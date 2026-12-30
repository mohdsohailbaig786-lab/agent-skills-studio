"""Haath v3: explicit offline file rename, move and copy (stdlib only).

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
import stat
import zipfile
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


def zip_files(sources, destination):
    """Create a new ZIP from 1..1000 regular files, stored by basename.

    Example: zip_files(["a.txt", "b.txt"], "bundle.zip"). Colliding basenames
    (case-insensitive), symlinks and existing output are rejected before writing.
    Entries use fixed timestamps and preserve contents, not file metadata.
    Returns output path and file count. Failures remove this call's partial ZIP.
    """
    if not isinstance(sources, (list, tuple)) or not 1 <= len(sources) <= 1000:
        raise ValueError("sources must contain 1..1000 file paths")
    dst = _path(destination)
    if dst.exists():
        raise FileExistsError(str(dst))
    if not dst.parent.is_dir():
        raise FileNotFoundError("destination parent must exist")
    paths, names = [], set()
    for source in sources:
        src = _path(source)
        if not src.is_file():
            raise ValueError("ZIP sources must be regular files")
        key = src.name.casefold()
        if key in names or any(c in src.name for c in ("\\", ":")):
            raise ValueError("ZIP basenames must be unique and portable")
        paths.append(src)
        names.add(key)
    created = False
    try:
        with dst.open("xb") as out:
            created = True
            with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                for src in paths:
                    entry = zipfile.ZipInfo(src.name, date_time=(1980, 1, 1, 0, 0, 0))
                    entry.compress_type = zipfile.ZIP_DEFLATED
                    entry.external_attr = (stat.S_IFREG | 0o600) << 16
                    with src.open("rb") as inp, archive.open(entry, "w") as target:
                        shutil.copyfileobj(inp, target)
    except BaseException:
        if created:
            dst.unlink(missing_ok=True)
        raise
    return {"destination": str(dst), "files": len(paths)}


def unzip(source, destination, max_files=1000, max_bytes=100 * 1024 * 1024):
    """Extract a ZIP into a NEW directory, with bounded validated members.

    Example: unzip("bundle.zip", "unpacked"). Reject traversal, absolute/drive
    paths, backslashes, symlinks/special files, encryption, portable-name clashes
    and file/directory conflicts before extraction. Limits count every entry
    and total uncompressed bytes. Malformed ZIPs raise zipfile.BadZipFile;
    invalid names/limits raise ValueError; I/O errors propagate. A failure after
    creating the output removes only that newly-created directory. Trusted local
    paths only; no defense against concurrent external filesystem mutation.
    """
    if type(max_files) is not int or max_files < 1 or type(max_bytes) is not int or max_bytes < 0:
        raise ValueError("limits must be positive file count and nonnegative byte count")
    src, dst = _pair(source, destination)
    with zipfile.ZipFile(src, "r") as archive:
        infos = archive.infolist()
        if len(infos) > max_files or sum(i.file_size for i in infos) > max_bytes:
            raise ValueError("ZIP exceeds extraction limits")
        entries, kinds = [], {}
        for info in infos:
            name = info.orig_filename
            parts = name.rstrip("/").split("/")
            mode = info.external_attr >> 16
            kind = stat.S_IFMT(mode)
            if (not name or "\x00" in name or "\\" in name or ":" in name
                    or name.startswith("/") or any(p in ("", ".", "..") for p in parts)
                    or kind not in (0, stat.S_IFREG, stat.S_IFDIR) or info.flag_bits & 1):
                raise ValueError("unsafe ZIP member")
            directory = info.is_dir()
            if kind == stat.S_IFDIR and not directory:
                raise ValueError("inconsistent ZIP directory")
            key = "/".join(parts).casefold()
            if key in kinds:
                raise ValueError("duplicate ZIP member")
            kinds[key] = directory
            entries.append((info, parts, directory))
        for key in kinds:
            parent = key.rpartition("/")[0]
            while parent:
                if parent in kinds and not kinds[parent]:
                    raise ValueError("ZIP file/directory conflict")
                parent = parent.rpartition("/")[0]
        dst.mkdir()
        try:
            total = 0
            for info, parts, directory in entries:
                target = dst.joinpath(*parts)
                if directory:
                    target.mkdir(parents=True, exist_ok=True)
                else:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with archive.open(info, "r") as inp, target.open("xb") as out:
                        while True:
                            chunk = inp.read(65536)
                            if not chunk:
                                break
                            total += len(chunk)
                            if total > max_bytes:
                                raise ValueError("ZIP exceeds extraction limits")
                            out.write(chunk)
        except BaseException:
            shutil.rmtree(dst)
            raise
    return {"destination": str(dst), "files": sum(not d for _, _, d in entries)}


def batch(sources, rule, dry_run=True):
    """Apply one declarative rename/copy/move rule to up to 1000 files.

    Example: batch(files, {"operation": "rename", "prefix": "done_"}) previews;
    pass dry_run=False to execute. A rule has operation and optional prefix /
    suffix around each file's stem (extension retained). Copy/move additionally
    require destination, an existing directory. Rename stays in each source's
    directory. No globs, code evaluation, recursion or implicit file discovery.

    Preflight every source and destination before any write: invalid rules,
    missing sources, duplicate sources, collisions and symlinks raise ValueError
    or OSError without changes. An empty source list returns an empty report.
    Execution is NOT transactional: stop on first I/O/validation failure and
    return completed/failed/not_run item statuses and an error. Earlier work is
    retained; inspect a failed move/rename for both paths after unlink failure.
    Reports preserve input order. dry_run defaults True and must be a bool.
    Trusted, non-concurrently-mutated local paths only, like the single helpers.
    """
    if not isinstance(sources, (list, tuple)) or len(sources) > 1000:
        raise ValueError("sources must be a list/tuple of at most 1000 paths")
    if type(dry_run) is not bool:
        raise ValueError("dry_run must be a bool")
    allowed = {"operation", "prefix", "suffix", "destination"}
    if not isinstance(rule, dict) or set(rule) - allowed:
        raise ValueError("rule must contain only operation, prefix, suffix, destination")
    operation = rule.get("operation")
    if operation not in ("rename", "copy", "move"):
        raise ValueError("operation must be rename, copy or move")
    prefix, suffix = rule.get("prefix", ""), rule.get("suffix", "")
    for value in (prefix, suffix):
        if not isinstance(value, str) or any(c in value for c in ("/", "\\", ":", "\x00")):
            raise ValueError("prefix/suffix must be portable basename text")
    if operation == "rename":
        if "destination" in rule:
            raise ValueError("rename does not accept a destination directory")
        directory = None
    else:
        directory = _path(rule.get("destination"))
        if not directory.is_dir():
            raise FileNotFoundError("batch destination directory must exist")
    items, seen_sources, seen_destinations = [], set(), set()
    for source in sources:
        src = _path(source)
        name = prefix + src.stem + suffix + src.suffix
        dst = (directory if directory is not None else src.parent) / name
        src, dst = _pair(src, dst)
        source_key = str(src.resolve()).casefold()
        destination_key = str(dst.parent.resolve() / dst.name).casefold()
        if source_key in seen_sources or destination_key in seen_destinations:
            raise ValueError("duplicate source or colliding batch destinations")
        seen_sources.add(source_key)
        seen_destinations.add(destination_key)
        items.append({"source": str(src), "destination": str(dst), "status": "planned"})
    report = {"operation": operation, "dry_run": dry_run, "completed": 0, "items": items}
    if dry_run:
        return report
    for index, item in enumerate(items):
        try:
            if operation == "rename":
                rename(item["source"], Path(item["destination"]).name)
            elif operation == "copy":
                copy(item["source"], item["destination"])
            else:
                move(item["source"], item["destination"])
        except (OSError, ValueError) as exc:
            item["status"] = "failed"
            item["error"] = {"type": type(exc).__name__, "message": str(exc)}
            for remaining in items[index + 1:]:
                remaining["status"] = "not_run"
            break
        item["status"] = "completed"
        report["completed"] += 1
    return report


def selftest():
    """Run deterministic offline checks in disposable temporary directories."""
    class HaathTests(unittest.TestCase):
        def test_zip_roundtrip_and_limits(self):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                a, b = root / "a.txt", root / "b.bin"
                a.write_text("hello اردو", encoding="utf-8")
                b.write_bytes(bytes(range(256)))
                archive = root / "bundle.zip"
                self.assertEqual(zip_files([a, b], archive)["files"], 2)
                out = root / "unpacked"
                self.assertEqual(unzip(archive, out)["files"], 2)
                self.assertEqual((out / a.name).read_bytes(), a.read_bytes())
                self.assertEqual((out / b.name).read_bytes(), b.read_bytes())
                for limits in ({"max_files": 1}, {"max_bytes": 2}, {"max_files": True}):
                    with self.assertRaises(ValueError):
                        unzip(archive, root / "limited", **limits)
                    self.assertFalse((root / "limited").exists())
                with self.assertRaises(FileExistsError):
                    zip_files([a], archive)
                with self.assertRaises(FileExistsError):
                    unzip(archive, out)
                for bad in ([], None, "a", [root / "missing"], [a, a]):
                    with self.assertRaises(ValueError):
                        zip_files(bad, root / "new.zip")
                self.assertFalse((root / "new.zip").exists())
                broken = root / "broken.zip"
                broken.write_bytes(b"not a zip")
                with self.assertRaises(zipfile.BadZipFile):
                    unzip(broken, root / "broken-out")
                self.assertFalse((root / "broken-out").exists())

        def test_zip_rejects_unsafe_names_and_symlinks(self):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                for i, name in enumerate(("../escape", "/absolute", "C:/drive", "a\\b", "a/../b", "a//b")):
                    archive = root / (str(i) + ".zip")
                    with zipfile.ZipFile(archive, "w") as z:
                        z.writestr(name, "bad")
                    with self.assertRaises(ValueError):
                        unzip(archive, root / "out")
                    self.assertFalse((root / "out").exists())
                archive = root / "link.zip"
                entry = zipfile.ZipInfo("link")
                entry.external_attr = (stat.S_IFLNK | 0o777) << 16
                with zipfile.ZipFile(archive, "w") as z:
                    z.writestr(entry, "outside")
                with self.assertRaises(ValueError):
                    unzip(archive, root / "out")
                conflict = root / "conflict.zip"
                with zipfile.ZipFile(conflict, "w") as z:
                    z.writestr("a", "file")
                    z.writestr("a/b", "nested")
                with self.assertRaises(ValueError):
                    unzip(conflict, root / "out")
                self.assertFalse((root / "out").exists())

        def test_batch_hundred_files_and_preview(self):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                files = [root / (str(i) + ".txt") for i in range(100)]
                for i, path in enumerate(files):
                    path.write_text(str(i))
                rule = {"operation": "rename", "prefix": "done_", "suffix": "_v3"}
                preview = batch(files, rule)
                self.assertEqual(len(preview["items"]), 100)
                self.assertTrue(all(p.exists() for p in files))
                self.assertEqual(preview["completed"], 0)
                report = batch(files, rule, dry_run=False)
                self.assertEqual(report["completed"], 100)
                self.assertFalse(any(p.exists() for p in files))
                renamed = [Path(row["destination"]) for row in report["items"]]
                self.assertEqual(renamed[9].name, "done_9_v3.txt")
                self.assertEqual(renamed[9].read_text(), "9")
                backup = root / "backup"
                backup.mkdir()
                copied = batch(renamed, {"operation": "copy", "destination": backup}, False)
                self.assertEqual(copied["completed"], 100)
                self.assertEqual(len(list(backup.iterdir())), 100)
                moved = root / "moved"
                moved.mkdir()
                result = batch([backup / renamed[0].name],
                               {"operation": "move", "destination": moved, "prefix": "copy_"}, False)
                self.assertEqual(result["completed"], 1)
                self.assertTrue((moved / ("copy_" + renamed[0].name)).exists())

        def test_batch_preflight_and_empty(self):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                src = root / " messy name.txt "
                src.write_text("keep")
                rule = {"operation": "rename", "prefix": "new_"}
                self.assertEqual(batch([], rule)["items"], [])
                for bad_rule in ({}, {"operation": "execute"}, {"operation": "copy"},
                                 {"operation": "rename", "prefix": "../"},
                                 {"operation": "rename", "destination": root},
                                 {"operation": "rename", "unknown": True}):
                    with self.assertRaises((ValueError, OSError)):
                        batch([src], bad_rule, False)
                for bad_sources in (None, "file", [src, root / "missing"], [src, src]):
                    with self.assertRaises((ValueError, OSError)):
                        batch(bad_sources, rule, False)
                with self.assertRaises(ValueError):
                    batch([src], rule, 1)
                other = root / "other"
                other.mkdir()
                twin = other / src.name
                twin.write_text("twin")
                target = root / "target"
                target.mkdir()
                with self.assertRaises(ValueError):
                    batch([src, twin], {"operation": "copy", "destination": target}, False)
                self.assertEqual(list(target.iterdir()), [])
                (root / ("new_" + src.name)).write_text("collision")
                with self.assertRaises(FileExistsError):
                    batch([src], rule, False)
                self.assertEqual(src.read_text(), "keep")

        def test_batch_reports_partial_io_failure(self):
            from unittest import mock
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                files = [root / str(i) for i in range(3)]
                for path in files:
                    path.write_text("data")
                target = root / "copies"
                target.mkdir()
                original_copy = copy
                def flaky(source, destination):
                    if Path(source).name == "1":
                        raise OSError("simulated failure")
                    return original_copy(source, destination)
                with mock.patch(__name__ + ".copy", side_effect=flaky):
                    report = batch(files, {"operation": "copy", "destination": target}, False)
                self.assertEqual(report["completed"], 1)
                self.assertEqual([r["status"] for r in report["items"]],
                                 ["completed", "failed", "not_run"])
                self.assertEqual(report["items"][1]["error"]["type"], "OSError")
                self.assertEqual([p.name for p in target.iterdir()], ["0"])
                self.assertTrue(all(p.exists() for p in files))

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
