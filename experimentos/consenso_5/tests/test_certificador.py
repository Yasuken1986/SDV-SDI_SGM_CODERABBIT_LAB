"""Deterministic synthetic numerical fixtures; no audio and no C5 v0.2 campaign."""
from fractions import Fraction
import math
import unittest
from unittest.mock import patch

import mpmath as oracle

from experimentos.consenso_5 import certificador as cert


D = float.fromhex("0x0.0000000000001p-1022")
F = float.fromhex("0x1.fffffffffffffp+1023")
BASE = dict(num_eps=D, den_eps_amp=D, mix_energy_floor=D, Mmax=F)


class CertifiedCells(unittest.TestCase):
    def cell(self, x, guides, weights, **changes):
        return cert.certify_cell(x, guides, weights, **{**BASE, **changes})

    def error(self, expected, *args, **kwargs):
        with self.assertRaises(cert.CellRejected) as raised:
            self.cell(*args, **kwargs)
        self.assertEqual(raised.exception.code, expected)

    def test_identity_and_zero_inactive(self):
        r = self.cell(1+0j, [2+0j, complex(math.nan, math.inf)], [1., -0.])
        self.assertEqual(r["gain"], 2.)
        self.assertEqual(r["certificate"], "exact_equal_ratios")
        self.assertEqual(r["precision_bits"], None)

    def test_independent_high_precision_unequal_weighted(self):
        self.assertEqual(oracle.libmp.BACKEND, "python")
        x = complex(.5, .25)
        guides = [complex(.2, .1), complex(.3, .7), complex(.9, -.5)]
        weights = [.125, .25, .625]
        with oracle.workdps(300):
            Q = lambda f: oracle.mpf(float(f).as_integer_ratio()[0]) / float(f).as_integer_ratio()[1]
            magnitude = lambda z: oracle.sqrt(Q(z.real)**2 + Q(z.imag)**2)
            den = magnitude(x)
            w = [Q(v) for v in weights]
            expected = oracle.exp(sum(wi * (oracle.log(magnitude(si)) - oracle.log(den))
                                      for wi, si in zip(w, guides)) / sum(w))
            actual = self.cell(x, guides, weights)
            self.assertEqual(actual["certificate"], "mpfr_outward_interval")
            self.assertEqual(actual["gain"], float(expected))
            self.assertIn(actual["precision_bits"], cert.PRECISIONS)

    def test_cancellation_order_and_reproducibility(self):
        args = (1+0j, [.5+0j, 2+0j], [1., 1.])
        a = self.cell(*args)
        b = self.cell(*args)
        self.assertEqual(a, b)
        self.assertEqual(a["gain"], 1.)
        rev = self.cell(1+0j, [2+0j, .5+0j], [1., 1.])
        self.assertEqual(rev["gain"], 1.)

    def test_bounds_exact_and_unrounded(self):
        r = self.cell(1+0j, [complex(D, 0), 1+0j], [1., 0.])
        self.assertEqual(r["gain"], D)
        self.assertEqual(self.cell(1+0j, [complex(F, 0), 1+0j], [1., 0.])["gain"], F)
        self.error("log_gain_below_range", 2+0j, [complex(D, 0), 1+0j], [1., 0.])
        self.error("log_gain_above_range", .5+0j, [complex(F, 0), 1+0j], [1., 0.])

    def test_ceiling_after_uncut_range(self):
        r = self.cell(1+0j, [4+0j, 1+0j], [1., 0.], Mmax=2.)
        self.assertEqual((r["gain_unclipped"], r["gain"]), (4., 2.))
        self.error("log_gain_above_range", .5+0j, [complex(F, 0), 1+0j],
                   [1., 0.], Mmax=1.)

    def test_ratio_overflow_but_geometric_gain_finite(self):
        r = self.cell(.5+0j, [complex(F, 0), .25+0j], [1., 1.], Mmax=F)
        with oracle.workdps(500):
            q = oracle.mpf(F.as_integer_ratio()[0])
            expected = float(oracle.sqrt(q))
        self.assertEqual(r["gain"], expected)

    def test_energy_gate_and_nonfinite_precedence(self):
        self.assertEqual(self.cell(2+0j, [1+0j, .5+0j], [1., 1.],
                                   mix_energy_floor=4.)["status"], "fallback")
        self.assertEqual(self.cell(0j, [1+0j, .5+0j], [1., 1.])["retirement"], 0j)
        self.assertEqual(self.cell(2+0j, [1+0j, .5+0j], [1., 1.],
                                   mix_energy_floor=math.nextafter(4., 0.))["status"], "normal")
        self.error("energy_out_of_range", complex(2.**600, 0), [1+0j, 1+0j], [1., 1.])
        self.error("nonfinite_input", complex(math.nan, 0), [1+0j, 1+0j], [1., 1.])
        self.error("nonfinite_input", 0j, [complex(math.nan, 0), 1+0j], [1., 0.])

    def test_invalid_weights_and_geometry(self):
        for w in ([-1., 1.], [float("inf"), 1.], [0., -0.], [True, 1.]):
            with self.subTest(weights=w):
                self.error("invalid_weights", 1+0j, [1+0j, 2+0j], w)
        self.error("invalid_cell_structure", 1+0j, [1+0j], [1.])
        self.error("invalid_synthesis_configuration", 1+0j, [1+0j, 2+0j], [1., 1.], Mmax=.5)

    def test_midpoint_exact_tie_even(self):
        a = Fraction(1)
        b = Fraction.from_float(math.nextafter(1., 2.))
        midpoint = (a+b)/2
        self.assertEqual(cert._round_sqrt(midpoint**2), float(a))
        c = Fraction.from_float(math.nextafter(float(b), 2.))
        midpoint = (b+c)/2
        self.assertEqual(cert._round_sqrt(midpoint**2), float(c))

    def test_256_bits_needed_for_midpoint_decision(self):
        im = float.fromhex("0x1.6a09e667f3bcdp-53")
        neighbor = math.nextafter(1., 2.)
        with oracle.workdps(300):
            q = lambda f: oracle.mpf(f.as_integer_ratio()[0]) / f.as_integer_ratio()[1]
            z = oracle.sqrt(q(neighbor)**2 + q(im)**2)
            expected = float(oracle.sqrt(z))
        r = self.cell(1+0j, [1+0j, complex(neighbor, im)], [1., 1.])
        self.assertEqual(r["precision_bits"], 256)
        self.assertEqual(r["gain"], expected)

    def test_retirement_phase_range_and_no_modification(self):
        x = complex(.125, -.25)
        self.assertEqual(cert.certified_retirement(x, 2.), complex(.25, -.5))
        self.assertEqual(x, complex(.125, -.25))
        signed = cert.certified_retirement(complex(-0., -0.), 2.)
        self.assertEqual(math.copysign(1., signed.real), -1.)
        self.assertEqual(math.copysign(1., signed.imag), -1.)
        with self.assertRaisesRegex(cert.CellRejected, "spectral_product_out_of_range"):
            cert.certified_retirement(complex(F, 0.), 2.)

    def test_budget_boundaries(self):
        self.assertEqual(cert.budget([(2**23, 64)])["planned_guide_cells"], 2**29)
        with self.assertRaisesRegex(cert.CellRejected, "log_synthesis_resource_limit"):
            cert.budget([(2**23+1, 64)])
        with self.assertRaisesRegex(cert.CellRejected, "log_synthesis_resource_limit"):
            cert.budget([(1, 65)])

    def test_precision_exhaustion_without_approximation(self):
        # A controlled, intentionally unresolved schedule exercises the true terminal guard.
        with patch.object(cert, "PRECISIONS", (2,)):
            self.error("magnitude_precision_limit", 1+0j, [.5+0j, 2+0j], [.3, .7])

    def test_resource_exhaustion_is_not_precision_exhaustion(self):
        with patch.object(cert, "_square_norm", side_effect=MemoryError):
            self.error("log_synthesis_resource_exhausted", 1+0j, [.5+0j, 2+0j], [.3, .7])


if __name__ == "__main__":
    unittest.main()
