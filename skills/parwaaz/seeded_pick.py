"""pick(["a", "b"], 5) returns one item reproducibly for a fixed ordered sequence and integer seed. Empty input returns None; invalid seed raises ValueError.

Use: import seeded_pick; run python3 seeded_pick.py --test for self-tests.
Network: none; Python standard library only.
"""

from random import Random


def pick(items, seed):
    if type(seed) is not int:
        raise ValueError('expected integer seed')
    items = tuple(items)
    return items[int(Random(seed).random() * len(items))] if items else None


def selftest():
    assert pick(['a', 'b'], 5) == 'b'
    assert pick([], 5) is None
    try:
        pick(['a'], None)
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
