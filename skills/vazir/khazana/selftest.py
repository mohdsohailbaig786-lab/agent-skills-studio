"""KHAZANA ke offline imtehan; sirf arzi files aur koi asli archive nahin."""

import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

MODULE = Path(__file__).with_name("vazir_khazana.py").resolve()
_spec = importlib.util.spec_from_file_location("khazana_under_test", MODULE)
k = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(k)


class KhazanaTests(unittest.TestCase):
    """ZIP, index, talash aur nakaami ki hifazat jaanche."""

    def setUp(self):
        """Har imtehan ke liye naya arzi folder tayyar kare."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.a = self.root / "khali.txt"
        self.b = self.root / "yaad.txt"
        self.a.write_bytes(b"")
        self.b.write_bytes("salam duniya".encode())
        self.index = self.root / "index.json"
        self.out = self.root / "one.zip"

    def test_roundtrip_and_membership(self):
        record = k.archive([self.a, self.b], self.out, self.index)
        with zipfile.ZipFile(self.out) as z:
            self.assertEqual(z.namelist(), [self.a.name, self.b.name])
            self.assertIsNone(z.testzip())
            self.assertEqual(z.read(self.b.name), self.b.read_bytes())
            self.assertEqual(z.read(self.a.name), b"")
        self.assertEqual(k.list_archives(self.index), [record])
        self.assertEqual(k.find_file(self.b, self.index), [
            {"archive": str(self.out), "source": str(self.b),
             "member": self.b.name, "size": self.b.stat().st_size}])
        self.assertEqual(k.find_file(self.root / "absent", self.index), [])

    def test_multiple_archives_and_deleted_source(self):
        k.archive([self.b], self.out, self.index)
        second = self.root / "two.zip"
        k.archive([self.b], second, self.index)
        self.b.unlink()
        self.assertEqual([r["archive"] for r in k.find_file(self.b, self.index)],
                         [str(self.out), str(second)])
        self.assertEqual(len(k.list_archives(self.index)), 2)

    def test_missing_index_is_read_only(self):
        self.assertEqual(k.list_archives(self.index), [])
        self.assertEqual(k.find_file(self.b, self.index), [])
        self.assertFalse(self.index.exists())

    def test_corrupt_index_preserved(self):
        for text in ("{broken", "[]", '{"version":2,"archives":[]}',
                     '{"version":1,"archives":[{}]}'):
            self.index.write_text(text)
            with self.assertRaises(ValueError):
                k.archive([self.b], self.out, self.index)
            self.assertEqual(self.index.read_text(), text)
            self.assertFalse(self.out.exists())

    def test_existing_archive_never_overwritten(self):
        self.out.write_bytes(b"keep")
        with self.assertRaises(FileExistsError):
            k.archive([self.b], self.out, self.index)
        self.assertEqual(self.out.read_bytes(), b"keep")
        self.assertFalse(self.index.exists())

    def test_reused_indexed_destination_rejected(self):
        k.archive([self.a], self.out, self.index)
        before = self.index.read_bytes()
        self.out.unlink()
        with self.assertRaises(FileExistsError):
            k.archive([self.b], self.out, self.index)
        self.assertEqual(self.index.read_bytes(), before)
        self.assertFalse(self.out.exists())

    def test_invalid_sources_and_collisions(self):
        directory = self.root / "folder"
        directory.mkdir()
        same = directory / self.b.name.upper()
        same.write_text("different")
        for files in ([], str(self.b), [self.b] * 1001, [self.a, self.a],
                      [self.b, same], [directory], [self.root / "missing"], [""]):
            with self.assertRaises((ValueError, OSError)):
                k.archive(files, self.out, self.index)
            self.assertFalse(self.out.exists())
            self.assertFalse(self.index.exists())

    def test_separate_paths_and_zip_extension(self):
        for output, index, files in ((self.out, self.out, [self.b]),
                                     (self.out, self.b, [self.b]),
                                     (self.b, self.index, [self.b]),
                                     (self.root / "bad.txt", self.index, [self.b])):
            with self.assertRaises(ValueError):
                k.archive(files, output, index)
        self.assertEqual(self.b.read_bytes(), b"salam duniya")

    def test_missing_parent(self):
        with self.assertRaises(FileNotFoundError):
            k.archive([self.a], self.out, self.root / "none" / "index.json")
        self.assertFalse(self.out.exists())

    def test_symlinks_rejected(self):
        link = self.root / "link.txt"
        link.symlink_to(self.b)
        with self.assertRaises(ValueError):
            k.archive([link], self.out, self.index)
        link.unlink()
        link.symlink_to(self.root / "missing")
        with self.assertRaises(ValueError):
            k.archive([self.a], self.out, link)
        self.assertFalse(self.out.exists())

    def test_failed_index_write_rolls_back_new_zip(self):
        k.archive([self.a], self.out, self.index)
        before = self.index.read_bytes()
        second = self.root / "two.zip"
        with patch.object(k.os, "replace", side_effect=OSError("disk failure")):
            with self.assertRaises(OSError):
                k.archive([self.b], second, self.index)
        self.assertFalse(second.exists())
        self.assertEqual(self.index.read_bytes(), before)
        self.assertEqual(list(self.root.glob(".khazana-*")), [])
        self.assertTrue(self.out.exists())

    def test_haath_failure_leaves_no_index(self):
        with patch.object(k, "_zip_files", side_effect=OSError("write failed")):
            with self.assertRaises(OSError):
                k.archive([self.b], self.out, self.index)
        self.assertFalse(self.index.exists())

    def test_import_does_not_create_data(self):
        result = subprocess.run([sys.executable, "-c",
            "import runpy; runpy.run_path(" + repr(str(MODULE)) + ")"],
            cwd=self.root, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.root / "khazana_index.json").exists())
        self.assertFalse(self.out.exists())

    def test_cli_and_fresh_process_persistence(self):
        def run(*args):
            return subprocess.run([sys.executable, str(MODULE), "--index", str(self.index), *args],
                                  cwd=self.root, capture_output=True, text=True)
        created = run("archive", str(self.out), str(self.b))
        self.assertEqual(created.returncode, 0, created.stderr)
        listing = run("list")
        found = run("find", str(self.b))
        self.assertEqual(listing.returncode, 0, listing.stderr)
        self.assertEqual(found.returncode, 0, found.stderr)
        self.assertEqual(json.loads(listing.stdout)[0], json.loads(created.stdout))
        self.assertEqual(json.loads(found.stdout)[0]["archive"], str(self.out))
        failed = run("archive", str(self.out), str(self.b))
        self.assertNotEqual(failed.returncode, 0)
        self.assertIn("KHAZANA:", failed.stderr)


    def test_restore_case(self):
        """Archive se bytes nikale aur purani file mehfooz rakhe."""
        k.archive([self.a, self.b], self.out, self.index)
        target = self.root / "restored.txt"
        self.b.unlink()
        k.restore(self.out, self.b.name, target)
        self.assertEqual(target.read_bytes(), b"salam duniya")
        with self.assertRaises(FileExistsError):
            k.restore(self.out, self.a.name, target)
        with self.assertRaises(ValueError):
            k.restore(self.out, "../bad", self.root / "bad")
        with self.assertRaises(ValueError):
            k.restore(self.out, "absent", self.root / "absent")
        k.restore(self.out, self.a.name, self.root / "empty")
        self.assertEqual((self.root / "empty").read_bytes(), b"")

    def test_integrity_case(self):
        """Sahi ZIP, tootay bytes aur ghair maujood ZIP jaanche."""
        k.archive([self.b], self.out, self.index)
        self.assertTrue(k.check_integrity(self.out)["ok"])
        self.out.write_bytes(b"not a zip")
        self.assertFalse(k.check_integrity(self.out)["ok"])
        self.out.unlink()
        self.assertFalse(k.check_integrity(self.out)["ok"])

    def test_missing_case(self):
        """Missing record mile magar index aur purana lookup na badlein."""
        self.assertEqual(k.missing_archives(self.index), [])
        record = k.archive([self.b], self.out, self.index)
        before = self.index.read_bytes()
        self.assertEqual(k.missing_archives(self.index), [])
        self.out.unlink()
        self.assertEqual(k.missing_archives(self.index), [record])
        self.assertEqual(k.list_archives(self.index), [record])
        self.assertEqual(self.index.read_bytes(), before)


def selftest():
    """Tamam arzi imtehan chala kar PASS ka sach ya jhoot de."""
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(KhazanaTests)
    return unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful()


if __name__ == "__main__":
    sys.exit(0 if selftest() else 1)
