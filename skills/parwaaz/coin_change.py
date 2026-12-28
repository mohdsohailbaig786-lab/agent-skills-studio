"""Find a minimum-count exact change plan with unlimited positive integer coins.
Usage: python3 skills/parwaaz/coin_change.py '{"coins":[1,3,4],"amount":6}'
Input: 1-50 positive integer denominations and integer amount 0..10000.
Output: JSON list of chosen coins, [] for zero, null if unreachable. Sorted
ascending coin iteration breaks equal-count ties deterministically. Duplicate
coins are allowed. Invalid/missing inputs raise ValueError; CLI exits 2.
Offline standard library only; no network/files/import effects. Tests: --test.
"""
def solve(data):
    coins, amount = data.get("coins"), data.get("amount")
    if not isinstance(coins, list) or not 1 <= len(coins) <= 50 or any(type(c) is not int or c <= 0 for c in coins):
        raise ValueError("coins must contain 1-50 positive integers")
    if type(amount) is not int or not 0 <= amount <= 10000:
        raise ValueError("amount must be an integer in 0..10000")
    coins = sorted(set(c for c in coins if c <= amount))
    counts, previous = [0] + [amount + 1] * amount, [None] * (amount + 1)
    for n in range(1, amount + 1):
        for c in coins:
            if c > n:
                break
            if counts[n-c] + 1 < counts[n]:
                counts[n], previous[n] = counts[n-c] + 1, c
    if counts[amount] > amount:
        return None
    out = []
    while amount:
        c = previous[amount]
        out.append(c)
        amount -= c
    return out


def selftest():
    assert solve({"coins": [1, 3, 4], "amount": 6}) == [3, 3]  # normal: greedy would fail
    assert solve({"coins": [4, 2, 2], "amount": 3}) is None and solve({"coins": [2], "amount": 0}) == []  # messy
    for bad in ({"coins": [1]}, {"coins": [0], "amount": 2}, {"coins": [True], "amount": 2}):  # adhura
        try:
            solve(bad)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid input accepted")


if __name__ == "__main__":
    import json
    import sys
    if sys.argv[1:] == ["--test"]:
        selftest()
        print("PASS: normal, messy, adhura")
    else:
        try:
            if len(sys.argv) != 2:
                raise ValueError("expected one JSON object or --test")
            data = json.loads(sys.argv[1])
            if not isinstance(data, dict):
                raise ValueError("expected JSON object")
            print(json.dumps(solve(data), allow_nan=False))
        except (ValueError, TypeError, KeyError, OverflowError) as exc:
            print("error: " + str(exc), file=sys.stderr)
            sys.exit(2)
          
