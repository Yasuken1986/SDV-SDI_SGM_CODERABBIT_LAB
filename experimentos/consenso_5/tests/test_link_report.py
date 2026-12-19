"""C5 failure publication: exercise renameat2 on real filesystem entries."""
import errno
import hashlib
import os
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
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

    def abort(self):
        with patch.object(s, "SyntheticCase", side_effect=ValueError("fixture")):
            report = s.synthesize(None, None, None, None, None, self.dest, output_subtype="PCM_16")
        self.assertEqual(report["status"], "BLOCKED")
        self.assertFalse(self.dest.exists())
        return report

    def identity(self, path):
        st = path.lstat()
        data = os.fsencode(os.readlink(path)) if path.is_symlink() else path.read_bytes()
        return st.st_dev, st.st_ino, st.st_size, hashlib.sha256(data).hexdigest()

    def test_rename_publishes_complete_report_and_consumes_source(self):
        with TemporaryDirectory(dir=self.root) as stage:
            source = Path(stage) / "origen ñ.json"
            s._write_report(source, {"fixture": True})
            before = self.identity(source)
            expected = source.read_bytes()
            self.assertEqual(s.link_report(source, self.target), "renameat2")
            self.assertFalse(source.exists())
            self.assertEqual(self.identity(self.target), before)
            self.assertEqual(self.target.read_bytes(), expected)
        self.assertEqual(list(self.root.iterdir()), [self.target])

    def test_existing_targets_are_unchanged(self):
        referent = self.root / "referente"
        referent.write_bytes(b"intacto")
        referent_before = self.identity(referent)
        for name in ("empty", "occupied", "symlink"):
            with self.subTest(name=name), TemporaryDirectory(dir=self.root) as stage:
                source = Path(stage) / "report.json"
                s._write_report(source, {"fixture": True})
                target = self.root / name
                if name == "symlink":
                    target.symlink_to(referent.name)
                else:
                    target.write_bytes(b"" if name == "empty" else b"original")
                before = self.identity(source), self.identity(target)
                with self.assertRaises(FileExistsError) as collision:
                    s.link_report(source, target)
                self.assertEqual(collision.exception.errno, errno.EEXIST)
                self.assertEqual((self.identity(source), self.identity(target)), before)
                self.assertEqual(target.is_symlink(), name == "symlink")
                self.assertEqual(self.identity(referent), referent_before)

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
            self.assertIn("renameat2 unavailable", self.abort()["diagnostic_write_error"])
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
        class Denied:
            def __call__(self, *_args):
                s.ctypes.set_errno(errno.EACCES)
                return -1

        with patch.object(s.ctypes, "CDLL", return_value=SimpleNamespace(renameat2=Denied())) as loader:
            with patch.object(s.os, "link", create=True) as link, patch.object(s.os, "rename") as rename:
                report = self.abort()
                self.assertIn(f"[Errno {errno.EACCES}]", report["diagnostic_write_error"])
                loader.assert_called_once_with(None, use_errno=True)
                link.assert_not_called()
                rename.assert_not_called()
        self.assertEqual(list(self.root.iterdir()), [])
