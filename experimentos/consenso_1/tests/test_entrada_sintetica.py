"""Guardas de archivos WAV sintéticos; no se usan canciones."""
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import consenso as c1


class TestEntradaSintetica(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def descriptor(self, path, samples, sr=8000):
        return dict(file_path=path.name, sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                    channels=2, frames=len(samples), sample_rate=sr,
                    duration_seconds=len(samples) / sr, subtype="FLOAT")

    def make_audio(self, samples, name="input.wav"):
        path = self.root / name
        sf.write(path, samples, 8000, format="WAV", subtype="FLOAT")
        return self.descriptor(path, samples)

    def test_wav_sintetico_valido_conserva_canales_y_muestras(self):
        samples = np.array([[0.125, -0.25], [-0.5, 0.0625], [0.75, -0.125]])
        row = self.make_audio(samples)
        _, actual, info = c1.audio(self.root, row)
        np.testing.assert_array_equal(actual, samples)
        self.assertEqual(info["frames"], 3)
        self.assertEqual(info["sample_rate"], 8000)
        self.assertEqual(info["sha256"], row["sha256"])

    def test_silencio_total_no_inesperado_y_canal_silencioso(self):
        # El contrato existente rechaza el silencio digital total inesperado.
        row = self.make_audio(np.zeros((7, 2)))
        with self.assertRaisesRegex(c1.Blocked, "silencio digital"):
            c1.audio(self.root, row)
        row = self.make_audio(np.column_stack((np.zeros(7), np.full(7, 0.25))))
        _, audio, _ = c1.audio(self.root, row)
        np.testing.assert_array_equal(audio[:, 0], np.zeros(7))

    def test_nan_inf_mono_y_multicanal_rechazados(self):
        for samples in (np.array([[np.nan, 1.0]]), np.array([[np.inf, 1.0]]),
                        np.ones((4, 1)), np.ones((4, 3))):
            with self.subTest(shape=samples.shape, first=samples[0, 0]):
                row = self.make_audio(samples)
                with self.assertRaises(c1.Blocked):
                    c1.audio(self.root, row)

    def test_hash_declarado_y_cabecera_incorrectos(self):
        samples = np.ones((4, 2)) * 0.25
        row = self.make_audio(samples)
        with self.assertRaisesRegex(c1.Blocked, "SHA-256 no coincide"):
            c1.audio(self.root, {**row, "sha256": "0" * 64})
        for key, value in (("sample_rate", 44100), ("frames", 5)):
            with self.subTest(key=key):
                with self.assertRaises(c1.Blocked):
                    c1.audio(self.root, {**row, key: value})

    def test_duplicados_de_id_o_sha_y_ramas_independientes(self):
        manifests = {
            "sdv": [{"id": "a", "sha256": "ABC"}, {"id": "b", "sha256": "DEF"}],
            "sdi": [{"id": "c", "sha256": "abc"}],
        }
        self.assertEqual(c1.duplicates(manifests), {"sdv", "sdi"})
        manifests["sdi"][0]["sha256"] = "123"
        self.assertEqual(c1.duplicates(manifests), set())
        manifests["sdv"][1]["id"] = "a"
        self.assertEqual(c1.duplicates(manifests), {"sdv"})


if __name__ == "__main__":
    unittest.main()
