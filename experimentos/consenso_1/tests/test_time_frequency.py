"""Synthetic checks for C1 factored time-frequency weights."""
import copy
from fractions import Fraction
import math
import unittest

import numpy as np

from test_flujo_sintetico import c1
from test_integracion_projected_real import DFT_ATOL, EPS, PARAMS


def factors(frames=14):
    g = [0.25, 0.5, 0.75, 0.5, 0.25, 0.5, 0.75] * ((frames + 6) // 7)
    return dict(alpha=[[0.75, 0.25], [0.25, 0.75]],
                phi=[[1, 0.75, 0.5, 0.25, 0], [0, 0.25, 0.5, 0.75, 1]],
                values=[g[:frames], [1 - x for x in g[:frames]]],
                max_delta_time=1, max_delta_frequency=1)


def reference_weights(config):
    """Scalar rational reference; only the tiny test fixture forms a full tensor."""
    alpha, phi, g = (config[key] for key in ("alpha", "phi", "values"))
    count, frames, bins = len(g), len(g[0]), len(phi[0])
    result = np.empty((count, frames, bins))
    for t in range(frames):
        for f in range(bins):
            q = [Fraction(g[k][t]) * sum(Fraction(a) * Fraction(p[f])
                                        for a, p in zip(alpha[k], phi, strict=True))
                 for k in range(count)]
            result[:, t, f] = [float(v / sum(q)) for v in q]
    return result


def reference_signal(mix, guides, mode, weights):
    n, hop = 8, 2
    window = np.sin(np.pi * np.arange(n) / n)
    dft = np.exp(-2j * np.pi * np.outer(np.arange(n), np.arange(n)) / n)
    full = np.concatenate((weights, weights[:, :, 1:-1][:, :, ::-1]), axis=2)
    signals = [np.pad(signal, ((n, n), (0, 0))) for signal in (mix, *guides)]
    output, mass = np.zeros_like(signals[0]), np.zeros(len(signals[0]))
    for t, start in enumerate(range(0, len(output) - n + 1, hop)):
        sl = slice(start, start + n)
        x, *stems = [dft @ (signal[sl] * window[:, None]) for signal in signals]
        masks = [(s * x.conj()).real / (abs(x)**2 + EPS) if mode == "projected_real"
                 else abs(s) / (abs(x) + EPS) for s in stems]
        merged = sum(full[k, t, :, None] * np.clip(mask, 0, 1)
                     for k, mask in enumerate(masks))
        output[sl] += (dft.conj().T @ ((1 - merged) * x)).real * window[:, None] / n
        mass[sl] += window**2
    return output[n:-n] / mass[n:-n, None]


class TimeFrequencyTests(unittest.TestCase):
    def test_joint_frames_match_scalar_reference(self):
        config = factors()
        joint, details = c1.time_frequency_weights(config, 2, 14, 5)
        actual = np.stack([joint(t) for t in range(14)], axis=1)
        np.testing.assert_allclose(actual, reference_weights(config), atol=2e-16, rtol=0)
        np.testing.assert_allclose(actual.sum(axis=0), 1, atol=1e-12, rtol=0)
        self.assertEqual((details["K"], details["T"], details["F"]), (2, 14, 5))

    def test_final_smoothness_inclusive_and_not_raw_factors(self):
        config = dict(alpha=[[1, 0], [0, 1]], phi=[[0.5, 0.75], [0.5, 0.25]],
                      values=[[0.5, 0.75], [0.5, 0.25]],
                      max_delta_time=0.25, max_delta_frequency=0.25)
        c1.time_frequency_weights(config, 2, 2, 2)
        for limit in ("max_delta_time", "max_delta_frequency"):
            with self.subTest(limit=limit), self.assertRaisesRegex(c1.Blocked, limit):
                c1.time_frequency_weights({**config, limit: math.nextafter(0.25, 0)}, 2, 2, 2)
        # Spatial support selects guide 0; changes in g do not change joint W.
        config.update(phi=[[1, 1], [0, 0]], max_delta_time=0, max_delta_frequency=0)
        joint, _ = c1.time_frequency_weights(config, 2, 2, 2)
        np.testing.assert_array_equal(joint(1), [[1, 1], [0, 0]])

    def test_zero_joint_denominator(self):
        config = dict(alpha=[[1, 0], [0, 1]], phi=[[1, 0], [0, 1]],
                      values=[[1], [0]], max_delta_time=1, max_delta_frequency=1)
        with self.assertRaisesRegex(c1.Blocked, "denominador inválido en trama 0, bin 1"):
            c1.time_frequency_weights(config, 2, 1, 2)

    def test_small_products_keep_positive_support_and_relative_weights(self):
        tiny = math.ulp(0.0)
        config = dict(alpha=[[1, 0], [0, 1]], phi=[[tiny, 2 * tiny], [1, 1]],
                      values=[[1], [tiny]], max_delta_time=1, max_delta_frequency=1)
        joint, _ = c1.time_frequency_weights(config, 2, 1, 2)
        np.testing.assert_allclose(joint(0), reference_weights(config)[:, 0],
                                   atol=2e-16, rtol=0)
        # Marginals are unitary, but only a subnormal × subnormal overlaps.
        config.update(alpha=[[tiny, tiny], [1, 0], [0, 1]],
                      phi=[[1, 1], [0, 0]], values=[[tiny], [0], [1]])
        joint, _ = c1.time_frequency_weights(config, 3, 1, 2)
        np.testing.assert_array_equal(joint(0), [[1, 1], [0, 0], [0, 0]])

    def test_invalid_inputs(self):
        for key in factors(2):
            broken = factors(2)
            del broken[key]
            with self.subTest(missing=key), self.assertRaises(c1.Blocked):
                c1.time_frequency_weights(broken, 2, 2, 5)
            for bad in (-1, math.inf, math.nan, True, None, "1"):
                broken = factors(2)
                if key.startswith("max_"):
                    broken[key] = bad
                else:
                    broken[key][0][0] = bad
                with self.subTest(key=key, bad=bad), self.assertRaises(c1.Blocked):
                    c1.time_frequency_weights(broken, 2, 2, 5)
        for overrides in (
                {"unknown": 0}, {"alpha": [[1, 1]]}, {"phi": [[1], [0]]},
                {"values": [[1, 1], [0]]}, {"values": [[1], [0]]},
                {"values": [[0.5, 1], [0.5, 0.1]]}, {"alpha": [[1, 0], [0.25, 1]]}):
            with self.subTest(overrides=overrides), self.assertRaises(c1.Blocked):
                c1.time_frequency_weights({**factors(2), **overrides}, 2, 2, 5)

    def test_render_both_modes_against_dft_and_stereo_independence(self):
        mix = np.column_stack((np.linspace(-.25, .375, 19), np.linspace(.125, -.375, 19)))
        guides = [mix * 0.3, np.roll(mix, 2, axis=0) * 1.2]
        for mode in ("projected_real", "magnitude_ratio"):
            with self.subTest(mode=mode):
                config = dict(fusion_domain="mask_stft", mask_extraction_mode=mode,
                              weighting_scheme="time_frequency", epsilon=EPS,
                              stft_params=dict(PARAMS), weights=factors())
                before = copy.deepcopy(config)
                actual = c1.render_branch(config, mix, guides, {})
                expected = reference_signal(mix, guides, mode, reference_weights(config["weights"]))
                self.assertEqual(actual.shape, mix.shape)
                np.testing.assert_allclose(actual, expected, atol=DFT_ATOL, rtol=0)
                changed = guides[0].copy()
                changed[:, 0] *= 2
                other = c1.render_branch(config, mix, [changed, guides[1]], {})
                np.testing.assert_array_equal(actual[:, 1], other[:, 1])
                self.assertFalse(np.array_equal(actual[:, 0], other[:, 0]))
                self.assertEqual(config, before)

    def test_dispatch_rejects_unsupported_domains_modes_and_wrong_frames(self):
        config = dict(fusion_domain="mask_stft", mask_extraction_mode="magnitude_ratio",
                      weighting_scheme="time_frequency", epsilon=EPS, stft_params=dict(PARAMS),
                      weights=factors())
        mix = np.zeros((19, 2))
        for overrides in ({"fusion_domain": "waveform"}, {"fusion_domain": "complex_stft"},
                          {"mask_extraction_mode": "other"}, {"weights": factors(13)}):
            with self.subTest(overrides=overrides.keys()), self.assertRaises(c1.Blocked):
                c1.render_branch({**config, **overrides}, mix, [mix, mix], {})
