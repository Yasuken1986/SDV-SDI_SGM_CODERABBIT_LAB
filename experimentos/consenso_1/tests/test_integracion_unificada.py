"""CR-02: selección de ejecución y trazabilidad con expedientes sintéticos."""
import json
import unittest
from unittest.mock import patch

from test_flujo_sintetico import c1, historico
import test_integracion_avg_wave as avg
import test_integracion_projected_real as projected


class C1UnifiedTests(unittest.TestCase):
    setUp = avg.IntegracionAvgWave.setUp
    expect = avg.IntegracionAvgWave.expect

    def fixture(self, name, variant):
        if variant == "avg_wave":
            return avg.IntegracionAvgWave.fixture(self, name)
        return projected.C1ProjectedReal.fixture(self, name)

    def no_export(self, state):
        for key in ("exported_variant", "output", "output_sha256"):
            self.assertNotIn(key, state)

    def blocked_before_dsp(self, f, reason):
        with patch.object(c1, "render_branch", wraps=c1.render_branch) as dsp:
            report = f.run({})
        dsp.assert_not_called()
        self.expect(report, "BLOCKED", "BLOCKED")
        self.assertEqual(report["selection_mode"], "unified")
        for state in report["branches"].values():
            self.assertIn(reason, state["reason"])
            self.assertNotIn("variant", state)
            self.no_export(state)
        self.assertEqual({p.name for p in f.output.iterdir()}, {"report.json"})
        return report

    def verify_variant(self, variant):
        f = self.fixture(variant, variant)
        legacy = f.run({})
        legacy_output = f.output
        f.output = self.root / f"{variant}-unified"
        f.cfg["variant"] = variant
        report = f.run({})
        self.expect(report)
        self.assertEqual(report["requested_variant"], variant)
        self.assertEqual(report["selection_mode"], "unified")
        self.assertEqual(report["configuration_sha256"],
                         historico.desc(f.case / "config.json")["sha256"])
        for branch, state in report["branches"].items():
            self.assertEqual(state["variant"], variant)
            self.assertEqual(state["exported_variant"], variant)
            output = f.output / state["output"]
            self.assertEqual(output.read_bytes(), (legacy_output / state["output"]).read_bytes())
            self.assertEqual(state["output_sha256"], historico.desc(output)["sha256"])
            self.assertEqual({k: v for k, v in state.items() if k != "exported_variant"},
                             legacy["branches"][branch])
        self.assertEqual(report["diagnostic_residual"], legacy["diagnostic_residual"])

    def test_selects_avg_wave(self):
        self.verify_variant("avg_wave")

    def test_selects_projected_real(self):
        self.verify_variant("projected_real")

    def test_invalid_variant_values(self):
        for index, value in enumerate((None, "", "waveform", "AVG_WAVE", True, [])):
            with self.subTest(value=value):
                f = self.fixture(f"bad-{index}", "avg_wave")
                f.cfg["variant"] = value
                self.assertIsNone(self.blocked_before_dsp(f, "variant debe ser")["requested_variant"])

    def test_mixed_selection_rejected_even_with_local_manifest_fault(self):
        for variant in ("avg_wave", "projected_real"):
            with self.subTest(variant=variant):
                f = self.fixture(variant, "avg_wave")
                f.cfg["branch_sdi"]["config"] = f.original_sdi_config
                f.cfg["variant"] = variant
                f.rows["sdv"] = None
                report = self.blocked_before_dsp(f, "incompatible con variant")
                self.assertEqual(report["requested_variant"], variant)

    def test_invalid_profile(self):
        f = self.fixture("custom", "avg_wave")
        f.cfg.update(profile="custom", variant="avg_wave")
        self.blocked_before_dsp(f, "selección unificada exige perfil core4")

    def test_cli_rejects_flag_conflicting_or_matching(self):
        for variant in ("avg_wave", "projected_real"):
            with self.subTest(variant=variant):
                f = self.fixture(variant, variant)
                f.run({})  # Serialize the fixture once in legacy mode.
                f.cfg["variant"] = variant
                config = f.case / "config.json"
                historico.dump(config, f.cfg)
                out = self.root / (variant + "-reject")
                with patch.object(c1, "render_branch", wraps=c1.render_branch) as dsp:
                    code = c1.main([str(config), str(out), "--trusted-review-path",
                                    str(f.registry), "--core4-avg-wave"])
                dsp.assert_not_called()
                self.assertEqual(code, 2)
                report = json.loads((out / "report.json").read_text())
                self.assertEqual(report["requested_variant"], variant)
                self.expect(report, "BLOCKED", "BLOCKED")
                for state in report["branches"].values():
                    self.assertIn("mutuamente excluyentes", state["reason"])
                    self.assertNotIn("variant", state)
                    self.no_export(state)
                self.assertEqual({p.name for p in out.iterdir()}, {"report.json"})

    def test_legacy_mixed_and_cli_keep_old_schema(self):
        f = self.fixture("mixed", "avg_wave")
        f.cfg["branch_sdi"]["config"] = f.original_sdi_config
        report = f.run({})
        self.expect(report)
        self.assertNotIn("selection_mode", report)
        self.assertNotIn("requested_variant", report)
        for branch, variant in (("sdv", "avg_wave"), ("sdi", "projected_real")):
            self.assertEqual(report["branches"][branch]["variant"], variant)
            self.assertNotIn("exported_variant", report["branches"][branch])
        out = self.root / "legacy-cli"
        code = c1.main([str(f.case / "config.json"), str(out), "--trusted-review-path",
                        str(f.registry), "--core4-avg-wave"])
        self.assertEqual(code, 2)
        legacy = json.loads((out / "report.json").read_text())
        self.expect(legacy, "PASS_LIMITED", "BLOCKED")
        self.assertNotIn("requested_variant", legacy)
        self.assertEqual((out / "SDV.wav").read_bytes(), (f.output / "SDV.wav").read_bytes())
        self.assertFalse((out / "SDI.wav").exists())

    def test_local_failure_before_and_after_dispatch(self):
        for fault in ("provenance", "nola"):
            with self.subTest(fault=fault):
                f = self.fixture(fault, "projected_real")
                f.cfg["variant"] = "projected_real"
                if fault == "provenance":
                    f.reviews.pop(0)
                else:
                    p = f.cfg["branch_sdv"]["config"]["stft_params"]
                    p["hop_length"] = p["n_fft"]
                report = f.run({})
                self.expect(report, "BLOCKED")
                self.assertEqual(report["requested_variant"], "projected_real")
                failed, valid = (report["branches"][b] for b in ("sdv", "sdi"))
                self.no_export(failed)
                if fault == "provenance":
                    self.assertNotIn("variant", failed)
                    self.assertIn("sin revisión independiente", failed["reason"])
                else:
                    self.assertEqual(failed["variant"], "projected_real")
                    self.assertIn("NOLA", failed["reason"])
                self.assertEqual(valid["variant"], "projected_real")
                self.assertEqual(valid["exported_variant"], "projected_real")
                self.assertEqual(valid["output_sha256"],
                                 historico.desc(f.output / valid["output"])["sha256"])
                self.assertIsNone(report["diagnostic_residual"])

    def test_shared_identity_not_hidden_by_local_parameter_error(self):
        f = self.fixture("duplicate", "projected_real")
        f.cfg["variant"] = "projected_real"
        f.cfg["branch_sdv"]["config"]["epsilon"] = 0
        f.rows["sdv"][0]["id"] = f.rows["sdi"][0]["id"]
        report = self.blocked_before_dsp(f, "ID o SHA-256 repetido")
        self.assertEqual(report["requested_variant"], "projected_real")

    def test_cross_branch_jobs_preserved(self):
        f = avg.IntegracionAvgWave.fixture(self, "jobs", mismatched_job=True)
        f.cfg["variant"] = "avg_wave"
        self.blocked_before_dsp(f, "no acreditan los mismos cuatro trabajos")
