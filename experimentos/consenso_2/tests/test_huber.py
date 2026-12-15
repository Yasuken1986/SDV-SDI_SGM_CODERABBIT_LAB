"""Independent scalar and spectral oracles; all signals are generated locally."""
import math
import statistics
import tempfile
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

import numpy as np
import soundfile as sf

from experimentos.consenso_2 import huber
from test_consenso import Fixture, N, descriptor


def loss(values, theta, sigma):
    u = [abs(x - theta) / sigma for x in values]
    return sum(v*v/2 if v <= 1.345 else 1.345*(v - 1.345/2) for v in u) / 5


def scalar_irls(values, floor):
    start = statistics.median(values)
    sigma = max(1.4826 * statistics.median(abs(x - start) for x in values), floor)
    theta = start
    for _ in range(10):
        ws = [min(1., 1.345 * sigma / abs(x - theta)) if x != theta else 1. for x in values]
        candidate = statistics.mean(x * w for x, w in zip(values, ws)) / statistics.mean(ws)
        if abs(candidate - theta) < 1e-5:
            return candidate
        theta = candidate
    return min((start, theta), key=lambda x: loss(values, x, sigma))


class TestHuber(TestCase):
    def solve(self, values, floor):
        diagnostics = dict.fromkeys(huber.COUNTERS, 0)
        result, = huber.aggregate(np.array(values)[:, None], floor, diagnostics)
        self.assertEqual(sum(diagnostics[key] for key in ("converged", "irls_non_converged",
                         "irls_fallback_zero_weight", "irls_fallback_non_finite")), 1)
        self.assertTrue(0 <= result <= 1)
        return result, diagnostics

    def test_convergencia_con_raiz_independiente_y_atenuacion(self):
        values = [0.18, 0.19, 0.20, 0.23, 0.98]
        sigma = 1.4826 * 0.02
        lo, hi = 0., 1.
        for _ in range(50):
            mid = (lo + hi) / 2
            gradient = sum(max(-1.345, min(1.345, (mid - x) / sigma)) for x in values)
            if gradient > 0:
                hi = mid
            else:
                lo = mid
        result, d = self.solve(values, 0.001)
        self.assertEqual(d["converged"], 1)
        self.assertAlmostEqual(result, (lo + hi) / 2, places=5)
        self.assertLess(result, statistics.mean(values))
        self.assertGreater(result, statistics.mean(values[:-1]))
        weight = huber.weights(np.array([abs(values[-1] - result)]), np.array([sigma]))[0]
        self.assertGreater(weight, 0.)
        self.assertLess(weight, 1.)

    def test_mad_cero_y_sensibilidad_del_piso(self):
        values = [0.2, 0.2, 0.2, 0.2, 1.]
        results = []
        for sigma in (0.01, 0.15):
            result, d = self.solve(values, sigma)
            self.assertEqual((d["mad_zero"], d["sigma_floor_applied"]), (1, 1))
            self.assertAlmostEqual(result, 0.2 + 1.345 * sigma / 4, places=5)
            results.append(result)
        self.assertGreater(results[1], results[0])
        for value in (0., 1.):
            self.assertEqual(self.solve([value] * 5, 0.01)[0], value)

    def test_denominador_y_candidato_invalidos(self):
        for numerator, denominator, key in (
            (1., 1e-13, "irls_fallback_zero_weight"),
            (1., math.nan, "irls_fallback_zero_weight"),
            (1., math.inf, "irls_fallback_zero_weight"),
            (math.inf, 1., "irls_fallback_non_finite"),
            (math.nan, 1., "irls_fallback_non_finite"),
        ):
            with self.subTest(numerator=numerator, denominator=denominator), patch.object(
                huber, "weighted_terms", return_value=(np.array([numerator]), np.array([denominator]))
            ):
                result, d = self.solve([0, 0.1, 0.3, 0.7, 1.], 0.1)
                self.assertEqual(result, 0.3)
                self.assertEqual((d[key], d["converged"]), (1, 0))

    def test_no_convergencia_compara_objetivo_y_empate(self):
        values = [0.2, 0.2, 0.2, 0.2, 1.]
        with patch.object(huber, "MAX_ITERS", 1):
            result, d = self.solve(values, 0.05)
            self.assertLess(loss(values, result, 0.05), loss(values, 0.2, 0.05))
            self.assertEqual((d["irls_non_converged"], d["non_converged_kept_candidate"]), (1, 1))
            tied = [0, 0, 0.125, 0.5, 0.625]
            self.assertEqual(loss(tied, 0.125, 1.), loss(tied, 0.375, 1.))
            for candidate, samples, initial, floor in ((0.95, values, 0.2, 0.05),
                                                        (0.375, tied, 0.125, 1.)):
                with patch.object(huber, "weighted_terms",
                                  return_value=(np.array([candidate]), np.ones(1))):
                    result, d = self.solve(samples, floor)
                    self.assertEqual(result, initial)
                    self.assertEqual((d["irls_non_converged"], d["non_converged_kept_candidate"]), (1, 0))


class TestFlujoHuber(TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def make(self, name):
        f = Fixture(self.root / name, spectral=True)
        for branch in ("sdv", "sdi"):
            f.cfg["branch_" + branch]["config"].update(robust_method="huber_irls", sigma_min=0.025)
        return f

    def test_rechaza_piso_invalido_en_una_sola_rama(self):
        for index, floor in enumerate((0, -1, float("inf"), float("nan"))):
            with self.subTest(floor=floor):
                f = self.make(f"floor{index}")
                # These strings exercise field-level rejection; non-finite
                # JSON numbers are rejected earlier by the shared parser.
                f.cfg["branch_sdv"]["config"]["sigma_min"] = floor if math.isfinite(floor) else str(floor)
                report = f.run()
                self.assertEqual(report["branches"]["sdv"]["status"], "BLOCKED")
                self.assertIn("sigma_min", report["branches"]["sdv"]["reason"])
                self.assertEqual(report["branches"]["sdi"]["status"], "PASS_LIMITED")
                self.assertFalse((f.out / "SDV.wav").exists())
        for floor in (float("nan"), float("inf")):
            from experimentos.consenso_2 import consenso
            config = f.cfg["branch_sdv"]["config"] | {"sigma_min": floor}
            with self.assertRaisesRegex(consenso.c1.Blocked, "sigma_min"):
                consenso.render_branch(config, None, None, {})

    def test_integracion_dft_y_oraculo_por_bin(self):
        f = self.make("oracle")
        report = f.run()
        self.assertEqual(report["status"], "PASS_LIMITED")
        repeated = f.root / "repeat"
        repeated_report = f.read_run(repeated)
        # FLOAT WAV can carry a PEAK timestamp; check each hash against its
        # own file and use the decoded samples for exact reproducibility.
        for run, directory in ((report, f.out), (repeated_report, repeated)):
            for state in run["branches"].values():
                self.assertEqual(state.pop("output_sha256"), descriptor(directory / state["output"])["sha256"])
        self.assertEqual(repeated_report, report)
        # Full DFT matrices, sorted scalar medians, independent scalar IRLS.
        n, hop = 16, 4
        window = np.sin(np.pi * np.arange(n) / n)
        dft = np.exp(-2j * np.pi * np.outer(np.arange(n), np.arange(n)) / n)
        for branch in ("sdv", "sdi"):
            state = report["branches"][branch]
            self.assertTrue(state["stft_geometry"]["cola"] and state["stft_geometry"]["nola"])
            guides = [sf.read(f.case / row["file_path"], always_2d=True)[0] for row in f.rows[branch]]
            expected = np.empty_like(f.mix)
            changed_from_median = False
            for ch, channel in enumerate("LR"):
                mix = np.pad(f.mix[:, ch].astype(float), n)
                stems = [np.pad(g[:, ch], n) for g in guides]
                out, mass = np.zeros_like(mix), np.zeros_like(mix)
                for start in range(0, len(mix)-n+1, hop):
                    sl = slice(start, start+n)
                    x = dft @ (mix[sl] * window)
                    s = np.array([dft @ (g[sl] * window) for g in stems])
                    masks = np.clip((s*x.conj()).real / (x.real**2+x.imag**2+1e-15), 0, 1)
                    theta = [scalar_irls(list(column), 0.025) for column in masks.T]
                    changed_from_median |= np.max(abs((theta - np.median(masks, axis=0))*x)) > 0.01
                    out[sl] += window * (dft.conj().T @ ((1 - np.array(theta))*x)).real / n
                    mass[sl] += window**2
                expected[:, ch] = out[n:n+N]/mass[n:n+N]
                self.assertLessEqual(state["roundtrip"][channel]["relative_rms"], 1e-6)
                d = state["huber_irls"]["channels"][channel]
                self.assertEqual(d["bins"], len(range(0, len(mix)-n+1, hop)) * (n//2+1))
                self.assertEqual(d["bins"], d["converged"] + d["irls_non_converged"])
            self.assertTrue(changed_from_median)
            np.testing.assert_allclose(f.samples(branch), expected, atol=1e-7, rtol=0)
            np.testing.assert_array_equal(f.samples(branch), f.samples(branch, repeated))

    def test_independencia_y_fallo_stft_aislado(self):
        base, other = self.make("base"), self.make("other")
        base.run()
        # Change only the SDV transform, safely and without touching SDI.
        other.cfg["branch_sdv"]["config"]["sigma_min"] = 0.7
        self.assertEqual(other.run()["status"], "PASS_LIMITED")
        self.assertTrue(np.any(base.samples("sdv") != other.samples("sdv")))
        np.testing.assert_array_equal(base.samples("sdi"), other.samples("sdi"))
        broken = self.make("broken")
        broken.cfg["branch_sdv"]["config"]["stft_params"]["hop_length"] = 16
        result = broken.run()
        self.assertEqual(result["branches"]["sdv"]["status"], "BLOCKED")
        self.assertIn("NOLA", result["branches"]["sdv"]["reason"])
        np.testing.assert_array_equal(base.samples("sdi"), broken.samples("sdi"))
        # Admitted L-only fixture perturbation leaves the opposite channel intact.
        left = Fixture(base.root.parent / "left", change_left=True)
        right = Fixture(base.root.parent / "unchanged")
        for fixture in (left, right):
            for branch in ("sdv", "sdi"):
                fixture.cfg["branch_" + branch]["config"].update(robust_method="huber_irls", sigma_min=0.025)
            self.assertEqual(fixture.run()["status"], "PASS_LIMITED")
        self.assertTrue(np.any(left.samples("sdv")[:, 0] != right.samples("sdv")[:, 0]))
        np.testing.assert_array_equal(left.samples("sdv")[:, 1], right.samples("sdv")[:, 1])
