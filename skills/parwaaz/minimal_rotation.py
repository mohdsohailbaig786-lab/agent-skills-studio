'''Return the lexicographically smallest cyclic rotation.
Usage: echo '{"text":"bca"}' | python3 minimal_rotation.py
Input: JSON object with text (a string, at most 4096 code points).
Output: JSON result. Invalid or missing input exits 2. Offline; no network.
Self-test: python3 minimal_rotation.py --test
'''
import json
import sys


def solve(data):
    if not isinstance(data, dict) or not isinstance(data.get('text'), str):
        raise ValueError('text must be a string')
    text = data['text']
    if len(text) > 4096:
        raise ValueError('text exceeds 4096 code points')
    return min(text[i:] + text[:i] for i in range(len(text))) if text else ''


def selftest():
    assert solve({'text': "bca"}) == 'abc', 'normal'
    assert solve({'text': "🙂a🙂"}) == 'a🙂🙂', 'messy'
    try:
        solve({})
    except ValueError:
        pass
    else:
        raise AssertionError('adhura: missing text accepted')
    print('PASS')


if __name__ == '__main__':
    if sys.argv[1:] == ['--test']:
        selftest()
    else:
        try:
            print(json.dumps(solve(json.load(sys.stdin))))
        except ValueError as exc:
            print(exc, file=sys.stderr)
            sys.exit(2)
