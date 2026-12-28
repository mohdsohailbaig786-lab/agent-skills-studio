"""Plan equally spaced viewing slit centers and angular openings on a zoetrope drum.

Usage: python3 skills/sitara/zoetrope_slits.py --data '{"slits":12,"radius_mm":100,"slit_width_mm":3}'
Tests: python3 skills/sitara/zoetrope_slits.py --test
Inputs: JSON object; slits integer 2..360; radius_mm 1..10000; slit_width_mm .01..1000 measured along circumference. Numeric strings are accepted; booleans rejected.
Outputs: JSON on stdout; pitch_deg, opening_deg, centers_deg.
Failure: invalid/incomplete input exits 2; test assertion failures exit nonzero.
Network: none; Python standard library only; no import-time actions.
Limits: Geometry only; not animation timing, structural safety or a strobe-safety assessment.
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
    count = number(data, 'slits', 2, 360)
    if not count.is_integer():
        raise ValueError('slits must be an integer')
    count = int(count)
    radius = number(data, 'radius_mm', 1, 10000)
    width = number(data, 'slit_width_mm', .01, 1000)
    pitch = 360 / count
    opening = math.degrees(width / radius)
    if opening >= pitch:
        raise ValueError('slits overlap or leave no material')
    return {'pitch_deg': pitch, 'opening_deg': opening,
            'centers_deg': [i * pitch for i in range(count)]}


def selftest():
    # normal
    out = plan({'slits': 12, 'radius_mm': 100, 'slit_width_mm': 3})
    assert out['pitch_deg'] == 30 and out['centers_deg'][-1] == 330
    assert math.isclose(out['opening_deg'], math.degrees(.03))
    # messy
    out = plan({'slits': ' 4 ', 'radius_mm': ' 50 ', 'slit_width_mm': '1'})
    assert out['centers_deg'] == [0, 90, 180, 270]
    # adhura
    try:
        plan({'slits': 4, 'radius_mm': 1, 'slit_width_mm': 100})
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
