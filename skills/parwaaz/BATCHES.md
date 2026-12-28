# Parwaaz batches

## Batch 1 — Math, logic and tools

- [units_convert.py](units_convert.py) — convert(1, "km", "m") returns 1000. Unknown units or dimensions raise ValueError.
- [business_days.py](business_days.py) — count_days("2026-12-28", "2027-01-02") returns weekdays in the half-open ISO date range. Invalid dates or reverse ranges raise ValueError.
- [stats_basics.py](stats_basics.py) — summarize([1, 2, 2]) returns a dict of mean, median and all modes. Empty input returns None for mean and median and [] for modes. Non-finite values raise ValueError.
- [seeded_pick.py](seeded_pick.py) — pick(["a", "b"], 5) returns one item reproducibly for a fixed ordered sequence and integer seed. Empty input returns None; invalid seed raises ValueError.
- [interval_merge.py](interval_merge.py) — merge([(1, 3), (2, 4)]) returns sorted merged closed intervals. Reversed endpoints and incomplete pairs raise ValueError.
- [topological_order.py](topological_order.py) — order({"build": ["test"], "test": []}) returns prerequisites first. Missing nodes and cycles raise ValueError.

All modules are offline and include three self-test cases. CI results are recorded in GitHub Actions.

## Batch 2 — Offline allocation and logic

- [largest_remainder.py](largest_remainder.py) — Allocate integer seats proportionally; stable input-order ties.
- [weighted_score.py](weighted_score.py) — Compute exact rational weighted scores, not statistical summaries.
- [pareto_frontier.py](pareto_frontier.py) — Return nondominated row indices, minimizing every objective; retain equal rows.
- [cartesian_rows.py](cartesian_rows.py) — Expand option axes into ordered combinations; cap output at 10000 rows.
- [round_robin.py](round_robin.py) — Create a single round-robin tournament; odd counts receive one bye each.
- [balanced_brackets.py](balanced_brackets.py) — Validate nested (), [] and {} while ignoring other characters (not code syntax).

Each module uses only the Python standard library, has no network or import-time side effects, and accepts a JSON object CLI argument. Run `python3 skills/parwaaz/<name>.py --test`. Each selftest has normal, messy/edge, and adhura/invalid cases (18 total). Invalid or missing inputs fail closed; see each usage docstring.

Scope review: compared Studio member inventories and Signal Desk SKILLS.md, SKILLS-2.md, local_calculator.py, signal_combo_skills.py and two_d_game_math.py. These implement exact seat apportionment, rational scoring, nondominated options, bounded option combinations, tournament pairings and delimiter nesting rather than existing arithmetic, game geometry, stats summaries, conversions, calendars or dependencies. No Signal Desk code copied.

Limits: largest_remainder accepts integer nonnegative weights; weighted_score accepts integers/rational strings (no floats); Pareto minimizes every objective and uses quadratic comparisons; cartesian_rows caps output at 10000 rows; round_robin supports 2–100 unique trimmed names without home/away balancing; balanced_brackets is not a source-code parser and does not interpret quotes/comments.

Verified test evidence (2026-12-28): [skill-selftests.yml run #83](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52261214140) completed with Status Success: all six new modules PASS (18 selftest cases), with all existing Python skills also PASS. [Tested batch commit 833fe4e](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/833fe4ef516077cb792168fdf578eb1830df6d42) contains the six modules and this Batch 2 index. This evidence update changes documentation only.
