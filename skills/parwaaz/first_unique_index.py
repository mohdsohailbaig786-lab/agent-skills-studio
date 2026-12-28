'''Return the first nonrepeating code point index, or null.
Usage: echo '{"text":"swiss"}' | python3 first_unique_index.py
Input: JSON object with text (a string, at most 4096 code points).
Output: JSON result. Invalid or missing input exits 2. Offline; no network.
Self-test: python3 first_unique_index.py --test
'''
import json
import sys
from collections import Counter


def solve(data):
    if not isinstance(data, dict) or not isinstance(data.get('text'), str):
        raise ValueError('text must be a string')
    text = data['text']
    if len(text) > 4096:
        raise ValueError('text exceeds 4096 code points')
    counts = Counter(text)
    return next((i for i, char in enumerate(text) if counts[char] == 1), None)


def selftest():
    assert solve({'text': "swiss"}) == 1, 'normal'
    assert solve({'text': "🙂é🙂é"}) == None, 'messy'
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
