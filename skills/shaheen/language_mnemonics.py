"""LANGUAGE companion: audit ampersand keyboard mnemonics in localized UI labels.

CLI: python language_mnemonics.py '["&Open", "&Options", "Save && Close"]'
Test: python language_mnemonics.py --test
Dialect: && is a literal &, single & marks the NEXT Unicode letter/number.
At most one mnemonic per label. Casefold + NFC keys collide within this one
menu group. Returns label indexes and code-point offsets, never edits text.
Not HTML entities, Qt rich text, platform rendering or accessibility validation.
Offline stdlib only; choose a single sibling-menu group per call.
"""
import argparse
import json
import unicodedata as ud


def audit(labels):
    """Report invalid markers, multiple keys and sibling collisions separately."""
    if not isinstance(labels, (list, tuple)) or any(not isinstance(s, str) for s in labels):
        raise TypeError('labels must be a list or tuple of strings')
    rows, invalid, multiple, groups = [], [], [], {}
    for index, text in enumerate(labels):
        keys, i = [], 0
        while i < len(text):
            if text[i] != '&':
                i += 1
                continue
            if i + 1 < len(text) and text[i + 1] == '&':
                i += 2
                continue
            if i + 1 == len(text) or ud.category(text[i + 1])[0] not in ('L', 'N'):
                invalid.append({'label': index, 'offset': i})
                i += 1
                continue
            end = i + 2
            while end < len(text) and ud.category(text[end])[0] == 'M':
                end += 1
            key = ud.normalize('NFC', text[i + 1:end].casefold())
            keys.append({'key': key, 'offset': i})
            i = end
        rows.append({'label': index, 'mnemonics': keys})
        if len(keys) > 1:
            multiple.append(index)
        for key in sorted({item['key'] for item in keys}):
            groups.setdefault(key, []).append(index)
    collisions = [{'key': key, 'labels': indexes} for key, indexes in sorted(groups.items())
                  if len(indexes) > 1]
    return {'ok': not (invalid or multiple or collisions), 'labels': rows,
            'invalid': invalid, 'multiple': multiple, 'collisions': collisions}


def selftest():
    """Synthetic multilingual, escaped, malformed and immutable-input checks."""
    assert audit([])['ok']
    assert audit(['&Open', '&Save', 'Save && Close', ''])['ok']
    assert audit(['&Open', '&options'])['collisions'] == [{'key': 'o', 'labels': [0, 1]}]
    assert audit(['&é', '&e\u0301'])['collisions'][0]['labels'] == [0, 1]
    assert audit(['&اردو', '&हिन्दी', '&9'])['ok']
    assert audit(['&&&A'])['labels'][0]['mnemonics'] == [{'key': 'a', 'offset': 2}]
    result = audit(['end&', '& x', '&!x', '&\u0301x', '&A &a'])
    assert [r['offset'] for r in result['invalid']] == [3, 0, 0, 0]
    assert result['multiple'] == [4] and result['collisions'] == []
    labels = ['&A', '&a']
    audit(labels)['labels'].clear()
    assert labels == ['&A', '&a']
    for bad in ('&Open', None, {}, [1], [None]):
        try:
            audit(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('invalid input accepted')
    print('LANGUAGE mnemonics selftests PASS')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('labels', nargs='?', help='JSON string array')
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
        return
    try:
        result = audit(json.loads(args.labels))
    except (ValueError, TypeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False))
    raise SystemExit(0 if result['ok'] else 1)


if __name__ == '__main__':
    main()
