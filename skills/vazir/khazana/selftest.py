"""KHAZANA ke offline imtehan; sirf arzi files aur koi asli archive nahin."""

import hashlib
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
             "member": self.b.name, "size": self.b.stat().st_size,
             "sha256": hashlib.sha256(self.b.read_bytes()).hexdigest()}])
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

import hashlib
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
             "member": self.b.name, "size": self.b.stat().st_size,
             "sha256": hashlib.sha256(self.b.read_bytes()).hexdigest()}])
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


    def test_checksum_case(self):
        """Khali aur bhari file ke hashes ZIP ke bytes se milne chahiye."""
        record = k.archive([self.a, self.b], self.out, self.index)
        self.assertEqual([f["sha256"] for f in record["files"]],
                         [hashlib.sha256(p.read_bytes()).hexdigest() for p in (self.a, self.b)])
        self.assertEqual(k.list_archives(self.index), [record])
        self.b.write_bytes(b"source changed")
        self.assertTrue(k.verify(self.out, self.index)["ok"])

    def test_verify_case(self):
        """Sahi CRC wala badla content bhi SHA-256 se pakra jaye."""
        k.archive([self.b], self.out, self.index)
        before = self.index.read_bytes()
        self.b.unlink()
        self.assertTrue(k.verify(self.out, self.index)["ok"])
        with zipfile.ZipFile(self.out, "w") as z:
            z.writestr(self.b.name, b"SALAM DUNIYA")
        self.assertTrue(k.check_integrity(self.out)["ok"])
        self.assertFalse(k.verify(self.out, self.index)["ok"])
        self.assertEqual(self.index.read_bytes(), before)
        self.out.unlink()
        self.assertFalse(k.verify(self.out, self.index)["ok"])

    def test_verify_member_set(self):
        """Ghayab, izafi aur dohray members ko bhi nakaam kahe."""
        k.archive([self.b], self.out, self.index)
        for names in ([], [self.b.name, "extra"], [self.b.name, self.b.name]):
            with zipfile.ZipFile(self.out, "w") as z:
                for name in names:
                    z.writestr(name, b"salam duniya")
            self.assertFalse(k.verify(self.out, self.index)["ok"])
        self.out.write_bytes(b"broken")
        self.assertFalse(k.verify(self.out, self.index)["ok"])
        with self.assertRaises(ValueError):
            k.verify(self.root / "unindexed.zip", self.index)

    def test_duplicate_case(self):
        """Badle naam ka wahi content do archives mein ek group banaye."""
        other = self.root / "other.txt"
        other.write_bytes(self.b.read_bytes())
        k.archive([self.a, self.b, other], self.out, self.index)
        self.assertEqual(k.duplicates(self.index), [])
        second = self.root / "two.zip"
        k.archive([other], second, self.index)
        before = self.index.read_bytes()
        groups = k.duplicates(self.index)
        self.assertEqual(len(groups), 1)
        self.assertEqual(groups[0]["sha256"], hashlib.sha256(b"salam duniya").hexdigest())
        self.assertEqual(len(groups[0]["files"]), 3)
        self.assertEqual({f["archive"] for f in groups[0]["files"]}, {str(self.out), str(second)})
        self.assertEqual(self.index.read_bytes(), before)
        other.write_bytes(b"different")
        third = self.root / "three.zip"
        k.archive([other], third, self.index)
        self.assertEqual(len(k.duplicates(self.index)[0]["files"]), 3)

    def test_legacy_case(self):
        """Purana be-hash index list, find, restore aur integrity mein chale."""
        record = k.archive([self.b], self.out, self.index)
        del record["files"][0]["sha256"]
        self.index.write_text(json.dumps({"version": 1, "archives": [record]}))
        before = self.index.read_bytes()
        self.assertEqual(k.list_archives(self.index), [record])
        self.assertEqual(k.find_file(self.b, self.index)[0]["member"], self.b.name)
        self.assertTrue(k.check_integrity(self.out)["ok"])
        self.assertEqual(k.missing_archives(self.index), [])
        target = self.root / "restored.txt"
        k.restore(self.out, self.b.name, target)
        self.assertEqual(target.read_bytes(), self.b.read_bytes())
        result = k.verify(self.out, self.index)
        self.assertFalse(result["ok"])
        self.assertIn("legacy", result["issues"][0]["reason"])
        self.assertEqual(k.duplicates(self.index), [])
        self.assertEqual(self.index.read_bytes(), before)
        k.archive([self.b], self.root / "new.zip", self.index)
        self.assertEqual(k.list_archives(self.index)[0], record)

    def test_invalid_checksum(self):
        """Ghalat hash ki soorat index ko chhere baghair mana kare."""
        record = k.archive([self.b], self.out, self.index)
        for digest in (None, 12, "x" * 64, "a" * 63, "A" * 64):
            record["files"][0]["sha256"] = digest
            self.index.write_text(json.dumps({"version": 1, "archives": [record]}))
            with self.assertRaises(ValueError):
                k.list_archives(self.index)

    def test_v3_cli(self):
        """Naye CLI commands ka JSON aur nakaami exit status jaanche."""
        def run(*args):
            return subprocess.run([sys.executable, str(MODULE), "--index", str(self.index), *args],
                                  cwd=self.root, capture_output=True, text=True)
        k.archive([self.b], self.out, self.index)
        k.archive([self.b], self.root / "two.zip", self.index)
        result = run("verify", str(self.out))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(json.loads(result.stdout)["ok"])
        result = run("duplicates")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(json.loads(result.stdout)), 1)
        self.out.write_bytes(b"broken")
        result = run("verify", str(self.out))
        self.assertEqual(result.returncode, 1)
        self.assertFalse(json.loads(result.stdout)["ok"])


    def test_backup_case(self):
        """Nayi copy ke bytes aur record milaye; overwrite aur rollback jaanche."""
        original = k.archive([self.a, self.b], self.out, self.index)
        target = self.root / "backup.zip"
        copied = k.backup(self.out, target, self.index)
        self.assertEqual(target.read_bytes(), self.out.read_bytes())
        self.assertEqual(copied["files"], original["files"])
        self.assertTrue(k.verify(target, self.index)["ok"])
        with self.assertRaises(FileExistsError):
            k.backup(self.out, target, self.index)
        before = self.index.read_bytes()
        failed = self.root / "failed.zip"
        with patch.object(k, "_write_index", side_effect=OSError("disk")):
            with self.assertRaises(OSError):
                k.backup(self.out, failed, self.index)
        self.assertFalse(failed.exists())
        self.assertEqual(self.index.read_bytes(), before)

    def test_rebuild_case(self):
        """Purane aur badle hashes dobara banaye; nakaami par index na badle."""
        k.archive([self.a, self.b], self.out, self.index)
        data = json.loads(self.index.read_text())
        for item in data["archives"][0]["files"]:
            item.pop("sha256")
        self.index.write_text(json.dumps(data))
        self.b.unlink()
        k.rebuild(self.index)
        self.assertTrue(k.verify(self.out, self.index)["ok"])
        with zipfile.ZipFile(self.out, "w") as z:
            z.writestr(self.a.name, b"")
            z.writestr(self.b.name, b"nayi yaad")
        self.assertFalse(k.verify(self.out, self.index)["ok"])
        rebuilt = k.rebuild(self.index)
        self.assertEqual(rebuilt[0]["files"][1]["size"], len(b"nayi yaad"))
        self.assertTrue(k.verify(self.out, self.index)["ok"])
        before = self.index.read_bytes()
        self.out.write_bytes(b"broken")
        with self.assertRaises(zipfile.BadZipFile):
            k.rebuild(self.index)
        self.assertEqual(self.index.read_bytes(), before)

    def test_stats_case(self):
        """Khali, bhare aur missing storage ki ginti bina likhe jaanche."""
        self.assertEqual(k.stats(self.index), {"archives": 0, "files": 0,
                         "total_size": 0, "archive_bytes": 0, "missing_archives": 0})
        self.assertFalse(self.index.exists())
        k.archive([self.a, self.b], self.out, self.index)
        size = self.b.stat().st_size
        self.assertEqual(k.stats(self.index)["files"], 2)
        self.assertEqual(k.stats(self.index)["total_size"], size)
        self.assertEqual(k.stats(self.index)["archive_bytes"], self.out.stat().st_size)
        before = self.index.read_bytes()
        self.out.unlink()
        self.assertEqual(k.stats(self.index)["missing_archives"], 1)
        self.assertEqual(k.stats(self.index)["files"], 2)
        self.assertEqual(self.index.read_bytes(), before)

    def test_v4_cli_and_old_case(self):
        """Naye CLI aur purane archive find restore verify rawayye saath jaanche."""
        k.archive([self.b], self.out, self.index)
        target = self.root / "cli.zip"
        for args in (("backup", str(self.out), str(target)),
                     ("rebuild",), ("index-rebuild",), ("stats",),
                     ("list",), ("find", str(self.b)), ("verify", str(self.out))):
            result = subprocess.run([sys.executable, str(MODULE), "--index",
                                     str(self.index), *args], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            json.loads(result.stdout)
        self.assertEqual(len(k.find_file(self.b, self.index)), 2)
        restored = self.root / "old.txt"
        k.restore(target, self.b.name, restored)
        self.assertEqual(restored.read_bytes(), self.b.read_bytes())



    def test_v5_source_coverage(self):
        """Source redundancy differs from hash duplicates and never rewrites index."""
        k.archive([self.a, self.b], self.out, self.index)
        other = self.root / "copy.zip"
        k.backup(self.out, other, self.index)
        before = self.index.read_bytes()
        self.b.unlink()
        report = k.source_coverage(self.index)
        self.assertEqual(report["under_replicated"], 0)
        self.assertTrue(all(row["copies"] == 2 for row in report["files"]))
        other.unlink()
        report = k.source_coverage(self.index)
        self.assertEqual(report["under_replicated"], 2)
        self.assertTrue(all(row["shortfall"] == 1 for row in report["files"]))
        self.assertTrue(all(row["missing_paths"] == [str(other)] for row in report["files"]))
        self.assertFalse(report["content_verified"])
        self.assertEqual(before, self.index.read_bytes())
        self.out.write_bytes(b"not a zip")
        self.assertTrue(all(row["copies"] == 1 for row in k.source_coverage(self.index)["files"]))
        self.assertEqual(k.source_coverage(self.index, 1)["under_replicated"], 0)

    def test_v5_coverage_validation_and_cli(self):
        empty = self.root / "missing-index.json"
        self.assertEqual(k.source_coverage(empty)["files"], [])
        self.assertFalse(empty.exists())
        for value in (True, False, 0, -1, 1.5, "2", None):
            with self.assertRaises(ValueError):
                k.source_coverage(empty, value)
        result = subprocess.run([sys.executable, str(Path(k.__file__)), "--index", str(empty),
                                 "coverage", "--min-copies", "3"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["min_copies"], 3)
        empty.write_text("broken", encoding="utf-8")
        with self.assertRaises(ValueError):
            k.source_coverage(empty)


    def test_v6_removal_impact(self):
        """Loss simulation distinguishes last-copy loss and an already missing path."""
        k.archive([self.a, self.b], self.out, self.index)
        other = self.root / "other.zip"
        k.archive([self.b], other, self.index)
        before = {p: p.read_bytes() for p in (self.index, self.out, other)}
        report = k.removal_impact(self.out, self.index)
        rows = {row["source"]: row for row in report["files"]}
        self.assertTrue(report["simulation_only"])
        self.assertFalse(report["content_verified"])
        self.assertEqual(report["newly_uncovered"], 1)
        self.assertEqual(rows[str(self.a)]["copies_after"], 0)
        self.assertEqual(rows[str(self.b)]["remaining_paths"], [str(other)])
        self.assertEqual(rows[str(self.b)]["shortfall_before"], 0)
        self.assertEqual(rows[str(self.b)]["shortfall_after"], 1)
        for p, data in before.items():
            self.assertEqual(p.read_bytes(), data)
        self.out.unlink()
        missing = k.removal_impact(self.out, self.index, min_copies=3)
        self.assertEqual(missing["newly_uncovered"], 0)
        self.assertTrue(all(row["copies_before"] == row["copies_after"]
                            for row in missing["files"]))
        for invalid in (0, -1, True, 1.5):
            with self.assertRaises(ValueError):
                k.removal_impact(other, self.index, invalid)
        with self.assertRaises(ValueError):
            k.removal_impact(self.root / "unknown.zip", self.index)
        absent = self.root / "absent-index.json"
        with self.assertRaises(ValueError):
            k.removal_impact(other, absent)
        self.assertFalse(absent.exists())

    def test_v6_impact_cli(self):
        k.archive([self.b], self.out, self.index)
        before = self.index.read_bytes()
        result = subprocess.run([sys.executable, str(MODULE), "--index", str(self.index),
                                 "impact", str(self.out), "--min-copies", "3"],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["files"][0]["shortfall_after"], 3)
        self.assertEqual(self.index.read_bytes(), before)
        self.assertTrue(self.out.is_file())


def selftest():
    """Tamam arzi imtehan chala kar PASS ka sach ya jhoot de."""
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(KhazanaTests)
    return unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful()


if __name__ == "__main__":
    sys.exit(0 if selftest() else 1)
