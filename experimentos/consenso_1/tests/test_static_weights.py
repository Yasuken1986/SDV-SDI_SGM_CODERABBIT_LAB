"""Focused synthetic checks for explicit C1 weights."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

from test_flujo_sintetico import apply_core_options, c1, historico
from test_integracion_projected_real import DFT_ATOL, EPS, PARAMS, direct_dft


class StaticWeightsTests(unittest.TestCase):
    def setUp(self):
        self.mix = np.column_stack((np.linspace(-0.25, 0.375, 19),
                                    np.linspace(0.125, -0.375, 19)))
        self.guides = [4 * self.mix, -self.mix]
        self.wave = {"fusion_domain": "waveform", "weighting_scheme": "static"}

    def test_waveform(self):
        report = {}
        out = c1.render_branch({**self.wave, "weights": [0.25, 0.75]},
                               self.mix, self.guides, report)
        np.testing.assert_allclose(out, 0.75 * self.mix, atol=DFT_ATOL, rtol=0)
        self.assertEqual(report["weights_shared_lr"], [0.25, 0.75])

    def test_projected_real(self):
        config = {**self.wave, "fusion_domain": "mask_stft",
                  "mask_extraction_mode": "projected_real", "epsilon": EPS,
                  "stft_params": PARAMS, "weights": [0.25, 0.75]}
        report = {}
        out = c1.render_branch(config, self.mix, self.guides, report)
        # A weighted sum of independent single-mask residuals is the oracle.
        first, _ = direct_dft(self.mix, self.guides[:1], EPS)
        second, _ = direct_dft(self.mix, self.guides[1:], EPS)
        np.testing.assert_allclose(out, 0.25 * first + 0.75 * second, atol=DFT_ATOL, rtol=0)
        self.assertEqual(report["weights_shared_lr"], config["weights"])

    def test_unified_different_branch_weights_shared_by_both_channels(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = historico.Fixture(Path(tmp), core=True)
            apply_core_options(f)
            f.cfg["variant"] = "avg_wave"
            vectors = {"sdv": [1, 0, 0, 0], "sdi": [0, 1, 0, 0]}
            for branch, weights in vectors.items():
                f.cfg[f"branch_{branch}"]["config"] = {**self.wave, "weights": weights}
            with patch.object(historico, "ROOT", Path(tmp), create=True):
                report = f.run({})
            self.assertEqual(report["status"], "PASS_LIMITED")
            for branch, weights in vectors.items():
                state = report["branches"][branch]
                self.assertEqual(state["exported_variant"], "avg_wave")
                self.assertEqual(state["weights_shared_lr"], weights)
                np.testing.assert_array_equal(f.samples(branch),
                                              f.mix - f.stems[branch][weights.index(1)])

    def test_invalid_vectors(self):
        cases = (
            ({}, "vector explícito"),
            ({"weights": 1}, "vector explícito"),
            ({"weights": [1]}, "longitud K"),
            ({"weights": [1, 0, 0]}, "longitud K"),
            ({"weights": [-0.1, 1.1]}, "no negativos"),
            ({"weights": [float("nan"), 1]}, "no finito"),
            ({"weights": [float("inf"), 1]}, "no finito"),
            ({"weights": [True, 0]}, "número obligatorio"),
            ({"weights": ["1", 0]}, "número obligatorio"),
            ({"weights": [1.0 + 2e-12, 0]}, "suma debe ser unitaria"),
            ({"weights": [1e308, 1e308]}, "suma fuera de rango"),
        )
        for extra, reason in cases:
            with self.subTest(extra=extra), self.assertRaisesRegex(c1.Blocked, reason):
                c1.render_branch({**self.wave, **extra}, self.mix, self.guides, {})

    def test_tolerance_does_not_normalize_and_zero_is_allowed(self):
        weight = 1 + 5e-13
        report = {}
        out = c1.render_branch({**self.wave, "weights": [weight, 0]},
                               self.mix, self.guides, report)
        self.assertEqual(report["weights_shared_lr"], [weight, 0])
        np.testing.assert_array_equal(out, self.mix - weight * self.guides[0])

    def test_arithmetic_rejects_explicit_weights(self):
        with self.assertRaisesRegex(c1.Blocked, "configuración incompatible"):
            c1.render_branch({**self.wave, "weighting_scheme": "arithmetic", "weights": [1, 0]},
                             self.mix, self.guides, {})
