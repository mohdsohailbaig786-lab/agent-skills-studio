"""Validate nested (), [] and {} while ignoring other characters (not code syntax).

Usage: python3 skills/parwaaz/balanced_brackets.py '{"text":"a(b[c])"}'
Input: JSON object with text string. Output: JSON boolean.
Failure: missing/nonstring text raises ValueError; CLI exits with an error.
Network: none. Standard library only; no files read or written.
Quotes and comments have no special meaning; this is not a language parser.
Tests: python3 skills/parwaaz/balanced_brackets.py --test
"""
import argparse
import json


def run(data):
    text = data.get('text')
    if not isinstance(text, str):
        raise ValueError('text string required')
    stack = []
    pairs = {')': '(', ']': '[', '}': '{'}
    for char in text:
        if char in '([{':
            stack.append(char)
        elif char in pairs:
            if not stack or stack.pop() != pairs[char]:
                return False
    return not stack


def selftest():
    # Normal.
    assert run({'text': 'a(b[c])'}) is True
    # Messy: crossed nesting is not balanced even with matching counts.
    assert run({'text': '  ([)]  '}) is False
    # Adhura: absent required text is not silently empty.
    try:
        run({})
    except ValueError:
        pass
    else:
        raise AssertionError('missing text accepted')
    print('balanced_brackets: 3 tests PASS')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    parser.add_argument('data', nargs='?')
    args = parser.parse_args()
    if args.test:
        selftest()
    else:
        try:
            value = json.loads(args.data) if args.data is not None else None
            if not isinstance(value, dict):
                raise ValueError('JSON object required')
            print(json.dumps(run(value)))
        except (ValueError, TypeError) as exc:
            parser.error(str(exc))
          
