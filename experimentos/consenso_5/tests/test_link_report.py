"""C5 failure publication: exercise the actual libc even on hosts with os.link."""
import errno
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from experimentos.consenso_5 import sintesis as s


class ReportTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.dest = self.root / "salida"
        self.target = self.root / "salida.failure.json"
        self.enterContext(patch.object(s.os, "link", None, create=True))

    def abort(self):
        with patch.object(s, "SyntheticCase", side_effect=ValueError("fixture")):
            report = s.synthesize(None, None, None, None, None, self.dest, output_subtype="PCM_16")
        self.assertEqual(report["status"], "BLOCKED")
        self.assertFalse(self.dest.exists())
        return report

    def test_linkat_and_collision(self):
        source = self.root / "origen ñ"
        other = self.root / "otro"
        source.write_bytes(b"original")
        other.write_bytes(b"different")
        identity = source.stat()
        self.assertEqual(s.link_report(source, self.target), "linkat")
        with self.assertRaises(FileExistsError) as collision:
            s.link_report(other, self.target)
        self.assertEqual(collision.exception.errno, errno.EEXIST)
        for path in (source, self.target):
            self.assertEqual(path.read_bytes(), b"original")
            self.assertEqual((path.stat().st_dev, path.stat().st_ino),
                             (identity.st_dev, identity.st_ino))
        self.assertEqual(other.read_bytes(), b"different")

    def test_complete_report_then_collision(self):
        first = self.abort()
        self.assertEqual(json.loads(self.target.read_bytes()), first)
        before = self.target.stat()
        self.assertIn("diagnostic_write_error", self.abort())
        self.assertEqual(self.target.stat().st_ino, before.st_ino)
        self.assertEqual(json.loads(self.target.read_bytes()), first)
        self.assertEqual(list(self.root.iterdir()), [self.target])

    def test_missing_symbol(self):
        with patch.object(s.ctypes, "CDLL", return_value=object()):
            self.assertIn("linkat unavailable", self.abort()["diagnostic_write_error"])
        self.assertEqual(list(self.root.iterdir()), [])

    def test_error_and_truncation(self):
        with self.assertRaises(FileNotFoundError):
            s.link_report(self.root / "missing", self.target)
        with self.assertRaises(ValueError):
            s.link_report(self.root, str(self.target) + "\0suffix")
        self.assertEqual(list(self.root.iterdir()), [])

    def test_incomplete_write(self):
        def fail(path, report):
            path.write_bytes(b"{")
            raise OSError(errno.ENOSPC, "full")

        with patch.object(s, "_write_report", fail):
            self.assertIn("diagnostic_write_error", self.abort())
        self.assertEqual(list(self.root.iterdir()), [])

    def test_native_denial_is_final(self):
        with patch.object(s.os, "link", side_effect=PermissionError(errno.EPERM, "denied")), \
                patch.object(s.ctypes, "CDLL") as loader:
            self.assertIn("denied", self.abort()["diagnostic_write_error"])
            loader.assert_not_called()
        self.assertEqual(list(self.root.iterdir()), [])
