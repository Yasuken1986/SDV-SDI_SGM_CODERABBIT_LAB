"""Tukey checks with independent scalar and DFT oracles, on synthetic audio."""
import math
import statistics
import tempfile
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

import numpy as np
import soundfile as sf

from experimentos.consenso_2 import consenso, tukey
from test_consenso import Fixture, N


def scalar_loss(values, theta, sigma):
    ratios = [min(abs(x - theta) / sigma / 4.685, 1) for x in values]
    return statistics.mean((4.685**2 / 6) * (1 - (1 - z*z)**3) for z in ratios)


def reference(values, floor):
    start = statistics.median(values)
    sigma = max(1.4826 * statistics.median(abs(x-start) for x in values), floor)
    theta = start
    for _ in range(10):
        z = [min(abs(x-theta) / sigma / 4.685, 1) for x in values]
        w = [(1-v*v)**2 for v in z]
        if math.fsum(w) / 5 < 1e-12:
            return start
        nxt = math.fsum(x*p for x, p in zip(values, w)) / math.fsum(w)
        if abs(nxt-theta) < 1e-5:
            return nxt
        theta = nxt
    return min((start, theta), key=lambda x: scalar_loss(values, x, sigma))


class TestTukey(TestCase):
    def solve(self, values, floor):
        counters = dict.fromkeys(tukey.COUNTERS, 0)
        result, = tukey.aggregate(np.array(values)[:, None], floor, counters)
        self.assertTrue(0 <= result <= 1)
        self.assertEqual(sum(counters[k] for k in ("converged", "irls_non_converged",
                         "irls_fallback_zero_weight", "irls_fallback_non_finite")), 1)
        return result, counters

    def test_oraculo_atenuacion_y_rechazo(self):
        weights = tukey.weights(np.array([0, 0.03, 0.04685, 0.05]), np.array([0.01]))
        self.assertEqual(weights[0], 1.)
        self.assertTrue(0 < weights[1] < 1)
        np.testing.assert_array_equal(weights[2:], [0., 0.])
        values = [0.21, 0.23, 0.24, 0.29, 1.]
        result, d = self.solve(values, 0.01)
        self.assertEqual(d["converged"], 1)
        self.assertNotAlmostEqual(result, statistics.median(values), places=4)
        self.assertAlmostEqual(result, reference(values, 0.01), places=12)
        self.assertEqual(result, self.solve(values[:-1] + [0.85], 0.01)[0])

    def test_mad_cero_piso_y_rango(self):
        values = [0.2, 0.2, 0.2, 0.24, 1.]
        narrow, counters = self.solve(values, 0.001)
        wide, _ = self.solve(values, 0.1)
        self.assertEqual((counters["mad_zero"], counters["sigma_floor_applied"]), (1, 1))
        self.assertAlmostEqual(narrow, 0.2)
        self.assertGreater(wide, narrow)
        for value in (0., 1.):
            self.assertAlmostEqual(self.solve([value]*5, 0.01)[0], value)

    def test_fallback_pesos_cero_denominador_y_candidato(self):
        for num, den, key in ((0., 0., "irls_fallback_zero_weight"),
                              (1., 1e-13, "irls_fallback_zero_weight"),
                              (1., math.nan, "irls_fallback_zero_weight"),
                              (1., math.inf, "irls_fallback_zero_weight"),
                              (math.nan, 1., "irls_fallback_non_finite")):
            with self.subTest(num=num, den=den), patch.object(
                tukey, "weighted_terms", return_value=(np.array([num]), np.array([den]))
            ):
                result, d = self.solve([0, 0.1, 0.3, 0.7, 1.], 0.1)
                self.assertEqual(result, 0.3)
                self.assertEqual((d[key], d["converged"], d["irls_non_converged"]), (1, 0, 0))

    def test_no_convergencia_objetivo_y_empate(self):
        values = [0.21, 0.23, 0.24, 0.29, 1.]
        sigma = 1.4826 * statistics.median(abs(x-0.24) for x in values)
        with patch.object(tukey, "MAX_ITERS", 1):
            result, d = self.solve(values, 0.01)
            self.assertLess(scalar_loss(values, result, sigma), scalar_loss(values, 0.24, sigma))
            self.assertEqual((d["irls_non_converged"], d["non_converged_kept_candidate"]), (1, 1))
            # At either candidate, exactly one guide fits and the other four saturate.
            tied = [0, 0.2, 0.4, 0.6, 0.8]
            self.assertEqual(scalar_loss(tied, 0.4, 0.01), scalar_loss(tied, 0.8, 0.01))
            for data, floor, candidate, expected in ((tied, 0.01, 0.8, 0.4),
                                                     (values, 0.01, 0.95, 0.24)):
                # Force the tiny scale only for the plateau tie: with five
                # distinct masks the computed MAD would exceed that scale.
                mad = 0 if data is tied else sigma / 1.4826
                with patch.object(tukey.np, "median", side_effect=[np.array([expected]), np.array([mad])]), \
                     patch.object(tukey, "weighted_terms",
                                  return_value=(np.array([candidate]), np.ones(1))):
                    result, d = self.solve(data, floor)
                    self.assertEqual(result, expected)
                    self.assertEqual((d["irls_non_converged"], d["non_converged_kept_candidate"]), (1, 0))


class TestFlujoTukey(TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def make(self, name, **kwargs):
        f = Fixture(self.root / name, **kwargs)
        for branch in ("sdv", "sdi"):
            f.cfg["branch_" + branch]["config"].update(robust_method="tukey_biweight", sigma_min=0.025)
        return f

    def test_configuracion_invalida(self):
        f = self.make("bad")
        config = f.cfg["branch_sdv"]["config"]
        for change in ({"sigma_min": 0}, {"sigma_min": -1}, {"sigma_min": math.inf},
                       {"sigma_min": math.nan}, {"joint_lr_distance": True}):
            with self.subTest(change=change), self.assertRaises(consenso.c1.Blocked):
                consenso.render_branch(config | change, None, None, {})
        with self.assertRaises(consenso.c1.Blocked):
            consenso.render_branch({k: v for k, v in config.items() if k != "sigma_min"}, None, None, {})

    def test_dft_mascaras_distintas_y_wav_reproducible(self):
        f = self.make("dft", spectral=True)
        report = f.run()
        self.assertEqual(report["status"], "PASS_LIMITED")
        repeat = f.root / "repeat"
        self.assertEqual(f.read_run(repeat)["status"], "PASS_LIMITED")
        n, hop = 16, 4
        window = np.sin(np.pi * np.arange(n) / n)
        dft = np.exp(-2j * np.pi * np.outer(np.arange(n), np.arange(n)) / n)
        for branch in ("sdv", "sdi"):
            state = report["branches"][branch]
            self.assertTrue(state["stft_geometry"]["cola"] and state["stft_geometry"]["nola"])
            self.assertEqual(state["stft_geometry"]["crop_frames"], N)
            guides = [sf.read(f.case / row["file_path"], always_2d=True)[0] for row in f.rows[branch]]
            expected = np.empty_like(f.mix)
            changed, varying = False, False
            for ch, channel in enumerate("LR"):
                mix = np.pad(f.mix[:, ch].astype(float), n)
                stems = [np.pad(g[:, ch], n) for g in guides]
                accum, coverage = np.zeros_like(mix), np.zeros_like(mix)
                for start in range(0, len(mix)-n+1, hop):
                    sl = slice(start, start+n)
                    x = dft @ (mix[sl] * window)
                    s = np.array([dft @ (g[sl] * window) for g in stems])
                    masks = np.clip((s * x.conj()).real / (abs(x)**2 + 1e-15), 0, 1)
                    theta = np.array([reference(list(column), 0.025) for column in masks.T])
                    varying |= np.ptp(theta) > 0.1
                    changed |= np.max(abs((theta - np.median(masks, axis=0))*x)) > 0.01
                    accum[sl] += window * (dft.conj().T @ ((1-theta)*x)).real / n
                    coverage[sl] += window**2
                expected[:, ch] = accum[n:n+N]/coverage[n:n+N]
                self.assertLessEqual(state["roundtrip"][channel]["relative_rms"], 1e-6)
                d = state["tukey_biweight"]["channels"][channel]
                self.assertEqual(d["bins"], d["converged"] + d["irls_non_converged"])
            self.assertTrue(changed and varying)
            np.testing.assert_allclose(f.samples(branch), expected, atol=1e-7, rtol=0)
            np.testing.assert_array_equal(f.samples(branch), f.samples(branch, repeat))

    def test_independencia_y_fallo_nola_por_rama(self):
        base, left, broken = self.make("base"), self.make("left", change_left=True), self.make("broken")
        self.assertEqual(base.run()["status"], "PASS_LIMITED")
        self.assertEqual(left.run()["status"], "PASS_LIMITED")
        self.assertTrue(np.any(base.samples("sdv")[:, 0] != left.samples("sdv")[:, 0]))
        np.testing.assert_array_equal(base.samples("sdv")[:, 1], left.samples("sdv")[:, 1])
        np.testing.assert_array_equal(base.samples("sdi"), left.samples("sdi"))
        broken.cfg["branch_sdv"]["config"]["stft_params"]["hop_length"] = 16
        report = broken.run()
        self.assertEqual(report["branches"]["sdv"]["status"], "BLOCKED")
        self.assertIn("NOLA", report["branches"]["sdv"]["reason"])
        self.assertFalse((broken.out / "SDV.wav").exists())
        np.testing.assert_array_equal(base.samples("sdi"), broken.samples("sdi"))
