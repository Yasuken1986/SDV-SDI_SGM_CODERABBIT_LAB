"""Focused synthetic checks for C1 magnitude ratio."""
import unittest

import numpy as np
import soundfile as sf

from test_flujo_sintetico import c1, historico
import test_integracion_projected_real as projected

DFT_ATOL, PARAMS = projected.DFT_ATOL, projected.PARAMS


def magnitude_config(epsilon, weights=None):
    config = dict(fusion_domain="mask_stft", mask_extraction_mode="magnitude_ratio",
                  weighting_scheme="arithmetic", stft_params=PARAMS, epsilon=epsilon)
    if weights is not None:
        config.update(weighting_scheme="static", weights=weights)
    return config


def oracle(mix, guides, epsilon, weights):
    """Full DFT with an independent overlap-add for the NFFT=8 fixture."""
    n, hop = 8, 2
    window = np.sin(np.pi * np.arange(n) / n)
    dft = np.exp(-2j * np.pi * np.outer(np.arange(n), np.arange(n)) / n)
    x, *stems = [np.pad(signal, ((n, n), (0, 0))) for signal in (mix, *guides)]
    result, mass = np.zeros_like(x), np.zeros(len(x))
    for start in range(0, len(x) - n + 1, hop):
        sl = slice(start, start + n)
        spectrum = dft @ (x[sl] * window[:, None])
        masks = [np.minimum(np.abs(dft @ (stem[sl] * window[:, None])) /
                            (np.abs(spectrum) + epsilon), 1) for stem in stems]
        residual = spectrum * (1 - np.tensordot(weights, masks, axes=1))
        result[sl] += (dft.conj().T @ residual).real * window[:, None] / n
        mass[sl] += window**2
    return result[n:-n] / mass[n:-n, None]


class MagnitudeRatioTests(unittest.TestCase):
    setUp = projected.C1ProjectedReal.setUp
    fixture = projected.C1ProjectedReal.fixture

    def test_arithmetic_static_phase_clipping_and_epsilon(self):
        mix = np.column_stack((np.linspace(-0.25, 0.375, 19),
                               np.linspace(0.125, -0.375, 19)))
        guides = [-0.2 * mix, 12 * mix]
        for weights in (None, [0.25, 0.75]):
            with self.subTest(weights=weights):
                outputs = []
                for epsilon in (0.125, 0.5):
                    report = {}
                    config = magnitude_config(epsilon, weights)
                    out = c1.render_branch(config, mix, guides, report)
                    expected = oracle(mix, guides, epsilon, weights or [0.5, 0.5])
                    np.testing.assert_allclose(out, expected, atol=DFT_ATOL, rtol=0)
                    self.assertEqual(out.shape, mix.shape)
                    self.assertEqual(report["variant"], "magnitude_ratio")
                    self.assertEqual(report["stft_geometry"]["crop_frames"], len(mix))
                    if weights is not None:
                        self.assertEqual(report["weights_shared_lr"], weights)
                    outputs.append(out)
                self.assertFalse(np.array_equal(*outputs))
        changed = guides[0].copy()
        changed[:, 0] *= 2
        out = c1.render_branch(magnitude_config(0.125), mix, guides, {})
        perturbed = c1.render_branch(magnitude_config(0.125), mix, [changed, guides[1]], {})
        self.assertFalse(np.array_equal(out[:, 0], perturbed[:, 0]))
        np.testing.assert_array_equal(out[:, 1], perturbed[:, 1])

    def test_independent_branch_configs_and_wav(self):
        f = self.fixture()
        configs = {"sdv": magnitude_config(0.125), "sdi": magnitude_config(0.5, [0, 1, 0, 0])}
        for branch, cfg in configs.items():
            f.cfg[f"branch_{branch}"]["config"] = cfg
        report = f.run({})
        self.assertEqual(report["status"], "PASS_LIMITED")
        for branch, cfg in configs.items():
            state = report["branches"][branch]
            weights = cfg.get("weights", [0.25] * 4)
            self.assertEqual(state["weights_shared_lr"], weights)
            self.assertEqual(state["variant"], "magnitude_ratio")
            self.assertEqual(state["configuration"], cfg)
            expected = oracle(f.mix / 32768, [s / 32768 for s in f.stems[branch]],
                              cfg["epsilon"], weights)
            actual, rate = sf.read(f.output / state["output"], dtype="int16", always_2d=True)
            self.assertEqual(rate, historico.SR)
            self.assertEqual(actual.shape, f.mix.shape)
            np.testing.assert_array_equal(actual, np.rint(expected * 32768))
            self.assertEqual(state["output_sha256"], historico.desc(f.output / state["output"])["sha256"])

    def test_invalid_configuration(self):
        mix = np.ones((19, 2))
        cases = [({"epsilon": value}, "epsilon") for value in (0, -1, True, np.nan, np.inf)]
        cases += [({"weights": [0.1, 0.2], "weighting_scheme": "static"}, "suma"),
                  ({"unexpected": 1}, "configuración incompatible"),
                  ({"stft_params": {**PARAMS, "hop_length": 8}}, "NOLA")]
        for overrides, reason in cases:
            with self.subTest(overrides=overrides), self.assertRaisesRegex(c1.Blocked, reason):
                c1.render_branch({**magnitude_config(1), **overrides}, mix, [mix, mix], {})

    def test_unified_selector_does_not_dispatch_magnitude_ratio(self):
        f = self.fixture()
        f.cfg["variant"] = "projected_real"
        f.cfg["branch_sdv"]["config"] = magnitude_config(0.125)
        report = f.run({})
        self.assertEqual(report["status"], "BLOCKED")
        sdv = report["branches"]["sdv"]
        self.assertIn("sin variant global", sdv["reason"])
        self.assertNotIn("variant", sdv)
        self.assertFalse((f.output / "SDV.wav").exists())
        self.assertEqual(report["branches"]["sdi"]["exported_variant"], "projected_real")
