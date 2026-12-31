"""Scheduler ke offline selftests; asli tasks aur dusre modules ko nahin chherte."""
import datetime
import importlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import vazir_scheduler as scheduler




class SchedulerTests(unittest.TestCase):
    """Alag temporary file mein API aur CLI jaancho."""


    def setUp(self):
        """Har test ke liye saaf store tayyar karo."""
        self.temp = tempfile.TemporaryDirectory()
        self.old = scheduler.STORE
        scheduler.STORE = Path(self.temp.name) / "tasks.json"
        self.past = "2000-01-01T00:00:00+00:00"
        self.future = "2999-01-01T00:00:00+00:00"
        self.command = [sys.executable, "-c", "pass"]


    def tearDown(self):
        """Asal setting wapas karo aur temporary cheezen hatao."""
        scheduler.STORE = self.old
        self.temp.cleanup()


    def test_add_list_cancel(self):
        """IDs dobara istemal na hon aur cancel sirf pending par chale."""
        self.assertEqual(scheduler.list(), [])
        later = scheduler.add(self.future, self.command)
        first = scheduler.add(self.past, self.command)
        self.assertEqual([t["id"] for t in scheduler.list()], [first, later])
        self.assertTrue(scheduler.cancel(first))
        self.assertFalse(scheduler.cancel(first))
        self.assertFalse(scheduler.cancel("1"))
        self.assertFalse(scheduler.cancel(999))
        self.assertEqual(scheduler.add(self.future, self.command), 3)
        self.assertEqual(scheduler.run_due(), [])


    def test_restart_and_execution(self):
        """Naye process ko saved task mile aur task do baar na chale."""
        marker = Path(self.temp.name) / "marker.txt"
        command = [sys.executable, "-c", "from pathlib import Path; Path(" + repr(str(marker)) + ").write_text('ok')"]
        ident = scheduler.add(self.past, command)
        path = scheduler.STORE
        importlib.reload(scheduler)
        scheduler.STORE = path
        rows = scheduler.run_due()
        self.assertEqual(rows[0]["id"], ident)
        self.assertEqual(rows[0]["status"], "done")
        self.assertEqual(marker.read_text(), "ok")
        self.assertEqual(scheduler.run_due(), [])
        result = subprocess.run([sys.executable, scheduler.__file__, "--store", str(path), "list"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)[0]["status"], "done")
        self.assertFalse(scheduler.cancel(ident))


    def test_due_order_and_future(self):
        """Due tasks tarteeb se aur future tasks abhi na chalein."""
        scheduler.add(self.future, self.command)
        second = scheduler.add("2001-01-01T00:00:00Z", self.command)
        first = scheduler.add(self.past, self.command)
        self.assertEqual([t["id"] for t in scheduler.run_due()], [first, second])
        self.assertEqual(scheduler.list()[-1]["status"], "pending")


    def test_timezone_and_boundary(self):
        """Offset aur bilkul due waqt ka muqabla theek ho."""
        self.assertEqual(scheduler._waqt("2000-01-01T05:30:00+05:30"), scheduler._waqt(self.past))
        fixed = scheduler._waqt(self.past)
        scheduler.add(fixed, self.command)
        class Frozen(datetime.datetime):
            @classmethod
            def now(cls, tz=None):
                """Test ka waqt ek jaga roko."""
                return fixed
        with patch.object(scheduler.datetime, "datetime", Frozen):
            self.assertEqual(len(scheduler.run_due()), 1)


    def test_failures_continue(self):
        """Missing command aur nonzero exit ke baad bhi agla task chale."""
        scheduler.add(self.past, [str(Path(self.temp.name) / "missing")])
        scheduler.add(self.past, [sys.executable, "-c", "raise SystemExit(7)"])
        scheduler.add(self.past, self.command)
        rows = scheduler.run_due()
        self.assertEqual([t["status"] for t in rows], ["failed", "failed", "done"])
        self.assertEqual(rows[1]["returncode"], 7)
        self.assertEqual(scheduler.run_due(), [])


    def test_timeout(self):
        """Lamba command timeout ke baad failed ho."""
        scheduler.add(self.past, self.command)
        with patch.object(scheduler.subprocess, "run", side_effect=subprocess.TimeoutExpired("test", 30)):
            self.assertEqual(scheduler.run_due()[0]["status"], "failed")


    def test_invalid_input(self):
        """Ghalat input store paida na kare."""
        for when, command in [("bad", self.command), (3, self.command), (self.past, []), (self.past, ""), (self.past, [3]), (self.past, ["bad\0arg"])]:
            with self.assertRaises(ValueError):
                scheduler.add(when, command)
        self.assertFalse(scheduler.STORE.exists())


    def test_corrupt_store_preserved(self):
        """Kharab JSON ko likh kar zaya na karo."""
        for content in ["{broken", '{}', '{"version":1,"next_id":1,"tasks":[{}]}']:
            scheduler.STORE.write_text(content)
            with self.assertRaises((ValueError, KeyError, TypeError)):
                scheduler.add(self.past, self.command)
            self.assertEqual(scheduler.STORE.read_text(), content)


    def test_running_not_replayed(self):
        """Crash ke baad running task khud dobara na chale."""
        scheduler.add(self.past, self.command)
        data = scheduler._load()
        data["tasks"][0]["status"] = "running"
        scheduler._save(data)
        self.assertEqual(scheduler.run_due(), [])
        self.assertEqual(scheduler.list()[0]["status"], "running")


    def test_no_shell_and_detached_list(self):
        """Shell operators sirf arguments hon aur list ki copy alag ho."""
        scheduler.add(self.past, 'echo "salam duniya" ; nope')
        rows = scheduler.list()
        self.assertEqual(rows[0]["command"], ["echo", "salam duniya", ";", "nope"])
        rows[0]["status"] = "cancelled"
        self.assertEqual(scheduler.list()[0]["status"], "pending")
        with patch.object(scheduler.subprocess, "run", return_value=subprocess.CompletedProcess([], 0)) as run:
            scheduler.run_due()
            self.assertIs(run.call_args.kwargs["shell"], False)


    def test_cli(self):
        """CLI se add, cancel aur run-due JSON dein."""
        prefix = [sys.executable, scheduler.__file__, "--store", str(scheduler.STORE)]
        result = subprocess.run(prefix + ["add", self.past] + self.command, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        ident = json.loads(result.stdout)
        result = subprocess.run(prefix + ["cancel", str(ident)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(json.loads(result.stdout))
        result = subprocess.run(prefix + ["run-due"], capture_output=True, text=True)
        self.assertEqual(json.loads(result.stdout), [])


    def test_repeat_and_weekdays(self):
        """Roz aur hafte ke din sahi offset aur agla waqt rakhein."""
        scheduler.add("2000-01-01T05:30:00+05:30", self.command, repeat="daily")
        task = scheduler.list()[0]
        self.assertEqual(task["repeat_offset"], 19800)
        now = scheduler._waqt("2000-01-03T00:00:00Z")
        self.assertEqual(scheduler._advance(task, now), "2000-01-04T00:00:00+00:00")
        task["repeat"] = [0, 2]
        self.assertEqual(scheduler._advance(task, now), "2000-01-05T00:00:00+00:00")
        self.assertTrue(scheduler.cancel(task["id"]))

    def test_catch_up_once_after_restart(self):
        """Band computer ke baad har pending kaam ek baar chale."""
        once = scheduler.add(self.past, self.command)
        repeat = scheduler.add(self.past, self.command, repeat="daily")
        path = scheduler.STORE
        importlib.reload(scheduler)
        scheduler.STORE = path
        rows = scheduler.run_due()
        self.assertEqual([row["id"] for row in rows], [once, repeat])
        self.assertEqual([row["status"] for row in rows], ["done", "done"])
        task = next(row for row in scheduler.list() if row["id"] == repeat)
        self.assertEqual(task["status"], "pending")
        self.assertGreater(scheduler._waqt(task["waqt"]), datetime.datetime.now(datetime.timezone.utc))
        self.assertEqual(scheduler.run_due(), [])

    def test_priority_and_next_due(self):
        """Due mein bari priority pehle; future mein asal waqt pehle."""
        self.assertIsNone(scheduler.next_due())
        later = scheduler.add(self.future, self.command, priority=100)
        low = scheduler.add(self.past, self.command, priority=-1)
        high = scheduler.add("2001-01-01T00:00:00Z", self.command, priority=5)
        tie = scheduler.add("2001-01-01T00:00:00Z", self.command, priority=5)
        self.assertEqual(scheduler.next_due()["id"], high)
        self.assertEqual([row["id"] for row in scheduler.run_due()], [high, tie, low])
        self.assertEqual(scheduler.next_due()["id"], later)
        self.assertEqual(scheduler.next_due()["waqt"], scheduler._waqt(self.future).isoformat())
        scheduler.cancel(later)
        self.assertIsNone(scheduler.next_due())

    def test_v2_validation_and_failed_repeat(self):
        """Ghalat rules na likhein aur failed repeat ka agla daur bache."""
        for rule in [[], [7], [True], "weekly", 1]:
            with self.assertRaises(ValueError):
                scheduler.add(self.past, self.command, repeat=rule)
        for priority in [True, "3", 1.5]:
            with self.assertRaises(ValueError):
                scheduler.add(self.past, self.command, priority=priority)
        self.assertFalse(scheduler.STORE.exists())
        scheduler.add(self.past, ["missing-vazir-test-command"], repeat=[0, 2, 4])
        self.assertEqual(scheduler.run_due()[0]["status"], "failed")
        self.assertEqual(scheduler.list()[0]["status"], "pending")
        self.assertEqual(scheduler.list()[0]["last_status"], "failed")



def run_tests():
    """Tamam selftests chala kar exit status do."""
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(SchedulerTests))
    return 0 if result.wasSuccessful() else 1




if __name__ == "__main__":
    sys.exit(run_tests())
