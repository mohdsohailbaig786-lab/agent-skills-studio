"""Offline JSON memory for user preferences, conversations and task history.

Run: python3 skills/vazir/memory/vazir_memory.py --test
Example: m = Memory('private-memory.json'); m.save('preferences', 'language', 'Hindi')
         m.recall('preferences', 'language'); m.forget('preferences', 'language')
Inputs: a caller-owned path, a category, a nonblank string key and a strict
JSON value. Category-only recall returns a key/value mapping. Save replaces
an existing key; forget returns whether a key was removed. Missing keys
raise KeyError. Bad inputs, corrupt stores and limits raise ValueError;
filesystem errors propagate. No network or third-party dependencies.
Use one writer (serialize mutations across processes); no encryption or
secure erasure. Keep the file out of Git and in a private local directory.
"""

import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

CATEGORIES = ('preferences', 'conversations', 'tasks')
MAX_RECORDS = 256
MAX_RECORD_BYTES = 16_384
MAX_STORE_BYTES = 262_144
MAX_KEY_LENGTH = 128


def _reject_constant(text):
    raise ValueError('Invalid JSON constant: ' + text)


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate JSON key')
        result[key] = value
    return result


def _encode(value):
    try:
        return json.dumps(value, ensure_ascii=False, allow_nan=False,
                          separators=(',', ':')).encode('utf-8')
    except (TypeError, ValueError, RecursionError) as exc:
        raise ValueError('Expected a JSON value') from exc


def _decode(raw):
    return json.loads(raw.decode('utf-8'), parse_constant=_reject_constant,
                      object_pairs_hook=_unique_object)


def _validate_key(key):
    if not isinstance(key, str) or not key.strip() or len(key) > MAX_KEY_LENGTH:
        raise ValueError('Key must be nonblank text of at most 128 characters')


class Memory:
    """Read and update one size-limited local store, with atomic replacement."""

    def __init__(self, path):
        self.path = Path(path)

    def _read(self):
        try:
            handle = self.path.open('rb')
        except FileNotFoundError:
            return {category: {} for category in CATEGORIES}
        with handle:
            raw = handle.read(MAX_STORE_BYTES + 1)
        if len(raw) > MAX_STORE_BYTES:
            raise ValueError('Store exceeds byte limit')
        try:
            data = _decode(raw)
            self._validate(data)
        except (ValueError, RecursionError) as exc:
            raise ValueError('Invalid memory store; not overwritten') from exc
        return data

    @staticmethod
    def _validate(data):
        if type(data) is not dict or set(data) != set(CATEGORIES):
            raise ValueError('Invalid memory store categories')
        if any(type(bucket) is not dict for bucket in data.values()):
            raise ValueError('Invalid memory category')
        if sum(map(len, data.values())) > MAX_RECORDS:
            raise ValueError('Too many records')
        for bucket in data.values():
            for key, value in bucket.items():
                _validate_key(key)
                _encode(key)
                if len(_encode(value)) > MAX_RECORD_BYTES:
                    raise ValueError('Record exceeds byte limit')

    def _write(self, data):
        self._validate(data)
        raw = _encode(data)
        if len(raw) > MAX_STORE_BYTES:
            raise ValueError('Store exceeds byte limit')
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(dir=self.path.parent, delete=False) as f:
                temporary = f.name
                f.write(raw)
                f.flush()
                os.fsync(f.fileno())
            os.replace(temporary, self.path)
        finally:
            if temporary is not None:
                Path(temporary).unlink(missing_ok=True)

    @staticmethod
    def _category(category):
        if category not in CATEGORIES:
            raise ValueError('Expected preferences, conversations or tasks')

    def save(self, category, key, value):
        self._category(category)
        _validate_key(key)
        raw = _encode(value)
        if len(raw) > MAX_RECORD_BYTES:
            raise ValueError('Record exceeds byte limit')
        try:
            normalized = _decode(raw)
        except RecursionError as exc:
            raise ValueError('Value is nested too deeply') from exc
        if type(value) is not type(normalized) or value != normalized:
            raise ValueError('Value must round-trip as JSON without conversion')
        data = self._read()
        data[category][key] = normalized
        self._write(data)

    def recall(self, category, key=None):
        self._category(category)
        if key is not None:
            _validate_key(key)
        bucket = self._read()[category]
        return bucket if key is None else bucket[key]

    def forget(self, category, key):
        self._category(category)
        _validate_key(key)
        data = self._read()
        if key not in data[category]:
            return False
        del data[category][key]
        self._write(data)
        return True


def selftest():
    class MemoryTests(unittest.TestCase):
        def setUp(self):
            directory = self.enterContext(tempfile.TemporaryDirectory())
            self.path = Path(directory) / 'memory.json'
            self.memory = Memory(self.path)

        def test_round_trip(self):
            for category, value in zip(CATEGORIES, ['हिन्दी', ['hello'], {'done': False}]):
                self.memory.save(category, 'same-key', value)
                self.assertEqual(Memory(self.path).recall(category, 'same-key'), value)
            self.memory.save('tasks', 'same-key', None)
            self.assertIsNone(self.memory.recall('tasks', 'same-key'))
            self.assertTrue(self.memory.forget('tasks', 'same-key'))
            self.assertFalse(self.memory.forget('tasks', 'same-key'))
            self.assertEqual(self.memory.recall('tasks'), {})
            self.assertEqual(self.memory.recall('conversations'), {'same-key': ['hello']})

        def test_empty_and_bad_input(self):
            self.assertEqual(self.memory.recall('tasks'), {})
            with self.assertRaises(KeyError):
                self.memory.recall('tasks', 'missing')
            for category, key, value in [('unknown', 'k', 0), ('tasks', '  ', 0),
                                         ('tasks', 'x' * 129, 0), ('tasks', 'k', float('nan')),
                                         ('tasks', 'k', {1: 'coercion'}), ('tasks', 'k', object())]:
                with self.subTest(category=category, key=key), self.assertRaises(ValueError):
                    self.memory.save(category, key, value)
            self.assertFalse(self.path.exists())

        def test_corrupt_or_incomplete_data_is_preserved(self):
            for raw in (b'', b'{"tasks":', b'{"tasks":{}}', b'\xff',
                        b'{"tasks":{},"tasks":{},"preferences":{},"conversations":{}}',
                        b' ' * (MAX_STORE_BYTES + 1)):
                with self.subTest(raw=raw[:40]):
                    self.path.write_bytes(raw)
                    with self.assertRaises(ValueError):
                        self.memory.save('tasks', 'k', 1)
                    with self.assertRaises(ValueError):
                        self.memory.forget('tasks', 'k')
                    self.assertEqual(self.path.read_bytes(), raw)

        def test_limits_preserve_existing_data(self):
            self.memory.save('tasks', 'k', 1)
            before = self.path.read_bytes()
            tests = [(MAX_RECORD_BYTES, 'é' * MAX_RECORD_BYTES, MAX_RECORDS, MAX_STORE_BYTES),
                     (MAX_RECORD_BYTES, 2, 1, MAX_STORE_BYTES),
                     (MAX_RECORD_BYTES, 2, MAX_RECORDS, len(before))]
            for record_limit, value, count_limit, store_limit in tests:
                with patch.multiple(sys.modules[__name__], MAX_RECORD_BYTES=record_limit,
                                    MAX_RECORDS=count_limit, MAX_STORE_BYTES=store_limit):
                    with self.assertRaises(ValueError):
                        self.memory.save('tasks', 'other', value)
                self.assertEqual(self.path.read_bytes(), before)

        def test_failed_replace(self):
            self.memory.save('tasks', 'k', 1)
            before = self.path.read_bytes()
            with patch.object(os, 'replace', side_effect=OSError('simulated failure')):
                with self.assertRaises(OSError):
                    self.memory.save('tasks', 'k', 2)
            self.assertEqual(self.path.read_bytes(), before)
            self.assertEqual(list(self.path.parent.iterdir()), [self.path])

    return unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(MemoryTests)).wasSuccessful()


if __name__ == '__main__':
    if sys.argv[1:] == ['--test']:
        sys.exit(0 if selftest() else 1)
    print(__doc__)
    sys.exit(2 if sys.argv[1:] else 0)
