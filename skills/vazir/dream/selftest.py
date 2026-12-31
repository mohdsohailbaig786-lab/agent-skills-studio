"""DREAM ke arzi aur offline imtehan; asal yaadein nahin chhoote."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from unittest.mock import patch


_spec = importlib.util.spec_from_file_location("dream_under_test", Path(__file__).with_name("vazir_dream.py"))
dream = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dream)




class DreamTests(unittest.TestCase):
    """Khulasa, sabaq, input aur disk ki hifazat jaanche."""


    def setUp(self):
        """Har imtehan ke liye alag file rakhe."""
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.memory = self.root / "memory.json"
        self.log = self.root / "dream_log.md"
        self.env = patch.dict(os.environ, {"VAZIR_DREAM_MEMORY": str(self.memory), "VAZIR_DREAM_LOG": str(self.log)})
        self.env.start()
        self.addCleanup(self.env.stop)
        self.day = dream._today()
        self.at = datetime.fromisoformat(self.day).replace(tzinfo=timezone.utc).timestamp()


    def write(self, data):
        """Sirf arzi snapshot banaye."""
        self.memory.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")


    def fixture(self):
        """Aaj aur purane kaam ka namoona de."""
        return {"tasks": {"qa": "selftest failed: Unicode اردو", "old": "purana kaam"},
                "preferences": {"lang": "Roman Urdu"}, "conversations": {},
                "_saved": {"tasks": {"qa": self.at, "old": self.at - 86400},
                           "preferences": {"lang": self.at}}}


    def test_v3_tags(self):
        """Tags case aur dohrayi saaf hon; ghalat tags kuch na likhein."""
        self.write(self.fixture())
        dream.summarize_day(self.day, tags=[" Work ", "WORK", "اردو"])
        self.assertEqual(["work", "اردو"], dream.search_dreams(tag="WORK")[0]["tags"])
        before = self.log.read_bytes()
        for tags in ([1], [""], ["x" * 81], 5):
            with self.assertRaises(ValueError):
                dream.summarize_day(self.day, tags=tags)
        self.assertEqual(before, self.log.read_bytes())

    def test_v3_search(self):
        """Keyword, poora tag aur dono shartein mil kar kaam karein."""
        self.assertEqual([], dream.search_dreams("x"))
        self.write(self.fixture())
        dream.summarize_day(self.day, tags=["Testing"])
        dream.improve_notes()
        before = self.log.read_bytes()
        self.assertEqual(1, len(dream.search_dreams("UNICODE", tag="testing")))
        self.assertEqual([], dream.search_dreams(tag="test"))
        self.assertEqual([], dream.search_dreams("missing", tag="testing"))
        self.assertEqual(before, self.log.read_bytes())

    def test_v3_recurring(self):
        """Aik din ki do naqal nahin; do din ka aik khwab recurring hai."""
        self.write({"tasks": {"a": "Fly   Home!"}, "_saved": {"tasks": {"a": self.at}}})
        dream.summarize_day(self.day)
        dream.summarize_day(self.day)
        self.assertEqual([], dream.recurring_dreams())
        other = datetime.fromtimestamp(self.at - 86400, timezone.utc).date().isoformat()
        self.write({"tasks": {"b": "fly home"}, "_saved": {"tasks": {"b": self.at - 86400}}})
        dream.summarize_day(other)
        before = self.log.read_bytes()
        groups = dream.recurring_dreams()
        self.assertEqual(1, len(groups))
        self.assertEqual(2, groups[0]["count"])
        self.assertEqual(sorted([other, self.day]), groups[0]["dates"])
        self.assertEqual([], dream.recurring_dreams(3))
        self.assertEqual(before, self.log.read_bytes())
        with self.assertRaises(ValueError):
            dream.recurring_dreams(True)

    def test_v3_purana(self):
        """Purana khulasa byte barabar rahe aur bina tags talash bhi ho."""
        self.write({"tasks": {"a": "pehla"}, "_saved": {"tasks": {"a": self.at}}})
        result = dream.summarize_day(self.day)
        self.assertEqual(f"## {self.day} | Raat ka khulasa\nYaadein: 0; kaam: 1.\n- tasks/a: pehla", result)
        self.assertEqual(result, dream.recall_summary(self.day))
        self.assertEqual([], dream.search_dreams("pehla")[0]["tags"])
        self.assertEqual([], dream.recurring_dreams())

    def test_v2_khulasa(self):
        """Module ke qadam aur unka nateeja mukhtasar nazar aaye."""
        self.write({"modules": {"run": {"module": "planner", "steps": [
            {"action": "plan banao", "status": "done"}, "test chalao"]}},
            "_saved": {"modules": {"run": self.at}}})
        result = dream.summarize_day(self.day)
        self.assertIn("planner: 2 qadam; plan banao (done); test chalao", result)

    def test_v2_importance(self):
        """Purana magar aham record pehle aaye aur hadd mein bhi bache."""
        tasks = {str(i): "aam" for i in range(6)}
        tasks["urgent"] = {"priority": "high", "steps": ["zaroori"]}
        stamps = {str(i): self.at + i + 1 for i in range(6)}
        stamps["urgent"] = self.at
        self.write({"tasks": tasks, "_saved": {"tasks": stamps}})
        result = dream.summarize_day(self.day)
        self.assertIn("tasks/urgent", result.splitlines()[2])
        self.assertIn("Mazeed 2", result)
        self.assertGreater(dream._importance(("x", "y", {"importance": 5}, 0)), 3)

    def test_v2_save_and_recall(self):
        """Nayi process bhi log se aakhri khulasa yaad kar sake."""
        self.assertEqual("", dream.recall_summary(self.day))
        self.write(self.fixture())
        first = dream.summarize_day(self.day)
        dream.improve_notes()
        self.assertEqual(first, dream.recall_summary(self.day))
        data = self.fixture()
        data["tasks"]["qa"] = "naya nateeja"
        self.write(data)
        second = dream.summarize_day(self.day)
        result = subprocess.run([sys.executable, "-c",
            "import runpy; m=runpy.run_path(" + repr(str(Path(dream.__file__))) + "); print(m['recall_summary'](" + repr(self.day) + "))"],
            capture_output=True, text=True)
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(second, result.stdout.rstrip())
        self.assertTrue(self.log.read_text(encoding="utf-8").startswith(first))

    def test_v2_purana(self):
        """Bina naye fields ke v1 ki waqt tarteeb aur matn wahi rahe."""
        self.write({"tasks": {"a": "pehla", "b": "doosra"},
                    "_saved": {"tasks": {"a": self.at, "b": self.at + 1}}})
        result = dream.summarize_day(self.day)
        self.assertEqual([f"## {self.day} | Raat ka khulasa", "Yaadein: 0; kaam: 2.",
                          "- tasks/b: doosra", "- tasks/a: pehla"], result.splitlines())


    def test_summary_and_source_unchanged(self):
        self.write(self.fixture())
        before = self.memory.read_bytes()
        result = dream.summarize_day(self.day)
        self.assertIn("Yaadein: 1; kaam: 1", result)
        self.assertIn("اردو", result)
        self.assertNotIn("purana kaam", result)
        self.assertEqual(before, self.memory.read_bytes())
        self.assertEqual(result + "\n\n", self.log.read_text(encoding="utf-8"))


    def test_notes_grounded_and_append(self):
        self.write(self.fixture())
        first = dream.summarize_day(self.day)
        result = dream.improve_notes()
        self.assertIn("regression test", result)
        self.assertEqual(3, sum(line.startswith("- ") for line in result.splitlines()))
        self.assertTrue(self.log.read_text(encoding="utf-8").startswith(first))


    def test_missing_and_unknown_dates(self):
        self.assertIn("nahin mila", dream.summarize_day(self.day))
        self.write({"tasks": {"legacy": "ghalti"}})
        self.assertIn("nahin mila", dream.summarize_day(self.day))
        self.assertIn("Koi wazeh ghalti", dream.improve_notes())


    def test_invalid_dates_no_write(self):
        for value in ("2026-02-30", "20261230", "2026-1-01", "../x", None, 1):
            with self.subTest(value=value), self.assertRaises(ValueError):
                dream.summarize_day(value)
        self.assertFalse(self.log.exists())


    def test_bad_json_no_write(self):
        self.memory.write_text("{", encoding="utf-8")
        with self.assertRaises(ValueError):
            dream.summarize_day(self.day)
        self.assertFalse(self.log.exists())


    def test_bad_metadata(self):
        for data in ([], {"_saved": []}, {"_saved": {"tasks": {"a": True}}, "tasks": {"a": "x"}}):
            self.write(data)
            with self.assertRaises(ValueError):
                dream.summarize_day(self.day)


    def test_expired_and_pinned(self):
        data = self.fixture()
        data["_expires"] = {"tasks": {"qa": 1}}
        self.write(data)
        self.assertNotIn("selftest failed", dream.summarize_day(self.day))
        data["_pinned"] = {"tasks": {"qa": True}}
        self.write(data)
        self.assertIn("selftest failed", dream.summarize_day(self.day))


    def test_bounded_and_single_line(self):
        data = {"tasks": {str(i): "hello\n## forged " + "x" * 500 for i in range(10)},
                "_saved": {"tasks": {str(i): self.at for i in range(10)}}}
        self.write(data)
        result = dream.summarize_day(self.day)
        self.assertIn("Mazeed 5", result)
        self.assertLess(len(result), 1600)
        self.assertEqual(1, sum(x.startswith("##") for x in result.splitlines()))


    def test_log_cannot_replace_source(self):
        self.write(self.fixture())
        before = self.memory.read_bytes()
        with patch.dict(os.environ, {"VAZIR_DREAM_LOG": str(self.memory)}), self.assertRaises(ValueError):
            dream.summarize_day(self.day)
        self.assertEqual(before, self.memory.read_bytes())


    def test_disk_error_propagates(self):
        with patch.dict(os.environ, {"VAZIR_DREAM_LOG": str(self.root)}), self.assertRaises(OSError):
            dream.summarize_day(self.day)


    def test_cli(self):
        self.write(self.fixture())
        result = subprocess.run([sys.executable, str(Path(dream.__file__)), "--date", self.day, "--improve"], capture_output=True, text=True)
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("Kal ke liye sabaq", result.stdout)


    def test_import_no_write(self):
        result = subprocess.run([sys.executable, "-c", "import runpy; runpy.run_path(" + repr(str(Path(dream.__file__))) + ")"], capture_output=True, text=True)
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertFalse(self.log.exists())





    def test_v4_review_calendar(self):
        """Latest daily entry, leap day, tag exclusion and gaps stay distinct."""
        self.log.write_text(
            '## 2024-02-28 | Raat ka khulasa\nYaadein: 1; kaam: 0.\nTags: ["old"]\n- a/b: old\n\n'
            '## 2024-02-28 | Raat ka khulasa\nYaadein: 1; kaam: 0.\nTags: ["work"]\n- a/b: latest\n\n'
            '## 2024-02-29 | Raat ka khulasa\nYaadein: 0; kaam: 0.\n\n', encoding="utf-8")
        before = self.log.read_bytes()
        report = dream.review_calendar("2024-02-28", "2024-03-01", " WORK ")
        self.assertEqual([row["status"] for row in report["days"]], ["saved", "filtered", "missing"])
        self.assertIn("latest", report["days"][0]["summary"])
        self.assertNotIn("old", report["days"][0]["summary"])
        self.assertEqual((report["saved_days"], report["missing_days"], report["filtered_days"]), (1, 1, 1))
        self.assertEqual(dream.review_calendar("2024-02-29", "2024-02-29")["saved_days"], 1)
        self.assertEqual(self.log.read_bytes(), before)
        self.assertFalse(self.memory.exists())

    def test_v4_review_validation_and_cli(self):
        self.assertEqual(dream.review_calendar("2024-01-01", "2024-12-31")["missing_days"], 366)
        self.assertFalse(self.log.exists())
        for start, end in (("2024-02-30", "2024-03-01"), ("2024-03-02", "2024-03-01"),
                           ("2024-01-01", "2025-01-01"), (None, "2024-03-01")):
            with self.assertRaises(ValueError):
                dream.review_calendar(start, end)
        with self.assertRaises(ValueError):
            dream.review_calendar("2024-01-01", "2024-01-01", [7])
        cmd = [sys.executable, str(Path(dream.__file__)), "--review-start", "2024-01-01",
               "--review-end", "2024-01-02"]
        result = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["missing_days"], 2)
        result = subprocess.run(cmd + ["--date", self.day], capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.log.exists())


    def test_v5_review_gaps(self):
        """Inclusive leap-day gaps reuse the calendar; filtered dates break gaps."""
        self.log.write_text(
            '## 2024-02-28 | Raat ka khulasa\nYaadein: 1; kaam: 0.\nTags: ["work"]\n\n'
            '## 2024-03-02 | Raat ka khulasa\nYaadein: 1; kaam: 0.\nTags: ["home"]\n\n', encoding="utf-8")
        before = self.log.read_bytes()
        result = dream.review_gaps("2024-02-27", "2024-03-03", "work")
        self.assertEqual(result["gaps"], [
            {"start": "2024-02-27", "end": "2024-02-27", "days": 1},
            {"start": "2024-02-29", "end": "2024-03-01", "days": 2},
            {"start": "2024-03-03", "end": "2024-03-03", "days": 1}])
        self.assertEqual((result["saved_days"], result["filtered_days"],
                          result["missing_days"], result["longest_gap"]), (1, 1, 4, 2))
        self.assertEqual(dream.review_gaps("2024-02-28", "2024-02-28")["gaps"], [])
        self.assertEqual(dream.review_gaps("2024-03-02", "2024-03-02", "work")["longest_gap"], 0)
        self.assertEqual(self.log.read_bytes(), before)
        for start, end in (("bad", "2024-01-01"), ("2024-01-02", "2024-01-01"),
                           ("2024-01-01", "2025-01-01")):
            with self.assertRaises(ValueError):
                dream.review_gaps(start, end)
        self.log.unlink()
        empty = dream.review_gaps("2024-01-01", "2024-12-31")
        self.assertEqual(empty["longest_gap"], 366)
        self.assertEqual(len(empty["gaps"]), 1)
        self.assertFalse(self.log.exists())

    def test_v5_gaps_cli(self):
        result = subprocess.run([sys.executable, str(Path(dream.__file__)),
                                 "--review-start", "2024-02-28", "--review-end", "2024-03-01",
                                 "--review-gaps"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["longest_gap"], 3)
        self.assertFalse(self.log.exists())
        invalid = subprocess.run([sys.executable, str(Path(dream.__file__)), "--review-gaps"],
                                 capture_output=True, text=True)
        self.assertNotEqual(invalid.returncode, 0)
        self.assertFalse(self.log.exists())


def selftest():
    """Tamam DREAM imtehan chala kar sach ya jhoot de."""
    return unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(DreamTests)).wasSuccessful()




if __name__ == "__main__":
    sys.exit(0 if selftest() else 1)
