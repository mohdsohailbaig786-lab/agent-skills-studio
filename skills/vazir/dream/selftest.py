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




def selftest():
    """Tamam DREAM imtehan chala kar sach ya jhoot de."""
    return unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(DreamTests)).wasSuccessful()




if __name__ == "__main__":
    sys.exit(0 if selftest() else 1)
