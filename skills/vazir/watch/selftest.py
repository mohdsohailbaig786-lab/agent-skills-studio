"""WATCH ke offline regression tests: temporary files se asli badlav jaancho."""

import csv
import io
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location("watch_under_test", Path(__file__).with_name("vazir_watch.py"))
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
Watcher = MODULE.Watcher


class WatchTests(unittest.TestCase):
    """Network ke baghair files, persistence aur commands ki jaanch karo."""

    def setUp(self):
        """Har test ko alag temporary folder do."""
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.root = self.base / "data"
        self.root.mkdir()
        self.state = self.base / "state.json"
        self.w = Watcher(self.state)

    def test_recursive_changes_and_restart(self):
        """Naya, ghata aur badla file restart ke baad bhi milna chahiye."""
        old = self.root / "old.txt"
        old.write_text("old")
        changed = self.root / "changed.txt"
        changed.write_text("one")
        self.w.watch(self.root)
        self.assertEqual(self.w.check(), [])
        old.unlink()
        changed.write_text("two")
        ns = changed.stat().st_mtime_ns + 2_000_000_000
        os.utime(changed, ns=(ns, ns))
        nested = self.root / "sub"
        nested.mkdir()
        fresh = nested / "new.txt"
        fresh.write_text("new")
        changes = Watcher(self.state).check()
        self.assertEqual(len(changes), 1)
        self.assertEqual(changes[0]["added"], [str(fresh)])
        self.assertEqual(changes[0]["deleted"], [str(old)])
        self.assertEqual(changes[0]["modified"], [str(changed)])
        self.assertEqual(Watcher(self.state).check(), [])
        self.assertEqual(json.loads(self.state.read_text())["version"], 1)

    def test_single_file_delete_recreate(self):
        """Akeli file mitne aur dobara banne par dono events do."""
        file = self.root / "one.txt"
        file.write_text("a")
        self.w.watch(file)
        file.unlink()
        self.assertEqual(self.w.check()[0]["deleted"], [str(file)])
        file.write_text("b")
        self.assertEqual(self.w.check()[0]["added"], [str(file)])

    def test_commands_persist_and_run_once(self):
        """Real command chale, env mile aur bina badlav dobara na chale."""
        output = self.base / "events.jsonl"
        program = "import os,sys;open(sys.argv[1],'a').write(os.environ['VAZIR_WATCH_EVENT']+'\\n')"
        self.w.watch(self.root)
        self.w.on_change(self.root, [sys.executable, "-c", program, str(output)])
        self.assertEqual(self.w.check(), [])
        self.assertFalse(output.exists())
        (self.root / "a").write_text("a")
        (self.root / "b").write_text("b")
        result = Watcher(self.state).check()
        self.assertEqual(result[0]["command"], {"returncode": 0})
        lines = output.read_text().splitlines()
        self.assertEqual(len(lines), 1)
        self.assertEqual(json.loads(lines[0])["path"], str(self.root))
        self.assertEqual(self.w.check(), [])
        self.w.on_change(self.root, None)
        (self.root / "c").write_text("c")
        self.assertIsNone(self.w.check()[0]["command"])
        self.assertEqual(len(output.read_text().splitlines()), 1)

    def test_command_failures_do_not_hide_changes(self):
        """Nonzero, missing command aur timeout ka natija saaf do."""
        self.w.watch(self.root, [sys.executable, "-c", "raise SystemExit(7)"])
        file = self.root / "x"
        file.write_text("1")
        self.assertEqual(self.w.check()[0]["command"], {"returncode": 7})
        self.w.on_change(self.root, [str(self.base / "no-such-executable")])
        file.write_text("22")
        self.assertEqual(self.w.check()[0]["command"], {"error": "FileNotFoundError"})
        with patch.object(MODULE.subprocess, "run", side_effect=subprocess.TimeoutExpired("test", 10)):
            file.write_text("333")
            self.assertEqual(self.w.check()[0]["command"], {"error": "TimeoutExpired"})
        self.assertEqual(self.w.check(), [])

    def test_state_inside_root_and_symlinks(self):
        """State apne aap event na banaye aur symlink traversal na ho."""
        w = Watcher(self.root / "watch.json")
        outside = self.base / "outside"
        outside.mkdir()
        (outside / "secret").write_text("no")
        try:
            (self.root / "link").symlink_to(outside, target_is_directory=True)
            (self.root / "loop").symlink_to(self.root, target_is_directory=True)
        except (OSError, NotImplementedError):
            pass
        self.assertEqual(w.watch(self.root)["files"], 0)
        self.assertEqual(w.check(), [])
        (outside / "other").write_text("no")
        self.assertEqual(w.check(), [])
        (self.root / "yes").write_text("yes")
        self.assertEqual(w.check()[0]["added"], [str(self.root / "yes")])
        self.assertEqual(w.check(), [])

    def test_validation_and_corrupt_state(self):
        """Ghalat input reject ho aur corrupt JSON jaisa hai waisa rahe."""
        with self.assertRaises(ValueError):
            self.w.watch(self.base / "missing")
        for command in ("echo no", [], [1], [""]):
            with self.assertRaises(ValueError):
                self.w.watch(self.root, command)
        with self.assertRaises(KeyError):
            self.w.on_change(self.root, ["echo"])
        self.state.write_text("{broken")
        with self.assertRaises(json.JSONDecodeError):
            self.w.check()
        self.assertEqual(self.state.read_text(), "{broken")
        self.state.write_text('{"version": 9, "watches": {}}')
        with self.assertRaises(ValueError):
            self.w.check()

    def test_multiple_roots_and_module_wrappers(self):
        """Default wrappers aur alag roots ek sath kaam karein."""
        other = self.base / "other.txt"
        other.write_text("a")
        with patch.dict(os.environ, {"VAZIR_WATCH_FILE": str(self.state)}):
            MODULE.watch(self.root)
            MODULE.watch(other)
            MODULE.on_change(other, None)
            (self.root / "new").write_text("n")
            other.write_text("longer")
            self.assertEqual(len(MODULE.check()), 2)
            self.assertEqual(MODULE.check(), [])

    def test_pattern_filter(self):
        """Sirf chune hue glob ki nested files dekho; baqi badlav chhor do."""
        nested = self.root / "sub"
        nested.mkdir()
        py = nested / "a.py"
        txt = self.root / "a.txt"
        py.write_text("one")
        txt.write_text("one")
        self.assertEqual(self.w.watch(self.root, patterns="*.py")["files"], 1)
        txt.write_text("ignored longer")
        self.assertEqual(self.w.check(), [])
        py.write_text("changed longer")
        self.assertEqual(Watcher(self.state).check()[0]["modified"], [str(py)])
        py.unlink()
        self.assertEqual(self.w.check()[0]["deleted"], [str(py)])
        py.write_text("again")
        self.assertEqual(self.w.check()[0]["added"], [str(py)])
        for invalid in ([], [1], [""], 3):
            with self.assertRaises(ValueError):
                self.w.watch(self.root, patterns=invalid)

    def test_event_types(self):
        """Ek check mein add, change aur delete alag pehchano."""
        changed = self.root / "changed"
        removed = self.root / "removed"
        changed.write_text("a")
        removed.write_text("a")
        self.w.watch(self.root)
        added = self.root / "added"
        added.write_text("a")
        changed.write_text("longer")
        removed.unlink()
        event = self.w.check()[0]
        self.assertEqual(event["events"], [
            {"type": "add", "path": str(added)},
            {"type": "change", "path": str(changed)},
            {"type": "delete", "path": str(removed)}])
        self.assertEqual(self.w.check(), [])

    def test_history(self):
        """History restart par bache, copy ho aur khaali check kuch na jore."""
        self.assertEqual(self.w.history(), [])
        self.w.watch(self.root)
        file = self.root / "a"
        file.write_text("a")
        first = self.w.check()
        file.unlink()
        second = self.w.check()
        self.assertEqual(Watcher(self.state).history(), first + second)
        self.assertEqual(self.w.history(1), second)
        self.assertEqual(self.w.history(0), [])
        self.w.history()[0]["added"].clear()
        self.assertEqual(self.w.history()[0], first[0])
        self.assertEqual(self.w.check(), [])
        self.assertEqual(len(self.w.history()), 2)
        with self.assertRaises(ValueError):
            self.w.history(-1)
        with patch.dict(os.environ, {"VAZIR_WATCH_FILE": str(self.state)}):
            self.assertEqual(MODULE.history(), first + second)

    def test_v3_type_and_pattern_query(self):
        """Type aur glob mil kar sirf chune events dein; state na badle."""
        changed = self.root / "edit.py"
        removed = self.root / "gone.txt"
        changed.write_text("a")
        removed.write_text("a")
        self.w.watch(self.root)
        fresh = self.root / "new.py"
        fresh.write_text("a")
        changed.write_text("longer")
        removed.unlink()
        original = self.w.check()
        before = self.state.read_bytes()
        for kind, key in (("add", "added"), ("change", "modified"), ("delete", "deleted")):
            result = self.w.history(event_type=kind)
            self.assertEqual(len(result), 1)
            self.assertEqual([e["type"] for e in result[0]["events"]], [kind])
            self.assertEqual(result[0][key], original[0][key])
            for other in {"added", "modified", "deleted"} - {key}:
                self.assertEqual(result[0][other], [])
        self.assertEqual(self.w.history(event_type="delete", patterns="*.py"), [])
        self.assertEqual(self.w.history(patterns="*.py")[0]["deleted"], [])
        self.assertEqual(self.w.history(event_type="add", limit=0), [])
        self.assertEqual(self.state.read_bytes(), before)
        self.assertEqual(self.w.history(), original)
        with self.assertRaises(ValueError):
            self.w.history(event_type="rename")

    def test_v3_time_range_and_legacy(self):
        """Dono hudood shamil hon, offset sahi ho aur purani be-waqt history bache."""
        self.w.watch(self.root)
        file = self.root / "a"
        file.write_text("a")
        first = self.w.check()
        self.assertIn("timestamp", first[0])
        file.unlink()
        second = self.w.check()
        data = self.w._load()
        data["history"][0]["timestamp"] = "2026-01-01T00:00:00+00:00"
        data["history"][1]["timestamp"] = "2026-01-02T00:00:00+00:00"
        legacy = dict(first[0])
        legacy.pop("timestamp")
        data["history"].append(legacy)
        self.w._save(data)
        equal = self.w.history(since="2026-01-01T05:30:00+05:30", until="2026-01-01T00:00:00Z")
        self.assertEqual(len(equal), 1)
        self.assertEqual(equal[0]["added"], first[0]["added"])
        self.assertEqual(len(self.w.history(since="2026-01-02")), 1)
        self.assertEqual(len(self.w.history(until="2026-01-01")), 1)
        self.assertEqual(len(self.w.history()), 3)
        self.assertEqual(self.w.history(limit=1), [legacy])
        self.assertEqual(self.w.history(since="2027-01-01"), [])
        for options in ({"since": "nope"}, {"since": 123},
                        {"since": "2026-01-02", "until": "2026-01-01"}):
            with self.assertRaises(ValueError):
                self.w.history(**options)
        self.assertEqual(Watcher(self.state).history(), self.w.history())

    def test_v3_csv_export_and_cli(self):
        """CSV quoting, Unicode, khaali export aur CLI filters round-trip hon."""
        self.assertEqual(list(csv.reader(io.StringIO(self.w.export_csv()))),
                         [["timestamp", "root", "type", "path"]])
        self.w.watch(self.root)
        file = self.root / 'naya,"naam-اردو\nfile.py'
        file.write_text("a")
        self.w.check()
        before = self.state.read_bytes()
        rows = list(csv.DictReader(io.StringIO(self.w.export_csv(event_type="add", patterns="*.py"))))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["path"], str(file))
        self.assertEqual(rows[0]["type"], "add")
        self.assertEqual(rows[0]["root"], str(self.root))
        self.assertTrue(rows[0]["timestamp"])
        command = [sys.executable, str(Path(__file__).with_name("vazir_watch.py")),
                   "--state", str(self.state)]
        out = subprocess.run(command + ["export", "--type", "add", "--since", "2000-01-01",
                                       "--until", "2100-01-01", "--pattern", "*.py"],
                             capture_output=True, text=True, check=True)
        self.assertEqual(list(csv.DictReader(io.StringIO(out.stdout))), rows)
        out = subprocess.run(command + ["history", "--type", "delete"],
                             capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(out.stdout), [])
        with patch.dict(os.environ, {"VAZIR_WATCH_FILE": str(self.state)}):
            self.assertEqual(MODULE.export_csv(), self.w.export_csv())
            self.assertEqual(MODULE.history(event_type="add"), self.w.history(event_type="add"))
        self.assertEqual(self.state.read_bytes(), before)

    def test_cli(self):
        """CLI se register aur check JSON sahi nikle."""
        command = [sys.executable, str(Path(__file__).with_name("vazir_watch.py")),
                   "--state", str(self.state)]
        registered = subprocess.run(command + ["watch", str(self.root)],
                                    capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(registered.stdout)["path"], str(self.root))
        (self.root / "cli").write_text("x")
        checked = subprocess.run(command + ["check"], capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(checked.stdout)[0]["added"], [str(self.root / "cli")])


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]], verbosity=2)
