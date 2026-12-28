"""Return the indices of one longest strictly increasing subsequence.

Usage: python3 increasing_subsequence.py 3 1 2 5 4
       python3 increasing_subsequence.py --test
"""
from bisect import bisect_left
import sys


def increasing_subsequence(values):
    tails, ends, parents = [], [], []
    for i, value in enumerate(values):
        j = bisect_left(tails, value)
        parents.append(ends[j - 1] if j else -1)
        if j == len(tails):
            tails.append(value)
            ends.append(i)
        else:
            tails[j], ends[j] = value, i
    result = []
    i = ends[-1] if ends else -1
    while i >= 0:
        result.append(i)
        i = parents[i]
    return result[::-1]


def selftest():
    assert increasing_subsequence([3, 1, 2, 5, 4]) == [1, 2, 4]
    assert len(increasing_subsequence([2, 2, 2])) == 1
    assert increasing_subsequence([]) == []
    print("PASS")


if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        selftest()
    else:
        try:
            values = [int(arg) for arg in sys.argv[1:]]
        except ValueError:
            sys.exit("Expected integers or --test")
        print(increasing_subsequence(values))
