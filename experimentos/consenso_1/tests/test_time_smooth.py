"""Synthetic oracles for C1 frame weights."""
import copy
import math
import unittest

import numpy as np

import test_integracion_projected_real as projected
from test_flujo_sintetico import c1


def inputs_config(mode, values, max_delta):
    return dict(fusion_domain="mask_stft", mask_extraction_mode=mode,
                weighting_scheme="time_smooth", stft_params=dict(projected.PARAMS),
                epsilon=projected.EPS, weights={"values": values, "max_delta": max_delta})


def reference(mix, guides, mode, weights):
    """Full DFT with independent overlap-add; the weight acts on every bin."""
    n, hop = 8, 2
    w = np.sin(np.pi * np.arange(n) / n)
    dft = np.exp(-2j * np.pi * np.outer(np.arange(n), np.arange(n)) / n)
    signals = [np.pad(s, ((n, n), (0, 0))) for s in (mix, *guides)]
    out, mass = np.zeros_like(signals[0]), np.zeros(len(signals[0]))
    for t, offset in enumerate(range(0, len(out) - n + 1, hop)):
        sl = slice(offset, offset + n)
        x, *stems = [dft @ (s[sl] * w[:, None]) for s in signals]
        if mode == "projected_real":
            masks = [(s * x.conj()).real / (abs(x)**2 + projected.EPS) for s in stems]
        else:
            masks = [abs(s) / (abs(x) + projected.EPS) for s in stems]
        merged = sum(row[t] * np.clip(m, 0, 1) for row, m in zip(weights, masks, strict=True))
        out[sl] += (dft.conj().T @ (x * (1 - merged))).real * w[:, None] / n
        mass[sl] += w**2
    return out[n:-n] / mass[n:-n, None]


class TimeSmoothTests(unittest.TestCase):
    def test_boundary_and_no_repair(self):
        v = [[0.75, 0.5, 0.25], [0.25, 0.5, 0.75]]
        actual, delta = c1.time_smooth_weights({"values": v, "max_delta": 0.25}, 2, 3)
        np.testing.assert_array_equal(actual, v)
        self.assertEqual(delta, 0.25)
        with self.assertRaisesRegex(c1.Blocked, "variación superior"):
            c1.time_smooth_weights({"values": v, "max_delta": math.nextafter(0.25, 0)}, 2, 3)
        near = [[1 - 5e-13] * 3, [0] * 3]
        actual, _ = c1.time_smooth_weights({"values": near, "max_delta": 0}, 2, 3)
        np.testing.assert_array_equal(actual, near)
        with self.assertRaisesRegex(c1.Blocked, "trama 1"):
            c1.time_smooth_weights({"values": [[1, 0.9, 1], [0, 0, 0]], "max_delta": 1}, 2, 3)

    def test_invalid_shapes_numbers_and_keys(self):
        valid = [[0.75, 0.5], [0.25, 0.5]]
        for values in ([], [[1, 1]], [[], []], [[1], [0, 0]],
                       [[1, 1, 1], [0, 0, 0]], [[1, 1], 0]):
            with self.subTest(values=values), self.assertRaisesRegex(c1.Blocked, "forma K x T"):
                c1.time_smooth_weights({"values": values, "max_delta": 1}, 2, 2)
        for value in (-0.5, math.nan, math.inf, True, "1", 10**400):
            with self.subTest(value=value), self.assertRaises(c1.Blocked):
                c1.time_smooth_weights({"values": [[value, 1], [0, 0]], "max_delta": 1}, 2, 2)
        for extra in ({}, {"max_delta": 1, "extra": 0}, *(
                {"max_delta": v} for v in (-1, math.nan, math.inf, False, None, "1"))):
            with self.subTest(extra=extra), self.assertRaises(c1.Blocked):
                c1.time_smooth_weights({"values": valid, **extra}, 2, 2)
        with self.assertRaisesRegex(c1.Blocked, "fuera de rango"):
            c1.time_smooth_weights({"values": [[1e308], [1e308]], "max_delta": 0}, 2, 1)

    def test_both_modes_against_dft_and_stereo(self):
        mix = np.column_stack((np.linspace(-0.25, 0.375, 19), np.linspace(0.125, -0.375, 19)))
        guides = [mix * 0.3, np.roll(mix, 2, axis=0) * 1.2]
        # N=19, padding 8 each side, FFT 8, hop 2: 14 frames.
        schedule = [0.25, 0.5, 0.75, 1, 0.75, 0.5, 0.25] * 2
        weights = [schedule, [1 - w for w in schedule]]
        originals = [v.copy() for v in (mix, *guides)]
        for mode in ("projected_real", "magnitude_ratio"):
            with self.subTest(mode=mode):
                config = inputs_config(mode, weights, 0.25)
                before = copy.deepcopy(config)
                report = {}
                result = c1.render_branch(config, mix, guides, report)
                expected = reference(mix, guides, mode, weights)
                np.testing.assert_allclose(result, expected, atol=projected.DFT_ATOL, rtol=0)
                self.assertEqual(result.shape, mix.shape)
                self.assertEqual(report["weights_shared_lr"], weights)
                self.assertEqual(report["time_smooth"], {"K": 2, "T": 14, "max_delta": 0.25})
                self.assertEqual(report["weighting_scheme"], "time_smooth")
                np.testing.assert_array_equal(result, c1.render_branch(config, mix, guides, {}))
                constant = c1.render_branch(inputs_config(mode, [[0.5] * 14] * 2, 0), mix, guides, {})
                self.assertGreater(np.max(abs(result - constant)), 1e-4)
                changed = guides[0].copy()
                changed[:, 0] *= 2
                other = c1.render_branch(config, mix, [changed, guides[1]], {})
                np.testing.assert_array_equal(result[:, 1], other[:, 1])
                self.assertFalse(np.array_equal(result[:, 0], other[:, 0]))
                self.assertEqual(config, before)
        for data, original in zip((mix, *guides), originals, strict=True):
            np.testing.assert_array_equal(data, original)

    def test_reject_unsupported_dispatch_and_wrong_transform_frame_count(self):
        mix = np.zeros((19, 2))
        config = inputs_config("projected_real", [[0.5] * 14] * 2, 0)
        for extra in ({"fusion_domain": "waveform"}, {"fusion_domain": "complex_stft"},
                      {"mask_extraction_mode": "unsupported"}, {"unknown": True},
                      {"weights": {"values": [[0.5] * 13] * 2, "max_delta": 0}}):
            with self.subTest(extra=extra), self.assertRaises(c1.Blocked):
                c1.render_branch({**config, **extra}, mix, [mix, mix], {})
