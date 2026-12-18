"""Campaña de integración Core-4: solo WAV y expedientes sintéticos."""
import json
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import soundfile as sf

import test_flujo_sintetico as flujo
from test_flujo_sintetico import apply_core_options, c1, historico



class IntegracionAvgWave(unittest.TestCase):
    setUp = flujo.TestFlujoSintetico.setUp

    def fixture(self, name="case", **kwargs):
        f = historico.Fixture(self.root / name, core=True, **kwargs)
        apply_core_options(f)
        f.original_sdi_config = f.cfg["branch_sdi"]["config"]
        for branch in ("sdv", "sdi"):
            f.cfg["branch_" + branch]["config"] = dict(
                fusion_domain="waveform", weighting_scheme="arithmetic")
        return f

    def run_case(self, f):
        def render(*args, **kwargs):
            return c1.render(*args, core4_avg_wave=True, **kwargs)

        with patch.object(historico, "c1", SimpleNamespace(render=render)):
            report = f.run({})
        self.assertEqual(report["validation"]["C7"], "NOT_EXECUTED")
        return report

    def expect(self, report, sdv="PASS_LIMITED", sdi="PASS_LIMITED"):
        self.assertEqual([report["branches"][x]["status"] for x in ("sdv", "sdi")],
                         [sdv, sdi])
        self.assertEqual(report["status"], "BLOCKED" if "BLOCKED" in (sdv, sdi)
                         else "PASS_LIMITED")

    def blocked_sdv(self, f, reason):
        report = self.run_case(f)
        self.expect(report, sdv="BLOCKED")
        self.assertIn(reason, report["branches"]["sdv"]["reason"])
        self.assertIsNone(report["diagnostic_residual"])
        return report

    def replace_audio(self, f, branch, index, data, *, subtype="PCM_16", rate=historico.SR):
        row = f.rows[branch][index]
        path = f.case / row["file_path"]
        sf.write(path, data, rate, subtype=subtype)
        geometry = dict(channels=2, frames=len(data), sample_rate=rate, subtype=subtype,
                        format="WAV", duration_seconds=len(data) / rate)
        row.update(historico.desc(path), **geometry)
        record = f.records[branch][index]["response"]
        response_path = f.case / record["artifact"]["file_path"]
        response = json.loads(response_path.read_text())
        response["output"]["download_sha256"] = row["sha256"]
        historico.dump(response_path, response)
        record["artifact"] = historico.desc(response_path)
        review = f.reviews[index + (4 if branch == "sdi" else 0)]
        review.update(response_sha256=record["artifact"]["sha256"],
                      download_sha256=row["sha256"], geometry=geometry)
        review["binding"]["download_sha256"] = row["sha256"]

    def oracle(self, f, branch):
        # Integer sample codes are exact for these short PCM16 fixtures.
        total = sum(stem.astype(np.int64) for stem in f.stems[branch])
        return np.rint((4 * f.mix.astype(np.int64) - total) / 4).astype(np.int16)

    def test_01_nominal(self):
        f = self.fixture()
        report = self.run_case(f)
        self.expect(report)
        self.assertEqual(report["configuration_sha256"],
                         historico.desc(f.case / "config.json")["sha256"])
        self.assertEqual(report["mix_original"]["sha256"], f.cfg["mix_original"]["sha256"])
        for branch, state in report["branches"].items():
            self.assertEqual(state["variant"], "avg_wave")
            self.assertEqual(state["weights_shared_lr"], [0.25] * 4)
            self.assertEqual([x["id"] for x in state["inputs"]],
                             [x["id"] for x in f.rows[branch]])
            self.assertEqual(state["manifest_sha256"],
                             f.cfg["branch_" + branch]["manifest"]["sha256"])
            self.assertEqual(state["output_sha256"],
                             historico.desc(f.output / state["output"])["sha256"])
            self.assertEqual(sf.info(f.output / state["output"]).subtype, "PCM_16")

        cli_out = self.root / "cli-out"
        self.assertEqual(c1.main([str(f.case / "config.json"), str(cli_out),
                                  "--trusted-review-path", str(f.registry),
                                  "--core4-avg-wave"]), 0)
        self.assertEqual(json.loads((cli_out / "report.json").read_text()), report)
        for subtype in ("PCM_24", "FLOAT"):
            with self.subTest(subtype=subtype):
                path = self.root / (subtype + ".wav")
                values = np.array([[0.125, -0.25]], dtype=np.float64)
                info = dict(subtype=subtype, frames=1, channels=2, sample_rate=8000, format="WAV")
                digest, exported = c1.encode(path, values, info)
                self.assertEqual(digest, historico.desc(path)["sha256"])
                self.assertEqual(sf.info(path).subtype, subtype)
                np.testing.assert_array_equal(exported, values)

    def test_02_formula_lr(self):
        f = self.fixture()
        self.expect(self.run_case(f))
        for branch in ("sdv", "sdi"):
            np.testing.assert_array_equal(f.samples(branch), self.oracle(f, branch))

    def test_03_independencia_lr(self):
        original, modified = self.fixture("original"), self.fixture("modified")
        stem = modified.stems["sdv"][0].copy()
        stem[:, 0] += 64
        self.replace_audio(modified, "sdv", 0, stem)
        for f in (original, modified):
            self.expect(self.run_case(f))
        delta = modified.samples("sdv").astype(int) - original.samples("sdv")
        np.testing.assert_array_equal(delta[:, 0], -16)
        np.testing.assert_array_equal(delta[:, 1], 0)
        np.testing.assert_array_equal(modified.samples("sdi"), original.samples("sdi"))

    def test_04_direccion(self):
        f = self.fixture()
        report = self.run_case(f)
        self.expect(report)
        for branch, other, role in (("sdv", "sdi", "instrumental"),
                                     ("sdi", "sdv", "vocal")):
            actual = f.samples(branch)
            np.testing.assert_array_equal(actual, self.oracle(f, branch))
            self.assertFalse(np.array_equal(actual, self.oracle(f, other)))
            self.assertTrue(all(row["role"] == role for row in f.rows[branch]))

    def test_05_id_duplicado(self):
        f = self.fixture()
        f.rows["sdv"][0]["id"] = f.rows["sdi"][0]["id"]
        report = self.run_case(f)
        self.expect(report, "BLOCKED", "BLOCKED")
        for state in report["branches"].values():
            self.assertIn("ID o SHA-256 repetido", state["reason"])

    def test_06_hash_duplicado(self):
        f = self.fixture()
        f.rows["sdv"][0]["sha256"] = f.rows["sdi"][0]["sha256"]
        f.rows["sdv"][0]["file_path"] = f.rows["sdi"][0]["file_path"]
        report = self.run_case(f)
        self.expect(report, "BLOCKED", "BLOCKED")
        for state in report["branches"].values():
            self.assertIn("ID o SHA-256 repetido", state["reason"])

    def test_07_geometria(self):
        f = self.fixture()
        self.replace_audio(f, "sdv", 0, f.stems["sdv"][0], rate=16000)
        self.blocked_sdv(f, "frecuencia, frames o duración distintos del Mix")

    def test_08_finitud(self):
        f = self.fixture()
        stem = f.stems["sdv"][0].astype(np.float64) / 32768
        stem[0, 0] = np.nan
        self.replace_audio(f, "sdv", 0, stem, subtype="FLOAT")
        self.blocked_sdv(f, "muestras no finitas")

    def test_09_silencio(self):
        f = self.fixture()
        self.replace_audio(f, "sdv", 0, np.zeros_like(f.stems["sdv"][0]))
        self.blocked_sdv(f, "silencio digital completo inesperado")

    def test_10_procedencia(self):
        f = self.fixture()
        f.reviews.pop(0)
        self.blocked_sdv(f, "sin revisión independiente")

    def test_11_trabajos(self):
        report = self.run_case(self.fixture(mismatched_job=True))
        self.expect(report, "BLOCKED", "BLOCKED")
        for state in report["branches"].values():
            self.assertEqual(len(state["inputs"]), 4)
            self.assertIn("no acreditan los mismos cuatro trabajos", state["reason"])

    def test_12_parcial(self):
        f = self.fixture()
        # A configuration valid for the general engine is outside this slice.
        f.cfg["branch_sdv"]["config"] = f.original_sdi_config
        self.blocked_sdv(f, "exige dominio waveform")
        np.testing.assert_array_equal(f.samples("sdi"), self.oracle(f, "sdi"))

        custom = self.fixture("custom")
        custom.cfg["profile"] = "custom"
        report = self.run_case(custom)
        self.expect(report, "BLOCKED", "BLOCKED")
        for state in report["branches"].values():
            self.assertIn("exige perfil core4", state["reason"])

    def test_13_rango(self):
        f = self.fixture()
        for i in range(4):
            stem = np.full_like(f.stems["sdv"][i], -32768 + i)
            self.replace_audio(f, "sdv", i, stem)
        self.blocked_sdv(f, "fuera del rango PCM")
        np.testing.assert_array_equal(f.samples("sdi"), self.oracle(f, "sdi"))

        for subtype, excess in (("PCM_24", 1.0), ("FLOAT", float(np.finfo(np.float32).max) * 2)):
            with self.subTest(subtype=subtype):
                path = self.root / (subtype + "-overflow.wav")
                info = dict(subtype=subtype, frames=1, channels=2, sample_rate=8000, format="WAV")
                with self.assertRaisesRegex(c1.Blocked, f"fuera del rango {subtype.split('_')[0]}"):
                    c1.encode(path, np.array([[excess, 0.0]]), info)
                self.assertFalse(path.exists())

    def test_14_residuo(self):
        f = self.fixture()
        report = self.run_case(f)
        self.expect(report)
        expected = (f.mix.astype(np.float64) - f.samples("sdv") - f.samples("sdi")) / 32768
        for i, channel in enumerate(("L", "R")):
            diag = report["diagnostic_residual"][channel]
            self.assertGreater(diag["peak"], 0)
            self.assertEqual(diag["peak"], np.max(np.abs(expected[:, i])))
            self.assertEqual(diag["rms"], np.sqrt(np.mean(expected[:, i] ** 2)))
