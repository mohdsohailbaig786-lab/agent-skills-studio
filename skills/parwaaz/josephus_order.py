"""Return circular counting-out elimination order for labels 0..n-1; count starts at label zero.
Usage: python3 skills/parwaaz/josephus_order.py '{"n":5,"step":2}'
Tests: python3 skills/parwaaz/josephus_order.py --test
Inputs: JSON object; n: integer 0..2000; step: integer 1..1000000; booleans rejected.
Output: JSON result (slice end indices are exclusive).
Failure: invalid/missing input raises ValueError; CLI prints error and exits 2.
Network: none; standard library only, no files, keys or import side effects.
"""
import json
import sys


def solve(data):
    if not isinstance(data, dict):
        raise ValueError('expected JSON object')
    n, step = data.get('n'), data.get('step')
    if type(n) is not int or type(step) is not int or not 0 <= n <= 2000 or not 1 <= step <= 1000000:
        raise ValueError('invalid n or step')
    people, out, index = list(range(n)), [], 0
    while people:
        index = (index + step - 1) % len(people)
        out.append(people.pop(index))
    return out


def selftest():
    # normal
    assert solve({"n":5,"step":2}) == [1,3,0,4,2]
    # messy / edge
    assert solve({"n":0,"step":99}) == []
    # adhura / invalid: absent field, malformed data and non-object
    for bad in ({}, {"n":4,"step":0}, None):
        try:
            solve(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid input accepted')
    print('josephus_order: PASS (normal, messy, adhura)')


if __name__ == '__main__':
    if sys.argv[1:] == ['--test']:
        selftest()
    else:
        try:
            if len(sys.argv) != 2:
                raise ValueError('provide one JSON object or --test')
            print(json.dumps(solve(json.loads(sys.argv[1])), ensure_ascii=False))
        except (ValueError, TypeError) as exc:
            print('error: ' + str(exc), file=sys.stderr)
            sys.exit(2)
          
