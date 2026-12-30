"""Haath v1: explicit offline file rename, move and copy (stdlib only).

Examples: copy("draft.txt", "backup.txt"); rename("draft.txt", "final.txt");
move("final.txt", "archive/final.txt"). Run python3 vazir_haath.py --test.
Inputs are nonempty string/Path paths; rename takes a single new basename.
Outputs are dictionaries with operation, source and destination. Only regular
files and existing real parent directories are accepted; no overwrite, symlink
or directory operations. Invalid inputs raise ValueError; missing files,
collisions and I/O failures raise OSError subclasses. Copy preserves contents,
not file metadata. Move copies then removes the source; a failed source removal
may leave both files, never silently deletes the destination. Rename uses a
same-directory hard link then unlinks source (same caveat on unlink failure).
No network, subprocess, background worker or import-time filesystem effects.
These helpers are for trusted, non-concurrently-mutated local paths, not a
sandbox or a transaction across external filesystem changes.
"""

import argparse
import os
from pathlib import Path
import shutil
import tempfile
import unittest


def _path(value):
    if not isinstance(value, (str, Path)) or not str(value).strip():
        raise ValueError("path must be nonempty text or Path")
    if "\x00" in str(value):
        raise ValueError("path cannot contain NUL")
    path = Path(value).absolute()
    for part in (path,) + tuple(path.parents):
        if part.is_symlink():
            raise ValueError("symlink paths are not supported")
    return path


def _pair(source, destination):
    src, dst = _path(source), _path(destination)
    if not src.exists():
        raise FileNotFoundError(str(src))
    if not src.is_file():
        raise ValueError("source must be a regular file")
    if dst.exists():
        raise FileExistsError(str(dst))
    if not dst.parent.is_dir():
        raise FileNotFoundError("destination parent must exist")
    return src, dst


def _copy_bytes(src, dst):
    created = False
    try:
        with src.open("rb") as inp:
            with dst.open("xb") as out:
                created = True
                shutil.copyfileobj(inp, out)
    except BaseException:
        if created:
            dst.unlink(missing_ok=True)
        raise


def copy(source, destination):
    """Copy one regular file's contents to a new exact destination path."""
    src, dst = _pair(source, destination)
    _copy_bytes(src, dst)
    return {"operation": "copy", "source": str(src), "destination": str(dst)}


def move(source, destination):
    """Copy to a new exact path, then remove source; never overwrite."""
    src, dst = _pair(source, destination)
    _copy_bytes(src, dst)
    src.unlink()
    return {"operation": "move", "source": str(src), "destination": str(dst)}


def rename(source, new_name):
    """Rename within the same directory; new_name must be one basename."""
    if (not isinstance(new_name, str) or not new_name.strip()
            or new_name in (".", "..") or any(c in new_name for c in ("/", "\\", "\x00"))):
        raise ValueError("new_name must be one nonempty basename")
    src = _path(source)
    src, dst = _pair(src, src.parent / new_name)
    os.link(src, dst, follow_symlinks=False)
    src.unlink()
    return {"operation": "rename", "source": str(src), "destination": str(dst)}


def selftest():
    """Run deterministic offline checks in disposable temporary directories."""
    class HaathTests(unittest.TestCase):
        def test_file_operations(self):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                src = root / " draft.txt "
                src.write_bytes(b"hello\x00world")
                dst = root / "copy.txt"
                result = copy(src, dst)
                self.assertEqual(result["operation"], "copy")
                self.assertEqual(dst.read_bytes(), src.read_bytes())
                rename(dst, "renamed.txt")
                self.assertFalse(dst.exists())
                (root / "archive").mkdir()
                result = move(root / "renamed.txt", root / "archive" / "final.txt")
                self.assertEqual(Path(result["destination"]).read_bytes(), src.read_bytes())
                self.assertFalse((root / "renamed.txt").exists())
                self.assertTrue(src.exists())

        def test_failures_preserve_files(self):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                src, dst = root / "a", root / "b"
                src.write_text("source")
                dst.write_text("keep")
                for function in (copy, move):
                    with self.assertRaises(FileExistsError):
                        function(src, dst)
                    with self.assertRaises(FileNotFoundError):
                        function(root / "missing", root / "new")
                    with self.assertRaises(FileNotFoundError):
                        function(src, root / "missing" / "new")
                    with self.assertRaises(ValueError):
                        function(root, root / "new")
                for bad in (None, "", "..", "a/b", "a\\b", 4):
                    with self.assertRaises(ValueError):
                        rename(src, bad)
                with self.assertRaises(FileExistsError):
                    rename(src, "b")
                with self.assertRaises(ValueError):
                    copy(None, root / "new")
                link = root / "link"
                link.symlink_to(src)
                with self.assertRaises(ValueError):
                    copy(link, root / "new")
                self.assertEqual(src.read_text(), "source")
                self.assertEqual(dst.read_text(), "keep")
                self.assertFalse((root / "new").exists())

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(HaathTests)
    if not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful():
        raise SystemExit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", action="store_true", required=True)
    parser.parse_args()
    selftest()
