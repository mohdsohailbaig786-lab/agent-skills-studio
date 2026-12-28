'''Return the length of the matching prefix at each offset; offset zero is zero.
Usage: echo '{"text":"ababa"}' | python3 z_prefix_lengths.py
Input: JSON object with text (a string, at most 4096 code points).
Output: JSON result. Invalid or missing input exits 2. Offline; no network.
Self-test: python3 z_prefix_lengths.py --test
'''
import json
import sys


def solve(data):
    if not isinstance(data, dict) or not isinstance(data.get('text'), str):
        raise ValueError('text must be a string')
    text = data['text']
    if len(text) > 4096:
        raise ValueError('text exceeds 4096 code points')
    z = [0] * len(text)
    left = right = 0
    for i in range(1, len(text)):
        if i < right:
            z[i] = min(right - i, z[i - left])
        while i + z[i] < len(text) and text[z[i]] == text[i + z[i]]:
            z[i] += 1
        if i + z[i] > right:
            left, right = i, i + z[i]
    return z


def selftest():
    assert solve({'text': "ababa"}) == [0, 0, 3, 0, 1], 'normal'
    assert solve({'text': "ééé"}) == [0, 2, 1], 'messy'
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
