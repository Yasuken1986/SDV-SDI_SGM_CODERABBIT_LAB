"""Oráculos sintéticos de las dos referencias aritméticas de I1."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import consenso as c1


class TestReferenciasSinteticas(unittest.TestCase):
    def test_media_onda_y_pesos_iguales_por_canal(self):
        mix = np.array([[0.5, -0.4], [0.2, 0.7], [-0.8, 0.3]])
        guides = [
            np.array([[0.1, 0.2], [0.4, -0.2], [-0.6, 0.1]]),
            np.array([[0.3, -0.4], [-0.2, 0.4], [0.2, -0.3]]),
        ]
        expected = np.array([[0.3, -0.3], [0.1, 0.6], [-0.6, 0.4]])
        np.testing.assert_allclose(c1.waveform(mix, guides), expected, atol=1e-15, rtol=0)

        changed = [g.copy() for g in guides]
        changed[0][:, 0] += 0.25
        altered = c1.waveform(mix, changed)
        np.testing.assert_array_equal(altered[:, 1], c1.waveform(mix, guides)[:, 1])
        np.testing.assert_allclose(altered[:, 0], expected[:, 0] - 0.125, atol=1e-15, rtol=0)

    def test_mascara_proyectada_con_dft_directa_y_bordes(self):
        # DFT completa explícita: oráculo independiente de rfft/irfft del motor.
        n, hop, epsilon = 8, 2, 0.3
        config = dict(n_fft=n, hop_length=hop,
                      analysis_window="sqrt_hann_periodic",
                      synthesis_window="sqrt_hann_periodic", center_padding="zero")
        mix = np.array([[0.22, -0.31], [0.1, 0.24], [-0.37, 0.11],
                        [0.32, -0.05], [0.11, 0.3], [-0.18, -0.2],
                        [0.07, 0.18], [0.24, -0.11], [-0.16, 0.29]])
        guides = [mix * 0.4, np.flip(mix, axis=0) * 0.6]
        window = np.sqrt(0.5 - 0.5 * np.cos(2 * np.pi * np.arange(n) / n))
        dft = np.exp(-2j * np.pi * np.outer(np.arange(n), np.arange(n)) / n)
        expected = np.zeros_like(mix)
        for ch in range(2):
            x = np.pad(mix[:, ch], (n, n))
            stems = [np.pad(g[:, ch], (n, n)) for g in guides]
            acc = np.zeros(len(x))
            mass = np.zeros(len(x))
            for pos in range(0, len(x) - n + 1, hop):
                X = dft @ (window * x[pos:pos+n])
                mask = np.zeros(n)
                for stem in stems:
                    S = dft @ (window * stem[pos:pos+n])
                    mask += np.clip(np.real(S * np.conj(X)) / (np.abs(X)**2 + epsilon), 0, 1)
                spectrum = X * (1 - mask / len(stems))
                frame = np.real(dft.conj().T @ spectrum / n)
                acc[pos:pos+n] += frame * window
                mass[pos:pos+n] += window * window
            expected[:, ch] = acc[n:n+len(mix)] / mass[n:n+len(mix)]

        transform = c1.Transform(config, len(mix))
        actual = transform.projected(mix, guides, epsilon)
        np.testing.assert_allclose(actual, expected, atol=2e-15, rtol=0)
        self.assertEqual(actual.shape, mix.shape)
        np.testing.assert_array_equal(actual, transform.projected(mix, guides, epsilon))

        changed = [g.copy() for g in guides]
        changed[0][:, 0] *= -1
        np.testing.assert_array_equal(transform.projected(mix, changed, epsilon)[:, 1],
                                      actual[:, 1])

    def test_silencio_baja_energia_y_roundtrip(self):
        config = dict(n_fft=8, hop_length=2, analysis_window="sqrt_hann_periodic",
                      synthesis_window="sqrt_hann_periodic", center_padding="zero")
        transform = c1.Transform(config, 9)
        mix = np.array([[0.0, (i - 4) * 1e-15] for i in range(9)])
        metrics = {}
        transform.roundtrip(mix, metrics)
        self.assertEqual(metrics["L"]["relative_rms"], 0.0)
        self.assertLessEqual(metrics["R"]["relative_rms"], c1.RMS_LIMIT)
        result = transform.projected(mix, [mix * 0.2, mix * 0.5], 1e-8)
        self.assertTrue(np.isfinite(result).all())
        np.testing.assert_array_equal(result[:, 0], np.zeros(9))
        np.testing.assert_allclose(result[:, 1], mix[:, 1], atol=1e-28, rtol=0)


if __name__ == "__main__":
    unittest.main()
