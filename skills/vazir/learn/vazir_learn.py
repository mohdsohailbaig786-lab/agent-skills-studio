"""LEARN v1: diye gaye matn se saada maloomat offline seekho."""
import argparse
import json
import os
from pathlib import Path
import re
import tempfile
import unicodedata
from datetime import date

STORE_PATH = Path.home() / '.vazir' / 'learn.json'
VERSION = 1


def _key(text):
    """Huroof aur fazool faaslon ko aik jaisa karo."""
    return ' '.join(unicodedata.normalize('NFKC', text).casefold().split())


def _load(path):
    """Purana record parho; kharab file ko kabhi na mitao."""
    if not path.exists():
        return {'version': VERSION, 'facts': []}
    data = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(data, dict) or data.get('version') != VERSION or not isinstance(data.get('facts'), list):
        raise ValueError('LEARN file ka format ghalat hai')
    for fact in data['facts']:
        if not isinstance(fact, dict) or not isinstance(fact.get('text'), str) or not fact['text'].strip() or fact.get('tags') not in (['naam'], ['jagah'], ['tareekh']):
            raise ValueError('LEARN fact ka format ghalat hai')
    return data


def _save(path, data):
    """Aarzi file se badlo taa ke adhoora JSON na bache."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent, delete=False) as out:
            temp = Path(out.name)
            json.dump(data, out, ensure_ascii=False, indent=2)
            out.write('\n')
            out.flush()
            os.fsync(out.fileno())
        os.replace(temp, path)
    finally:
        if temp is not None and temp.exists():
            temp.unlink()


def _facts(text):
    """Wazeh labels aur adadi tareekhon se facts nikalo, andaza nahin."""
    label = r'(?:naam|name|jagah|place|city|shehar|location)'
    pattern = re.compile(r'\b(?P<label>' + label + r')\s*(?:(?:is|hai)\s+|[:=]\s*)(?P<value>[^\n,;.!?]+?)(?=\s+(?:aur|and)\s+' + label + r'\b|[\n,;.!?]|$)', re.I)
    for match in pattern.finditer(text):
        value = re.split(r'\s+(?:aur|and)\s+(?=' + label + r'\b)', match['value'], flags=re.I)[0].strip()
        value = re.sub(r'\s+(?:hai|hain)$', '', value, flags=re.I).strip()
        if value:
            tag = 'naam' if match['label'].casefold() in ('naam', 'name') else 'jagah'
            yield {'text': ' '.join(value.split()), 'tags': [tag]}
    for match in re.finditer(r'(?<!\w)(\d{4}-\d{2}-\d{2}|\d{1,2}[/-]\d{1,2}[/-]\d{4})(?!\w)', text):
        raw = match[0]
        try:
            if re.fullmatch(r'\d{4}-\d{2}-\d{2}', raw):
                value = date.fromisoformat(raw)
            else:
                day, month, year = map(int, re.split(r'[/-]', raw))
                value = date(year, month, day)
        except ValueError:
            continue
        yield {'text': value.isoformat(), 'tags': ['tareekh']}


def note(text, path=None):
    """Matn se naye facts seekho; pehle se maujood fact dobara na likho."""
    if not isinstance(text, str):
        raise TypeError('text string hona chahiye')
    path = Path(path) if path is not None else STORE_PATH
    data = _load(path)
    seen = {(f['tags'][0], _key(f['text'])) for f in data['facts']}
    added = []
    for fact in _facts(text):
        key = (fact['tags'][0], _key(fact['text']))
        if key not in seen:
            seen.add(key)
            data['facts'].append(fact)
            added.append(fact)
    if added:
        _save(path, data)
    return added


def recall(topic='', path=None):
    """Topic ke alfaaz ya tag se facts lao; khaali topic sab laata hai."""
    if not isinstance(topic, str):
        raise TypeError('topic string hona chahiye')
    aliases = {'name': 'naam', 'place': 'jagah', 'city': 'jagah', 'date': 'tareekh'}
    words = [aliases.get(word, word) for word in _key(topic).split()]
    path = Path(path) if path is not None else STORE_PATH
    return [f for f in _load(path)['facts'] if all(word in _key(f['text'] + ' ' + ' '.join(f['tags'])) for word in words)]


def main():
    """Command line se note, recall ya mehfooz selftest chalao."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    parser.add_argument('--path', type=Path)
    parser.add_argument('action', nargs='?', choices=('note', 'recall'))
    parser.add_argument('text', nargs='?', default='')
    args = parser.parse_args()
    if args.test:
        import importlib.util
        spec = importlib.util.spec_from_file_location('learn_selftest', Path(__file__).with_name('selftest.py'))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.run_tests()
        return
    if args.action is None:
        parser.error('note ya recall chuno')
    try:
        result = note(args.text, args.path) if args.action == 'note' else recall(args.text, args.path)
    except (OSError, ValueError, TypeError) as error:
        parser.exit(1, str(error) + '\n')
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
