'''Return the earliest longest substring with no repeated code points.
Usage: echo '{"text":"abcabc"}' | python3 longest_unique_window.py
Input: JSON object with text (a string, at most 4096 code points).
Output: JSON result. Invalid or missing input exits 2. Offline; no network.
Self-test: python3 longest_unique_window.py --test
'''
import json
import sys


def solve(data):
    if not isinstance(data, dict) or not isinstance(data.get('text'), str):
        raise ValueError('text must be a string')
    text = data['text']
    if len(text) > 4096:
        raise ValueError('text exceeds 4096 code points')
    seen = {}
    left = start = size = 0
    for i, char in enumerate(text):
        left = max(left, seen.get(char, -1) + 1)
        seen[char] = i
        if i - left + 1 > size:
            start, size = left, i - left + 1
    return text[start:start + size]


def selftest():
    assert solve({'text': "abcabc"}) == 'abc', 'normal'
    assert solve({'text': "éé🙂é"}) == 'é🙂', 'messy'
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
