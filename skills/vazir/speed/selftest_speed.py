"""SPEED v1 ki offline jaanch: python selftest_speed.py --test."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import vazir_speed as speed


def selftest():
    """Aarzi fixtures se waqt, profiling, failure aur hudood jaancho."""
    class Tests(unittest.TestCase):
        """Repo ke doosre modules ya user data ko na chherne wali jaanch."""
        def setUp(self):
            """Har jaanch ka naya profile aur aarzi root ho."""
            speed._last = []
            self.tmp = tempfile.TemporaryDirectory()
            self.addCleanup(self.tmp.cleanup)
            self.root = Path(self.tmp.name)

        def test_time_and_result(self):
            """Kaam ek baar chale aur monotonic waqt wapas mile."""
            calls = []
            def kaam():
                """Jaanch ke liye ek nishan rakho."""
                calls.append(1)
                return {'jawab': 42}
            with patch.object(speed, 'perf_counter', side_effect=[10, 10.25]):
                row = speed.time_it(kaam)
            self.assertEqual(row, {'result': {'jawab': 42}, 'seconds': 0.25})
            self.assertEqual(calls, [1])
            self.assertTrue(any(r['function'] == 'kaam' for r in speed.slow(100)))

        def test_invalid_and_failure(self):
            """Ghalat callable aur kaam ki exception chhup na jaye."""
            with self.assertRaises(TypeError):
                speed.time_it(None)
            def nakaam():
                """Asal failure ki naqal."""
                raise RuntimeError('jaan boojh kar')
            with self.assertRaisesRegex(RuntimeError, 'jaan boojh kar'):
                speed.time_it(nakaam)
            self.assertTrue(any(r['function'] == 'nakaam' for r in speed.slow(100)))
            speed.time_it(lambda: None)
            self.assertFalse(any(r['function'] == 'nakaam' for r in speed.slow(100)))

        def test_slow(self):
            """Khaali profile, sorting, copy aur limit ki jaanch."""
            self.assertEqual(speed.slow(), [])
            speed._last = [dict(file='x', line=1, function='tez', self_seconds=1),
                           dict(file='x', line=2, function='sust', self_seconds=4)]
            rows = speed.slow(1)
            self.assertEqual(rows[0]['function'], 'sust')
            rows[0]['function'] = 'badal'
            self.assertEqual(speed.slow(1)[0]['function'], 'sust')
            for bad in [0, -1, True, 1.5, None]:
                with self.assertRaises(ValueError):
                    speed.slow(bad)

        def test_real_benchmark(self):
            """Asal subprocess mein PASS, FAIL, TIMEOUT aur continuation dekho."""
            scripts = {'a.py': 'import sys; assert sys.argv[1:] == ["--test"]',
                       'b.py': 'raise SystemExit(3)',
                       'c.py': 'import time; time.sleep(5)',
                       'd.py': 'pass'}
            for name, text in scripts.items():
                (self.root / name).write_text(text, encoding='utf-8')
            rows = speed.benchmark(root=self.root, timeout=1)
            self.assertEqual([r['status'] for r in rows], ['PASS', 'FAIL', 'TIMEOUT', 'PASS'])
            self.assertEqual([r['returncode'] for r in rows], [0, 3, None, 0])
            self.assertTrue(all(r['seconds'] >= 0 for r in rows))
            with patch.object(speed.subprocess, 'run', side_effect=OSError):
                self.assertEqual([r['status'] for r in speed.benchmark(root=self.root)], ['ERROR'] * 4)

        def test_selection_and_limits(self):
            """Khaali, duplicate, missing aur bahari raaste jaancho."""
            self.assertEqual(speed.benchmark(root=self.root), [])
            (self.root / 'one.py').write_text('pass', encoding='utf-8')
            self.assertEqual(speed.benchmark([], root=self.root), [])
            rows = speed.benchmark(['one.py', 'one.py'], root=self.root)
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]['module'], 'one.py')
            for bad in [0, -1, True, float('nan'), float('inf'), '1']:
                with self.assertRaises(ValueError):
                    speed.benchmark(root=self.root, timeout=bad)
            with self.assertRaises(TypeError):
                speed.benchmark('one.py', root=self.root)
            with self.assertRaises(FileNotFoundError):
                speed.benchmark(['missing.py'], root=self.root)
            with self.assertRaises((ValueError, FileNotFoundError)):
                speed.benchmark(['../outside.py'], root=self.root)
            (self.root / 'note.txt').write_text('pass', encoding='utf-8')
            with self.assertRaises(ValueError):
                speed.benchmark(['note.txt'], root=self.root)
            try:
                (self.root / 'link.py').symlink_to(self.root / 'one.py')
            except (OSError, NotImplementedError):
                pass
            else:
                with self.assertRaises(ValueError):
                    speed.benchmark(['link.py'], root=self.root)

    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    if not result.wasSuccessful():
        raise AssertionError('SPEED selftests nakaam')
    print('PASS SPEED v1 - raftaar')


if __name__ == '__main__':
    if sys.argv[1:] != ['--test']:
        raise SystemExit('Istemaal: python selftest_speed.py --test')
    selftest()
