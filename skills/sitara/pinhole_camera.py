"""Estimate rectilinear pinhole-camera field of view and subject projection.

Usage: python3 skills/sitara/pinhole_camera.py --data '{"distance_mm":50,"film_width_mm":36,"subject_width_mm":1000,"subject_distance_mm":2000}'
Tests: python3 skills/sitara/pinhole_camera.py --test
Inputs: JSON object; distance_mm and film_width_mm .01..10000; subject_width_mm .01..1e7; subject_distance_mm .01..1e9. Numeric strings are accepted; booleans rejected.
Outputs: JSON on stdout; horizontal_fov_deg, projected_width_mm, fits_width.
Failure: invalid/incomplete input exits 2; test assertion failures exit nonzero.
Network: none; Python standard library only; no import-time actions.
Limits: Ideal similar triangles only; no diffraction, exposure or optical distortion model.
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
    distance = number(data, 'distance_mm', .01, 10000)
    film = number(data, 'film_width_mm', .01, 10000)
    subject = number(data, 'subject_width_mm', .01, 1e7)
    away = number(data, 'subject_distance_mm', .01, 1e9)
    projected = distance * subject / away
    return {'horizontal_fov_deg': math.degrees(2 * math.atan(film / (2 * distance))),
            'projected_width_mm': projected, 'fits_width': projected <= film}


def selftest():
    # normal
    out = plan({'distance_mm': 50, 'film_width_mm': 36, 'subject_width_mm': 1000, 'subject_distance_mm': 2000})
    assert out['projected_width_mm'] == 25 and out['fits_width']
    assert math.isclose(out['horizontal_fov_deg'], 39.597752709049864)
    # messy
    out = plan({'distance_mm': ' 50 ', 'film_width_mm': ' 10 ', 'subject_width_mm': '1000', 'subject_distance_mm': '2000'})
    assert out['projected_width_mm'] == 25 and not out['fits_width']
    # adhura
    try:
        plan({'distance_mm': 50})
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
