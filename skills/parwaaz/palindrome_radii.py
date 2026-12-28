'''Return odd palindrome radii including the center, one per index.
Usage: echo '{"text":"ababa"}' | python3 palindrome_radii.py
Input: JSON object with text (a string, at most 4096 code points).
Output: JSON result. Invalid or missing input exits 2. Offline; no network.
Self-test: python3 palindrome_radii.py --test
'''
import json
import sys


def solve(data):
    if not isinstance(data, dict) or not isinstance(data.get('text'), str):
        raise ValueError('text must be a string')
    text = data['text']
    if len(text) > 4096:
        raise ValueError('text exceeds 4096 code points')
    result = []
    for i in range(len(text)):
        radius = 1
        while i >= radius and i + radius < len(text) and text[i-radius] == text[i+radius]:
            radius += 1
        result.append(radius)
    return result


def selftest():
    assert solve({'text': "ababa"}) == [1, 2, 3, 2, 1], 'normal'
    assert solve({'text': "🙂🙂🙂🙂"}) == [1, 2, 2, 1], 'messy'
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
