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

## Batch 3 — Offline discrete analysis and tabulation

- [run_length.py](run_length.py) — Count adjacent equal string runs, preserving whitespace and order; not file/image compression.
- [coin_change.py](coin_change.py) — Minimum-count exact change using unlimited integer denominations; null when unreachable, deterministic ties.
- [histogram_bins.py](histogram_bins.py) — Count measurements into explicit bins, with separate underflow/overflow; final right edge included.
- [piecewise_linear.py](piecewise_linear.py) — Exact rational interpolation between sorted tabulated knots; no extrapolation.
- [relation_properties.py](relation_properties.py) — Check reflexive, symmetric, antisymmetric and transitive relations over an explicit universe.
- [contingency_counts.py](contingency_counts.py) — Cross-tabulate categorical pairs with sorted labels, row/column totals and grand total.

Each module has a purpose/usage/input/output/failure/network docstring, side-effect-free imports, a selftest() function and a guarded --test entry point. Run python3 skills/parwaaz/<name>.py --test. Each has three named normal, messy/edge and adhura/invalid test groups (18 groups total). CLI accepts one JSON object and prints JSON, or exits 2 for invalid/missing fields. Standard-library-only, offline, no keys or network/files.

Scope review: compared this file's Batch 1–2 inventory and Signal Desk SKILLS.md, SKILLS-2.md, local_calculator.py, signal_combo_skills.py and two_d_game_math.py. New operations are adjacent run grouping, dynamic-programming change planning, explicit-bin counting, tabulated rational interpolation, relation axioms and categorical cross-tabs—not existing arithmetic expressions, summary statistics, unit/date conversion, interval merging, dependency order, allocation/scoring, Pareto comparisons, products, tournament scheduling or bracket checks. No Signal Desk code copied.

Limits: run_length allows 10000 strings; coin_change allows 50 input coins and amount 0..10000; histogram allows 10000 finite values and 2..1001 strictly increasing edges; interpolation accepts 2..1000 unique-x knots, integers or short rational strings, not floats; relation checks allow 50 nodes/2500 pairs and quadratic pair comparisons; contingency allows 10000 rows/100 labels per axis. Whitespace remains literal in categorical/string inputs. These are bounded utilities, not inference or optimization solvers beyond the stated change problem.

Verified evidence (2026-12-28): [skill-selftests.yml run #135](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52264504252) completed with Status Success; its summary explicitly lists all six Batch 3 modules PASS, and every other Python skill in that run PASS. [Tested commit 1dce91f](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/1dce91febcb2023eedc11601aa38af4b8937f9df) includes all six modules. This Batch 3 index is a documentation-only follow-up; its own workflow will be verified separately after commit.

## Batch 4 — Offline ordered and discrete models

- [inversion_count.py](inversion_count.py) — Count out-of-order index pairs (strict greater-than; equal values are not inversions).
- [grid_paths.py](grid_paths.py) — Count right/down lattice paths avoiding blocked cells.
- [integer_partitions.py](integer_partitions.py) — Count unordered positive-integer partitions, not coin-change minimums.
- [finite_differences.py](finite_differences.py) — Build successive forward-difference rows for a finite integer sequence; no extrapolation.
- [isotonic_fit.py](isotonic_fit.py) — Fit a nondecreasing sequence by exact unweighted least squares using pooled adjacent violators.
- [stable_matching.py](stable_matching.py) — Find proposer-optimal stable one-to-one matching with complete strict preference lists (Gale-Shapley).

Every module is standard-library-only and offline, with side-effect-free imports, a usage docstring (purpose, CLI example, inputs, outputs, failure and network behavior), a callable solve(data), selftest(), and a guarded --test entry point. Example: python3 skills/parwaaz/grid_paths.py --test. CLI takes one JSON object and prints JSON; invalid or missing required fields exit 2. Every selftest has named normal, messy/edge and adhura groups, plus malformed-input checks (18 primary groups across six modules). No credentials, file writes or network calls.

Scope review (2026-12-28): compared this file's Batch 1–3 inventory with [Signal Desk SKILLS.md](https://github.com/shkshair-create/signal-desk-agent/blob/main/SKILLS.md) and [SKILLS-2.md](https://github.com/shkshair-create/signal-desk-agent/blob/main/SKILLS-2.md). No code copied. Inversion counts measure ordering violations, not summary statistics or sorting output. Grid paths count blocked-lattice routes, not dependency ordering or calendars. Integer partitions count unordered decompositions, unlike coin_change's minimum coin count with supplied denominations. Finite differences return a difference table, not interpolation or arithmetic-expression evaluation. Isotonic fitting pools violations under a monotonic constraint, not weighted scoring or Pareto selection. Stable matching uses two-sided strict preferences, not round-robin tournament fixtures. Signal Desk's provider/watchdog, reporting, reminders, drafting, research, calendar/timezone and bounded arithmetic utilities do not implement these six operations.

Limits: inversion_count uses quadratic comparisons for at most 1000 values; grid_paths supports 1..100 rows/columns and at most 10000 blocked coordinates (zero-based, duplicates ignored), right/down movement only; integer_partitions accepts n=0..500; finite_differences accepts 1..100 values and makes no predictions; isotonic_fit accepts 1..1000 values and returns exact rational strings for an unweighted nondecreasing fit; stable_matching requires equally sized complete strict preference matrices of size 1..50, IDs 0..n-1, and is proposer-optimal (not fairness-optimal). Integer value lists reject booleans, floats and magnitudes above 10**9. CLI argument length is capped at 200000 characters. No statistical confidence, generic solver or cryptographic functionality is claimed.

Verified code evidence (2026-12-28): [skill-selftests.yml run #178](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52273241120) completed with Status Success at [commit 6be88f7](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/6be88f7970e8a60c95838b247d576c38df6396f1). Its summary explicitly lists all six Batch 4 modules PASS and every other Python skill PASS. This index-only follow-up does not change tested code; its own push workflow is checked separately before handoff.

## Batch 5 — Offline sequences and queue models

- [max_subarray.py](max_subarray.py) — Find the maximum-sum nonempty contiguous integer slice; ties use earliest start then earliest end.
- [edit_distance.py](edit_distance.py) — Compute unit-cost Levenshtein distance between two literal strings (Unicode code points, not graphemes).
- [permutation_cycles.py](permutation_cycles.py) — Decompose an explicit zero-based permutation into canonical disjoint cycles, including fixed points.
- [spiral_order.py](spiral_order.py) — Traverse a rectangular integer matrix clockwise from its top-left corner without mutating input.
- [josephus_order.py](josephus_order.py) — Return circular counting-out elimination order for labels 0..n-1; count starts at label zero.
- [fifo_queue.py](fifo_queue.py) — Simulate a single-server first-in-first-out queue; equal arrivals retain input order. Return per-job start, finish and wait.

All six are original standard-library-only offline modules with side-effect-free imports, solve(data), usage/input/output/failure/network docstrings and selftest() via --test. Each has three named groups: normal, messy/edge and adhura/invalid (18 groups), including absent-field and malformed-input checks. CLI takes one JSON object, emits JSON, exits 2 on invalid input; no network, keys or file writes.

Scope review: compared Batch 1–4 above and Signal Desk SKILLS.md, SKILLS-2.md, local_calculator.py, signal_combo_skills.py and two_d_game_math.py. These add contiguous-slice optimization (not inversion counting), string edit distance (not transliteration), permutation cycle decomposition (not relation axioms), matrix spiral traversal (not grid path counting), circular elimination (not tournament pairings), and FIFO service timing (not stable matching). No upstream code copied. Only skills/parwaaz/ changed; TEAM.md and other members untouched.

Limits: max_subarray uses 1..10000 integers and earliest-start/earliest-end ties; edit_distance compares literal Unicode code points up to 500 per string, no normalization; permutation_cycles includes fixed points and allows 10000 entries; spiral_order allows 1000 rectangular rows/10000 integer cells; josephus_order supports n 0..2000 and step 1..1000000 with quadratic list deletion; fifo_queue supports 10000 nonnegative integer arrival/duration pairs, stable equal-arrival ties and input-order output. These are bounded deterministic utilities, not game-physics or general scheduling optimizers.

Verified evidence (2026-12-28): [skill-selftests.yml run #226](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52284548490) completed with Status Success for [commit a35667c](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/a35667c). Its summary explicitly lists all six Batch 5 Python modules PASS. This documentation-only preservation/evidence update does not change tested Python code; its own push workflow is checked before handoff.

## Batch 7 — Offline integer sequence analysis

- [majority_vote.py](majority_vote.py) — Find the integer occurring more than half the time, or null.
- [prefix_totals.py](prefix_totals.py) — Return a leading zero followed by cumulative signed totals.
- [turning_points.py](turning_points.py) — Return indices of strict local peaks or valleys; endpoints and ties are excluded.
- [missing_ranges.py](missing_ranges.py) — Return inclusive missing integer ranges between the smallest and largest observed values.
- [next_warmer.py](next_warmer.py) — Return the distance to the next strictly larger value at each position, or zero.
- [odd_occurrences.py](odd_occurrences.py) — Return sorted distinct integers whose counts are odd.

All six modules use only the standard library and accept a JSON object with `values` (up to 10,000 integers, excluding booleans). Run `python3 skills/parwaaz/<module>.py --test` for the normal, messy, and missing-input cases. Invalid CLI input exits 2. No network or file writes. See the repository Actions tab for CI results.

## Batch 6 — Offline sequence and text analysis

- `increasing_subsequence.py` — Existing Batch 6 skill.
- `z_prefix_lengths.py` — Return the length of the matching prefix at each offset; offset zero is zero.
- `minimal_rotation.py` — Return the lexicographically smallest cyclic rotation.
- `longest_unique_window.py` — Return the earliest longest substring with no repeated code points.
- `palindrome_radii.py` — Return odd palindrome radii including the center, one per index.
- `first_unique_index.py` — Return the first nonrepeating code point index, or null.

The five new modules take a JSON object with `text` (up to 4096 Unicode code points), run offline with the standard library, and support `--test` with normal, messy and missing-input cases. Invalid input exits 2.

## Open Source Collection

Six offline integer math skills adapted from [more-itertools recipes](https://github.com/more-itertools/more-itertools/blob/a49d0c5db3087f8788b0c0c9cf11769e1240850d/more_itertools/recipes.py), [MIT license](https://github.com/more-itertools/more-itertools/blob/a49d0c5db3087f8788b0c0c9cf11769e1240850d/LICENSE), upstream commit `a49d0c5db3087f8788b0c0c9cf11769e1240850d`. Each module preserves the MIT notice and includes deterministic normal, messy, and missing-input selftests.

- [polynomial_eval.py](polynomial_eval.py) — Evaluate descending integer coefficients at an integer point.
- [polynomial_derivative.py](polynomial_derivative.py) — Differentiate descending integer coefficients; constants return [0].
- [linear_convolution.py](linear_convolution.py) — Compute full discrete linear convolution of two integer vectors.
- [matrix_transpose.py](matrix_transpose.py) — Swap rows and columns of a nonempty rectangular integer matrix.
- [matrix_multiply.py](matrix_multiply.py) — Multiply compatible nonempty rectangular integer matrices.
- [nth_combination.py](nth_combination.py) — Select a lexicographic combination by zero-based position, without enumeration.

Run `python3 skills/parwaaz/<module>.py --test`. Arrays and matrix axes are bounded to 64 and integer magnitude to 10^9; combination ordering is by input position, so repeated values may yield identical value lists. No packages, network, or keys are needed. See [skill-selftests.yml runs](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/workflows/skill-selftests.yml) for CI status.

## Post-v1.0.0 round — PLANNER, SHATRANJ aur SPEED

Scope: owner ki wazeh ijazat se sirf teen asal module folders
skills/vazir/{planner,shatranj,speed}/ aur yeh BATCHES.md. TEAM.md,
router, workflow aur doosre members ki files is round mein nahin badli gayin.

Duplicate review: main ke existing module sources, un ke READMEs aur Studio
skills/INDEX.md dekhe. Planner v22 ke tags/status/JSON, queue/dependency APIs;
SHATRANJ v3 ke legal moves/FEN/undo/SAN/suggest; SPEED v1 ke time_it/slow/
benchmark barqarar hain. Neeche ke APIs in reviewed sources mein nahin the.

- PLANNER: schedule_analysis(plan_steps(...)) baseline CPM report deta hai:
  earliest/latest start/finish, slack_minutes, tamam zero-slack critical_tasks,
  duration_minutes aur work_minutes. Unlimited workers aur zero handoff time
  maana gaya hai; done tasks bhi baseline mein shamil hain. Yeh advisory lower
  bound hai, deadline ya resource-constrained schedule ka wada nahin. Input ki
  detached validation existing _step_plan se hoti hai; caller ka plan nahin badalta.
- SHATRANJ: g.material_report() detached per-side PNBRQK counts, points aur
  white-minus-black balance deta hai. Pawn 1, knight/bishop 3, rook 5, queen 9;
  king count hota hai magar points 0. Promoted pieces actual board se gine jate
  hain. CLI mein material command bhi hai. Yeh positional evaluation, capture
  history, draw adjudication ya winning-side guarantee nahin.
- SPEED: compare_runs(baseline, current, relative_tolerance=0.10,
  absolute_tolerance=0.0) benchmark rows ko module name se milata hai. Verdicts:
  regression, improvement, stable, missing, added, failed, recovered. Timing
  change ko dono thresholds se strictly zyada hona chahiye; barabar boundary
  stable hai. Zero baseline par ratio null hai. Non-PASS rows ko tez result
  nahin samjha jata. Sirf report banti hai: tests khud nahin chalte, input aur
  last profile nahin badalte. Same-machine repeated measurements behtar hain;
  yeh statistical significance test nahin.

API examples (repository root se Python):

    from skills.vazir.planner.vazir_planner import plan_steps, schedule_analysis
    print(schedule_analysis(plan_steps("Draft; Review")))
    from skills.vazir.shatranj.vazir_shatranj import Chess
    print(Chess().material_report())
    from skills.vazir.speed.vazir_speed import compare_runs
    print(compare_runs([{"module":"x.py","seconds":1,"status":"PASS"}],
                       [{"module":"x.py","seconds":2,"status":"PASS"}]))

Selftests existing --test entry points mein integrate hain:

    python3 skills/vazir/planner/vazir_planner.py --test
    python3 skills/vazir/shatranj/vazir_shatranj.py --test
    python3 skills/vazir/shatranj/selftest.py --test
    python3 skills/vazir/speed/vazir_speed.py --test
    python3 skills/vazir/speed/selftest_speed.py --test

Nayi regressions: fork/join aur tied critical paths, empty/invalid plans,
immutability aur done-baseline semantics; capture/undo, en passant,
underpromotion aur extra queens; timing boundaries, zero baselines,
missing/failed/recovered modules, bad rows/tolerances aur profile preservation.
Sab additions stdlib-only, offline hain; purane APIs/test cases nahin hataye.

Code commits: SPEED 1dfa380; SHATRANJ 81dbb6a; PLANNER 97757d2.
Verified code gate: Skill selftests #783, commit 97757d2, Status Success;
teeno main modules aur SHATRANJ/SPEED ke alag selftest files PASS.
https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52975202949
Pehle SPEED push ke run #780 mein SPEED PASS tha lekin DREAM ke do tests FAIL
the; un files ko nahin chheda. Baad ke combined #783 mein workflow Success hai.
Yeh gate evidence code push ka hai; is documentation commit ka run alag hoga.


## Next-level round — dependency impact, move-tree audit, repeated runs (2026-12-31)

Scope: only the three authorized module source files and this append-only Parwaaz log. TEAM.md, workflows, router and other members' files unchanged. Existing module APIs, selftests, READMEs and skills/INDEX.md were reviewed before choosing these additions: prior CPM scheduling, material reports, legal-move/SAN and single-run comparison remain intact. The reviewed inventory had no matching module-level downstream-impact, bounded perft or failure-aware repeated-run API.

- **PLANNER**: `dependency_impact(plan_steps(...), task_ids)` reports selected roots, downstream IDs with shortest edge distances, and affected estimated work. Root tasks are excluded from affected totals; independent tasks and other ancestors stay out. Done tasks remain included deliberately for retest scope. It does not reopen tasks, execute work or predict delay. Unknown/duplicate IDs and invalid plans fail with ValueError; empty selection is valid.
- **SHATRANJ**: `Chess().perft(depth=1)` returns exact-depth legal path counts and a deterministic sorted root-move divide for depths 0..2. Initial counts are 1, 20 and 400. Promotions, castling and en passant use existing legality rules. Depth zero counts the empty path even at mate; positive-depth terminal nodes count zero. This bounded diagnostic is not an engine score or draw adjudicator.
- **SPEED**: `aggregate_runs([benchmark_rows, ...])` returns per-module PASS sample count, median/min/max PASS seconds, observed status counts and missing-run count. Failed/time-out/error samples never become fast measurements. No PASS samples yields None timings. Empty inputs are valid, duplicate rows and bad times/statuses rejected. Descriptive only: comparable machines are required; it does not execute benchmarks or claim statistical significance.

All APIs are stdlib-only, offline, read-only reports and leave input state intact. Each addition has normal, edge, invalid-input and immutability regression checks wired into its existing main-module selftest:

```sh
python3 skills/vazir/planner/vazir_planner.py --test
python3 skills/vazir/shatranj/vazir_shatranj.py --test
python3 skills/vazir/speed/vazir_speed.py --test
```

Code commits: SPEED dc93d0855b7340e9a89305b9a1cee8a21c6c793c; PLANNER 669f21894213467e69f6e06b85531cf3cd05c9c6; SHATRANJ e7dc4d3272d5425d56c27cf45411140310a7998a.

Verified code gate: Skill selftests **#807**, commit **e7dc4d3**, **Success**. Its summary explicitly lists the three main modules and the separate SHATRANJ and SPEED selftest files **PASS**; no failed Python skill rows were observed.
https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52983907444
This note records the code-push gate; its own documentation-only workflow will be checked separately before handoff. The repository files were read back and matched the intended complete source (apart from final newline).

## Next-level round — completion audit, mobility inventory, explicit budgets (2026-12-31)

Existing source and module READMEs were reviewed first: CPM/dependency impact,
material/perft/SAN, and comparison/repeated-run summaries already exist and
are not duplicated by these additions. Only the following three source files
and this Parwaaz batch log are changed by this round; TEAM.md and workflows
remain untouched.

- PLANNER: readiness_audit(plan_steps(...)) separates pending ready IDs,
  pending blocked IDs with unfinished direct prerequisites, and inconsistent
  done IDs whose direct prerequisites remain pending. Advisory tracking audit
  only: does not reopen work, enforce execution or inspect transitive completion.
- SHATRANJ: Chess().mobility_report() inventories current-turn legal moves by
  source square and PNBRQK piece type. Four promotion choices count separately.
  Terminal positions report zero. No board/clock/history mutation, scoring,
  attack-map interpretation, opposite-side comparison or search guarantee.
- SPEED: budget_report(benchmark_rows, {module: seconds}) checks explicit
  absolute per-module ceilings. Equality passes; over-budget, missing and
  non-PASS modules fail. Unconfigured rows do not participate. Empty policy
  fails closed. Invalid, boolean, negative and nonfinite limits are rejected.
  This does not run tests or claim stable hardware-independent timing.

Each addition has regression assertions called by its main selftest() via
--test, including boundary/edge and state-preservation checks. Existing tests
and APIs remain intact. All additions use only the stdlib and no network.

Code commits:
- PLANNER: 08f593511e48dd8d0f78e4bee0b6318a3e11e47b
- SHATRANJ: 036ef782fab1b2778905b513e079149558251828
- SPEED: 091da49b05aad317dbd169e628f12175399a980a

Verified code-push gate: Skill selftests #836, commit 091da49, Success (1m 4s).
The summary explicitly reports PASS for all three main modules plus
shatranj/selftest.py and speed/selftest_speed.py. No failed Python-skill row
was observed. Source readback matched the intended full source for all three.
https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52989917398

This evidence is for the code push; the documentation-only push is checked
separately before final handoff.


## Next-level round — prerequisite closure, piece threats, stability gate (2026-12-31)

Reviewed the existing module source, READMEs and this batch log before choosing
these additions. Existing CPM, downstream impact, readiness audit, material,
SAN, perft, mobility, comparison, aggregation and absolute budget APIs remain
unchanged; these new reports serve different questions.

- PLANNER: prerequisite_closure(plan, task_ids) collects transitive upstream
  prerequisites in validated plan order. Shared ancestors count once; selected
  roots are excluded. Done ancestors remain visible, while pending IDs and
  pending_work_minutes describe only unfinished prerequisite effort. Empty
  selections work; unknown/duplicate/untrimmed IDs are rejected. No execution,
  reopening, deadline forecast or downstream retest calculation is performed.
- SHATRANJ: Chess().threat_report(side=None) inventories attacked pieces of the
  current turn or explicit w/b side, with square, piece and geometric defended
  flag. Includes kings and pinned attackers/defenders, using attacked(). This
  is not a legal-capture or hanging-piece verdict. Results are algebraically
  sorted; board, clocks, history and undo remain untouched.
- SPEED: stability_gate(runs, modules, consecutive=3) requires trailing PASS
  observations in oldest-first run order. Missing rows and all non-PASS states
  reset streaks. Empty policies fail closed; invalid inputs are rejected.
  Reports readiness per configured module without running work or evaluating
  speed, statistical confidence or future reliability.

All additions are offline stdlib-only and include normal, edge, invalid-input
and nonmutation selftest assertions called from the existing --test entrypoints:

    python3 skills/vazir/planner/vazir_planner.py --test
    python3 skills/vazir/shatranj/vazir_shatranj.py --test
    python3 skills/vazir/speed/vazir_speed.py --test

Only these three source files and this log were edited. TEAM.md, workflows,
router and all other members' files were not edited by this round.

Code commits:
- SPEED d076dba4a7e59b04ce29c0dcf6c938068a11a2db
- PLANNER 2669c0a340f2c7287b73876791573a13b966338e
- SHATRANJ 3032c9c5ecb261eab8cbc61585e5dbdb8a880da9
- SHATRANJ fixture correction 7d40fe06483ee2addd2a8a29a9081f4f5900e7e5
- SHATRANJ isolated-rook fixture 3817b8322eac65c07d3bc2375dc351b897fd15ea

The first SHATRANJ gate (#857) exposed an incorrect knight fixture; the
correction uses the intended diagonal bishop attack. The next gate (#858)
revealed that the bishop also checked the fixture king; the isolated-rook
fixture moves that king to h1. PLANNER and SPEED passed both runs. Full source readback at the exact committed SHAs matches the intended
source for all three modules. Final gate evidence is recorded in the handoff.


## Next-level round — tag effort, pawn structure, elapsed attribution (2026-12-31)

Duplicate review: read all three current module sources, their READMEs, this log,
and skills/INDEX.md. Existing CPM, dependency impact/closure/readiness,
material/perft/mobility/threat reports, compare_runs/aggregate_runs/budget_report/
stability_gate remain intact. Kohinoor tag_rollup.py was also checked: that is
an inverted record-ID index, not a validated labeled-plan pending/done effort
summary. No existing implementation was copied or replaced.

- PLANNER: tag_effort(plan_steps(...)) returns total, untagged and sorted tag
  buckets with pending_count/done_count and pending_minutes/done_minutes.
  Normalized duplicate tags contribute once. Multi-tag buckets overlap and
  MUST NOT be added together; total counts each task once. Estimates are not
  elapsed time or a resource schedule. Empty plans and clarification-only
  plans have zero counts; malformed plans use existing validation.
- SHATRANJ: Chess().pawn_structure() reports both sides' doubled_files,
  isolated pawn squares and passed pawn squares. White advances toward rank 8,
  black toward rank 1; only opposing pawns strictly ahead on the same/adjacent
  files prevent passed status. Categories can overlap. This geometric report
  ignores blockers, tactics, en passant and king safety; it is not a promotion
  guarantee or positional evaluation. No extra input; board/history unchanged.
- SPEED: elapsed_breakdown(benchmark_rows) attributes observed serial elapsed
  seconds by module and status (PASS/FAIL/TIMEOUT/ERROR), descending seconds
  with module-name tie breaks, percent and cumulative_percent. Failed test
  time is included explicitly, never labeled a successful speed measurement.
  A zero total has null shares. Invalid rows, duplicate modules and overflowing
  totals fail. It is not a parallel makespan, CPU profile, optimization forecast
  or correctness gate, and does not run benchmarks or change the last profile.

Examples (Python from repository root):

    from skills.vazir.planner.vazir_planner import plan_steps, tag_effort
    print(tag_effort(plan_steps('Draft; Review')))
    from skills.vazir.shatranj.vazir_shatranj import Chess
    print(Chess().pawn_structure())
    from skills.vazir.speed.vazir_speed import elapsed_breakdown
    print(elapsed_breakdown([{'module': 'a.py', 'seconds': 2, 'status': 'PASS'}]))

All additions are offline, stdlib-only read-only reports. Normal, edge and
nonmutation regression assertions are integrated into existing selftest().
PLANNER/SPEED also test malformed inputs; SPEED tests zero and overflow totals.
SHATRANJ fixtures cover both colors, doubled/isolated pawns, same-rank pawns,
empty pawn inventories and move/undo preservation. Existing tests retained.

    python3 skills/vazir/planner/vazir_planner.py --test
    python3 skills/vazir/shatranj/vazir_shatranj.py --test
    python3 skills/vazir/speed/vazir_speed.py --test

Code commits:
- PLANNER f2bd6bee571ac553da72988e5ca1bfbfa57a156f
- SHATRANJ 0065063d03ac00397d8fd8c20a836e3749c707e2
- SPEED 03017eb6a26c92b08b691968997a97d19469ee0b

Complete committed source readback at each SHA matched intended source.
Only these three source files and this log changed in this round; TEAM.md,
workflows and all other members' files are untouched. Code-push and final
post-documentation Actions gate evidence is reported in the handoff.

Verified code-push gate: Skill selftests #880, commit 03017eb, Success (1m 8s).
All three main modules plus shatranj/selftest.py and speed/selftest_speed.py
are explicitly PASS in the summary; no failed Python-skill rows were observed.
https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/53003941884
The documentation-only push is checked separately before final handoff.


## Next-level round — redundant edges, checking moves, failure spans (2026-12-31)

Duplicate review: inspected the three existing module sources and this batch
inventory before selecting these additions. Existing dependency closure,
impact/readiness/CPM/tag effort, geometric threat/mobility/pawn reports and
benchmark comparisons/aggregation/budgets/stability/elapsed breakdown remain
unchanged. The new reports answer different questions; no old API replaced.

- PLANNER: redundant_dependencies(plan_steps(...)) reports direct prerequisites
  already implied transitively by another direct prerequisite, with task,
  dependency and all direct via IDs. Validated plan/dependency order is retained.
  Includes done tasks: a structural audit, not readiness or a schedule. Does not
  delete edges: explicit business handoffs may be intentional. Empty/chain
  graphs return []; invalid graphs reuse existing plan validation.
- SHATRANJ: g.checking_moves() lists legal checking moves and mate-in-one flags
  for the current turn, in legal_moves coordinate order. Promotion choices are
  separate. Uses independent game copies; board, clocks, turn, history and undo
  remain untouched. One ply only, not a best-move score, forced-mate search or
  draw-rule implementation. Terminal positions return []. Work scales with
  legal moves and reply generation; no network, engine or extra dependency.
- SPEED: failure_spans(runs) finds contiguous non-PASS spans by module over
  chronological benchmark snapshots. Zero-based inclusive start/end indices,
  per-observation statuses and recovered_at (next PASS index, or None) preserve
  failure/recovery history rather than just a trailing stability streak. The
  module universe is the union of all runs, so any absence, including before
  first appearance, is MISSING. An absent module never counts as PASS. Output
  is module-sorted then chronological; no wall-clock duration is inferred.
  Existing row validation rejects invalid statuses, duplicate names and bad
  timings. Inputs and last profile remain unchanged; benchmarks are not run.

Examples from repository root (Python):

    from skills.vazir.planner.vazir_planner import plan_steps, redundant_dependencies
    p = plan_steps('Audit', [
        {'id': 'a', 'title': 'Draft'},
        {'id': 'b', 'title': 'Review', 'depends_on': ['a']},
        {'id': 'c', 'title': 'Ship', 'depends_on': ['a', 'b']}])
    assert redundant_dependencies(p) == [{'task': 'c', 'dependency': 'a', 'via': ['b']}]
    from skills.vazir.shatranj.vazir_shatranj import Chess
    assert Chess().checking_moves() == []
    from skills.vazir.speed.vazir_speed import failure_spans
    assert failure_spans([[{'module': 'demo', 'seconds': 1, 'status': 'FAIL'}]]) == [
        {'module': 'demo', 'start': 0, 'end': 0, 'statuses': ['FAIL'], 'recovered_at': None}]

Selftests are wired into each existing selftest(), invoked by:

    python3 skills/vazir/planner/vazir_planner.py --test
    python3 skills/vazir/shatranj/vazir_shatranj.py --test
    python3 skills/vazir/speed/vazir_speed.py --test

New assertions cover transitive/multiple witnesses, empty and chain plans,
invalid/duplicate IDs and detached output; opening/no checks, Fool's Mate,
terminal mate/stalemate, checking/nonchecking promotions, and complete state
preservation; mixed FAIL/MISSING/TIMEOUT/ERROR spans, recovery, open spans,
leading absence, empty snapshots, invalid rows and last-profile preservation.
All existing tests retained. Source readback at each exact code commit matches
intended content (avoiding stale main-branch raw caches).

Code commits:
- PLANNER: f57ba0b4addc12ec83aa19679559d635769a673a
- SHATRANJ: 6bf9162b2481f5d3e15768ed7ccdf24ad53b938d
- SPEED: 5bb56960494488a04ca887b55a74cc377d676122

Scope: only these three module source files and skills/parwaaz/BATCHES.md are
changed by this round. TEAM.md, workflow files and other members stay untouched.

Verified code gate: [Actions #899](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/53010400933)
at 5bb5696 completed Success (59s). Summary explicitly lists upgraded
vazir_planner.py, vazir_shatranj.py and vazir_speed.py PASS, plus both companion
selftest files PASS; no Python FAIL rows. This index is a documentation-only
follow-up; its own post-push result is verified separately in the handoff.
