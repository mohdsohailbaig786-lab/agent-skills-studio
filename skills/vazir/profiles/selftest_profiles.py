"""PROFILES v1 ki offline jaanch: python selftest_profiles.py --test."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


def run_tests():
    """Asli user data ko chhuye baghair har bunyadi rawayya jaanchein."""
    class ProfilesTests(unittest.TestCase):
        """Har jaanch ka apna aarzi data folder hai."""
        def setUp(self):
            """Naya module aur khaali folder tayyar karein."""
            self.tmp = tempfile.TemporaryDirectory()
            self.addCleanup(self.tmp.cleanup)
            env = patch.dict(os.environ, {'VAZIR_PROFILES_DIR': self.tmp.name})
            env.start()
            self.addCleanup(env.stop)
            source = Path(__file__).with_name('vazir_profiles.py')
            spec = importlib.util.spec_from_file_location('profiles_under_test', source)
            self.p = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(self.p)

        def test_initial_and_create(self):
            """Import file na banaye aur naya user khaali ho."""
            p = self.p
            self.assertIsNone(p.current_user())
            self.assertEqual(list(Path(self.tmp.name).iterdir()), [])
            with self.assertRaises(RuntimeError):
                p.get_profile()
            data = p.switch_user(' Ali ')
            self.assertEqual(p.current_user(), 'Ali')
            self.assertEqual(data, {'version': 1, 'name': 'Ali', 'memory': {}, 'settings': {}})
            self.assertTrue(p.profile_path('Ali').is_file())

        def test_isolation_return_and_copy(self):
            """Do users ki yaad aur settings na milen aur wapsi par bachain."""
            p = self.p
            p.switch_user('Ali')
            p.save_profile(memory={'city': 'Lahore'}, settings={'lang': 'ur'})
            path = p.profile_path('Ali')
            before = path.read_bytes()
            p.switch_user('Sara')
            self.assertEqual(p.get_profile()['memory'], {})
            p.save_profile(memory={'city': 'Delhi'}, settings={'lang': 'en'})
            self.assertNotEqual(path, p.profile_path('Sara'))
            data = p.switch_user('Ali')
            self.assertEqual(path.read_bytes(), before)
            self.assertEqual(data['memory']['city'], 'Lahore')
            self.assertEqual(data['settings']['lang'], 'ur')
            data['memory']['city'] = 'badal'
            self.assertEqual(p.get_profile()['memory']['city'], 'Lahore')
            p.save_profile(settings={})
            self.assertEqual(p.get_profile()['memory']['city'], 'Lahore')
            self.assertEqual(p.get_profile()['settings'], {})

        def test_names_and_validation(self):
            """Unicode aur raaston wale naam mehfooz aur mukhtalif rahen."""
            p = self.p
            for naam in ['../Ali', 'ALI', 'Ali', 'علی', 'a/b', 'a_b']:
                p.switch_user(naam)
                self.assertEqual(p.profile_path(naam).parent, Path(self.tmp.name).resolve())
                self.assertEqual(p.current_user(), naam)
            self.assertEqual(len(list(Path(self.tmp.name).glob('*.json'))), 6)
            for bad in ['', '  ', None, 1, 'x' * 101]:
                with self.assertRaises(ValueError):
                    p.switch_user(bad)
            self.assertEqual(p.current_user(), 'a_b')
            before = p.profile_path('a_b').read_bytes()
            for bad in [[], 4, 'text']:
                with self.assertRaises(TypeError):
                    p.save_profile(memory=bad)
            with self.assertRaises(ValueError):
                p.save_profile(settings={'x': float('nan')})
            self.assertEqual(p.profile_path('a_b').read_bytes(), before)

        def test_corrupt_file_preserved(self):
            """Kharab JSON aur ghalat dhacha na mitayen na user badlein."""
            p = self.p
            p.switch_user('Ali')
            path = p.profile_path('Sara')
            for content in ['{bad', json.dumps({'version': 1, 'name': 'Sara', 'memory': [], 'settings': {}})]:
                path.write_text(content, encoding='utf-8')
                with self.assertRaises(ValueError):
                    p.switch_user('Sara')
                self.assertEqual(path.read_text(encoding='utf-8'), content)
                self.assertEqual(p.current_user(), 'Ali')

        def test_restart_persistence(self):
            """Naye Python amal mein bhi purani file wapas mile."""
            p = self.p
            p.switch_user('Ali')
            p.save_profile(memory={'yaad': 7}, settings={'mode': 'quiet'})
            code = "import vazir_profiles as p; p.switch_user('Ali'); assert p.current_user() == 'Ali'; assert p.get_profile()['memory'] == {'yaad': 7}; assert p.get_profile()['settings'] == {'mode': 'quiet'}"
            result = subprocess.run([sys.executable, '-c', code], cwd=Path(__file__).parent,
                                    capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr)

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(ProfilesTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        raise SystemExit(1)
    print('PROFILES v1 selftests PASS')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        run_tests()
    else:
        parser.print_help()
