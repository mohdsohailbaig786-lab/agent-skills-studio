"""LEARN ke offline imtihaan; asal yaad-dasht ko nahin chherte."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('learn_under_test', Path(__file__).with_name('vazir_learn.py'))
learn = importlib.util.module_from_spec(spec)
spec.loader.exec_module(learn)


class LearnTests(unittest.TestCase):
    """Har imtihaan apni aarzi JSON file istemaal karta hai."""

    def setUp(self):
        """Naya aarzi folder banao."""
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / 'nested' / 'learn.json'

    def test_extract_and_recall(self):
        """Naam, jagah aur tareekh seekh kar dobara parho."""
        added = learn.note('Mera naam: Ali Khan; jagah: Lahore; mulaqat 2027-01-05.', self.path)
        self.assertEqual(len(added), 3)
        self.assertEqual(learn.recall('naam', self.path)[0]['text'], 'Ali Khan')
        self.assertEqual(learn.recall('place Lahore', self.path)[0]['tags'], ['jagah'])
        self.assertEqual(learn.recall('date', self.path)[0]['text'], '2027-01-05')
        self.assertEqual(len(json.loads(self.path.read_text())['facts']), 3)
        self.assertEqual(learn.recall('missing', self.path), [])

    def test_duplicates_no_write(self):
        """Case aur faaslay badlein tab bhi file dobara na likho."""
        learn.note('name: Ali   Khan; name: ALI KHAN', self.path)
        before = self.path.read_bytes(), self.path.stat().st_mtime_ns
        self.assertEqual(learn.note('name: ali khan', self.path), [])
        self.assertEqual(before, (self.path.read_bytes(), self.path.stat().st_mtime_ns))
        self.assertEqual(len(learn.recall('', self.path)), 1)
        learn.note('place: Ali Khan', self.path)
        self.assertEqual(len(learn.recall('', self.path)), 2)

    def test_dates_and_labels(self):
        """Ghalat tareekh chhoro aur aik tareekh ko aik hi rakho."""
        learn.note('naam hai Sara aur jagah hai New Delhi. 05/01/2027 2027-01-05 31/02/2027', self.path)
        self.assertEqual(len(learn.recall('', self.path)), 3)
        self.assertEqual(learn.recall('name', self.path)[0]['text'], 'Sara')
        self.assertEqual(learn.recall('jagah', self.path)[0]['text'], 'New Delhi')

    def test_empty_and_types(self):
        """Khaali aur be-pattern matn koi file nahin banate."""
        self.assertEqual(learn.note('aam guftagu', self.path), [])
        self.assertEqual(learn.recall('', self.path), [])
        self.assertFalse(self.path.exists())
        for bad in (None, 5, [], {}):
            with self.assertRaises(TypeError):
                learn.note(bad, self.path)
            with self.assertRaises(TypeError):
                learn.recall(bad, self.path)

    def test_unicode(self):
        """Unicode maloomat JSON mein salamat rakho."""
        learn.note('name: \u0639\u0644\u06cc; city: \u0644\u0627\u06c1\u0648\u0631', self.path)
        self.assertEqual(len(learn.recall('', self.path)), 2)
        self.assertEqual(learn.recall('naam', self.path)[0]['text'], '\u0639\u0644\u06cc')

    def test_corruption_preserved(self):
        """Kharab JSON ko khamoshi se overwrite mat karo."""
        self.path.parent.mkdir(parents=True)
        for raw in ('{', '[]', '{"version":2,"facts":[]}', '{"version":1,"facts":[{}]}'):
            self.path.write_text(raw)
            with self.assertRaises(ValueError):
                learn.note('name: Sara', self.path)
            self.assertEqual(self.path.read_text(), raw)

    def test_cli_persistence(self):
        """Alag process mein bhi seekhi maloomat milni chahiye."""
        command = [sys.executable, str(Path(__file__).with_name('vazir_learn.py')), '--path', str(self.path)]
        result = subprocess.run(command + ['note', 'name: Sara'], capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        result = subprocess.run(command + ['recall', 'Sara'], capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)[0]['text'], 'Sara')


def run_tests():
    """Tamam imtihaan chalao aur nakaami par exit code aik do."""
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(LearnTests))
    if not result.wasSuccessful():
        raise SystemExit(1)


if __name__ == '__main__':
    run_tests()
