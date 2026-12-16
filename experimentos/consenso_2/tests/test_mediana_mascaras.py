"""Synthetic array tests; no integration with audio or model code."""

import unittest

import numpy as np

from mediana_mascaras import mediana_mascaras


def masks(values):
    return np.broadcast_to(np.array(values)[:, None, None, None], (len(values), 2, 2, 3)).copy()


class TestMedianaMascaras(unittest.TestCase):
    def test_mediana_k3(self):
        x = masks([1, 0, .25])
        x[:, 1, 0, 2] = [.75, 1, 0]
        expected = np.full((2, 2, 3), .25)
        expected[1, 0, 2] = .75
        np.testing.assert_array_equal(mediana_mascaras(x), expected)

    def test_mediana_k4_promedia_los_dos_centros(self):
        np.testing.assert_allclose(mediana_mascaras(masks([1, .2, 0, .6])),
                                   np.full((2, 2, 3), .4), rtol=0, atol=1e-15)
        result = mediana_mascaras(masks([1, 0, 1, 0]).astype(np.uint8))
        np.testing.assert_array_equal(result, np.full((2, 2, 3), .5))

    def test_mediana_k5(self):
        np.testing.assert_array_equal(mediana_mascaras(masks([.75, .125, 1, .5, 0])),
                                      np.full((2, 2, 3), .5))

    def test_rechaza_k_insuficiente(self):
        for k in (0, 1, 2):
            with self.subTest(k=k), self.assertRaisesRegex(ValueError, "K >= 3"):
                mediana_mascaras(np.zeros((k, 2, 2, 3)))

    def test_rechaza_dimensiones_incompatibles(self):
        for shape in ((3, 2, 3), (3, 1, 2, 3), (3, 3, 2, 3), (3, 2, 0, 3),
                      (3, 2, 2, 0), (3, 2, 2, 3, 1)):
            with self.subTest(shape=shape), self.assertRaisesRegex(ValueError, "forma"):
                mediana_mascaras(np.zeros(shape))

    def test_rechaza_nan_e_inf(self):
        for invalid in (np.nan, np.inf, -np.inf):
            x = masks([0, .5, 1])
            x[1, 1, 0, 2] = invalid
            with self.subTest(value=invalid), self.assertRaisesRegex(ValueError, "finitos"):
                mediana_mascaras(x)

    def test_rechaza_valores_fuera_de_rango(self):
        for invalid in (np.nextafter(0., -1.), np.nextafter(1., 2.)):
            x = masks([0, .5, 1])
            x[0, 0, 0, 0] = invalid
            with self.subTest(value=invalid), self.assertRaisesRegex(ValueError, r"\[0, 1\]"):
                mediana_mascaras(x)

    def test_independencia_lr(self):
        x = masks([0, .25, 1])
        baseline = mediana_mascaras(x)
        x[:, 0] = .75
        actual = mediana_mascaras(x)
        np.testing.assert_array_equal(actual[1], baseline[1])
        np.testing.assert_array_equal(actual[0], np.full((2, 3), .75))

    def test_independencia_entre_ramas(self):
        sdv, sdi = masks([0, .25, 1]), masks([0, .25, .75, 1])
        results = mediana_mascaras(sdv), mediana_mascaras(sdi)
        sdv[:] = 1
        np.testing.assert_array_equal(mediana_mascaras(sdv), np.ones((2, 2, 3)))
        np.testing.assert_array_equal(mediana_mascaras(sdi), results[1])
        sdv[:] = masks([0, .25, 1])
        sdi[:] = 0
        np.testing.assert_array_equal(mediana_mascaras(sdi), np.zeros((2, 2, 3)))
        np.testing.assert_array_equal(mediana_mascaras(sdv), results[0])

    def test_invariante_a_permutaciones_de_k(self):
        for k in (4, 5):
            x = np.random.default_rng(42).random((k, 2, 2, 3))
            with self.subTest(k=k):
                np.testing.assert_array_equal(mediana_mascaras(x), mediana_mascaras(x[::-1]))

    def test_no_muta_ni_comparte_almacenamiento(self):
        for values in ([1, 0, .5], [1, 0, .5, .25]):
            x = masks(values)
            before = x.copy()
            x.setflags(write=False)
            with self.subTest(k=len(x)):
                result = mediana_mascaras(x)
                self.assertFalse(np.shares_memory(x, result))
                result[:] = 0
                np.testing.assert_array_equal(x, before)

    def test_determinismo(self):
        x = np.random.default_rng(1729).random((5, 2, 3, 4))
        self.assertEqual(mediana_mascaras(x).tobytes(), mediana_mascaras(x).tobytes())

    def test_rechaza_datos_no_reales_o_enmascarados(self):
        x = masks([0, .5, 1])
        for invalid in (x.astype(str), x.astype(bool), x.astype(complex), x.astype(object),
                        np.ma.array(x, mask=x == .5)):
            with self.subTest(dtype=invalid.dtype), self.assertRaises(TypeError):
                mediana_mascaras(invalid)
