"""Synthetic checks of direct complex fusion and its separation from mask modes."""
import unittest

import numpy as np
import soundfile as sf

import test_integracion_projected_real as projected
import test_integracion_unificada as unified
import test_time_frequency as tf
from test_flujo_sintetico import c1, historico


def config(scheme="arithmetic", weights=None):
    cfg = dict(fusion_domain="complex_stft", weighting_scheme=scheme,
               stft_params=dict(projected.PARAMS))
    if weights is not None:
        cfg["weights"] = weights
    return cfg


def reference(mix, guides, weights):
    """Full DFT, explicit overlap-add, and temporal subtraction."""
    n, hop = 8, 2
    window = np.sin(np.pi * np.arange(n) / n)
    dft = np.exp(-2j * np.pi * np.outer(np.arange(n), np.arange(n)) / n)
    full = weights[:, :, [0, 1, 2, 3, 4, 3, 2, 1]]
    stems = [np.pad(g, ((n, n), (0, 0))) for g in guides]
    out, mass = np.zeros_like(stems[0]), np.zeros(len(stems[0]))
    for t, start in enumerate(range(0, len(out) - n + 1, hop)):
        sl = slice(start, start + n)
        fused = sum(full[k, t, :, None] * (dft @ (g[sl] * window[:, None]))
                    for k, g in enumerate(stems))
        out[sl] += (dft.conj().T @ fused).real * window[:, None] / n
        mass[sl] += window**2
    return mix - out[n:n + len(mix)] / mass[n:n + len(mix), None]


class ComplexStftTests(unittest.TestCase):
    def setUp(self):
        n = np.arange(19)
        self.mix = np.column_stack((0.3 * np.cos(n), 0.3 * np.sin(n / 2)))
        self.guides = [np.roll(self.mix, 1, axis=0), -0.75 * np.roll(self.mix, 2, axis=0)]

    def test_all_five_schemes_against_full_dft(self):
        explicit = tf.factors()
        tempor = np.array(explicit["values"])
        tempor[:, 7] = 0.5  # Smooth the boundary between the two fixture periods.
        freq = np.array(explicit["alpha"]) @ np.array(explicit["phi"])
        cases = [
            ("arithmetic", None, np.full((2, 14, 5), 0.5)),
            ("static", [0.25, 0.75], np.broadcast_to(np.array([0.25, 0.75])[:, None, None], (2, 14, 5))),
            ("frequency_bands", {key: explicit[key] for key in ("alpha", "phi")},
             np.broadcast_to(freq[:, None, :], (2, 14, 5))),
            ("time_smooth", dict(values=tempor.tolist(), max_delta=0.25),
             np.broadcast_to(tempor[:, :, None], (2, 14, 5))),
            ("time_frequency", explicit, tf.reference_weights(explicit)),
        ]
        for scheme, params, weights in cases:
            with self.subTest(scheme=scheme):
                report = {}
                actual = c1.render_branch(config(scheme, params), self.mix, self.guides, report)
                self.assertEqual(actual.shape, self.mix.shape)
                self.assertEqual(report["weighting_scheme"], scheme)
                self.assertEqual(report["variant"], "complex_stft")
                np.testing.assert_allclose(actual, reference(self.mix, self.guides, weights),
                                           atol=projected.DFT_ATOL, rtol=0)
                for metrics in report["roundtrip"].values():
                    self.assertLessEqual(metrics["relative_rms"], c1.RMS_LIMIT)
                    self.assertLessEqual(metrics["normalized_max"], c1.PEAK_LIMIT)

    def test_transform_linearity_and_roundtrip_both_channels(self):
        tr = c1.Transform(projected.PARAMS, len(self.mix))
        for channel in range(2):
            a, b = (tr.pad_signal(g[:, channel]) for g in self.guides)
            direct, combined = np.zeros(tr.length), np.zeros(tr.length)
            for start in tr.offsets:
                spec_a, spec_b = tr.analyze(a, start), tr.analyze(b, start)
                expected = 0.25 * spec_a + 0.75 * spec_b
                np.testing.assert_allclose(tr.analyze(0.25 * a + 0.75 * b, start),
                                           expected, atol=projected.DFT_ATOL, rtol=0)
                tr.accumulate(direct, start, expected)
                tr.accumulate(combined, start, 0.25 * spec_a)
                tr.accumulate(combined, start, 0.75 * spec_b)
            reconstructed = tr.crop(direct)
            self.assertEqual(reconstructed.shape, (len(self.mix),))
            np.testing.assert_allclose(reconstructed, tr.crop(combined), atol=projected.DFT_ATOL, rtol=0)
            np.testing.assert_allclose(reconstructed, (0.25 * a + 0.75 * b)[tr.keep],
                                       atol=projected.DFT_ATOL, rtol=0)
        for scheme, weights in (("arithmetic", None), ("static", [0.25, 0.75])):
            fft = c1.render_branch(config(scheme, weights), self.mix, self.guides, {})
            np.testing.assert_allclose(fft, c1.waveform(self.mix, self.guides, weights),
                                       atol=projected.DFT_ATOL, rtol=0)

    def test_phase_cancellation_and_stereo_independence(self):
        a = self.guides[0]
        opposite = -a
        actual = c1.render_branch(config(), self.mix, [a, opposite], {})
        np.testing.assert_array_equal(actual, self.mix)
        changed = opposite.copy()
        changed[:, 0] *= 0.5
        other = c1.render_branch(config(), self.mix, [a, changed], {})
        np.testing.assert_array_equal(actual[:, 1], other[:, 1])
        np.testing.assert_allclose(other[:, 0], self.mix[:, 0] - 0.25 * a[:, 0],
                                   atol=projected.DFT_ATOL, rtol=0)

    def test_reject_incompatible_parameters(self):
        cases = [
            config("static", weights) for weights in ([1], [0.2, 0.3], [-1, 2], [np.nan, 1], [np.inf, 1])
        ] + [
            config("frequency_bands", {"alpha": [[1, 0], [0, 1]], "phi": [[1], [0]]}),
            config("time_smooth", {"values": [[0.5] * 13] * 2, "max_delta": 0}),
            config("time_frequency", tf.factors(13)),
            {**config(), "mask_extraction_mode": "projected_real"},
            {**config(), "epsilon": 0.1},
            {**config(), "weights": [0.5, 0.5]},
            {**config(), "stft_params": {**projected.PARAMS, "hop_length": 3}},
        ]
        for cfg in cases:
            with self.subTest(cfg=cfg), self.assertRaises(c1.Blocked):
                c1.render_branch(cfg, self.mix, self.guides, {})

    def test_reject_nonfinite_complex_intermediate_even_for_zero_weight(self):
        huge = np.full_like(self.mix, np.finfo(float).max)
        with self.assertRaisesRegex(c1.Blocked, "guía 2: espectro no finito"):
            c1.render_branch(config("static", [1, 0]), self.mix, [self.guides[0], huge], {})


class ComplexStftFlowTests(unittest.TestCase):
    setUp = unified.C1UnifiedTests.setUp

    def test_core4_branch_configs_geometries_and_wav(self):
        f = projected.C1ProjectedReal.fixture(self, "complex")
        configs = {"sdv": config(), "sdi": config("static", [0, 1, 0, 0])}
        for branch, cfg in configs.items():
            f.cfg[f"branch_{branch}"]["config"] = cfg
        report = f.run({})
        self.assertEqual(report["status"], "PASS_LIMITED")
        for branch, weights in (("sdv", [0.25] * 4), ("sdi", [0, 1, 0, 0])):
            state = report["branches"][branch]
            self.assertEqual(state["variant"], "complex_stft")
            self.assertEqual(state["configuration"], configs[branch])
            actual, rate = sf.read(f.output / state["output"], always_2d=True, dtype="int16")
            self.assertEqual(rate, historico.SR)
            self.assertEqual(actual.shape, f.mix.shape)
            expected = f.mix - sum(w * g for w, g in zip(weights, f.stems[branch], strict=True))
            # A true half-tie can round in either direction after STFT roundtrip.
            self.assertLessEqual(np.max(np.abs(actual - expected)), 0.5 + projected.DFT_ATOL * 32768)
            self.assertEqual(state["output_sha256"], historico.desc(f.output / state["output"])["sha256"])

    def test_existing_global_selector_cannot_dispatch_complex(self):
        f = projected.C1ProjectedReal.fixture(self, "unified-complex")
        f.cfg["variant"] = "projected_real"
        f.cfg["branch_sdv"]["config"] = config()
        report = f.run({})
        self.assertEqual(report["status"], "BLOCKED")
        self.assertIn("sin variant global", report["branches"]["sdv"]["reason"])
        self.assertFalse((f.output / "SDV.wav").exists())
        self.assertTrue((f.output / "SDI.wav").is_file())
