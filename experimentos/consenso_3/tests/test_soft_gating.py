import copy
import math
import unittest
from unittest.mock import patch

import numpy as np

from soft_gating import TAU_CONFIG, _interpolate, soft_gating


def fixture():
    config = dict(branch="branch_sdv", declared_ids=["A", "B", "C"],
                  admitted_ids=["A", "B", "C"], channels=["L", "R"],
                  fusion_domain="mask_stft", mask_extraction_mode="projected_real",
                  band_edges_hz=[0, 10, 20, 30], bin_hz=[0, 5, 10, 15, 20, 25, 30],
                  descriptor_ids=["u", "v"], softmax_temperature=1., alpha_reg=1.,
                  alpha_pen=1., band_smooth_radius=0, temporal_ema=0.,
                  smoothing_causality="causal_ema", den_eps=1e-15, sum_tol=1e-12,
                  model_profiles={"A": [[1., 0.]]*3, "B": [[0., 1.]]*3})
    cues = np.zeros((2, 3, 3, 2))
    cues[:, 1:, 1, 0] = 1.
    masks = np.stack([np.full((2, 3, 7), val) for val in (.125, .5, .875)])
    return config, cues, masks


def run(c, u, m, risks=None):
    return soft_gating(c, u, risks or {}, m, [c["mask_extraction_mode"]]*len(c["admitted_ids"]))


class GatingTests(unittest.TestCase):
    def test_oracle_and_reproducibility(self):
        c, u, masks = fixture()
        prior = [.25, .5, .25]
        c["prior_weights"] = {k: [p]*3 for k, p in zip(c["admitted_ids"], prior)}
        first, report = run(c, u, masks)
        other, report2 = run(copy.deepcopy(c), u.copy(), masks.copy())
        self.assertEqual(report, report2)
        for key in first:
            np.testing.assert_array_equal(first[key], other[key])
        np.testing.assert_array_equal(first["instant"][0, 0, 1], prior)
        a = .25 * math.e
        np.testing.assert_allclose(first["instant"][0, 1, 1], [a/(a+.75), .5/(a+.75), .25/(a+.75)])
        output = first["applied"]
        self.assertTrue(np.all(np.isfinite(output) & (output >= 0) & (output <= 1)))
        np.testing.assert_allclose(output.sum(axis=-1), 1, atol=c["sum_tol"], rtol=0)
        np.testing.assert_allclose(first["mask"], np.einsum("ctfk,kctf->ctf", output, masks))

    def test_extreme_softmax_and_prior_beta_zero(self):
        c, u, m = fixture()
        c.update(softmax_temperature=1e308, alpha_reg=1e308)
        r, report = run(c, u, m)
        self.assertEqual(report["fallbacks"], [])
        np.testing.assert_array_equal(r["instant"][0, 1, 1], [1., 0., 0.])
        c["softmax_temperature"] = 0
        r, _ = run(c, u, m)
        np.testing.assert_array_equal(r["instant"], np.full((2, 3, 3, 3), 1/3))

    def test_prior_selection_by_id_and_complementarity(self):
        c, u, m = fixture()
        c.update(prior_weights={"A": [.2]*3, "B": [.3]*3, "C": [.5]*3},
                 admitted_ids=["C", "A"], softmax_temperature=0)
        self.assertEqual(run(c, u, m[[2, 0]])[1]["reason"], "complementarity_not_attested")
        c["complementary_pair"] = ["A", "C"]
        result, _ = run(c, u, m[[2, 0]])
        np.testing.assert_allclose(result["applied"][0, 0, 0], [5/7, 2/7])
        c["admitted_ids"] = []
        self.assertEqual(run(c, u, m[:0])[1]["reason"], "insufficient_k")
        c["prior_weights"] = None
        with self.assertRaisesRegex(ValueError, "prior_weights"):
            run(c, u, m[:0])

    def test_frequency_edges_and_causal_ema(self):
        c, u, m = fixture()
        c.update(band_smooth_radius=1, temporal_ema=.5)
        r, _ = run(c, u, m)
        spike = r["instant"][0, 1, 1]
        flat = np.full(3, 1/3)
        np.testing.assert_allclose(r["smoothed"][0, 0], np.tile(flat, (3, 1)))
        np.testing.assert_allclose(r["smoothed"][0, 1, 0], .5*flat+.5*(flat+spike)/2)
        np.testing.assert_allclose(r["smoothed"][0, 1, 1], .5*flat+.5*(2*flat+spike)/3)
        np.testing.assert_allclose(r["smoothed"][0, 2, 0],
                                   .5*r["smoothed"][0, 1, 0]+.5*(flat+spike)/2)
        np.testing.assert_allclose(r["interpolated"][0, 1, 2],
                                   .5*(r["smoothed"][0, 1, 0]+r["smoothed"][0, 1, 1]))

    def test_penalties_deterministic_and_independent(self):
        c, u, m = fixture()
        c["penalty_convex_weights"] = {"e_quad": .5, "e_proj": .5}
        risks = {k: np.zeros((3, 2, 3, 3)) for k in c["penalty_convex_weights"]}
        first, _ = run(c, u, m, risks)
        risks["e_quad"][0, 0, 1, 1] = .9
        second, report = run(c, u, m, risks)
        self.assertLess(second["instant"][0, 1, 1, 0], first["instant"][0, 1, 1, 0])
        np.testing.assert_array_equal(first["applied"][1], second["applied"][1])
        c["penalty_convex_weights"] = dict(reversed(list(c["penalty_convex_weights"].items())))
        third, reversed_report = run(c, u, m, risks)
        self.assertEqual(report, reversed_report)
        np.testing.assert_array_equal(second["applied"], third["applied"])
        sdi = dict(c, branch="branch_sdi", mask_extraction_mode="magnitude_ratio",
                   penalty_convex_weights={"e_sil": 1.})
        a, _ = run(sdi, u, m, {"e_sil": risks["e_proj"]})
        run(c, u*0, m, risks)
        b, _ = run(sdi, u, m, {"e_sil": risks["e_proj"]})
        np.testing.assert_array_equal(a["mask"], b["mask"])

    def test_fallback_trace_matches_effective_bin_not_candidate(self):
        c, u, m = fixture()
        c.update(prior_weights={"A": [.2, .5, .2], "B": [.3, .25, .3], "C": [.5, .25, .5]},
                 band_smooth_radius=1, temporal_ema=.5)
        u[0, 1, 1, 0] = np.nan
        snapshots = (copy.deepcopy(c), u.copy(), m.copy())
        r, report = run(c, u, m)
        self.assertTrue(np.isnan(r["instant"][0, 1, 1]).all())
        self.assertEqual([e["bin"] for e in report["fallbacks"]], [2, 3])
        self.assertEqual(report["fallbacks"][0]["band"], 1)
        expected = ([.35, .275, .375], [.5, .25, .25])
        for e, target in zip(report["fallbacks"], expected):
            vector = report["weight_vectors"][e["vector_ref"]]
            np.testing.assert_array_equal(vector, r["applied"][0, 1, e["bin"]])
            np.testing.assert_allclose(vector, target)
            self.assertEqual((e["channel"], e["frame"], e["stage"]), ("L", 1, "instant"))
            self.assertEqual(e["config_sha256"], report["config_sha256"])
        self.assertFalse(np.array_equal(r["applied"][0, 1, 2], r["interpolated"][0, 1, 2]))
        self.assertEqual(c, snapshots[0])
        np.testing.assert_array_equal(u, snapshots[1])
        np.testing.assert_array_equal(m, snapshots[2])

    def test_invalid_interpolation_is_traced_without_replacing_band(self):
        c, u, m = fixture()
        counter = 0

        def inject(weights, bins, centers):
            nonlocal counter
            result = _interpolate(weights, bins, centers)
            counter += 1
            if counter == 2:  # First call is prior interpolation.
                result[3] = np.nan
            return result

        with patch("soft_gating._interpolate", side_effect=inject):
            r, report = run(c, u, m)
        entry, = report["fallbacks"]
        self.assertEqual((entry["stage"], entry["channel"], entry["bin"]), ("interpolation", "L", 3))
        self.assertTrue(np.isnan(r["interpolated"][0, 0, 3]).all())
        self.assertTrue(np.isfinite(r["smoothed"][0, 0, 1]).all())
        np.testing.assert_array_equal(r["applied"][0, 0, 3],
                                      report["weight_vectors"][entry["vector_ref"]])

    def test_denominator_fallback_and_tau_config_scope(self):
        c, u, m = fixture()
        c.update(alpha_pen=100., penalty_convex_weights={"e_proj": 1.})
        r, report = run(c, u, m, {"e_proj": np.full((3, 2, 3, 3), .9)})
        self.assertEqual(len(report["fallbacks"]), 42)
        np.testing.assert_allclose(r["applied"], 1/3)
        c["sum_tol"] = .875
        c["model_profiles"]["A"] = [[.125, 0.]]*3
        with self.assertRaisesRegex(ValueError, "model_profiles"):
            run(c, u, m, {"e_proj": np.zeros((3, 2, 3, 3))})
        c["model_profiles"]["A"] = [[1 - TAU_CONFIG/4, 0.]]*3
        _, adjusted = run(c, u, m, {"e_proj": np.zeros((3, 2, 3, 3))})
        self.assertIn("model_profiles.A.0", adjusted["configuration_adjustment_masses"])

    def test_rejects_bad_structure_not_fallback(self):
        c, u, m = fixture()
        for changed in ({"channels": ["R", "L"]}, {"temporal_ema": True},
                        {"alpha_reg": 10**400}, {"model_profiles": None},
                        {"penalty_convex_weights": {"e_sil": 1.}},
                        {"prior_weights": {"A": [1.]*3}}, {"bin_hz": [2,1]}):
            with self.subTest(keys=list(changed)), self.assertRaises(ValueError):
                run(dict(c, **changed), u, m)
        with self.assertRaisesRegex(ValueError, "guide_modes"):
            soft_gating(c, u, {}, m, ["projected_real", "projected_real", "magnitude_ratio"])
        with self.assertRaisesRegex(ValueError, "descriptors"):
            run(c, u[:, :, :-1], m)
        m[0, 0, 0, 0] = np.inf
        with self.assertRaisesRegex(ValueError, "masks"):
            run(c, u, m)
