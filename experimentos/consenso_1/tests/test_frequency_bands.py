"""Synthetic tests for frequency-dependent C1 mask weights."""
import copy
import math
import unittest

import numpy as np
import soundfile as sf

import test_integracion_projected_real as projected
from test_flujo_sintetico import c1, historico

PARAMS, EPS, ATOL = projected.PARAMS, projected.EPS, projected.DFT_ATOL
ALPHA = [[1, 0], [0, 1]]
PHI = [[1, 0.75, 0.5, 0.25, 0], [0, 0.25, 0.5, 0.75, 1]]


def config(mode, alpha=ALPHA, phi=PHI):
    return {"fusion_domain": "mask_stft", "weighting_scheme": "frequency_bands",
            "mask_extraction_mode": mode, "stft_params": dict(PARAMS), "epsilon": EPS,
            "weights": {"alpha": copy.deepcopy(alpha), "phi": copy.deepcopy(phi)}}


def reference(mix, guides, mode, weights):
    """Independent full DFT and overlap-add with mirrored frequency weights."""
    n, hop = 8, 2
    w = np.sin(np.pi * np.arange(n) / n)
    dft = np.exp(-2j * np.pi * np.outer(np.arange(n), np.arange(n)) / n)
    full = np.concatenate((weights, weights[:, 1:-1][:, ::-1]), axis=1)
    signals = [np.pad(x, ((n, n), (0, 0))) for x in (mix, *guides)]
    out = np.zeros_like(signals[0]); mass = np.zeros(len(out))
    for start in range(0, len(out) - n + 1, hop):
        sl = slice(start, start + n)
        x, *ss = [dft @ (s[sl] * w[:, None]) for s in signals]
        if mode == "projected_real":
            masks = [np.clip((s * x.conj()).real / (np.abs(x)**2 + EPS), 0, 1) for s in ss]
        else:
            masks = [np.clip(np.abs(s) / (np.abs(x) + EPS), 0, 1) for s in ss]
        merged = sum(full[k, :, None] * m for k, m in enumerate(masks))
        out[sl] += (dft.conj().T @ (x * (1 - merged))).real * w[:, None] / n
        mass[sl] += w**2
    return out[n:-n] / mass[n:-n, None]


class FrequencyBandsTests(unittest.TestCase):
    def setUp(self):
        self.mix = np.column_stack((np.linspace(-.25, .375, 19), np.linspace(.125, -.375, 19)))
        self.guides = [self.mix * .3, self.mix * 1.2]

    def test_effective_weights_overlap_and_specialization(self):
        weights, bands = c1.frequency_band_weights({"alpha": ALPHA, "phi": PHI}, 2, 5)
        self.assertEqual(bands, 2)
        np.testing.assert_array_equal(weights, PHI)
        self.assertEqual(weights[0, 0], 1)
        self.assertEqual(weights[1, -1], 1)
        self.assertEqual(weights[0, 2], .5)

    def test_small_sum_error_is_accepted_without_normalizing(self):
        value = 1 - 5e-13
        weights, _ = c1.frequency_band_weights(
            {"alpha": [[value, value], [0, 0]], "phi": PHI}, 2, 5)
        np.testing.assert_array_equal(weights[0], [value] * 5)
        np.testing.assert_array_equal(weights[1], [0] * 5)
        with self.assertRaises(c1.Blocked):
            c1.frequency_band_weights({"alpha": [[1 - 2e-12] * 2, [0, 0]],
                                       "phi": PHI}, 2, 5)

    def test_validation_and_no_silent_renormalization(self):
        cases = [None, {}, {"alpha": ALPHA, "phi": PHI, "extra": 1},
                 {"alpha": [[1], [0]], "phi": [[1]*5]},
                 {"alpha": [[1, 0]], "phi": PHI},
                 {"alpha": [[1, 0], [0]], "phi": PHI},
                 {"alpha": ALPHA, "phi": [[1]*4, [0]*4]},
                 {"alpha": ALPHA, "phi": [[1]*5]},
                 {"alpha": [[-0.1, 0], [1.1, 1]], "phi": PHI},
                 {"alpha": ALPHA, "phi": [[1]*5, [-0.01]*5]},
                 {"alpha": [[math.nan, 0], [0, 1]], "phi": PHI},
                 {"alpha": ALPHA, "phi": [[math.inf]*5, [0]*5]},
                 {"alpha": [[True, 0], [0, 1]], "phi": PHI},
                 {"alpha": [[0.9, 0], [0, 1]], "phi": PHI},
                 {"alpha": ALPHA, "phi": [[.8]*5, [0]*5]},
                 {"alpha": [[1e308, 0], [1e308, 1]], "phi": PHI}]
        for value in cases:
            original = copy.deepcopy(value)
            with self.subTest(value=value), self.assertRaises(c1.Blocked):
                c1.frequency_band_weights(value, 2, 5)
            self.assertEqual(repr(value), repr(original))
        # Each input partition can satisfy tolerance while their product does not.
        with self.assertRaisesRegex(c1.Blocked, "pesos efectivos"):
            c1.frequency_band_weights({"alpha": [[1 + 8e-13, 1 + 8e-13], [0, 0]],
                                       "phi": [[1 + 8e-13]*5, [0]*5]}, 2, 5)

    def test_both_modes_against_independent_dft_and_stereo(self):
        for mode in ("projected_real", "magnitude_ratio"):
            with self.subTest(mode=mode):
                cfg = config(mode); original = copy.deepcopy(cfg)
                before = [x.copy() for x in [self.mix, *self.guides]]
                report = {}
                out = c1.render_branch(cfg, self.mix, self.guides, report)
                np.testing.assert_allclose(out, reference(self.mix, self.guides, mode, np.array(PHI)),
                                           atol=ATOL, rtol=0)
                self.assertEqual(out.shape, self.mix.shape)
                self.assertEqual(report["weights_shared_lr"], PHI)
                self.assertEqual(report["weighting_scheme"], "frequency_bands")
                self.assertEqual(report["frequency_bands"], {"K": 2, "B": 2, "F": 5,
                                 "normalized": True, "sum_absolute_tolerance": 1e-12, "shared_lr": True})
                self.assertEqual(cfg, original)
                for x, old in zip([self.mix, *self.guides], before):
                    np.testing.assert_array_equal(x, old)
                np.testing.assert_array_equal(out, c1.render_branch(cfg, self.mix, self.guides, {}))
                changed = self.guides[0].copy(); changed[:, 0] *= 2
                other = c1.render_branch(cfg, self.mix, [changed, self.guides[1]], {})
                np.testing.assert_array_equal(out[:, 1], other[:, 1])
                self.assertFalse(np.array_equal(out[:, 0], other[:, 0]))

    def test_static_equivalence_for_both_extractions(self):
        for mode in ("projected_real", "magnitude_ratio"):
            band = config(mode, [[.25, .25], [.75, .75]])
            static = {k: copy.deepcopy(v) for k, v in band.items() if k != "weights"}
            static.update(weighting_scheme="static", weights=[.25, .75])
            np.testing.assert_allclose(c1.render_branch(band, self.mix, self.guides, {}),
                                       c1.render_branch(static, self.mix, self.guides, {}),
                                       atol=ATOL, rtol=0)

    def test_unsupported_configurations_block(self):
        for cfg in ({**config("projected_real"), "fusion_domain": "waveform"},
                    {**config("projected_real"), "mask_extraction_mode": "bad"},
                    {**config("projected_real"), "unexpected": 1},
                    {**config("projected_real"), "weighting_scheme": "time_frequency"},
                    {**config("projected_real"), "weights": None}):
            with self.subTest(cfg=cfg), self.assertRaises(c1.Blocked):
                c1.render_branch(cfg, self.mix, self.guides, {})

    def test_independent_branches_and_actual_report(self):
        case = projected.C1ProjectedReal(methodName="test_B01_roundtrip")
        case.setUp(); self.addCleanup(case.doCleanups)
        f = case.fixture()
        f.cfg["branch_sdv"]["config"] = config("projected_real", [[1, 0], [0, 1], [0, 0], [0, 0]])
        f.cfg["branch_sdi"]["config"] = config("magnitude_ratio", [[0, 0], [0, 0], [1, 0], [0, 1]])
        report = f.run({})
        self.assertEqual(report["status"], "PASS_LIMITED")
        self.assertEqual(report["validation"]["C7"], "NOT_EXECUTED")
        self.assertEqual(report["configuration_sha256"], historico.desc(f.case / "config.json")["sha256"])
        for branch in ("sdv", "sdi"):
            state = report["branches"][branch]
            weights = np.array(state["weights_shared_lr"])
            mode = f.cfg["branch_" + branch]["config"]["mask_extraction_mode"]
            expected = reference(f.mix / 32768, [s / 32768 for s in f.stems[branch]], mode, weights)
            data, sr = sf.read(f.output / state["output"], dtype="int16", always_2d=True)
            self.assertEqual(sr, historico.SR)
            np.testing.assert_array_equal(data, np.rint(expected * 32768))
            self.assertEqual(state["output_sha256"], historico.desc(f.output / state["output"])["sha256"])
        self.assertNotEqual(report["branches"]["sdv"]["weights_shared_lr"],
                            report["branches"]["sdi"]["weights_shared_lr"])


if __name__ == "__main__":
    unittest.main()
