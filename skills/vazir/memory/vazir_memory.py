"""Offline JSON memory for user preferences, conversations and task history.

Run: python3 skills/vazir/memory/vazir_memory.py --test
Example: m = Memory('private-memory.json'); m.save('preferences', 'language', 'Hindi')
         m.recall('preferences', 'language'); m.forget('preferences', 'language')
V2: save(category, key, value, tags=['work']); recall(category, keyword='plan',
    tags=['work']); export_json() returns JSON text; import_json(text) replaces
    the store atomically and returns its record count. Exports are plaintext.
Search matches keys and JSON values case-insensitively, with all tags required.
Omit category to return matching mappings grouped by category. V1 data is readable.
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


def _tags(tags):
    if type(tags) not in (list, tuple) or len(tags) > 32:
        raise ValueError('Expected a list or tuple of at most 32 tags')
    result = []
    for tag in tags:
        if type(tag) is not str or not tag.strip() or len(tag) > 64:
            raise ValueError('Expected nonblank tags of at most 64 characters')
        tag = tag.strip().casefold()
        if len(tag) > 64:
            raise ValueError('Normalized tag exceeds 64 characters')
        _encode(tag)
        if tag not in result:
            result.append(tag)
    return result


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
        if type(data) is not dict or set(data) - {'_tags'} != set(CATEGORIES):
            raise ValueError('Invalid memory store categories')
        if any(type(bucket) is not dict for bucket in (data[c] for c in CATEGORIES)):
            raise ValueError('Invalid memory category')
        if sum(map(len, (data[c] for c in CATEGORIES))) > MAX_RECORDS:
            raise ValueError('Too many records')
        for bucket in (data[c] for c in CATEGORIES):
            for key, value in bucket.items():
                _validate_key(key)
                _encode(key)
                if len(_encode(value)) > MAX_RECORD_BYTES:
                    raise ValueError('Record exceeds byte limit')

        metadata = data.get('_tags', {})
        if type(metadata) is not dict or set(metadata) - set(CATEGORIES):
            raise ValueError('Invalid tag categories')
        for category, entries in metadata.items():
            if type(entries) is not dict or set(entries) - set(data[category]):
                raise ValueError('Invalid tag references')
            for tags in entries.values():
                if type(tags) is not list or not tags or tags != _tags(tags):
                    raise ValueError('Invalid stored tags')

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

    def save(self, category, key, value, *, tags=()):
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
        self._set_tags(data, category, key, _tags(tags))
        self._write(data)

    @staticmethod
    def _set_tags(data, category, key, tags):
        if tags:
            data.setdefault('_tags', {}).setdefault(category, {})[key] = tags
        elif category in data.get('_tags', {}):
            data['_tags'][category].pop(key, None)
            if not data['_tags'][category]:
                del data['_tags'][category]
            if not data['_tags']:
                del data['_tags']

    def recall(self, category=None, key=None, *, keyword=None, tags=()):
        if category is not None or key is not None:
            self._category(category)
        wanted = set(_tags(tags))
        if keyword is not None:
            if type(keyword) is not str or not keyword.strip():
                raise ValueError('Keyword must be nonblank text')
            keyword = keyword.strip().casefold()
        data = self._read()

        def matches(cat, name, value):
            labels = data.get('_tags', {}).get(cat, {}).get(name, ())
            return wanted.issubset(labels) and (
                keyword is None or keyword in name.casefold()
                or keyword in _encode(value).decode('utf-8').casefold())

        def bucket(cat):
            return {name: value for name, value in data[cat].items()
                    if matches(cat, name, value)}

        if key is not None:
            _validate_key(key)
            value = data[category][key]
            if not matches(category, key, value):
                raise KeyError(key)
            return value
        if category is not None:
            return bucket(category)
        return {cat: bucket(cat) for cat in CATEGORIES}

    def forget(self, category, key):
        self._category(category)
        _validate_key(key)
        data = self._read()
        if key not in data[category]:
            return False
        del data[category][key]
        self._set_tags(data, category, key, ())
        self._write(data)
        return True

    def export_json(self):
        return _encode(self._read()).decode('utf-8')

    def import_json(self, snapshot):
        if type(snapshot) is not str or len(snapshot) > MAX_STORE_BYTES:
            raise ValueError('Expected size-limited JSON text')
        try:
            raw = snapshot.encode('utf-8')
            if len(raw) > MAX_STORE_BYTES:
                raise ValueError('Store exceeds byte limit')
            data = _decode(raw)
            self._validate(data)
        except (ValueError, RecursionError) as exc:
            raise ValueError('Invalid memory snapshot') from exc
        self._read()  # Do not overwrite a corrupt existing store.
        self._write(data)
        return sum(len(data[cat]) for cat in CATEGORIES)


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

        def test_v2_search_and_snapshot(self):
            self.path.write_text('{"preferences":{},"conversations":{},"tasks":{"old":1}}',
                                 encoding='utf-8')
            self.assertEqual(self.memory.recall('tasks', 'old'), 1)
            self.memory.save('tasks', 'Trip', {'city': 'Straße'}, tags=[' Work ', 'WORK', 'Urgent'])
            expected = {'Trip': {'city': 'Straße'}}
            self.assertEqual(self.memory.recall('tasks', keyword='STRASSE',
                                                tags=['urgent', 'work']), expected)
            self.assertEqual(self.memory.recall(keyword='trip')['tasks'], expected)
            self.assertEqual(self.memory.recall('tasks', tags=['missing']), {})
            snapshot = self.memory.export_json()
            other = Memory(self.path.with_name('restored.json'))
            self.assertEqual(other.import_json(snapshot), 2)
            self.assertEqual(other.recall('tasks', tags=['WORK']), expected)
            self.assertTrue(other.forget('tasks', 'Trip'))
            self.assertNotIn('_tags', _decode(other.export_json().encode('utf-8')))

        def test_v2_invalid_import_preserves_store(self):
            self.memory.save('tasks', 'keep', 1)
            before = self.path.read_bytes()
            for raw in ('{', '{}', ' ' * (MAX_STORE_BYTES + 1),
                        '{"tasks":{},"preferences":{},"conversations":{},"_tags":{"tasks":{"missing":["x"]}}}'):
                with self.subTest(raw=raw[:40]), self.assertRaises(ValueError):
                    self.memory.import_json(raw)
                self.assertEqual(self.path.read_bytes(), before)
            for tags in ('work', [' '], [None]):
                with self.assertRaises(ValueError):
                    self.memory.save('tasks', 'keep', 2, tags=tags)
            with patch.object(os, 'replace', side_effect=OSError('simulated failure')):
                with self.assertRaises(OSError):
                    self.memory.import_json(self.memory.export_json())
            self.assertEqual(self.path.read_bytes(), before)

    return unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(MemoryTests)).wasSuccessful()


if __name__ == '__main__':
    if sys.argv[1:] == ['--test']:
        sys.exit(0 if selftest() else 1)
    print(__doc__)
    sys.exit(2 if sys.argv[1:] else 0)
