import math
import unittest

import numpy as np

from characterize import characterize


def fixture(*values):
    return np.tile(np.array(values, dtype=np.complex128)[:, None, None, None], (1, 2, 2, 3))


class PhaseCases(unittest.TestCase):
    def close(self, actual, expected):
        np.testing.assert_allclose(actual, expected, rtol=0, atol=16 * math.ulp(1.0))

    def test_equal_phase_and_cardinality(self):
        for k in (2, 3, 4):
            z = fixture(*(complex(a, a) for a in range(1, k + 1)))
            for config in ({}, {"scheme": "static", "weights": [1 / k] * k}):
                with self.subTest(k=k, config=config):
                    out = characterize(z, **config)
                    self.close(out.ratio, 1)
                    self.close(out.gamma, 1)
                    np.testing.assert_array_equal(out.contributors, k)
                    self.assertEqual(len(out.pairs), k * (k - 1) // 2)

    def test_analytic_angles_and_total_cancellation(self):
        for name, z, ratio, gamma in (
            ("pi/3", complex(0.5, math.sqrt(3) / 2), math.sqrt(3) / 2, 0.5),
            ("pi/2", 1j, math.sqrt(0.5), 0),
            ("pi", -1, 0, -1),
        ):
            with self.subTest(angle=name):
                out = characterize(fixture(1, z))
                self.close(out.ratio, ratio)
                self.close(out.gamma, gamma)
        np.testing.assert_array_equal(characterize(fixture(1, -1)).ratio, 0)
        np.testing.assert_array_equal(characterize(fixture(1, 1j, -1, -1j)).ratio, 0)
        self.close(characterize(fixture(1, -1, 1j)).ratio, 1 / 3)

    def test_same_angle_different_retention(self):
        for small, large in ((1 / 128, 1), (1, 128)):
            out = characterize(fixture(1, -small))
            self.close(out.ratio, abs(1 - small) / (1 + small))
            self.close(out.gamma, -1)
            out = characterize(fixture(1, -large))
            self.close(out.ratio, abs(1 - large) / (1 + large))
            self.close(out.gamma, -1)
        out = characterize(fixture(1, -1), scheme="static", weights=(0.875, 0.125))
        self.close(out.ratio, 0.75)
        self.close(out.gamma, -1)

    def test_zero_weight_pairs_and_subnormal_weight(self):
        z = fixture(1, -1, 1j)
        options = {"scheme": "static", "weights": [0.5, 0.5, 0]}
        active = characterize(z, **options)
        all_pairs = characterize(z, **options, include_zero_weight_pairs=True)
        self.assertEqual(active.pairs, ((0, 1),))
        self.assertEqual(all_pairs.pairs, ((0, 1), (0, 2), (1, 2)))
        self.close(all_pairs.gamma[:, 0, 0, 0], [-1, 0, 0])
        np.testing.assert_array_equal(active.ratio, all_pairs.ratio)
        np.testing.assert_array_equal(active.ratio, 0)
        tiny = math.ulp(0.0)
        single = characterize(fixture(tiny, 0), scheme="static", weights=(tiny, 1))
        self.close(single.ratio, 1)
        self.assertTrue(np.isnan(single.gamma).all())

    def test_silence_support_and_experimental_floor(self):
        self.assertTrue(np.isnan(characterize(fixture(0, 0)).ratio).all())
        self.assertTrue(np.isnan(characterize(fixture(0, 0)).gamma).all())
        z = fixture(1, -1)
        z[:, 0, 0, 0] = 0
        z[1, 0, 0, 1] = 0
        z[1, 1, 0, 1] = -1e-250
        raw = characterize(z)
        floored = characterize(z, amplitude_floor=1e-250)
        self.assertTrue(np.isnan(raw.ratio[0, 0, 0]))
        self.assertEqual(raw.ratio[0, 0, 1], 1)
        self.assertTrue(np.isnan(raw.gamma[0, 0, 0, 1]))
        self.assertEqual(raw.gamma[0, 1, 0, 1], -1)
        self.assertTrue(np.isnan(floored.gamma[0, 1, 0, 1]))
        self.assertEqual(floored.supported_contributors[1, 0, 1], 1)
        self.assertEqual(raw.supported_contributors[1, 0, 1], 2)
        np.testing.assert_array_equal(raw.ratio, floored.ratio)

    def test_time_frequency_and_stereo_locality(self):
        z = fixture(1, 1)
        z[1, 1, 0, 0] = -1
        z[1, 0, 0, 1] = -1
        z[1, 0, 1, 2] = 3j
        z[1, 1, 1, 2] = 2
        out = characterize(z)
        self.close(out.ratio, [[[1, 0, 1], [1, 1, math.sqrt(10) / 4]],
                               [[0, 1, 1], [1, 1, 1]]])
        self.close(out.gamma[0], [[[1, -1, 1], [1, 1, 0]], [[-1, 1, 1], [1, 1, 1]]])
        z[1, 0, :, :] = 0.2
        changed = characterize(z)
        np.testing.assert_array_equal(out.ratio[1], changed.ratio[1])
        np.testing.assert_array_equal(out.gamma[:, 1], changed.gamma[:, 1])
        self.assertFalse(np.array_equal(out.ratio[0], changed.ratio[0]))

    def test_common_rotation_and_pair_symmetry(self):
        z = fixture(3 + 4j, -2j)
        phase = complex(math.cos(0.37), math.sin(0.37))
        original = characterize(z)
        rotated = characterize(z * phase)
        swapped = characterize(z[::-1])
        self.close(original.gamma, -0.8)
        self.close(original.gamma, swapped.gamma)
        self.close(original.gamma, rotated.gamma)
        self.close(original.ratio, rotated.ratio)

    def test_extremes_bounds_and_determinism(self):
        with np.errstate(all="raise"):
            for scale in (math.ulp(0.0), 1e-300, 1e300, float.fromhex("0x1.fffffffffffffp+1023")):
                with self.subTest(scale=scale):
                    z = fixture(complex(scale, scale), complex(scale, -scale))
                    before = z.copy()
                    result = characterize(z)
                    self.close(result.ratio, math.sqrt(0.5))
                    self.close(result.gamma, 0)
                    again = characterize(z)
                    for field in ("ratio", "gamma", "contributors", "supported_contributors"):
                        self.assertEqual(getattr(result, field).tobytes(), getattr(again, field).tobytes())
                    np.testing.assert_array_equal(z, before)
                    self.assertTrue(((0 <= result.ratio) & (result.ratio <= 1)).all())
                    self.assertTrue(((abs(result.gamma) <= 1) & np.isfinite(result.gamma)).all())

    def test_rejects_invalid_weights_and_geometry(self):
        for weights in ((-0.1, 1.1), (math.nan, 1), (math.inf, 0), (0.25, 0.25),
                        (1,), (True, 0), ("1", 0)):
            with self.subTest(weights=weights), self.assertRaises(ValueError):
                characterize(fixture(1, 1), scheme="static", weights=weights)
        for z in (fixture(1, 1)[:, :1], fixture(1, 1)[:, :, :0], fixture(1, math.inf)):
            with self.assertRaises(ValueError):
                characterize(z)
        for floor in (-1, math.nan, math.inf):
            with self.assertRaises(ValueError):
                characterize(fixture(1, 1), amplitude_floor=floor)


if __name__ == "__main__":
    unittest.main()
