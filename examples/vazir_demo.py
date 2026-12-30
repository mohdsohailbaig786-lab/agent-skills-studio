"""Roman Urdu mein Vazir ke mojooda modules ka offline safar.

Usage: python3 examples/vazir_demo.py
       python3 examples/vazir_demo.py --test
Inputs: no user data; fixed, secret-free story and optional --test flag.
Outputs: numbered module results as JSON; --test runs deterministic selftests.
Failures: a failed step stops the demo, prints only its exception category to
stderr and exits 1. No retries or fabricated results. Invalid CLI exits 2.
Network: none; stdlib only. Dimaag is explicitly off even if the environment
opts in. Memory lives in a temporary directory and is removed after each run.
Imports do not run the demo, access files, or change the Dimaag environment.
"""
import argparse
from contextlib import redirect_stderr, redirect_stdout
import importlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch


def load_skills():
    """Resolve sibling modules even when launched outside the repository."""
    root = str(Path(__file__).resolve().parents[1])
    added = root not in sys.path
    if added:
        sys.path.insert(0, root)
    try:
        return {name: importlib.import_module(
            'skills.vazir.' + name + '.vazir_' + name)
            for name in ('dimaag', 'memory', 'planner', 'language', 'knowledge')}
    finally:
        if added:
            sys.path.remove(root)


def run_demo():
    """Run real calls; the routing advice never executes a guessed action."""
    skills = load_skills()
    results = []

    def show_step(module, story, result):
        results.append((module, result))
        print(f'Qadam {len(results)} | {module} | {story}')
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))

    print('Chalo studio ki chhoti tayari karein; sab kuch offline hai.')
    choice = skills['dimaag'].Dimaag(enabled=False).reply(
        'Kal ki tayari yaad rakhni hai')
    show_step('dimaag', 'Pehle mashwara: kis module se kaam hoga?', choice)
    if choice['routing']['skill'] != 'memory':
        raise ValueError('memory ka wazeh mashwara darkar hai')
    print('Mashwara memory hai; agle calls hum wazeh taur par chala rahe hain.')
    with tempfile.TemporaryDirectory(prefix='vazir-demo-') as temporary:
        memory = skills['memory'].Memory(Path(temporary) / 'memory.json')
        note = 'Kal studio mein chhota demo dikhana hai.'
        saved = memory.save('tasks', 'tayari', note)
        show_step('memory.save', 'Yaad mehfooz ki (null API ka return hai).', saved)
        recalled = memory.recall('tasks', 'tayari')
        show_step('memory.recall', 'Wohi yaad wapas mili.', recalled)
        plan = skills['planner'].plan('Yaad parho; Demo tayar karo; Demo dikhao')
        show_step('planner', 'Ab teen qadam ka mansuba bana.', plan)
        analysis = skills['language'].analyze('Aaj ka demo achha hai!')
        show_step('language', 'Ek jumle ka lafzi jaiza liya.', analysis)
        summary = skills['knowledge'].tldr(
            'Demo offline chalta hai. Demo ke liye internet zaroori nahi.')
        show_step('knowledge', 'Chhote note ka TLDR mila.', summary)
    print('Safar mukammal; aarzi yaad saaf ho gayi.')
    return results


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true', help='offline selftests')
    args = parser.parse_args(argv)
    if args.test:
        return 0 if selftest() else 1
    try:
        run_demo()
    except Exception as exc:
        print('Demo nakaam: ' + type(exc).__name__ +
              '; agla qadam nahi chala.', file=sys.stderr)
        return 1
    return 0


def selftest():
    """Check real output, messy inputs, missing memory and a failed step."""
    skills = load_skills()

    class DemoTests(unittest.TestCase):
        def test_story(self):
            output = io.StringIO()
            with patch.object(skills['dimaag'], 'send',
                              side_effect=AssertionError('network forbidden')) as send:
                with patch.dict('os.environ', {'VAZIR_DIMAAG_ENABLED': '1'}):
                    with redirect_stdout(output):
                        rows = run_demo()
                send.assert_not_called()
            self.assertEqual([name for name, _ in rows], [
                'dimaag', 'memory.save', 'memory.recall', 'planner',
                'language', 'knowledge'])
            self.assertEqual(rows[0][1]['source'], 'core')
            self.assertEqual(rows[0][1]['routing']['skill'], 'memory')
            self.assertIn('off', rows[0][1]['status'])
            self.assertIsNone(rows[1][1])
            self.assertEqual(rows[2][1], 'Kal studio mein chhota demo dikhana hai.')
            self.assertEqual(len(rows[3][1]['tasks']), 3)
            self.assertTrue(rows[4][1]['tokens'])
            self.assertIn(rows[5][1], (
                'Demo offline chalta hai.',
                'Demo ke liye internet zaroori nahi.'))
            lines = output.getvalue().splitlines()
            for index, (module, result) in enumerate(rows, 1):
                header = next(i for i, line in enumerate(lines)
                              if line.startswith(f'Qadam {index} | {module} |'))
                self.assertEqual(json.loads(lines[header + 1]), result)
            self.assertIn('Safar mukammal', output.getvalue())

        def test_messy_and_invalid(self):
            brain = skills['dimaag'].Dimaag(enabled=False)
            self.assertEqual(brain.reply('  YAAD!?  ')['routing']['skill'], 'memory')
            for question in ('yaad aur plan', '???'):
                self.assertTrue(brain.reply(question)['routing']['needs_clarification'])
            with self.assertRaises(ValueError):
                brain.reply(' \n ')
            self.assertEqual(len(skills['planner'].plan(
                '  Yaad parho ; ;\n Demo dikhao  ')['tasks']), 2)
            with self.assertRaises(ValueError):
                skills['planner'].plan(' ')
            self.assertEqual(skills['language'].analyze('')['tokens'], [])
            with self.assertRaises(TypeError):
                skills['language'].analyze(None)
            self.assertEqual(skills['knowledge'].tldr(''), '')
            with self.assertRaises(ValueError):
                skills['knowledge'].tldr(42)
            with tempfile.TemporaryDirectory() as temporary:
                memory = skills['memory'].Memory(Path(temporary) / 'memory.json')
                with self.assertRaises(KeyError):
                    memory.recall('tasks', 'missing')
                with self.assertRaises(ValueError):
                    memory.save('invalid', 'key', 'value')

        def test_failure_stops_story(self):
            output, errors = io.StringIO(), io.StringIO()
            with patch.object(skills['planner'], 'plan',
                              side_effect=ValueError('private-detail')):
                with redirect_stdout(output), redirect_stderr(errors):
                    self.assertEqual(main([]), 1)
            self.assertIn('Qadam 3 | memory.recall', output.getvalue())
            self.assertNotIn('Qadam 4', output.getvalue())
            self.assertNotIn('Safar mukammal', output.getvalue())
            self.assertIn('Demo nakaam: ValueError', errors.getvalue())
            self.assertNotIn('private-detail', errors.getvalue())

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(DemoTests)
    return unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful()


if __name__ == '__main__':
    raise SystemExit(main())
    
