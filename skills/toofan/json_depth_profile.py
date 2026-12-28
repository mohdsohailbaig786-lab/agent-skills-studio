"""Count JSON containers and scalar leaves and maximum nesting depth without emitting keys or values.
Usage: python3 skills/toofan/json_depth_profile.py < input.txt
Tests: python3 skills/toofan/json_depth_profile.py --test
Input: trusted-size UTF-8 stdin text. Output: JSON on stdout.
Failure: invalid input emits a generic JSON error and exits 1; no input echoed.
Network: none. Standard library only. Importing has no side effects.
"""
import json
import sys


def inspect(text):
    def reject(value):
        raise ValueError('nonfinite JSON number')
    root = json.loads(text, parse_constant=reject)
    stack = [(root, 0)]
    result = {'containers': 0, 'leaves': 0, 'max_depth': 0}
    while stack:
        value, depth = stack.pop()
        result['max_depth'] = max(result['max_depth'], depth)
        if isinstance(value, (dict, list)):
            result['containers'] += 1
            children = value.values() if isinstance(value, dict) else value
            stack.extend((v, depth + 1) for v in children)
        else:
            result['leaves'] += 1
    return result


def selftest():
    # Normal input
    assert inspect('{"a":[1,2]}') == {'containers': 2, 'leaves': 2, 'max_depth': 2}
    # Messy input
    assert inspect(' \n [null, {}, [true]] ') == {'containers': 3, 'leaves': 2, 'max_depth': 2}
    # Incomplete / empty input
    try:
        inspect('{')
    except ValueError:
        pass
    else:
        raise AssertionError('incomplete JSON accepted')
    print('PASS json_depth_profile')


if __name__ == "__main__":
    if sys.argv[1:] == ['--test']:
        selftest()
    else:
        try:
            if sys.argv[1:]:
                raise ValueError('unexpected arguments')
            result = inspect(sys.stdin.read())
            print(json.dumps(result, ensure_ascii=True, allow_nan=False))
        except (ValueError, TypeError, RecursionError) as exc:
            print(json.dumps({'error': 'invalid or unsupported input'}))
            sys.exit(1)
          
