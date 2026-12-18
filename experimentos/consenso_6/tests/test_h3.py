"""Only synthetic masks, scores and injected numerical boundary states."""

from dataclasses import replace
import json
import math
import unittest
from unittest.mock import patch

import numpy as np

from experimentos.consenso_6 import h3


CFG = h3.HuberConfig(huber_delta=1, min_scale_floor=0.05, max_iters=40,
                     conv_tol=1e-12, den_eps=1e-12)


def fixture():
    return np.array([0.125, 0.125, 0.875])[:, None, None, None].repeat(2, axis=1)


def run(values=None, scores=None, **changes):
    kwargs = dict(branch="branch_sdv", guide_ids=("a", "b", "c"),
                  stage_domain="soft_mask_proj", guide_domains=("soft_mask_proj",) * 3,
                  stage_aggregator="huber_within_des", margin_comp=0, band_edges=(0, 1),
                  band_kernel=(1,), lambda_t=0, huber=CFG)
    kwargs.update(changes)
    if values is None:
        values = fixture()
    if scores is None:
        scores = np.zeros_like(values)
    return h3.h3_des_bounded_aggregation(values, scores, **kwargs)


def cell(result, channel="L", index=0):
    return result[1]["channels"][channel]["bins"][index]


class H3Tests(unittest.TestCase):
    def test_margin_includes_exact_boundary_and_ties(self):
        scores = np.broadcast_to(np.array([0, -1, -1])[:, None, None, None], (3, 2, 1, 1))
        output, report = run(scores=scores, margin_comp=1)
        again, again_report = run(scores=scores, margin_comp=1)
        self.assertEqual(report, again_report)
        np.testing.assert_array_equal(output, again)
        self.assertEqual(cell((output, report))["support"], [0, 1, 2])
        expected = 1 / (1 + 2 * math.exp(-1))
        self.assertAlmostEqual(cell((output, report))["base_weights"][0], expected, places=15)
        self.assertEqual(cell(run(scores=scores, margin_comp=math.nextafter(1., 0)))["support"], [0])

    def test_transition_projection_owners_and_unprojected_ema_state(self):
        values = np.broadcast_to(fixture(), (3, 2, 2, 4))
        # Frame 0: band 0 picks a; band 1 picks b and c. Frame 1: band 0
        # switches to b and c, band 1 switches to a. Scores tie within each pair.
        pattern = np.array([[[0, -1], [-1, 0]], [[-1, 0], [0, -1]], [[-1, 0], [0, -1]]])
        scores = np.broadcast_to(pattern[:, None], (3, 2, 2, 2))
        result = run(values, scores, band_edges=(0, 2, 3), band_kernel=(1, 2, 1), lambda_t=0.5)
        report = result[1]["channels"]["L"]
        np.testing.assert_allclose(report["smoothed_weights"][0][0], [2/3, 1/6, 1/6],
                                   atol=0, rtol=1e-15)
        np.testing.assert_allclose(report["smoothed_weights"][1], [[0.5, 0.25, 0.25]]*2,
                                   atol=0, rtol=1e-15)
        self.assertEqual(cell(result, index=1)["base_weights"], [1, 0, 0])
        self.assertEqual(cell(result, index=2)["base_weights"], [0, 0.5, 0.5])
        self.assertEqual(cell(result, index=3)["band"], 1)
        self.assertEqual(cell(result, index=4)["base_weights"], [0, 0.5, 0.5])
        self.assertEqual(cell(result, index=6)["base_weights"], [1, 0, 0])
        # Asymmetric support makes interpolation observable inside band 0.
        pattern[:, 0, 0] = [0, 0, -1]
        pattern[:, 0, 1] = [-1, 0, 0]
        result = run(values, np.broadcast_to(pattern[:, None], (3, 2, 2, 2)),
                     band_edges=(0, 2, 3), band_kernel=(1,), lambda_t=0)
        np.testing.assert_allclose(cell(result, index=0)["base_weights"], [0.5, 0.5, 0])
        self.assertEqual(cell(result, index=2)["base_weights"][0], 0)
        np.testing.assert_allclose(cell(result, index=2)["base_weights"], [0, 0.6, 0.4])
        base, fallback = h3._project(np.array([0, 1., 0]), np.array([True, False, True]),
                                     np.array([0.75, 0, 0.25]))
        self.assertTrue(fallback)
        np.testing.assert_array_equal(base, [0.75, 0, 0.25])

    def test_linearity_for_one_or_two_effective_models(self):
        for logits, expected in (([0, -1, -1], 0.125), ([0, -1, 0], 0.5)):
            with self.subTest(logits=logits), patch.object(h3, "_huber") as huber:
                scores = np.broadcast_to(np.array(logits)[:, None, None, None], (3, 2, 1, 1))
                result = run(scores=scores)
                huber.assert_not_called()
                np.testing.assert_array_equal(result[0], expected)
                self.assertEqual(cell(result)["route"], "linear_within_des")

    def test_huber_improves_objective_with_fixed_nonuniform_base(self):
        scores = np.broadcast_to(np.log([2., 1., 1.])[:, None, None, None], (3, 2, 1, 1))
        result = run(scores=scores, margin_comp=1)
        info = cell(result)
        self.assertEqual(info["route"], "huber_within_des")
        self.assertEqual(info["base_weights"], [0.5, 0.25, 0.25])
        self.assertEqual(info["irls"]["initial"], 0.3125)
        self.assertEqual(info["irls"]["termination"], "tolerance")
        self.assertTrue(info["irls"]["converged"])
        self.assertLess(info["irls"]["objective_candidate"], info["irls"]["objective_initial"])
        # Closed form: the two near values are quadratic, the outlier linear.
        self.assertAlmostEqual(result[0][0, 0, 0], 0.125 + 0.25 * 0.05 / 0.75, places=10)

    def test_mad_zero_uses_floor(self):
        trace = cell(run())["irls"]
        self.assertEqual(trace["mad"], 0)
        self.assertEqual(trace["scale"], CFG.min_scale_floor)

    def test_insufficient_and_nonfinite_denominator(self):
        natural = run(huber=replace(CFG, den_eps=1.0))
        self.assertEqual(cell(natural)["irls"]["events"],
                         ["irls_invalid_candidate", "irls_fallback_zero_weight",
                          "h3_huber_fallback_to_init"])
        np.testing.assert_array_equal(natural[0], cell(natural)["irls"]["initial"])
        with patch.object(h3, "_irls_terms", return_value=(np.ones(3), math.nan)):
            injected = run()
        self.assertIn("invalid_denominator", cell(injected)["irls"]["events"])
        self.assertNotIn("irls_fallback_zero_weight", cell(injected)["irls"]["events"])

    def test_nonfinite_candidate_returns_exact_linear_initial(self):
        linear = run(stage_aggregator="linear_within_des", huber=None)[0]
        with patch.object(h3, "_mean", side_effect=[float(linear[0, 0, 0]), math.inf]*2):
            result = run(huber=replace(CFG, max_iters=1))
        np.testing.assert_array_equal(result[0], linear)
        self.assertEqual(cell(result)["irls"]["events"],
                         ["irls_invalid_candidate", "irls_non_converged",
                          "nonfinite_candidate", "h3_huber_fallback_to_init"])

    def test_objective_tie_and_worse_return_initial_even_after_tolerance(self):
        result = run(values=np.full_like(fixture(), 0.25))
        self.assertIn("irls_objective_tie", cell(result)["irls"]["events"])
        np.testing.assert_array_equal(result[0], 0.25)
        with patch.object(h3, "_objective", side_effect=(1., 2., 1., 2.)):
            result = run(huber=replace(CFG, conv_tol=1))
        self.assertEqual(cell(result)["irls"]["termination"], "tolerance")
        self.assertIn("irls_objective_worse", cell(result)["irls"]["events"])
        np.testing.assert_array_equal(result[0], cell(result)["irls"]["initial"])

    def test_iteration_limit_can_keep_improvement_without_convergence(self):
        result = run(huber=replace(CFG, max_iters=1))
        trace = cell(result)["irls"]
        self.assertEqual(trace["termination"], "iteration_limit")
        self.assertFalse(trace["converged"])
        self.assertEqual(trace["events"], ["irls_non_converged"])
        self.assertLess(trace["objective_candidate"], trace["objective_initial"])
        self.assertNotEqual(result[0][0, 0, 0], trace["initial"])

    def test_rejects_incompatible_inputs_and_variants(self):
        for changes in (
            {"stage_domain": "complex_stft"}, {"stage_domain": "waveform"},
            {"stage_domain": "log_ratio_geom"}, {"stage_aggregator": "tukey"},
            {"stage_aggregator": "median"}, {"stage_aggregator": "wiener"},
            {"guide_domains": ("soft_mask_proj", "soft_mask_mag", "soft_mask_proj")},
            {"guide_ids": ("a", "a", "c")}, {"h3_huber_init_mode": "subset_median_inv2"},
            {"huber": None}, {"huber": replace(CFG, min_scale_floor=0)},
            {"lambda_t": 1}, {"band_edges": (0, 0.5, 1)}, {"band_kernel": (1, 0, 1)},
            {"values": fixture()[:0]}, {"values": fixture() + 1}, {"values": fixture() * math.nan},
            {"scores": np.zeros((3, 2, 1, 2))},
            {"scores": np.broadcast_to(np.array([0, -1000, 0])[:, None, None, None], (3, 2, 1, 1)),
             "margin_comp": 1000},
        ):
            with self.subTest(changes=tuple(changes)), self.assertRaises(ValueError):
                run(**changes)
        mag = run(stage_domain="soft_mask_mag", guide_domains=("soft_mask_mag",)*3)
        np.testing.assert_array_equal(run()[0], mag[0])

    def test_independent_channels_and_inputs_not_mutated(self):
        scores = np.zeros_like(fixture())
        values = fixture()
        expected = run(values, scores)
        for channel, untouched in ((0, "R"), (1, "L")):
            modified, changed_scores = values.copy(), scores.copy()
            changed_scores[2, channel] = -1
            modified[:, channel] = 0.7
            snapshots = (modified.tobytes(), changed_scores.tobytes())
            actual = run(modified, changed_scores)
            self.assertEqual(snapshots, (modified.tobytes(), changed_scores.tobytes()))
            np.testing.assert_array_equal(actual[0][1-channel], expected[0][1-channel])
            self.assertEqual(actual[1]["channels"][untouched], expected[1]["channels"][untouched])
            self.assertNotEqual(actual[0][channel, 0, 0], expected[0][channel, 0, 0])

    def test_independent_branches_and_exact_reproducibility(self):
        for branch, other in (("branch_sdv", "branch_sdi"), ("branch_sdi", "branch_sdv")):
            first = run(branch=branch)
            distinct = run(np.full_like(fixture(), 0.7), branch=other)
            second = run(branch=branch)
            self.assertEqual(first[1]["branch"], branch)
            self.assertEqual(distinct[1]["branch"], other)
            self.assertEqual(first[0].tobytes(), second[0].tobytes())
            self.assertEqual(json.dumps(first[1], allow_nan=False).encode(),
                             json.dumps(second[1], allow_nan=False).encode())
            self.assertFalse(np.array_equal(first[0], distinct[0]))

    def test_two_stages_only_and_minority_contribution_remains(self):
        result = run()
        self.assertGreater(result[0][0, 0, 0], 0.125)
        self.assertLess(result[0][0, 0, 0], cell(result)["irls"]["initial"])
        self.assertEqual(result[1]["synthesis_status"], "NOT_EXECUTED")
        self.assertEqual(cell(result)["route"], "huber_within_des")
        self.assertEqual(cell(result)["support"], [0, 1, 2])


class GlobalCardinalityTests(unittest.TestCase):
    def test_single_guide_is_selected_and_returned_for_both_modes(self):
        values = np.array([[[[0.125], [0.375]], [[0.625], [0.875]]]])
        scores = np.array([[[[0.0], [2.0]], [[-1.0], [1.0]]]])
        for mode in ("linear_within_des", "huber_within_des"):
            with self.subTest(mode=mode), patch.object(h3, "_huber") as huber:
                result = run(values, scores, guide_ids=("one",),
                             guide_domains=("soft_mask_proj",),
                             stage_aggregator=mode,
                             huber=CFG if mode == "huber_within_des" else None)
                huber.assert_not_called()
                np.testing.assert_array_equal(result[0], values[0])
                for channel in ("L", "R"):
                    report = result[1]["channels"][channel]
                    self.assertEqual(report["des_eligible"], [[[True]], [[True]]])
                    for record in report["bins"]:
                        self.assertEqual(record["support"], [0])
                        self.assertEqual(record["base_weights"], [1.0])
                        self.assertFalse(record["projection_fallback"])
                        self.assertEqual(record["route"], "linear_within_des")
                        self.assertNotIn("irls", record)

    def test_two_guides_with_one_or_two_active_use_weighted_mean(self):
        values = np.array([[[[0.25]], [[0.125]]], [[[0.75]], [[0.875]]]])
        # L includes both: softmax(log 3, 0) = [3/4,1/4].
        # R excludes the first: support [1].
        scores = np.array([[[[math.log(3)]], [[-2.0]]], [[[0.0]], [[0.0]]]])
        for mode in ("linear_within_des", "huber_within_des"):
            with self.subTest(mode=mode), patch.object(h3, "_huber") as huber:
                result = run(values, scores, guide_ids=("one", "two"),
                             guide_domains=("soft_mask_proj",) * 2, margin_comp=1.5,
                             stage_aggregator=mode,
                             huber=CFG if mode == "huber_within_des" else None)
                huber.assert_not_called()
                np.testing.assert_array_equal(result[0], [[[0.375]], [[0.875]]])
                for channel, support, weights in (
                    ("L", [0, 1], [0.75, 0.25]), ("R", [1], [0.0, 1.0])
                ):
                    record = cell(result, channel)
                    self.assertEqual(record["support"], support)
                    self.assertEqual(record["base_weights"], weights)
                    self.assertEqual(record["route"], "linear_within_des")
                    self.assertFalse(record["projection_fallback"])
                    self.assertNotIn("irls", record)

    def test_empty_guides_rejected_with_matching_metadata(self):
        with self.assertRaisesRegex(ValueError, "K>=1"):
            run(np.empty((0, 2, 1, 1)), np.empty((0, 2, 1, 1)),
                guide_ids=(), guide_domains=())

    def test_small_cardinality_still_rejects_wrong_shapes_and_nonfinite(self):
        for k in (1, 2):
            good = np.full((k, 2, 1, 1), 0.25)
            ids, domains = tuple(str(i) for i in range(k)), ("soft_mask_proj",) * k
            for values, scores in (
                (np.full((k, 1, 1, 1), 0.25), good),
                (good, np.zeros((k, 2, 1, 2))),
                (np.full_like(good, np.nan), good),
                (np.full_like(good, np.inf), good),
                (good, np.full_like(good, -np.inf)),
            ):
                with self.subTest(k=k, values_shape=values.shape,
                                  scores_shape=scores.shape,
                                  values_finite=np.isfinite(values).all(),
                                  scores_finite=np.isfinite(scores).all()):
                    with self.assertRaises(ValueError):
                        run(values, scores, guide_ids=ids, guide_domains=domains)
