"""convert(1, "km", "m") returns 1000. Unknown units or dimensions raise ValueError.

Use: import units_convert; run python3 units_convert.py --test for self-tests.
Network: none; Python standard library only.
"""

def convert(value, source, target):
    units = {'m': ('length', 1), 'km': ('length', 1000), 'cm': ('length', .01), 'kg': ('mass', 1), 'g': ('mass', .001)}
    source, target = source.strip().lower(), target.strip().lower()
    if source not in units or target not in units or units[source][0] != units[target][0]:
        raise ValueError('expected compatible units')
    return value * units[source][1] / units[target][1]


def selftest():
    assert convert(1, 'km', 'm') == 1000
    assert convert(100, ' CM ', 'M') == 1
    try:
        convert(1, '', 'm')
    except ValueError:
        pass
    else:
        raise AssertionError('expected ValueError')


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true', required=True)
    parser.parse_args()
    selftest()
    print('PASS')
