"""REMOTE ke offline regression tests; seedha ya --test ke saath chalao."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from vazir_remote import Remote, status


class RemoteTests(unittest.TestCase):
    """Asli local subprocess aur arzi folders se rawayya jaancho."""

    def setUp(self):
        """Har test ko alag arzi queue do."""
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.worker = Remote(self.temp.name)

    def put(self, name, spec):
        """Mukammal command JSON queue mein rakho."""
        (self.worker.commands / (name + ".json")).write_text(json.dumps(spec), encoding="utf-8")

    def test_success_restart_and_new_arrival(self):
        """Naya kaam chale aur restart par dobara na chale."""
        self.put("one", {"argv": [sys.executable, "-c", "print('sitara')"]})
        self.assertEqual(status(self.temp.name)["pending"], ["one"])
        result = self.worker.run_once()[0]
        self.assertEqual((result["returncode"], result["stdout"]), (0, "sitara\n"))
        saved = json.loads((self.worker.results / "one.json").read_text())
        self.assertEqual(saved, result)
        self.assertEqual(Remote(self.temp.name).run_once(), [])
        self.put("two", {"argv": [sys.executable, "-c", "print('new')"]})
        self.assertEqual(len(self.worker.run_once()), 1)
        self.assertEqual(self.worker.status()["complete"], ["one", "two"])

    def test_failures(self):
        """Ghalat JSON, argv, timeout aur missing executable mehfooz report hon."""
        (self.worker.commands / "bad.json").write_text("{", encoding="utf-8")
        for name, spec in (("argv", {"argv": "echo no"}),
                           ("timeout", {"argv": ["x"], "timeout": -1}),
                           ("missing", {"argv": [str(self.worker.root / "no-such-program")]})):
            self.put(name, spec)
        results = self.worker.run_once()
        self.assertEqual(len(results), 4)
        self.assertTrue(all(r["state"] == "error" for r in results))
        self.assertEqual(self.worker.status()["pending"], [])

    def test_exit_and_timeout(self):
        """Nonzero exit aur waqt khatam hona alag report hon."""
        self.put("exit", {"argv": [sys.executable, "-c", "import sys; print('oops', file=sys.stderr); sys.exit(7)"]})
        self.put("slow", {"argv": [sys.executable, "-c", "import time; time.sleep(2)"], "timeout": 0.1})
        results = {r["id"]: r for r in self.worker.run_once()}
        self.assertEqual(results["exit"]["returncode"], 7)
        self.assertIn("oops", results["exit"]["stderr"])
        self.assertEqual(results["slow"]["state"], "timeout")

    def test_claim_and_partial_files(self):
        """Adhoori files nazarandaz hon; claimed command dobara na chale."""
        (self.worker.commands / "upload.tmp").write_text("{", encoding="utf-8")
        self.put("claimed", {"argv": [sys.executable, "-c", "raise Exception()"]})
        (self.worker.claims / "claimed.json").mkdir()
        self.assertEqual(self.worker.status()["running"], ["claimed"])
        self.assertEqual(self.worker.run_once(), [])

    def test_shell_false_and_output_limit(self):
        """Shell nishan literal rahen aur bara output truncate ho."""
        self.put("literal", {"argv": [sys.executable, "-c", "import sys; print(sys.argv[1])", "; echo unsafe"]})
        self.put("large", {"argv": [sys.executable, "-c", "print('x' * 70000)"]})
        results = {r["id"]: r for r in self.worker.run_once()}
        self.assertEqual(results["literal"]["stdout"], "; echo unsafe\n")
        self.assertTrue(results["large"]["stdout_truncated"])
        self.assertEqual(len(results["large"]["stdout"]), 65536)

    def test_cli_status(self):
        """CLI bhi isi queue ka status JSON de."""
        result = subprocess.run([sys.executable, str(Path(__file__).with_name("vazir_remote.py")),
                                 "--root", self.temp.name, "--status"],
                                capture_output=True, text=True, timeout=5)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["pending"], [])


def run_tests():
    """Tamam tests chala kar CI wala exit code do."""
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(RemoteTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(run_tests())
