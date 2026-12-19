"""Scope barrier tests; every WAV used here comes from synthetic fixtures."""
from copy import deepcopy
from hashlib import sha256
import json
import math
from pathlib import Path
import unittest
from unittest.mock import patch

from experimentos.consenso_5.tests.test_sintesis import Campaign as Fixture
from experimentos.consenso_5.tests.test_sintesis import _seal, avg_fixtures, s


class ScopeTests(unittest.TestCase):
    # Reuse setup without importing the historical campaign into unittest discovery.
    setUp = Fixture.setUp
    add_provenance = Fixture.add_provenance

    def run_case(self, name, reason=None):
        dest = self.root / name
        before = set(self.root.iterdir())
        mix = self.f.cfg["mix_original"]
        if reason is None:
            report = s.synthesize(self.f.case, mix, self.rows, self.f.registry,
                                  self.specs, dest, output_subtype="PCM_16")
            self.assertEqual(report["status"], "PASS_LIMITED", report)
            self.assertEqual(report["scope"], "synthetic")
            self.assertEqual(report["synthetic_provenance"]["mix"]["sha256"], mix["sha256"])
            for branch in s.BRANCHES:
                proofs = report["synthetic_provenance"]["branches"][branch]
                self.assertEqual(len(proofs), len(self.rows[branch]))
            self.assertEqual(sorted(p.name for p in dest.iterdir()),
                             ["SDI.wav", "SDV.wav", "report.json"])
        else:
            with (patch.object(s.Grid, "analyze") as stft,
                  patch.object(s.cert, "certify_cell") as cert,
                  patch.object(s.c1, "encode") as encode):
                report = s.synthesize(self.f.case, mix, self.rows, self.f.registry,
                                      self.specs, dest, output_subtype="PCM_16")
                for fn in (stft, cert, encode):
                    fn.assert_not_called()
            self.assertEqual(report["status"], "BLOCKED")
            self.assertEqual(report["code"], "synthetic_scope_rejected")
            self.assertEqual(report["reason"], reason)
            self.assertEqual(report["scope"], "unverified")
            self.assertEqual(report["stage"], "admission")
            self.assertTrue(all(v == 0 for v in report["counts"].values()))
            self.assertFalse(dest.exists())
            self.assertNotIn("outputs", report)
            failure = self.root / (name + ".failure.json")
            self.assertEqual(set(self.root.iterdir()) - before, {failure})
            self.assertEqual(json.loads(failure.read_text()), report)
        print("SCOPE_JSON", json.dumps(dict(case=name, report=report), sort_keys=True))
        return report

    def test_nominal_repetition(self):
        first = self.run_case("first")
        self.assertEqual(first, self.run_case("second"))
        old = json.loads(Path("auditorias/validacion_c5_integral/report.json").read_text())
        historical_comparison = deepcopy(first)
        # The fixture predates synthetic_provenance, which run_case checks separately.
        del historical_comparison["synthetic_provenance"]
        for branch in ("branch_sdi", "branch_sdv"):
            for channel in ("L", "R"):
                current = historical_comparison["branches"][branch]["channels"][channel]
                historical = old["branches"][branch]["channels"][channel]
                # Only these FFT diagnostics may differ across platforms.
                for field, values, baseline in (
                    ("delta_stft", current, historical),
                    ("error", current["roundtrip"], historical["roundtrip"]),
                ):
                    with self.subTest(branch=branch, channel=channel, metric=field):
                        value = values.pop(field)
                        del baseline[field]
                        self.assertIn(type(value), (int, float))
                        self.assertTrue(math.isfinite(value), value)
                        if field == "error":
                            self.assertLessEqual(value, 1e-10)
        self.assertEqual(historical_comparison, old)

        for path in (self.root / "first").iterdir():
            self.assertEqual(path.read_bytes(), (self.root / "second" / path.name).read_bytes())
        for name, expected in (
            ("SDI.wav", "6814dc22c8d7078939618bb239ff1044e177115c976ccffe28f3b510bd7fe4e7"),
            ("SDV.wav", "77b1af20b57aa89ae851f64b6034f6ec208c5f1442f3d96f97fb5a4515def9ff"),
        ):
            with self.subTest(wav=name):
                self.assertEqual(sha256((self.root / "first" / name).read_bytes()).hexdigest(),
                                 expected)

    def test_mix_missing(self):
        self.f.cfg["mix_original"].pop("synthetic_provenance")
        self.assertEqual(self.run_case("mix_missing", "missing_or_incomplete_synthetic_provenance")
                         ["asset"], "mix")

    def test_guide_missing_even_at_zero_weight(self):
        row = self.rows["branch_sdv"][0]
        self.assertEqual(self.specs["branch_sdv"]["weights"][row["model_id"]], 0.)
        row.pop("synthetic_provenance")
        self.assertEqual(self.run_case("guide_missing", "missing_or_incomplete_synthetic_provenance")
                         ["asset"], row["id"])

    def test_declared_real_and_mixed(self):
        mix = self.f.cfg["mix_original"]
        with patch.dict(mix["synthetic_provenance"], generator="real_recording"):
            self.run_case("real_mix_claim", "unsupported_synthetic_recipe")
        self.rows["branch_sdi"][1]["model_family"] = "real_model"
        self.run_case("mixed_guide_claim", "non_synthetic_model_family")

    def test_unknown_and_incomplete(self):
        row = self.rows["branch_sdi"][1]
        proof = row["synthetic_provenance"]
        with patch.dict(proof, recipe="unknown"):
            self.run_case("unknown", "unsupported_synthetic_recipe")
        proof.pop("job_id")
        self.run_case("incomplete", "missing_or_incomplete_synthetic_provenance")

    def test_cross_bundle_claim(self):
        row = self.rows["branch_sdv"][1]
        with patch.dict(row["synthetic_provenance"], mix_sha256="a"*64):
            self.run_case("cross_bundle", "synthetic_identity_mismatch")

    def test_false_claim_with_consistent_hashes_even_at_zero_weight(self):
        stem = deepcopy(self.f.stems["sdv"][0])
        stem[0, 0] += 1
        avg_fixtures.IntegracionAvgWave.replace_audio(self, self.f, "sdv", 0, stem)
        self.rows = _seal(self.f)
        self.add_provenance()
        self.assertEqual(self.run_case("false_claim", "samples_do_not_match_synthetic_recipe")
                         ["asset"], "sdv0")


del Fixture
