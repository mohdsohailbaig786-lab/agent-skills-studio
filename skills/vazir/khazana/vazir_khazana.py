"""KHAZANA v9: files ke ZIP aur un ka mustaqil JSON index sambhale.

Misal: python vazir_khazana.py --index /tmp/index.json archive /tmp/a.zip a.txt
List: python vazir_khazana.py --index /tmp/index.json list
Talash: python vazir_khazana.py --index /tmp/index.json find a.txt
Imtehan: python vazir_khazana.py --test
Input 1..1000 regular files hain; output archive aur source/member/size ka record hai.
Ghalat input par ValueError, disk masle par OSError; CLI nonzero deta hai.
HAATH ka zip_files stdlib zipfile se ZIP banata hai; yahan usi ko reuse kiya hai.
Network, password, encryption aur import par disk likhna nahin hota.
VAULT passwords ke liye hai; yeh sirf files aur plaintext metadata ke liye hai.
Trusted local paths aur single writer zaroori hain; yeh sandbox nahin hai.
"""

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
import zipfile


def _path(value):
    """Saaf absolute path de aur symlink ke har hisse ko mana kare."""
    if not isinstance(value, (str, Path)) or not str(value).strip() or "\x00" in str(value):
        raise ValueError("nonempty path required")
    path = Path(os.path.abspath(value))
    if any(part.is_symlink() for part in (path, *path.parents)):
        raise ValueError("symlinks are not supported")
    return path


def _load(index):
    """Maujood index jaanche; ghair maujood index ko khaali samjhe."""
    if not index.exists():
        return {"version": 1, "archives": []}
    data = json.loads(index.read_text(encoding="utf-8"))
    if (not isinstance(data, dict) or type(data.get("version")) is not int
            or data["version"] != 1 or not isinstance(data.get("archives"), list)):
        raise ValueError("invalid KHAZANA index")
    seen = set()
    for row in data["archives"]:
        if (not isinstance(row, dict) or not isinstance(row.get("archive"), str)
                or not Path(row["archive"]).is_absolute() or row["archive"] in seen
                or not isinstance(row.get("files"), list) or not row["files"]):
            raise ValueError("invalid archive record")
        seen.add(row["archive"])
        members = set()
        for item in row["files"]:
            if (not isinstance(item, dict) or not isinstance(item.get("source"), str)
                    or not Path(item["source"]).is_absolute()
                    or not isinstance(item.get("member"), str)
                    or item["member"] in ("", ".", "..")
                    or any(c in item["member"] for c in ("/", "\\", ":", "\x00"))
                    or item["member"].casefold() in members
                    or type(item.get("size")) is not int or item["size"] < 0):
                raise ValueError("invalid file record")
            if "sha256" in item and (not isinstance(item["sha256"], str)
                    or len(item["sha256"]) != 64
                    or any(c not in "0123456789abcdef" for c in item["sha256"])):
                raise ValueError("invalid SHA-256 checksum")
            members.add(item["member"].casefold())
    return data


def _write_index(index, data):
    """Arzi file ko atomically badle; nakaami par purana index salamat rakhe."""
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=index.parent,
                                         prefix=".khazana-", delete=False) as out:
            temporary = Path(out.name)
            json.dump(data, out, ensure_ascii=False, indent=2)
            out.write("\n")
            out.flush()
            os.fsync(out.fileno())
        os.replace(temporary, index)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def _zip_files(sources, destination):
    """HAATH ka pehle se maujood ZIP helper sirf zaroorat par load kare."""
    path = Path(__file__).resolve().parents[1] / "haath" / "vazir_haath.py"
    spec = importlib.util.spec_from_file_location("_khazana_haath", path)
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    return helper.zip_files(sources, destination)


def archive(files, destination, index_path="khazana_index.json"):
    """Naya ZIP aur index record banaye; purani file kabhi overwrite na kare."""
    if not isinstance(files, (list, tuple)) or not 1 <= len(files) <= 1000:
        raise ValueError("files must contain 1..1000 paths")
    sources = [_path(value) for value in files]
    output, index = _path(destination), _path(index_path)
    if output.suffix.lower() != ".zip":
        raise ValueError("destination must end in .zip")
    if output == index or index in sources or output in sources:
        raise ValueError("source, archive and index paths must be separate")
    if not index.parent.is_dir():
        raise FileNotFoundError("index parent must exist")
    if index.exists() and any(src.exists() and os.path.samefile(src, index) for src in sources):
        raise ValueError("index cannot be a source")
    data = _load(index)
    if any(row["archive"] == str(output) for row in data["archives"]):
        raise FileExistsError("archive already indexed")
    _zip_files(sources, output)
    try:
        with zipfile.ZipFile(output) as zipped:
            items = []
            for src, info in zip(sources, zipped.infolist()):
                with zipped.open(info) as incoming:
                    digest = _checksum(incoming)
                items.append({"source": str(src), "member": info.filename,
                              "size": info.file_size, "sha256": digest})
            record = {"archive": str(output), "files": items}
        data["archives"].append(record)
        _write_index(index, data)
    except BaseException:
        output.unlink(missing_ok=True)
        raise
    return record


def list_archives(index_path="khazana_index.json"):
    """Index ke tamam archives aur un ki files parhe; ZIP ko na chhere."""
    return _load(_path(index_path))["archives"]


def find_file(file, index_path="khazana_index.json"):
    """Exact source path se tamam archive aur member matches wapas de."""
    source = str(_path(file))
    return [{"archive": row["archive"], **item}
            for row in list_archives(index_path) for item in row["files"]
            if item["source"] == source]


def _checksum(stream):
    """Stream ke bytes ka SHA-256 tukron mein parh kar de."""
    digest = hashlib.sha256()
    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
        digest.update(chunk)
    return digest.hexdigest()


def verify(archive_path, index_path="khazana_index.json"):
    """ZIP ke asal bytes ko index se milaye; purane be-hash record ko fail kahe."""
    path = _path(archive_path)
    rows = [row for row in list_archives(index_path) if row["archive"] == str(path)]
    if not rows:
        raise ValueError("archive is not indexed")
    issues = []
    try:
        with zipfile.ZipFile(path) as zipped:
            infos = zipped.infolist()
            expected = {item["member"] for item in rows[0]["files"]}
            for info in infos:
                if info.filename not in expected:
                    issues.append({"member": info.filename, "reason": "unexpected member"})
            for item in rows[0]["files"]:
                name = item["member"]
                matches = [info for info in infos if info.filename == name]
                if len(matches) != 1 or matches[0].is_dir():
                    issues.append({"member": name, "reason": "missing or repeated member"})
                    continue
                if "sha256" not in item:
                    issues.append({"member": name, "reason": "checksum unavailable (legacy index)"})
                    continue
                with zipped.open(matches[0]) as incoming:
                    actual = _checksum(incoming)
                if actual != item["sha256"] or matches[0].file_size != item["size"]:
                    issues.append({"member": name, "reason": "checksum or size mismatch",
                                   "expected": item["sha256"], "actual": actual})
    except (OSError, zipfile.BadZipFile, RuntimeError, NotImplementedError, EOFError) as exc:
        issues.append({"reason": str(exc)})
    return {"archive": str(path), "ok": not issues, "issues": issues}


def duplicates(index_path="khazana_index.json"):
    """Ek jaise content ko mukhtalif archives mein index ke hashes se dhoonde."""
    groups = {}
    for row in list_archives(index_path):
        for item in row["files"]:
            if "sha256" in item:
                groups.setdefault(item["sha256"], []).append({"archive": row["archive"], **item})
    return [{"sha256": digest, "files": files} for digest, files in groups.items()
            if len({item["archive"] for item in files}) > 1]


def check_integrity(archive_path):
    """ZIP ke tamam members parh kar CRC aur banawat ka natija de."""
    path = _path(archive_path)
    try:
        with zipfile.ZipFile(path) as zipped:
            bad = zipped.testzip()
        return {"archive": str(path), "ok": bad is None, "bad_member": bad}
    except (OSError, zipfile.BadZipFile, RuntimeError, NotImplementedError, EOFError) as exc:
        return {"archive": str(path), "ok": False, "error": str(exc)}


def missing_archives(index_path="khazana_index.json"):
    """Index mein darj magar disk par ghair maujood ZIP records de."""
    return [row for row in list_archives(index_path)
            if not _path(row["archive"]).exists()]


def restore(archive_path, member, destination):
    """Ek mehfooz basename member nayi file mein nikale; purani na mitaye."""
    source, output = _path(archive_path), _path(destination)
    if (not isinstance(member, str) or member in ("", ".", "..")
            or any(c in member for c in ("/", "\\", ":", "\x00"))):
        raise ValueError("safe member basename required")
    if output.exists():
        raise FileExistsError(str(output))
    created = False
    try:
        with zipfile.ZipFile(source) as zipped:
            matches = [info for info in zipped.infolist() if info.filename == member]
            if len(matches) != 1 or matches[0].is_dir():
                raise ValueError("one regular member required")
            info = matches[0]
            if (info.external_attr >> 16) & 0o170000 == 0o120000:
                raise ValueError("symlink member not supported")
            with zipped.open(info) as incoming, output.open("xb") as outgoing:
                created = True
                while True:
                    chunk = incoming.read(1024 * 1024)
                    if not chunk:
                        break
                    outgoing.write(chunk)
    except BaseException:
        if created:
            output.unlink(missing_ok=True)
        raise
    return {"archive": str(source), "member": member, "destination": str(output)}



def backup(archive_path, destination, index_path="khazana_index.json"):
    """Darj ZIP ki bilkul wahi copy naye naam se rakhe aur index mein jore."""
    import shutil
    source, output, index = _path(archive_path), _path(destination), _path(index_path)
    data = _load(index)
    rows = [row for row in data["archives"] if row["archive"] == str(source)]
    if not rows:
        raise ValueError("archive is not indexed")
    if output == source or output == index or output.suffix.lower() != ".zip":
        raise ValueError("separate .zip destination required")
    if output.exists() or any(row["archive"] == str(output) for row in data["archives"]):
        raise FileExistsError(str(output))
    if not verify(source, index)["ok"]:
        raise ValueError("archive verification failed; rebuild legacy index first")
    created = False
    try:
        with source.open("rb") as incoming, output.open("xb") as outgoing:
            created = True
            shutil.copyfileobj(incoming, outgoing, 1024 * 1024)
        record = {**rows[0], "archive": str(output),
                  "files": [dict(item) for item in rows[0]["files"]]}
        data["archives"].append(record)
        _write_index(index, data)
    except BaseException:
        if created:
            output.unlink(missing_ok=True)
        raise
    return record


def rebuild(index_path="khazana_index.json"):
    """Darj ZIP bytes se sab hashes aur sizes nikal kar index aik baar badle."""
    index = _path(index_path)
    data = _load(index)
    for row in data["archives"]:
        with zipfile.ZipFile(_path(row["archive"])) as zipped:
            infos = zipped.infolist()
            expected = {item["member"] for item in row["files"]}
            if (len(infos) != len(expected)
                    or {info.filename for info in infos} != expected
                    or any(info.is_dir() or
                           (info.external_attr >> 16) & 0o170000 == 0o120000
                           for info in infos)):
                raise ValueError("archive membership changed")
            for item in row["files"]:
                info = zipped.getinfo(item["member"])
                with zipped.open(info) as incoming:
                    item["sha256"] = _checksum(incoming)
                item["size"] = info.file_size
    if index.exists():
        _write_index(index, data)
    return data["archives"]


def stats(index_path="khazana_index.json"):
    """Index ki file copies aur uncompressed bytes gine; disk par ZIP bytes alag de."""
    rows = list_archives(index_path)
    sizes = []
    missing = 0
    for row in rows:
        path = _path(row["archive"])
        if path.is_file():
            sizes.append(path.stat().st_size)
        elif not path.exists():
            missing += 1
        else:
            raise ValueError("archive must be a regular file")
    return {"archives": len(rows), "files": sum(len(row["files"]) for row in rows),
            "total_size": sum(item["size"] for row in rows for item in row["files"]),
            "archive_bytes": sum(sizes), "missing_archives": missing}


def source_coverage(index_path="khazana_index.json", min_copies=2):
    """Har source ke distinct maujood archive paths gine; bytes verify nahin kare.

    Read-only redundancy planning, not a content or independent-device guarantee.
    Legacy records count too. Missing archives stay visible; no source reads.
    """
    if type(min_copies) is not int or min_copies < 1:
        raise ValueError("min_copies must be a positive integer")
    groups = {}
    for row in list_archives(index_path):
        path = _path(row["archive"])
        present = path.is_file()
        if path.exists() and not present:
            raise ValueError("archive must be a regular file")
        for item in row["files"]:
            group = groups.setdefault(item["source"], {"present": set(), "missing": set()})
            group["present" if present else "missing"].add(str(path))
    files = []
    for source, group in sorted(groups.items()):
        copies = len(group["present"])
        files.append({"source": source, "available_paths": sorted(group["present"]),
                      "missing_paths": sorted(group["missing"]), "copies": copies,
                      "shortfall": max(0, min_copies - copies)})
    return {"min_copies": min_copies, "files": files,
            "under_replicated": sum(item["shortfall"] > 0 for item in files),
            "content_verified": False}


def removal_impact(archive_path, index_path="khazana_index.json", min_copies=2):
    """Simulate losing one indexed path; never delete or verify any bytes.

    Exact source identity and distinct path counts follow source_coverage.
    A missing target already contributes zero copies. Not deletion permission.
    """
    target = str(_path(archive_path))
    coverage = source_coverage(index_path, min_copies)
    affected = []
    for item in coverage["files"]:
        if target not in item["available_paths"] + item["missing_paths"]:
            continue
        remaining = [path for path in item["available_paths"] if path != target]
        before, after = item["copies"], len(remaining)
        affected.append({"source": item["source"], "copies_before": before,
                         "copies_after": after, "remaining_paths": remaining,
                         "shortfall_before": item["shortfall"],
                         "shortfall_after": max(0, min_copies - after),
                         "newly_uncovered": before > 0 and after == 0})
    if not affected:
        raise ValueError("archive is not indexed")
    return {"archive": target, "min_copies": min_copies, "files": affected,
            "newly_uncovered": sum(item["newly_uncovered"] for item in affected),
            "content_verified": False, "simulation_only": True}


def directory_outage(directory, index_path="khazana_index.json", min_copies=2):
    """Read-only loss simulation for every present archive under one directory.

    Directory membership uses path components, never string prefixes. No scan,
    deletion, source reads or verification; a directory is not a physical device.
    Missing archive paths already count as unavailable. Unknown roots are valid.
    CLI: --index INDEX outage DIRECTORY [--min-copies N].
    """
    root = _path(directory)
    coverage = source_coverage(index_path, min_copies)
    files = []
    lost = set()
    for row in coverage["files"]:
        removed = [p for p in row["available_paths"] if root in Path(p).parents]
        if not removed:
            continue
        lost.update(removed)
        remaining = sorted(set(row["available_paths"]) - set(removed))
        files.append({"source": row["source"], "lost_paths": sorted(removed),
                      "remaining_paths": remaining, "copies_before": row["copies"],
                      "copies_after": len(remaining),
                      "shortfall_before": row["shortfall"],
                      "shortfall_after": max(0, min_copies - len(remaining)),
                      "newly_uncovered": not remaining})
    return {"directory": str(root), "min_copies": min_copies, "files": files,
            "lost_archives": sorted(lost),
            "newly_uncovered": sum(row["newly_uncovered"] for row in files),
            "content_verified": False, "simulation_only": True}


def _outage_selftest():
    """Exercise component boundaries, nested loss, legacy records and no writes."""
    import unittest
    import subprocess

    class OutageTests(unittest.TestCase):
        def test_directory_outage(self):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                folder = root / "backup"
                folder.mkdir()
                nested = folder / "nested"
                nested.mkdir()
                sibling = root / "backup-other"
                sibling.mkdir()
                paths = [folder / "a.zip", nested / "b.zip", sibling / "c.zip"]
                for path in paths:
                    path.write_bytes(b"not a verified zip")
                index = root / "index.json"
                source = str(root / "deleted-source.txt")
                rows = [{"archive": str(p), "files": [
                    {"source": source, "member": "note.txt", "size": 1}]} for p in paths]
                index.write_text(json.dumps({"version": 1, "archives": rows}))
                before = index.read_bytes()
                result = directory_outage(folder, index)
                self.assertEqual(result["lost_archives"], sorted(map(str, paths[:2])))
                self.assertEqual(result["files"][0]["copies_after"], 1)
                self.assertEqual(result["files"][0]["shortfall_after"], 1)
                self.assertEqual(result["newly_uncovered"], 0)
                paths[2].unlink()
                self.assertEqual(directory_outage(folder, index)["newly_uncovered"], 1)
                paths[0].unlink()
                paths[1].unlink()
                self.assertEqual(directory_outage(folder, index)["files"], [])
                self.assertEqual(index.read_bytes(), before)
                for value in (True, 0, -1, 1.5):
                    with self.assertRaises(ValueError):
                        directory_outage(folder, index, value)
                absent = root / "absent.json"
                self.assertEqual(directory_outage(folder, absent)["files"], [])
                self.assertFalse(absent.exists())
                cli = subprocess.run([sys.executable, __file__, "--index", str(index),
                                      "outage", str(folder)], capture_output=True, text=True)
                self.assertEqual(cli.returncode, 0, cli.stderr)
                self.assertTrue(json.loads(cli.stdout)["simulation_only"])
                index.write_text("broken")
                with self.assertRaises(ValueError):
                    directory_outage(folder, index)
                self.assertEqual(index.read_text(), "broken")

    return unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(OutageTests)).wasSuccessful()


def recovery_plan(sources, index_path="khazana_index.json"):
    """Read-only greedy restore itinerary for 1..1000 explicit source paths.

    CLI: --index INDEX plan SOURCE [SOURCE ...]. Reuses source_coverage.
    Pick the present archive covering most still-unassigned sources; break ties
    by absolute archive path. Not an optimal set cover, content/version check,
    extraction, deletion permission or guarantee of recoverability. Unknown
    and unavailable sources are explicit. No source/ZIP bytes are opened.
    """
    if not isinstance(sources, (list, tuple)) or not 1 <= len(sources) <= 1000:
        raise ValueError("sources must contain 1..1000 paths")
    wanted = {str(_path(source)) for source in sources}
    coverage = source_coverage(index_path)
    candidates = {}
    for row in coverage["files"]:
        if row["source"] in wanted:
            for path in row["available_paths"]:
                candidates.setdefault(path, set()).add(row["source"])
    members = {row["archive"]: {f["source"]: f["member"] for f in row["files"]}
               for row in list_archives(index_path)}
    remaining, selected = set(wanted), []
    while candidates:
        path = min(candidates, key=lambda p: (-len(candidates[p] & remaining), p))
        assigned = sorted(candidates.pop(path) & remaining)
        if not assigned:
            break
        selected.append({"archive": path, "files": [
            {"source": source, "member": members[path][source]} for source in assigned]})
        remaining.difference_update(assigned)
    return {"sources": sorted(wanted), "archives": selected,
            "unavailable_sources": sorted(remaining), "complete": not remaining,
            "strategy": "greedy-most-unassigned-then-path", "content_verified": False,
            "planning_only": True}


def _plan_selftest():
    """Offline fixtures: overlap/ties, missing and unknown sources, CLI, no writes."""
    import unittest
    import subprocess

    class PlanTests(unittest.TestCase):
        def test_itinerary_and_no_writes(self):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                index = root / "index.json"
                a, b, c = [root / name for name in ("a.txt", "b.txt", "c.txt")]
                one, two, gone = [root / name for name in ("a.zip", "b.zip", "gone.zip")]
                one.write_bytes(b"present but not verified")
                two.write_bytes(b"present but not verified")
                rows = [{"archive": str(path), "files": [
                    {"source": str(s), "member": s.name, "size": 1} for s in files]}
                    for path, files in ((one, [a, b]), (two, [b, c]), (gone, [c]))]
                index.write_text(json.dumps({"version": 1, "archives": rows}))
                before = {p: p.read_bytes() for p in (index, one, two)}
                result = recovery_plan([c, b, a, a], index)
                self.assertTrue(result["complete"])
                self.assertFalse(result["content_verified"])
                self.assertEqual([r["archive"] for r in result["archives"]], [str(one), str(two)])
                self.assertEqual(result["archives"][0]["files"], [
                    {"source": str(s), "member": s.name} for s in (a, b)])
                self.assertEqual(result["archives"][1]["files"], [
                    {"source": str(c), "member": c.name}])
                self.assertEqual(result, recovery_plan([a, b, c], index))
                for p, data in before.items():
                    self.assertEqual(p.read_bytes(), data)
                one.unlink()
                result = recovery_plan([a, c, root / "unknown"], index)
                self.assertFalse(result["complete"])
                self.assertEqual(result["unavailable_sources"], sorted([str(a), str(root / "unknown")]))
                self.assertEqual(result["archives"][0]["archive"], str(two))

        def test_validation_and_cli(self):
            with tempfile.TemporaryDirectory() as tmp:
                index = Path(tmp) / "absent.json"
                source = Path(tmp) / "not-created"
                result = recovery_plan([source], index)
                self.assertEqual(result["unavailable_sources"], [str(source)])
                self.assertFalse(index.exists())
                for bad in ([], "file", [True], [""], [source] * 1001):
                    with self.assertRaises(ValueError):
                        recovery_plan(bad, index)
                cli = subprocess.run([sys.executable, __file__, "--index", str(index),
                                      "plan", str(source)], capture_output=True, text=True)
                self.assertEqual(cli.returncode, 0, cli.stderr)
                self.assertEqual(json.loads(cli.stdout), result)
                self.assertFalse(index.exists())
                index.write_text("broken")
                with self.assertRaises(ValueError):
                    recovery_plan([source], index)
                self.assertEqual(index.read_text(), "broken")
                link = Path(tmp) / "link"
                link.symlink_to(source)
                with self.assertRaises(ValueError):
                    recovery_plan([link], index)

    return unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(PlanTests)).wasSuccessful()



def source_versions(source, index_path="khazana_index.json"):
    """Historical content variants for one exact source; no disk verification.

    CLI: --index INDEX versions SOURCE. Groups known (sha256, size) pairs,
    including missing archive paths. Legacy rows stay explicitly unknown.
    Insertion order is NOT a timestamp; no latest-version claim is made.
    """
    source = str(_path(source))
    groups, unknown = {}, []
    for item in find_file(source, index_path):
        location = {"archive": item["archive"], "member": item["member"]}
        if "sha256" not in item:
            unknown.append({**location, "size": item["size"]})
        else:
            key = (item["sha256"], item["size"])
            groups.setdefault(key, []).append(location)
    variants = [{"sha256": digest, "size": size,
                 "locations": sorted(locations, key=lambda x: (x["archive"], x["member"]))}
                for (digest, size), locations in sorted(groups.items())]
    return {"source": source, "variants": variants,
            "known_variants": len(variants),
            "unknown_locations": sorted(unknown, key=lambda x: (x["archive"], x["member"])),
            "has_known_divergence": len(variants) > 1,
            "content_verified": False, "historical_only": True}


def _versions_selftest():
    """Mixed/legacy inventories, deterministic grouping, CLI and no writes."""
    import unittest
    import subprocess

    class VersionsTests(unittest.TestCase):
        def test_history(self):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                index, source = root / "index.json", root / "deleted.txt"
                rows = []
                for name, digest, size in (("b", "a" * 64, 2), ("a", "a" * 64, 2),
                                           ("c", "b" * 64, 2), ("d", None, 2),
                                           ("e", "a" * 64, 3)):
                    item = {"source": str(source), "member": name, "size": size}
                    if digest is not None:
                        item["sha256"] = digest
                    rows.append({"archive": str(root / (name + ".zip")), "files": [item]})
                index.write_text(json.dumps({"version": 1, "archives": rows}))
                before = index.read_bytes()
                result = source_versions(source, index)
                self.assertEqual(result["known_variants"], 3)
                self.assertTrue(result["has_known_divergence"])
                self.assertFalse(result["content_verified"])
                self.assertEqual([Path(x["archive"]).name for x in result["variants"][0]["locations"]],
                                 ["a.zip", "b.zip"])
                self.assertEqual(len(result["unknown_locations"]), 1)
                rows.reverse()
                index.write_text(json.dumps({"version": 1, "archives": rows}))
                self.assertEqual(source_versions(source, index), result)
                index.write_bytes(before)
                cli = subprocess.run([sys.executable, __file__, "--index", str(index),
                                      "versions", str(source)], capture_output=True, text=True)
                self.assertEqual(cli.returncode, 0, cli.stderr)
                self.assertEqual(json.loads(cli.stdout), result)
                self.assertEqual(index.read_bytes(), before)
                self.assertFalse(source.exists())
                self.assertEqual(source_versions(root / "unknown", index)["known_variants"], 0)

        def test_empty_invalid_and_legacy(self):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                index, source = root / "absent.json", root / "source"
                self.assertEqual(source_versions(source, index)["unknown_locations"], [])
                self.assertFalse(index.exists())
                for bad in (True, "", None):
                    with self.assertRaises(ValueError):
                        source_versions(bad, index)
                index.write_text(json.dumps({"version": 1, "archives": [
                    {"archive": str(root / "a.zip"), "files": [
                        {"source": str(source), "member": "x", "size": 0}]}]}))
                result = source_versions(source, index)
                self.assertFalse(result["has_known_divergence"])
                self.assertEqual(result["known_variants"], 0)
                self.assertEqual(len(result["unknown_locations"]), 1)
                index.write_text("broken")
                with self.assertRaises(ValueError):
                    source_versions(source, index)
                self.assertEqual(index.read_text(), "broken")

    return unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(VersionsTests)).wasSuccessful()


def archive_overlap(archive_path, index_path="khazana_index.json"):
    """Compare indexed source membership, not content or backup safety.

    Missing archives remain historical candidates; no ZIP/source bytes are read.
    Sorted exact paths make output stable regardless of index insertion order.
    """
    target = str(_path(archive_path))
    records = {row["archive"]: row for row in list_archives(index_path)}
    if target not in records:
        raise ValueError("archive is not indexed")
    wanted = {item["source"] for item in records[target]["files"]}
    rows = []
    for path in sorted(records):
        if path == target:
            continue
        other = {item["source"] for item in records[path]["files"]}
        shared = sorted(wanted & other)
        rows.append({"archive": path, "shared_sources": shared,
                     "target_only": sorted(wanted - other),
                     "candidate_only": sorted(other - wanted),
                     "intersection_count": len(shared), "union_count": len(wanted | other),
                     "same_membership": wanted == other})
    return {"archive": target, "comparisons": rows, "content_verified": False,
            "historical_metadata_only": True}


def _overlap_selftest():
    """Exercise overlap, disjoint sets, stable order, CLI and no-write behavior."""
    import unittest
    import subprocess

    class OverlapTests(unittest.TestCase):
        def test_membership(self):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                index = root / "index.json"
                a, b, c = [str(root / x) for x in ("a", "b", "c")]
                paths = [str(root / (x + ".zip")) for x in ("one", "two", "three", "four")]
                rows = [{"archive": p, "files": [{"source": s, "member": Path(s).name,
                         "size": 1} for s in sources]}
                        for p, sources in zip(paths, ([a, b], [b, c], [a, b], [c]))]
                index.write_text(json.dumps({"version": 1, "archives": rows}))
                before = index.read_bytes()
                result = archive_overlap(paths[0], index)
                by_path = {r["archive"]: r for r in result["comparisons"]}
                self.assertEqual(by_path[paths[1]]["shared_sources"], [b])
                self.assertEqual(by_path[paths[1]]["union_count"], 3)
                self.assertTrue(by_path[paths[2]]["same_membership"])
                self.assertEqual(by_path[paths[3]]["intersection_count"], 0)
                self.assertFalse(result["content_verified"])
                self.assertEqual(index.read_bytes(), before)
                rows.reverse()
                index.write_text(json.dumps({"version": 1, "archives": rows}))
                self.assertEqual(archive_overlap(paths[0], index), result)
                cli = subprocess.run([sys.executable, __file__, "--index", str(index),
                                      "overlap", paths[0]], capture_output=True, text=True)
                self.assertEqual(cli.returncode, 0, cli.stderr)
                self.assertEqual(json.loads(cli.stdout), result)
                self.assertEqual(set(root.iterdir()), {index})
                with self.assertRaises(ValueError):
                    archive_overlap(root / "unknown.zip", index)

        def test_absent_and_invalid(self):
            with tempfile.TemporaryDirectory() as tmp:
                index = Path(tmp) / "missing.json"
                with self.assertRaises(ValueError):
                    archive_overlap(Path(tmp) / "a.zip", index)
                self.assertFalse(index.exists())
                with self.assertRaises(ValueError):
                    archive_overlap("", index)
                index.write_text("bad json")
                with self.assertRaises(ValueError):
                    archive_overlap(Path(tmp) / "a.zip", index)
                self.assertEqual(index.read_text(), "bad json")

    return unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(OverlapTests)).wasSuccessful()


def member_conflicts(index_path="khazana_index.json"):
    """Find historical basename groups referring to different source paths.

    Casefold matches the existing archive basename policy. No content reads,
    extraction, verification, deletion or index writes; not overwrite permission.
    """
    groups = {}
    for row in list_archives(index_path):
        for item in row["files"]:
            groups.setdefault(item["member"].casefold(), []).append({
                "archive": row["archive"], "source": item["source"],
                "member": item["member"]})
    conflicts = []
    for key, locations in sorted(groups.items()):
        sources = sorted({item["source"] for item in locations})
        if len(sources) > 1:
            conflicts.append({"member_key": key, "sources": sources,
                "locations": sorted(locations, key=lambda r: (r["archive"], r["member"], r["source"]))})
    return {"conflicts": conflicts, "conflict_groups": len(conflicts),
            "content_verified": False, "historical_only": True}


def _conflicts_selftest():
    """Offline filename ambiguity regression, including CLI and no writes."""
    import unittest
    import subprocess

    class ConflictTests(unittest.TestCase):
        def test_distinct_sources_and_cli(self):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                index = root / "index.json"
                a, b = str(root / "a" / "note.txt"), str(root / "b" / "note.txt")
                rows = []
                for name, source, member in (("z.zip", a, "Note.txt"),
                        ("a.zip", b, "NOTE.TXT"), ("b.zip", a, "Note.txt"),
                        ("c.zip", a, "only.txt"), ("d.zip", a, "only.txt")):
                    rows.append({"archive": str(root / name), "files": [
                        {"source": source, "member": member, "size": 0}]})
                index.write_text(json.dumps({"version": 1, "archives": rows}))
                before = index.read_bytes()
                result = member_conflicts(index)
                self.assertEqual(result["conflict_groups"], 1)
                group = result["conflicts"][0]
                self.assertEqual(group["member_key"], "note.txt")
                self.assertEqual(group["sources"], [a, b])
                self.assertEqual(len(group["locations"]), 3)
                self.assertEqual(group["locations"][0]["archive"], str(root / "a.zip"))
                self.assertFalse(result["content_verified"])
                cli = subprocess.run([sys.executable, __file__, "--index", str(index),
                    "member-conflicts"], capture_output=True, text=True)
                self.assertEqual(cli.returncode, 0, cli.stderr)
                self.assertEqual(json.loads(cli.stdout), result)
                self.assertEqual(index.read_bytes(), before)
                self.assertEqual(sorted(p.name for p in root.iterdir()), ["index.json"])

        def test_empty_and_validation(self):
            with tempfile.TemporaryDirectory() as tmp:
                index = Path(tmp) / "index.json"
                self.assertEqual(member_conflicts(index)["conflicts"], [])
                self.assertFalse(index.exists())
                for bad in (True, "", None):
                    with self.assertRaises(ValueError):
                        member_conflicts(bad)
                index.write_text("broken")
                with self.assertRaises(ValueError):
                    member_conflicts(index)
                self.assertEqual(index.read_text(), "broken")
                index.write_text(json.dumps({"version": 1, "archives": [
                    {"archive": str(Path(tmp) / "a.zip"), "files": [
                        {"source": str(Path(tmp) / "a"), "member": "../bad", "size": 0}]}]}))
                with self.assertRaises(ValueError):
                    member_conflicts(index)

    return unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(ConflictTests)).wasSuccessful()


def selftest():
    """Alag selftest file ke offline imtehan chala kar natija de."""
    spec = importlib.util.spec_from_file_location(
        "_khazana_selftest", Path(__file__).with_name("selftest.py"))
    tests = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tests)
    return tests.selftest() and _outage_selftest() and _plan_selftest() and _versions_selftest() and _overlap_selftest() and _conflicts_selftest()


def main(argv=None):
    """CLI se archive, list, find ya arzi imtehan chalaye."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", action="store_true")
    parser.add_argument("--index", default="khazana_index.json")
    commands = parser.add_subparsers(dest="command")
    create = commands.add_parser("archive")
    create.add_argument("destination")
    create.add_argument("files", nargs="+")
    commands.add_parser("list")
    commands.add_parser("member-conflicts", help="historical cross-source basename ambiguity")
    find = commands.add_parser("find")
    find.add_argument("file")
    recover = commands.add_parser("restore")
    recover.add_argument("archive")
    recover.add_argument("member")
    recover.add_argument("destination")
    integrity = commands.add_parser("integrity")
    integrity.add_argument("archive")
    commands.add_parser("missing")
    hashes = commands.add_parser("verify")
    hashes.add_argument("archive")
    commands.add_parser("duplicates")
    versions = commands.add_parser("versions")
    versions.add_argument("source")
    copy = commands.add_parser("backup")
    copy.add_argument("archive")
    copy.add_argument("destination")
    commands.add_parser("rebuild", aliases=["index-rebuild"])
    commands.add_parser("stats")
    coverage = commands.add_parser("coverage")
    coverage.add_argument("--min-copies", type=int, default=2)
    impact = commands.add_parser("impact")
    impact.add_argument("archive")
    impact.add_argument("--min-copies", type=int, default=2)
    outage = commands.add_parser("outage", help="simulate loss of an archive directory")
    outage.add_argument("directory")
    outage.add_argument("--min-copies", type=int, default=2)
    plan = commands.add_parser("plan", help="read-only greedy multi-source recovery itinerary")
    plan.add_argument("sources", nargs="+")
    overlap = commands.add_parser("overlap", help="compare historical source membership")
    overlap.add_argument("archive")
    args = parser.parse_args(argv)
    if args.test:
        return 0 if selftest() else 1
    try:
        if args.command == "member-conflicts":
            result = member_conflicts(args.index)
        elif args.command == "versions":
            result = source_versions(args.source, args.index)
        elif args.command == "plan":
            result = recovery_plan(args.sources, args.index)
        elif args.command == "overlap":
            result = archive_overlap(args.archive, args.index)
        elif args.command == "outage":
            result = directory_outage(args.directory, args.index, args.min_copies)
        elif args.command == "archive":
            result = archive(args.files, args.destination, args.index)
        elif args.command == "backup":
            result = backup(args.archive, args.destination, args.index)
        elif args.command in ("rebuild", "index-rebuild"):
            result = rebuild(args.index)
        elif args.command == "impact":
            result = removal_impact(args.archive, args.index, args.min_copies)
        elif args.command == "coverage":
            result = source_coverage(args.index, args.min_copies)
        elif args.command == "stats":
            result = stats(args.index)
        elif args.command == "list":
            result = list_archives(args.index)
        elif args.command == "find":
            result = find_file(args.file, args.index)
        elif args.command == "restore":
            result = restore(args.archive, args.member, args.destination)
        elif args.command == "integrity":
            result = check_integrity(args.archive)
        elif args.command == "verify":
            result = verify(args.archive, args.index)
        elif args.command == "duplicates":
            result = duplicates(args.index)
        elif args.command == "missing":
            result = missing_archives(args.index)
        else:
            parser.error("archive, list, find, restore, integrity, missing, verify, duplicates, backup, rebuild, stats or --test required")
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 1 if args.command in ("integrity", "verify") and not result["ok"] else 0
    except (ValueError, OSError, zipfile.BadZipFile, RuntimeError, NotImplementedError, EOFError) as exc:
        print("KHAZANA: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
