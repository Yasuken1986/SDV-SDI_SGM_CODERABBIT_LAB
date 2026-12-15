"""Pruebas de integración locales con expedientes sintéticos de C1."""
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "experimentos/consenso_1"))
import consenso as c1

spec = importlib.util.spec_from_file_location(
    "fixtures_historicos_c1", ROOT / "auditorias/validacion_c1/sintetico.py")
historico = importlib.util.module_from_spec(spec)
spec.loader.exec_module(historico)

CORE_OPTIONS = [
    {"mvsep_sep_type": 40, "add_opt1": "171", "add_opt2": "2", "add_opt3": "0"},
    {"mvsep_sep_type": 48, "add_opt1": "11", "add_opt2": "2"},
    {"mvsep_sep_type": 123, "add_opt1": "163", "add_opt2": "2"},
    {"mvsep_sep_type": 146, "add_opt1": "189"},
]


def apply_core_options(fixture, melband="11"):
    for branch in ("sdv", "sdi"):
        for idx, row in enumerate(fixture.rows[branch]):
            options = dict(CORE_OPTIONS[idx])
            if idx == 1:
                options["add_opt1"] = melband
            row["mvsep_config"] = options
            rec = fixture.records[branch][idx]
            review = fixture.reviews[idx + (4 if branch == "sdi" else 0)]
            for kind in ("request", "response"):
                path = fixture.case / rec[kind]["artifact"]["file_path"]
                data = json.loads(path.read_text())
                data["mvsep_config"] = options
                historico.dump(path, data)
                rec[kind]["artifact"] = historico.desc(path)
                review[kind + "_sha256"] = historico.desc(path)["sha256"]
            review["binding"]["mvsep_config"] = options


class TestFlujoSintetico(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        historico.ROOT = self.root

    def fixture(self, name, **kwargs):
        return historico.Fixture(self.root / name, **kwargs)

    def test_core4_melband_11_y_4_configuracion_y_reporte(self):
        for variant in ("11", "4"):
            with self.subTest(variant=variant):
                f = self.fixture("core" + variant, core=True)
                apply_core_options(f, variant)
                report = f.run({})
                self.assertEqual(report["status"], "PASS_LIMITED")
                for branch in ("sdv", "sdi"):
                    state = report["branches"][branch]
                    self.assertEqual(state["status"], "PASS_LIMITED")
                    self.assertEqual(state["weights_shared_lr"], [0.25] * 4)
                    self.assertEqual(len(state["inputs"]), 4)
                    self.assertTrue(all("sha256" in x["audio"] for x in state["inputs"]))
                    self.assertIn("configuration", state)
                    self.assertEqual(state["validations"]["provenance_and_temporal_review"],
                                     "PASS_LIMITED")
                self.assertEqual(set(report["diagnostic_residual"]), {"L", "R"})
                self.assertEqual(report["mix_original"]["sha256"], f.cfg["mix_original"]["sha256"])

    def test_core4_rechaza_identificadores_y_opciones_no_autorizados(self):
        for i, (key, value) in enumerate((("mvsep_sep_type", 41), ("add_opt1", "999"),
                                          ("add_opt2", "8"), ("add_opt3", "1"))):
            with self.subTest(key=key):
                f = self.fixture(f"bad{i}", core=True)
                apply_core_options(f)
                f.rows["sdv"][0]["mvsep_config"][key] = value
                report = f.run({})
                self.assertEqual(report["status"], "BLOCKED")
                self.assertEqual(report["branches"]["sdv"]["status"], "BLOCKED")
                self.assertIn("configuración no corresponde", report["branches"]["sdv"]["reason"])

    def test_core4_rechaza_tipo_de_identidad_malformado(self):
        f = self.fixture("bad-model-id", core=True)
        apply_core_options(f)
        f.rows["sdv"][0]["model_id"] = []
        report = f.run({})
        self.assertEqual(report["status"], "BLOCKED")
        self.assertEqual(report["branches"]["sdv"]["status"], "BLOCKED")

    def test_k_cero_y_uno_suspenden_la_rama_con_informe(self):
        for k in (0, 1):
            with self.subTest(k=k):
                f = self.fixture(f"k{k}")
                f.rows["sdv"] = f.rows["sdv"][:k]
                report = f.run({})
                self.assertEqual(report["status"], "BLOCKED")
                self.assertEqual(report["branches"]["sdv"]["status"], "BLOCKED")
                self.assertEqual(report["branches"]["sdi"]["status"], "PASS_LIMITED")
                self.assertFalse((f.output / "SDV.wav").exists())
                self.assertTrue((f.output / "report.json").exists())

    def test_incomplete_duplicate_rate_length_and_missing_evidence(self):
        cases = (
            ("incomplete", lambda f: f.rows["sdv"][0].pop("model_name")),
            ("id", lambda f: f.rows["sdv"][1].update(id=f.rows["sdv"][0]["id"])),
            ("sha", lambda f: f.rows["sdv"][1].update(sha256=f.rows["sdv"][0]["sha256"])),
            ("sr", lambda f: f.rows["sdv"][0].update(sample_rate=16000)),
            ("length", lambda f: f.rows["sdv"][0].update(frames=10)),
            ("evidence", lambda f: f.records["sdv"][0].pop("request")),
        )
        for tag, mutate in cases:
            with self.subTest(tag=tag):
                f = self.fixture(tag)
                mutate(f)
                report = f.run({})
                self.assertEqual(report["status"], "BLOCKED")
                self.assertEqual(report["branches"]["sdv"]["status"], "BLOCKED")
                self.assertFalse((f.output / "SDV.wav").exists())

    def test_mix_silencioso_bloquea_ambas_ramas(self):
        f = self.fixture("silent")
        path = f.case / "mix.wav"
        sf.write(path, np.zeros((historico.N, 2)), historico.SR, subtype="PCM_16")
        f.cfg["mix_original"]["sha256"] = historico.desc(path)["sha256"]
        report = f.run({})
        self.assertEqual(report["status"], "BLOCKED")
        for branch in ("sdv", "sdi"):
            self.assertEqual(report["branches"][branch]["status"], "BLOCKED")
            self.assertIn("silencio", report["branches"][branch]["reason"])
            self.assertFalse((f.output / f"{branch.upper()}.wav").exists())

    def test_corruptos_y_geometria_real_incompatible(self):
        for tag in ("corrupt", "mono", "multicanal", "nan", "inf", "sr", "length"):
            with self.subTest(tag=tag):
                f = self.fixture("invalid-" + tag)
                row = f.rows["sdv"][0]
                path = f.case / row["file_path"]
                if tag == "corrupt":
                    path.write_bytes(b"RIFF invalid synthetic WAV")
                else:
                    channels = 1 if tag == "mono" else 3 if tag == "multicanal" else 2
                    frames = historico.N - 1 if tag == "length" else historico.N
                    rate = 16000 if tag == "sr" else historico.SR
                    data = np.full((frames, channels), 0.25, dtype=np.float32)
                    if tag in ("nan", "inf"):
                        data[0, 0] = np.nan if tag == "nan" else np.inf
                    sf.write(path, data, rate, subtype="FLOAT")
                    row.update(subtype="FLOAT", frames=frames, sample_rate=rate,
                               duration_seconds=frames / rate)
                row["sha256"] = historico.desc(path)["sha256"]
                report = f.run({})
                self.assertEqual(report["status"], "BLOCKED")
                self.assertEqual(report["branches"]["sdv"]["status"], "BLOCKED")
                self.assertEqual(report["branches"]["sdi"]["status"], "PASS_LIMITED")
                self.assertFalse((f.output / "SDV.wav").exists())

    def test_determinismo_y_ausencia_de_ganancia_en_flujo(self):
        f = self.fixture("repeat")
        first = f.run({})
        second_path = self.root / "repeat-output"
        code = c1.main([str(f.case / "config.json"), str(second_path),
                        "--trusted-review-path", str(f.registry)])
        self.assertEqual(code, 0)
        second = json.loads((second_path / "report.json").read_text())
        self.assertEqual(first["configuration_sha256"], second["configuration_sha256"])
        self.assertEqual(first["status"], second["status"])
        for branch in ("sdv", "sdi"):
            left = f.samples(branch)
            right, sr = sf.read(second_path / f"{branch.upper()}.wav", dtype="int16", always_2d=True)
            self.assertEqual(sr, historico.SR)
            np.testing.assert_array_equal(left, right)
        expected = np.rint(f.mix - np.mean(f.stems["sdv"], axis=0))
        np.testing.assert_array_equal(f.samples("sdv"), expected)

    def test_cli_devuelve_estado_bloqueado_y_no_sobrescribe(self):
        f = self.fixture("cli")
        f.run({}, "omitted")
        output = self.root / "cli-second"
        code = c1.main([str(f.case / "config.json"), str(output)])
        self.assertEqual(code, 2)
        self.assertEqual(json.loads((output / "report.json").read_text())["status"], "BLOCKED")
        marker = output / "marker"
        marker.write_text("conservar")
        with self.assertRaises(FileExistsError):
            c1.main([str(f.case / "config.json"), str(output)])
        self.assertEqual(marker.read_text(), "conservar")


if __name__ == "__main__":
    unittest.main()
