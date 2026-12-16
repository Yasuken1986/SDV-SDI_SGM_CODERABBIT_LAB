"""Pruebas de integración locales con expedientes sintéticos de C1."""
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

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
CORE_STEMS = {"sdv": ("other", "other", "instrumental", "instrum"), "sdi": ("vocals",) * 4}


def apply_core_options(fixture, melband="11", *, stem_overrides=None):
    for branch in ("sdv", "sdi"):
        for idx, row in enumerate(fixture.rows[branch]):
            options = dict(CORE_OPTIONS[idx])
            if idx == 1:
                options["add_opt1"] = melband
            row["mvsep_config"] = options
            stem = (stem_overrides or {}).get((branch, idx), CORE_STEMS[branch][idx])
            row["source_output_name"] = stem
            rec = fixture.records[branch][idx]
            review = fixture.reviews[idx + (4 if branch == "sdi" else 0)]
            for kind in ("request", "response"):
                path = fixture.case / rec[kind]["artifact"]["file_path"]
                data = json.loads(path.read_text())
                data["mvsep_config"] = options
                if kind == "response":
                    data["output"]["name"] = stem
                historico.dump(path, data)
                rec[kind]["artifact"] = historico.desc(path)
                review[kind + "_sha256"] = historico.desc(path)["sha256"]
            review["binding"]["mvsep_config"] = options
            review["binding"]["source_output_name"] = stem
            checks = review["checks"]
            support = fixture.trust / next(iter(checks.values()))["artifact"]["file_path"]
            data = json.loads(support.read_text())
            for entry in data.values():
                entry["output"] = stem
            historico.dump(support, data)
            for check in checks.values():
                check["artifact"] = historico.desc(support)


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
                    self.assertEqual(tuple(x["provenance"]["source_output_name"]
                                           for x in state["inputs"]), CORE_STEMS[branch])
                    self.assertTrue(all("sha256" in x["audio"] for x in state["inputs"]))
                    self.assertIn("configuration", state)
                    self.assertEqual(state["validations"]["provenance_and_temporal_review"],
                                     "PASS_LIMITED")
                self.assertEqual(set(report["diagnostic_residual"]), {"L", "R"})
                self.assertEqual(report["mix_original"]["sha256"], f.cfg["mix_original"]["sha256"])

    def test_core4_bloquea_stem_incorrecto_aunque_la_procedencia_coincida(self):
        invalid_stems = {"sdv": ("instrumental", "vocals", "instrum", "other"),
                         "sdi": ("other", "Vocals", "vocals ", "instrumental")}
        for branch, stems in invalid_stems.items():
            sibling = "sdi" if branch == "sdv" else "sdv"
            for idx, stem in enumerate(stems):
                with self.subTest(branch=branch, model=idx, stem=stem):
                    f = self.fixture(f"bad-stem-{branch}-{idx}", core=True)
                    apply_core_options(f, stem_overrides={(branch, idx): stem})
                    report = f.run({})
                    historico.status(report, **{branch: "stem Core-4 incompatible", sibling: None})
                    reason = report["branches"][branch]["reason"]
                    self.assertIn(f.rows[branch][idx]["model_id"], reason)
                    self.assertIn(branch.upper(), reason)
                    self.assertIn(f"observado {stem!r}, esperado {CORE_STEMS[branch][idx]!r}", reason)
                    self.assertFalse((f.output / f"{branch.upper()}.wav").exists())
                    self.assertTrue((f.output / f"{sibling.upper()}.wav").is_file())

    def test_custom_no_aplica_el_mapa_core4(self):
        f = self.fixture("custom-non-core4-stems", core=True)
        f.cfg["profile"] = "custom"
        apply_core_options(f, stem_overrides={("sdv", 0): "synthetic-instrumental",
                                              ("sdi", 0): "synthetic-vocal"})
        report = f.run({})
        self.assertEqual(report["status"], "PASS_LIMITED")
        historico.status(report, sdv=None, sdi=None)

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

    def test_core4_valida_conjunto_completo_por_modelo(self):
        models = ("M01_BS124", "M02_MEL", "M03_POLAR124", "M04_SUB")
        for model, valid in zip(models, CORE_OPTIONS, strict=True):
            self.assertTrue(c1.core4_config_valid(model, valid))
            integers = {key: int(value) for key, value in valid.items()}
            self.assertTrue(c1.core4_config_valid(model, integers))
            self.assertFalse(c1.core4_config_valid(model, {**valid, "output_format": "1"}))
            for key in {"add_opt2", "add_opt3"} - valid.keys():
                with self.subTest(model=model, parameter=key, problem="additional"):
                    self.assertFalse(c1.core4_config_valid(model, {**valid, key: "0"}))
            for key, value in valid.items():
                for invalid in (999, True, float(value)):
                    with self.subTest(model=model, parameter=key, invalid=invalid):
                        self.assertFalse(c1.core4_config_valid(model, {**valid, key: invalid}))
                with self.subTest(model=model, parameter=key, problem="missing"):
                    incomplete = {k: v for k, v in valid.items() if k != key}
                    self.assertFalse(c1.core4_config_valid(model, incomplete))

    def test_core4_bloquea_opcion_extra_admitida_en_otro_modelo(self):
        f = self.fixture("extra-core-option", core=True)
        apply_core_options(f)
        f.rows["sdv"][3]["mvsep_config"]["add_opt2"] = "2"
        report = f.run({})
        historico.status(report, sdv="configuración no corresponde", sdi=None)
        self.assertEqual(report["status"], "BLOCKED")

    def test_via_b_wav_reporte_bordes_e_independencia_lr(self):
        # A last partial hop exercises the right edge independently of frame alignment.
        with patch.object(historico, "N", 517):
            runs = []
            for left in (False, True):
                f = self.fixture(f"stft-left-{left}", left=left)
                report = f.run({})  # Provenance, render, export and JSON readback.
                historico.status(report, sdv=None, sdi=None)
                self.assertEqual(report["status"], "PASS_LIMITED")
                state = report["branches"]["sdi"]
                config = f.cfg["branch_sdi"]["config"]
                self.assertEqual(state["configuration"], config)
                self.assertEqual(state["variant"], "projected_real")
                self.assertEqual(state["stft_geometry"], {
                    "padding_each_edge": 64, "crop_frames": 517, "cola": True, "nola": True,
                })
                self.assertEqual(set(state["roundtrip"]), {"L", "R"})
                for metrics in state["roundtrip"].values():
                    self.assertTrue(0 <= metrics["relative_rms"] <= 1e-6)
                    self.assertTrue(0 <= metrics["normalized_max"] <= 1e-5)
                wav = f.output / "SDI.wav"
                self.assertEqual(state["output"], wav.name)
                self.assertEqual(state["output_sha256"], historico.desc(wav)["sha256"])
                self.assertEqual(sf.info(wav).format, "WAV")
                self.assertEqual(sf.info(wav).subtype, "PCM_16")
                output = f.samples("sdi")  # Also checks shape and sample rate.
                # These stems are nearly proportional to the mix (PCM rounding).
                # Check every sample, including the first and final partial hops.
                expected = f.mix - np.mean(f.stems["sdi"], axis=0)
                np.testing.assert_allclose(output, expected, atol=2, rtol=0)
                runs.append(output)
            self.assertTrue(np.any(runs[0][:, 0] != runs[1][:, 0]))
            np.testing.assert_array_equal(runs[0][:, 1], runs[1][:, 1])

    def test_via_b_suspende_solo_sdi_si_stft_no_es_valida(self):
        cases = (
            ({"hop_length": 15}, "hop_length debe dividir"),
            ({"hop_length": 64}, "NOLA incumplida"),
            ({"hop_length": 32, "analysis_window": "hann"}, "COLA incumplida"),
        )
        for idx, (params, expected) in enumerate(cases):
            with self.subTest(params=params):
                f = self.fixture(f"bad-stft-{idx}")
                f.cfg["branch_sdi"]["config"]["stft_params"].update(params)
                self.assert_stft_block(f, expected)

    def test_via_b_suspende_y_conserva_metricas_si_falla_roundtrip(self):
        f = self.fixture("bad-roundtrip")
        # Test-only stricter limit forces failure without replacing the transform.
        with patch.object(c1, "RMS_LIMIT", 0.0):
            state = self.assert_stft_block(f, "error de reconstrucción STFT/iSTFT")
        self.assertEqual(set(state["roundtrip"]), {"L", "R"})
        self.assertTrue(any(m["relative_rms"] > 0 for m in state["roundtrip"].values()))

    def assert_stft_block(self, fixture, expected):
        report = fixture.run({})
        historico.status(report, sdv=None, sdi=expected)
        self.assertEqual(report["status"], "BLOCKED")
        self.assertIsNone(report["diagnostic_residual"])
        self.assertFalse((fixture.output / "SDI.wav").exists())
        state = report["branches"]["sdi"]
        self.assertNotIn("output", state)
        self.assertNotIn("output_sha256", state)
        np.testing.assert_array_equal(fixture.samples("sdv"),
                                      np.rint(fixture.mix - np.mean(fixture.stems["sdv"], axis=0)))
        return state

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
