"""Budget equal-part prepared cyanotype stock solutions for a supplied coating rate.

Usage: python3 skills/sitara/cyanotype_coating.py --data '{"area_m2":0.5,"rate_ml_m2":20,"waste_percent":10}'
Tests: python3 skills/sitara/cyanotype_coating.py --test
Inputs: JSON object; area_m2 .0001..1000; rate_ml_m2 .01..1000; waste_percent 0..100. Numeric strings are accepted; booleans rejected.
Outputs: JSON on stdout; working_ml, stock_a_ml, stock_b_ml.
Failure: invalid/incomplete input exits 2; test assertion failures exit nonzero.
Network: none; Python standard library only; no import-time actions.
Limits: Volume planning only for caller-specified 1:1 stocks; no chemical recipe, exposure or safety guidance. Verify product instructions.
"""
import argparse
import json
import math


def number(data, key, low, high):
    value = data[key]
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        raise ValueError(key + ': number required')
    value = float(value)
    if not math.isfinite(value) or not low <= value <= high:
        raise ValueError(key + ': out of range')
    return value


def plan(data):
    area = number(data, 'area_m2', .0001, 1000)
    rate = number(data, 'rate_ml_m2', .01, 1000)
    waste = number(data, 'waste_percent', 0, 100)
    total = area * rate * (1 + waste / 100)
    return {'working_ml': total, 'stock_a_ml': total / 2, 'stock_b_ml': total / 2}


def selftest():
    # normal
    out = plan({'area_m2': .5, 'rate_ml_m2': 20, 'waste_percent': 10})
    assert out == {'working_ml': 11, 'stock_a_ml': 5.5, 'stock_b_ml': 5.5}
    # messy
    out = plan({'area_m2': ' 1 ', 'rate_ml_m2': ' 10 ', 'waste_percent': '0'})
    assert out == {'working_ml': 10, 'stock_a_ml': 5, 'stock_b_ml': 5}
    # adhura
    try:
        plan({'area_m2': 1, 'rate_ml_m2': 20})
    except (ValueError, KeyError, TypeError):
        pass
    else:
        raise AssertionError('adhura must fail')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    parser.add_argument('--data', help='JSON object described above')
    args = parser.parse_args()
    if args.test:
        selftest()
        print('normal, messy, adhura: PASS')
        return
    try:
        if args.data is None or len(args.data) > 100000:
            raise ValueError('--data required, at most 100000 characters')
        data = json.loads(args.data)
        if not isinstance(data, dict):
            raise ValueError('JSON object required')
        print(json.dumps(plan(data), allow_nan=False, sort_keys=True))
    except (ValueError, TypeError, KeyError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
