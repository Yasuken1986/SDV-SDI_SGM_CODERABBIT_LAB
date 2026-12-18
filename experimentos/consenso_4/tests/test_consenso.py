from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import soundfile as sf

from consenso import (Suspended, STFT, check_config, prior_weights, process_channel,
                      projected, run)
from fixtures import CONFIG, dump, fixture
from statistics_c4 import combine, correlation, covariance, ess, solve_qp


class Kernels(unittest.TestCase):
    def test_schema(self):
        check_config(CONFIG)
        for patch_values in ({"den_eps": True}, {"gamma_prior": float("nan")},
                             {"mask_extraction_mode": "magnitude_ratio"},
                             {"magnitude_epsilon_amplitude": .01},
                             {"band_edges_bins": [0, 4]}, {"qp": None},
                             {"max_cov_cond": float("inf")}):
            with self.subTest(values=patch_values), self.assertRaises(Suspended):
                check_config(CONFIG | patch_values)
        missing = dict(CONFIG)
        missing.pop("min_variance_floor")
        with self.assertRaises(Suspended):
            check_config(missing)

    def test_prior(self):
        ids = ["c", "a", "b"]
        cfg = CONFIG | {"prior_weights": {"a": [.3], "b": [.2], "c": [.5]}}
        weights, origin = prior_weights(cfg, ids)
        np.testing.assert_array_equal(weights, [[.5, .3, .2]])
        self.assertEqual(origin, "explicit")
        for bad in ({"a": .5, "b": .5}, {"a": True, "b": 0, "c": 0},
                    {"a": 1.001, "b": .1, "c": .1}, {"a": .9, "b": .05, "c": .05},
                    {"a": .3, "b": .3, "c": .4, "d": .1}):
            with self.subTest(prior=bad), self.assertRaises(Suspended):
                prior_weights(CONFIG | {"prior_weights": bad}, ids)

    def test_projection_and_classification(self):
        x = np.array([[2j, 0j, 0.125j, 0.0625j]])
        stems = np.repeat(x[..., None], 3, axis=2)
        self.assertTrue(np.allclose(projected(np.array([[-2j, 2j, 9j]]), x[0, :1],
                                             np.array([4.]), 1.), [[0, .8, 1]]))
        c = CONFIG | {"projection_min_mix_power": 0.015625, "band_edges_bins": [0, 4]}
        d = {}
        y = process_channel(x, stems, c, np.array([[.25, .25, .5]]), ["a","b","c"], d)
        self.assertEqual((d["exact_mix_null"], d["unresolved_cells"], d["valid_cells"]), (1, 2, 1))
        self.assertEqual(y[0, 1], x[0, 1])
        self.assertIsNone(d["blocks"][0]["omega"])
        self.assertEqual(d["blocks"][0]["prior_cells"], 1)

    def test_disagreement_includes_block_without_observations(self):
        x = np.array([[0j, 0j], [0j, 0j], [2j, 0j], [0j, 0j]])
        stems = np.zeros((4, 2, 3), dtype=complex)
        stems[2, 0] = [-2j, 2j, 9j]
        c = CONFIG | {"analysis_window_frames": 2, "band_edges_bins": [0, 2],
                      "projected_epsilon_power": 1.0}
        report = {}
        process_channel(x, stems, c, np.array([[.25, .25, .5]]), ["a", "b", "c"], report)
        empty, mixed = report["blocks"]
        self.assertEqual(empty["support"], "no_observations")
        self.assertIsNone(empty["omega"])
        absent = dict(valid=0, D=None, u_dis=None, denominator=None, reason="no_observations")
        self.assertEqual(empty["disagreement"], [dict(frame=i, **absent) for i in (0, 1)])
        self.assertEqual(mixed["disagreement"][1], dict(frame=3, **absent))
        present = mixed["disagreement"][0]
        self.assertEqual((present["frame"], present["valid"], present["reason"]), (2, 1, None))
        expected_d = 14/75  # Variance across projected, clipped masks [0, .8, 1].
        self.assertAlmostEqual(present["D"], expected_d)
        self.assertAlmostEqual(present["denominator"], expected_d + c["tau_unc"])
        self.assertAlmostEqual(present["u_dis"], expected_d/(expected_d + c["tau_unc"]))

    def test_covariance_and_correlations(self):
        masks = np.array([[0, .5, 1], [1, .5, 0]])
        a, reg = covariance(masks, .25, .01)
        expected = np.outer([-.5, 0, .5], [-.5, 0, .5])
        np.testing.assert_array_equal(a, expected)
        np.testing.assert_allclose(reg, .75*expected + (.25/6+.01)*np.eye(3))
        r = correlation(reg, 1e-12)
        np.testing.assert_allclose(r, reg/np.sqrt(np.outer(reg.diagonal(), reg.diagonal())))
        self.assertEqual(ess(a, 1e-10, 1e-12), (None, None, "degenerate_variance"))
        self.assertEqual(ess(np.zeros((3,3)), 1e-10, 1e-12),
                         (None, 0., "zero_discrepancy_consensus"))
        same, _ = covariance(np.full((4,3), .1), .25, .01)
        self.assertFalse(np.any(same))
        diff, value, status = ess(np.eye(3)-np.ones((3,3))/3, 1e-10, 1e-12)
        np.testing.assert_allclose(diff, 1.5*np.eye(3)-.5)
        self.assertAlmostEqual(value, 2)
        self.assertEqual(status, "valid")

    def test_qp_certificate(self):
        r = np.array([[1, .95, .95], [.95, 1, .2], [.95, .2, 1]])
        # Positive definite case with correlated model a at a binding lower bound.
        r[0,1] = r[1,0] = r[0,2] = r[2,0] = .75
        c = CONFIG | {"gamma_prior": 0}
        p = np.full(3, 1/3)
        cert, reason = solve_qp(r, p, ["a","b","c"], c)
        self.assertIsNone(reason)
        np.testing.assert_allclose(cert["weights"], [.1, .45, .45], atol=1e-14)
        self.assertEqual(cert["active"], ["a"])
        self.assertGreater(cert["mu"][0], 0)
        self.assertLess(cert["stationarity"], 1e-10)
        self.assertLess(cert["complementarity"], 1e-10)
        self.assertEqual(solve_qp(r, p, ["a","b","c"], c)[0], cert)
        self.assertEqual(solve_qp(r, p, ["a","b","c"], c | {"qp": c["qp"] | {"max_active_sets": 6}}),
                         (None, "active_set_budget"))

    def test_exact_mask_range(self):
        mask = np.ones((1,3))
        np.testing.assert_array_equal(combine(mask, [.25,.25,.5])[0], [1.])
        excess = np.nextafter(.25, 1.)
        self.assertEqual(sum([excess, .25, .5]), 1)
        self.assertEqual(combine(mask, [excess,.25,.5])[1][0], 0)
        self.assertIsNotNone(combine(mask, [.4,.4,.2000000000001])[1])
        np.testing.assert_allclose(combine(np.array([[0.,.4,.6]]), [.25,.25,.5])[0], [.4])

    def test_stft_geometry(self):
        x = np.arange(31, dtype=float)/100
        stft = STFT(CONFIG, len(x))
        np.testing.assert_allclose(stft.synthesize(stft.analyze(x)), x, atol=1e-15)
        with self.assertRaisesRegex(Suspended, "nola"):
            STFT(CONFIG | {"stft": CONFIG["stft"] | {"hop_length": 8}}, len(x))


class Execution(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def run_fixture(self, name="out"):
        return run(self.root/"config.json", self.root/"manifest.json", self.root/name)

    def test_success_reproducible(self):
        fixture(self.root)
        report = self.run_fixture()
        self.assertEqual(report["status"], "SUCCESS")
        self.assertEqual(report, self.run_fixture("repeat"))
        for name in ("SDV", "SDI"):
            a, rate = sf.read(self.root/"out"/f"{name}.wav")
            self.assertEqual((a.shape, rate), ((31, 2), 8000))
            self.assertEqual((self.root/"out"/f"{name}.wav").read_bytes(),
                             (self.root/"repeat"/f"{name}.wav").read_bytes())
        self.assertEqual(report["C7"], "NOT_EXECUTED")

    def test_admission_and_branch_isolation(self):
        _, m = fixture(self.root)
        m["branch_sdv"][0]["model_id"] = m["branch_sdv"][1]["model_id"]
        m["branch_sdv"][2]["source_mix_sha256"] = "0"*64
        dump(self.root/"manifest.json", m)
        r = self.run_fixture()
        self.assertEqual(r["branches"]["branch_sdv"]["status"], "SUSPENDED")
        self.assertEqual([x["reason"] for x in r["branches"]["branch_sdv"]["rejected"]],
                         ["duplicate_model_identity", "duplicate_model_identity", "source_mix_mismatch"])
        self.assertEqual(r["branches"]["branch_sdi"]["status"], "SUCCESS")
        self.assertFalse((self.root/"out"/"SDV.wav").exists())

    def test_exact_null_channel(self):
        fixture(self.root, mute_right=True)
        r = self.run_fixture()
        self.assertEqual(r["status"], "SUCCESS")
        self.assertGreater(r["branches"]["branch_sdv"]["channels"]["R"]["exact_mix_null"], 0)
        samples, _ = sf.read(self.root/"out"/"SDV.wav")
        np.testing.assert_array_equal(samples[:, 1], 0)
        self.assertTrue(np.any(samples[:, 0]))

    def test_no_observations(self):
        fixture(self.root, zero=True)
        r = self.run_fixture()
        self.assertEqual(r["status"], "SUSPENDED")
        self.assertEqual(list((self.root/"out").glob("*.wav")), [])

    def test_fallback_and_low_energy(self):
        cfg, _ = fixture(self.root)
        cfg["branch_sdv"]["stat_min_mean_mix_power"] = 100.
        cfg["branch_sdi"]["projection_min_mix_power"] = 100.
        dump(self.root/"config.json", cfg)
        r = self.run_fixture()
        sdv, sdi = (r["branches"][name] for name in ("branch_sdv","branch_sdi"))
        self.assertEqual((sdv["status"], sdi["status"]), ("FALLBACK_PRIOR", "SUSPENDED"))
        blocks = sdv["channels"]["L"]["blocks"]
        self.assertTrue(all(b["omega"] is None and b["ess"] is None for b in blocks))
        self.assertTrue(all(b["prior_cells"] == b["valid"] for b in blocks))
        self.assertGreater(sdi["channels"]["L"]["unresolved_cells"], 0)
        self.assertFalse((self.root/"out"/"SDI.wav").exists())

    def test_write_failure_isolated(self):
        fixture(self.root)
        from consenso import write_verified
        def fail_one(path, data, rate):
            if path.name == "SDV.wav":
                raise OSError("synthetic_write_failure")
            return write_verified(path, data, rate)
        with patch("consenso.write_verified", side_effect=fail_one):
            r = self.run_fixture()
        self.assertEqual(r["status"], "FAILED")
        self.assertEqual(r["branches"]["branch_sdi"]["status"], "SUCCESS")
        self.assertEqual(sorted(p.name for p in (self.root/"out").iterdir()), ["SDI.wav","report.json"])


    def test_channel_independence(self):
        fixture(self.root)
        first = self.run_fixture()["branches"]["branch_sdv"]["channels"]
        fixture(self.root, right_gain=.77)
        second = self.run_fixture("changed")["branches"]["branch_sdv"]["channels"]
        self.assertEqual(first["L"], second["L"])
        self.assertNotEqual(first["R"], second["R"])
        a, _ = sf.read(self.root/"out"/"SDV.wav")
        b, _ = sf.read(self.root/"changed"/"SDV.wav")
        np.testing.assert_array_equal(a[:, 0], b[:, 0])
        self.assertTrue(np.any(a[:, 1] != b[:, 1]))

    def test_indefinite_r_reg_uses_prior_even_with_positive_hessian(self):
        cfg, _ = fixture(self.root)
        r_reg = np.array([[1., .9, .9], [.9, 1., -.9], [.9, -.9, 1.]])
        for branch in cfg.values():
            branch["gamma_prior"] = 1.
        dump(self.root/"config.json", cfg)
        self.assertLess(np.linalg.eigvalsh(r_reg)[0], 0)
        np.linalg.cholesky(2*(r_reg + np.eye(3)))
        self.assertLess(np.linalg.cond(r_reg), cfg["branch_sdv"]["max_cov_cond"])
        with patch("consenso.correlation", return_value=r_reg), patch("consenso.solve_qp") as qp:
            report = self.run_fixture()
        qp.assert_not_called()
        self.assertEqual(report["status"], "FALLBACK_PRIOR")
        for state in report["branches"].values():
            self.assertEqual(state["status"], "FALLBACK_PRIOR")
            self.assertTrue((self.root/"out"/state["wav"]).is_file())
            blocks = [b for c in state["channels"].values() for b in c["blocks"] if b["valid"]]
            self.assertTrue(blocks)
            for block in blocks:
                self.assertIs(block["r_reg_positive_definite"], False)
                self.assertEqual(block["fallback_cause"],
                                 "regularized_correlation_not_positive_definite")
                self.assertEqual(block["weights_origin"], "prior")
                self.assertEqual(block["weights"], state["prior"][block["band"]])
                self.assertEqual(block["prior_cells"], block["valid"])

    def test_reg_guard_and_exact_range_failed(self):
        cfg, m = fixture(self.root)
        cfg["branch_sdv"]["max_cov_cond"] = 1.
        cfg["branch_sdi"]["stat_min_mean_mix_power"] = 100.
        cfg["branch_sdi"]["prior_weights"] = {"m0": .25, "m1": .5,
                                             "m2": float(np.nextafter(.25, 1))}
        data, rate = sf.read(self.root/"mix.wav")
        from hashlib import sha256
        for i, row in enumerate(m["branch_sdi"]):
            p = self.root/row["path"]
            sf.write(p, data*(i+2), rate, subtype="DOUBLE")
            row["sha256"] = sha256(p.read_bytes()).hexdigest()
        dump(self.root/"manifest.json", m)
        dump(self.root/"config.json", cfg)
        r = self.run_fixture()
        sdv, sdi = (r["branches"][name] for name in ("branch_sdv","branch_sdi"))
        self.assertEqual((sdv["status"], sdi["status"]), ("FALLBACK_PRIOR", "FAILED"))
        self.assertEqual(r["status"], "FAILED")
        self.assertTrue(any(b["fallback_cause"] == "regularized_correlation_condition"
                            and b["r_reg_condition"] > 1 for b in sdv["channels"]["L"]["blocks"]))
        self.assertEqual(sdi["incidents"][0]["reason"], "mask_out_of_range")
        self.assertFalse((self.root/"out"/"SDI.wav").exists())
