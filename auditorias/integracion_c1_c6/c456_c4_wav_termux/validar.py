"""Linux synthetic validation; exercise the unchanged campaign with only the C4 writer overlaid."""
import hashlib
from pathlib import Path, UnsupportedOperation
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
SOURCE = Path("experimentos/consenso_4/consenso.py")
CAMPAIGN = ROOT / "auditorias/integracion_c1_c6/c456_termux_synthetic_campaign"
sys.path[:0] = [str(ROOT), str(CAMPAIGN)]
import numpy as np
import runner
from experimentos.consenso_4 import consenso as c4


class Publication(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.target = self.root / "SDV.wav"
        self.data = np.array([[0.25, -0.125], [0.0, 0.5]])
        self.rate = 8000

    def test_verified_file_only_visible_after_publication(self):
        read = c4.sf.read

        def verify(stream, **kwargs):
            self.assertFalse(self.target.exists())
            return read(stream, **kwargs)

        with patch.object(c4.sf, "read", side_effect=verify):
            digest = c4.write_verified(self.target, self.data, self.rate)
        self.assertEqual(hashlib.sha256(self.target.read_bytes()).hexdigest(), digest)
        data, rate = read(self.target)
        self.assertEqual(rate, self.rate)
        np.testing.assert_array_equal(self.data, data)
        self.assertEqual(list(self.root.iterdir()), [self.target])

    def test_collision_preserves_bytes_and_hash(self):
        previous = b"prior contents"
        self.target.write_bytes(previous)
        digest = hashlib.sha256(previous).hexdigest()
        with self.assertRaises(FileExistsError):
            c4.write_verified(self.target, self.data, self.rate)
        self.assertEqual(self.target.read_bytes(), previous)
        self.assertEqual(hashlib.sha256(self.target.read_bytes()).hexdigest(), digest)
        self.assertEqual(list(self.root.iterdir()), [self.target])

    def test_readback_failure_cleans_staging(self):
        with patch.object(c4.sf, "read", side_effect=OSError("readback")):
            with self.assertRaisesRegex(OSError, "readback"):
                c4.write_verified(self.target, self.data, self.rate)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_unavailable_primitive_fails_closed(self):
        with patch.object(c4.ctypes, "CDLL", return_value=object()):
            with self.assertRaisesRegex(OSError, "renameat2_unavailable"):
                c4.write_verified(self.target, self.data, self.rate)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_parent_descriptor_remains_anchored(self):
        read = c4.sf.read
        moved = self.root / "moved"
        parent = self.root / "initial"
        parent.mkdir()
        target = parent / "SDI.wav"

        def verify(stream, **kwargs):
            parent.rename(moved)
            parent.mkdir()
            (parent / target.name).write_bytes(b"other directory")
            return read(stream, **kwargs)

        # The reviewed route likewise addresses its stage through a held descriptor.
        with patch.object(c4.sf, "read", side_effect=verify):
            digest = c4.write_verified(target, self.data, self.rate)
        self.assertEqual(target.read_bytes(), b"other directory")
        published = moved / target.name
        self.assertEqual(hashlib.sha256(published.read_bytes()).hexdigest(), digest)
        self.assertEqual(list(moved.iterdir()), [published])


def main():
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Publication)
    if not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful():
        return 1
    # Importing C4 above uses the checkout; drop its namespace before extracting
    # the candidate so the campaign loads the frozen Git archive plus one overlay.
    for key in list(sys.modules):
        if key == "experimentos" or key.startswith("experimentos."):
            del sys.modules[key]
    archive = runner.archive_checkout

    def extract_with_overlay(scratch):
        archive(scratch)
        shutil.copyfile(ROOT / SOURCE, scratch / SOURCE)

    sys.argv = [str(CAMPAIGN / "runner.py"), "--development"]
    with patch.object(runner, "archive_checkout", extract_with_overlay), patch.object(
        Path, "hardlink_to", side_effect=UnsupportedOperation("unavailable for validation")
    ):
        return runner.main()


if __name__ == "__main__":
    if hasattr(sys, "getandroidapilevel") or sys.platform != "linux":
        sys.exit("Este validador está reservado para Linux de desarrollo")
    sys.exit(main())
