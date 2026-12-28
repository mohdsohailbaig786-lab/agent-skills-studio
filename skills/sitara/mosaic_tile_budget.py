"""Count square mosaic tiles on a rectangular grid; edge tiles count whole, no cutting optimization.
Usage: python3 skills/sitara/mosaic_tile_budget.py --data '{"width":100,"height":100,"tile":20,"gap":0}'
Inputs: JSON object as illustrated; finite numbers or numeric strings accepted.
Outputs: JSON planning data on stdout. Units follow the example description.
Failure: incomplete/invalid JSON or out-of-range values exit 2 on stderr.
Network: none. Standard library only; imports have no side effects.
Tests: python3 skills/sitara/mosaic_tile_budget.py --test
"""
import argparse
import json
import math
import sys


def number(d, key, low, high, integer=False):
    value = d.get(key)
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise ValueError('missing or invalid ' + key)
    value = float(value)
    if not math.isfinite(value) or not low <= value <= high:
        raise ValueError('out of range ' + key)
    if integer and not value.is_integer():
        raise ValueError('integer required ' + key)
    return int(value) if integer else value


def plan(d):
    if not isinstance(d, dict):
        raise ValueError('JSON object required')
    w = number(d, 'width', 1, 100000)
    h = number(d, 'height', 1, 100000)
    t = number(d, 'tile', 0.1, 10000)
    g = number(d, 'gap', 0, 1000)
    cols = math.ceil((w+g)/(t+g))
    rows = math.ceil((h+g)/(t+g))
    return {'columns': cols, 'rows': rows, 'tiles': cols*rows}


def selftest():
    def normal():
        assert plan({"width":100,"height":100,"tile":20,"gap":0}) == {'columns': 5, 'rows': 5, 'tiles': 25}

    def messy():
        data = {"width":100,"height":100,"tile":20,"gap":0}
        data = {k: ('  '+str(v)+'  ' if isinstance(v, (int, float)) else v) for k, v in data.items()}
        assert plan(data) == {'columns': 5, 'rows': 5, 'tiles': 25}

    def adhura():
        for data in ({}, None, {'width': float('nan')}):
            try:
                plan(data)
            except (ValueError, TypeError, OverflowError):
                continue
            raise AssertionError('incomplete input accepted')

    for case in (normal, messy, adhura):
        case()
        print(case.__name__ + ': PASS')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    parser.add_argument('--data')
    args = parser.parse_args()
    if args.test:
        selftest()
    else:
        try:
            if args.data is None:
                raise ValueError('--data required')
            print(json.dumps(plan(json.loads(args.data)), allow_nan=False))
        except (ValueError, TypeError, OverflowError) as exc:
            print('error: ' + str(exc), file=sys.stderr)
            sys.exit(2)
          
