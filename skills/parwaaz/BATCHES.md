# Parwaaz batches

## Batch 1 — Math, logic and tools

- [units_convert.py](units_convert.py) — convert(1, "km", "m") returns 1000. Unknown units or dimensions raise ValueError.
- [business_days.py](business_days.py) — count_days("2026-12-28", "2027-01-02") returns weekdays in the half-open ISO date range. Invalid dates or reverse ranges raise ValueError.
- [stats_basics.py](stats_basics.py) — summarize([1, 2, 2]) returns a dict of mean, median and all modes. Empty input returns None for mean and median and [] for modes. Non-finite values raise ValueError.
- [seeded_pick.py](seeded_pick.py) — pick(["a", "b"], 5) returns one item reproducibly for a fixed ordered sequence and integer seed. Empty input returns None; invalid seed raises ValueError.
- [interval_merge.py](interval_merge.py) — merge([(1, 3), (2, 4)]) returns sorted merged closed intervals. Reversed endpoints and incomplete pairs raise ValueError.
- [topological_order.py](topological_order.py) — order({"build": ["test"], "test": []}) returns prerequisites first. Missing nodes and cycles raise ValueError.

All modules are offline and include three self-test cases. CI results are recorded in GitHub Actions.
