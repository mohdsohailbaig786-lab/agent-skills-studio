"""MOOD companion: gap-aware transitions between last logged moods per day.
Usage: python3 skills/sitara/mood_daily_transitions.py --data '{"entries":[{"at":"2026-12-30T18:00:00","mood":"busy"},{"at":"2026-12-31T18:00:00","mood":"khush"}]}'
Tests: python3 skills/sitara/mood_daily_transitions.py --test
Explicit decoded MOOD exports only; never reads MOOD_FILE. 0..10000 entries.
All timestamps must be naive or all timezone-aware. Aware timestamps and
calendar dates normalize to UTC; naive timestamps retain their wall dates.
Unsorted input accepted; latest timestamp per day wins, equal timestamps
use the last input entry. Tags ignored. Default max_gap_days=1 excludes
missing-day gaps; allowed 1..366. Reports counts, row probabilities, skipped
gaps and daily representatives, not time spent or predictions/diagnoses.
Opt-in include_runs=true reports consecutive same-mood daily representatives
and longest_run_days per mood. Missing days always break runs, independently
of max_gap_days. These are observed daily labels, not continuous mood duration.
Optional comparison_lag_days=1..366 adds an exact calendar-lag matrix: only
observed day pairs exactly that many days apart count, regardless of adjacent
transition max_gap_days. No missing labels are invented, no prediction implied.
No network, dependencies, writes or import-time I/O. Personal data stays local.
"""
import argparse
from datetime import datetime, timezone, timedelta
import json
import unittest


_MOODS = ("khush", "busy", "thaka")




def compute(entries, max_gap_days=1, include_runs=False, comparison_lag_days=None):
    if comparison_lag_days is not None and (type(comparison_lag_days) is not int or not 1 <= comparison_lag_days <= 366):
        raise ValueError("comparison_lag_days integer 1..366 required")
    if type(include_runs) is not bool:
        raise ValueError("include_runs must be boolean")
    if not isinstance(entries, list) or len(entries) > 10000:
        raise ValueError("0..10000 exported entries required")
    if type(max_gap_days) is not int or not 1 <= max_gap_days <= 366:
        raise ValueError("max_gap_days integer 1..366 required")
    daily = {}
    aware_mode = None
    for index, entry in enumerate(entries):
        if not isinstance(entry, dict) or entry.get("mood") not in _MOODS:
            raise ValueError("entry mood must be khush/busy/thaka")
        stamp = entry.get("at")
        if not isinstance(stamp, str) or not ("T" in stamp or " " in stamp):
            raise ValueError("ISO datetime required, not a date")
        try:
            moment = datetime.fromisoformat(stamp)
        except ValueError as exc:
            raise ValueError("invalid ISO datetime") from exc
        aware = moment.utcoffset() is not None
        if aware_mode is not None and aware != aware_mode:
            raise ValueError("do not mix naive and timezone-aware timestamps")
        aware_mode = aware
        if aware:
            moment = moment.astimezone(timezone.utc)
        day = moment.date()
        old = daily.get(day)
        if old is None or moment >= old[0]:
            daily[day] = (moment, entry["mood"], index)
    days = sorted(daily)
    counts = {a: {b: 0 for b in _MOODS} for a in _MOODS}
    skipped = []
    for a, b in zip(days, days[1:]):
        gap = (b - a).days
        if gap > max_gap_days:
            skipped.append({"from": a.isoformat(), "to": b.isoformat(), "gap_days": gap})
        else:
            counts[daily[a][1]][daily[b][1]] += 1
    probabilities = {a: {b: counts[a][b] / sum(counts[a].values())
                         if sum(counts[a].values()) else None for b in _MOODS} for a in _MOODS}
    result = {"calendar": "UTC" if aware_mode else "naive-wall", "days_recorded": len(days),
            "daily": [{"day": d.isoformat(), "mood": daily[d][1], "entry_index": daily[d][2]} for d in days],
            "counts": counts, "probabilities": probabilities, "skipped_gaps": skipped,
            "transition_count": sum(sum(row.values()) for row in counts.values())}
    if include_runs:
        runs = []
        previous = None
        for day in days:
            mood = daily[day][1]
            # Missing calendar days always break runs, even if transition gaps are allowed.
            if previous is not None and (day - previous).days == 1 and runs[-1]["mood"] == mood:
                runs[-1]["end"] = day.isoformat()
                runs[-1]["days"] += 1
            else:
                runs.append({"mood": mood, "start": day.isoformat(), "end": day.isoformat(), "days": 1})
            previous = day
        result["runs"] = runs
        result["longest_run_days"] = {m: max((r["days"] for r in runs if r["mood"] == m), default=0) for m in _MOODS}
    if comparison_lag_days is not None:
        lag_counts = {a: {b: 0 for b in _MOODS} for a in _MOODS}
        for day in days:
            # Ordinals avoid datetime overflow near year 9999.
            target_ordinal = day.toordinal() + comparison_lag_days
            if target_ordinal <= datetime.max.date().toordinal():
                target = day.fromordinal(target_ordinal)
                if target in daily:
                    lag_counts[daily[day][1]][daily[target][1]] += 1
        result["lag_comparison"] = {
            "lag_days": comparison_lag_days,
            "counts": lag_counts,
            "pair_count": sum(sum(row.values()) for row in lag_counts.values()),
            "probabilities": {a: {b: lag_counts[a][b] / sum(lag_counts[a].values())
                if sum(lag_counts[a].values()) else None for b in _MOODS} for a in _MOODS}}
    return result




def selftest():
    def event(at, mood):
        return {"at": at, "mood": mood}
    class Tests(unittest.TestCase):
        def test_normal(self):
            entries = [event("2026-12-28T10:00:00", "thaka"), event("2026-12-28T19:00:00", "busy"),
                       event("2026-12-29T10:00:00", "khush"), event("2026-12-31T10:00:00", "khush")]
            r = compute(entries)
            self.assertEqual(r["counts"]["busy"]["khush"], 1)
            self.assertEqual(r["probabilities"]["busy"]["khush"], 1.0)
            self.assertIsNone(r["probabilities"]["thaka"]["busy"])
            self.assertEqual(r["transition_count"], 1)
            self.assertEqual(r["skipped_gaps"][0]["gap_days"], 2)
            self.assertEqual(compute(entries, 2)["counts"]["khush"]["khush"], 1)
        def test_messy(self):
            entries = [event("2026-12-31T01:00:00+02:00", "busy"),
                       event("2026-12-29T23:00:00Z", "thaka"),
                       event("2026-12-30T23:00:00Z", "khush")]
            before = json.dumps(entries)
            r = compute(entries)
            self.assertEqual(r["calendar"], "UTC")
            self.assertEqual(r["days_recorded"], 2)
            self.assertEqual(r["daily"][-1]["mood"], "khush")
            self.assertEqual(r["counts"]["thaka"]["khush"], 1)
            self.assertEqual(json.dumps(entries), before)
            self.assertEqual(compute([])["transition_count"], 0)
            self.assertEqual(compute([entries[0]])["transition_count"], 0)
        def test_runs(self):
            entries = [event("2026-12-31T10:00", "busy"), event("2026-12-28T10:00", "khush"),
                       event("2026-12-29T10:00", "khush"), event("2026-12-31T09:00", "khush")]
            before = json.dumps(entries)
            r = compute(entries, include_runs=True)
            self.assertEqual(r["runs"], [{"mood":"khush", "start":"2026-12-28", "end":"2026-12-29", "days":2},
                                          {"mood":"busy", "start":"2026-12-31", "end":"2026-12-31", "days":1}])
            self.assertEqual(r["longest_run_days"], {"khush":2,"busy":1,"thaka":0})
            self.assertNotIn("runs", compute(entries))
            self.assertEqual(compute([], include_runs=True)["runs"], [])
            self.assertEqual(compute([], include_runs=True)["longest_run_days"]["busy"], 0)
            same = [event("2026-12-28T10:00", "busy"), event("2026-12-30T10:00", "busy")]
            self.assertEqual(len(compute(same, 366, True)["runs"]), 2)
            aware = [event("2026-12-30T01:00+02:00", "khush"),event("2026-12-30T23:00Z", "khush")]
            self.assertEqual(compute(aware, include_runs=True)["longest_run_days"]["khush"], 2)
            self.assertEqual(json.dumps(entries), before)
            for bad in (0, 1, None, "true", []):
                with self.assertRaises(ValueError):
                    compute([], include_runs=bad)
        def test_exact_lag(self):
            entries = [event("2026-12-01T09:00", "busy"), event("2026-12-02T09:00", "thaka"),
                       event("2026-12-08T09:00", "khush"), event("2026-12-15T09:00", "busy")]
            before = json.dumps(entries)
            r = compute(entries, comparison_lag_days=7)
            lag = r.pop("lag_comparison")
            self.assertEqual(r, compute(entries))
            self.assertEqual(lag["pair_count"], 2)
            self.assertEqual(lag["counts"]["busy"]["khush"], 1)
            self.assertEqual(lag["probabilities"]["busy"]["khush"], 1)
            self.assertIsNone(lag["probabilities"]["thaka"]["busy"])
            self.assertEqual(json.dumps(entries), before)
            self.assertEqual(compute([], comparison_lag_days=1)["lag_comparison"]["pair_count"], 0)
            edge = [event("9999-12-31T09:00", "busy")]
            self.assertEqual(compute(edge, comparison_lag_days=366)["lag_comparison"]["pair_count"], 0)
            aware = [event("2026-12-02T01:00+02:00", "busy"), event("2026-12-08T23:00Z", "khush")]
            self.assertEqual(compute(aware, comparison_lag_days=7)["lag_comparison"]["pair_count"], 1)
            for bad in (0, 367, True, 1.5, "7", []):
                with self.assertRaises(ValueError):
                    compute([], comparison_lag_days=bad)

        def test_adhura(self):
            for entries, gap in [(None, 1), ([{}], 1), ([event("2026-12-31", "busy")], 1),
                                 ([event("not T date", "busy")], 1), ([event("2026-12-31T01:00", "sad")], 1),
                                 ([], True), ([], 0), ([], 367),
                                 ([event("2026-12-30T01:00Z", "busy"), event("2026-12-31T01:00", "khush")], 1),
                                 ([event("2026-12-31T01:00", "khush")] * 10001, 1)]:
                with self.assertRaises(ValueError):
                    compute(entries, gap)
    result = unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    if not result.wasSuccessful():
        raise AssertionError("MOOD daily transitions selftest failed")




def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", action="store_true")
    parser.add_argument("--data")
    args = parser.parse_args()
    if args.test:
        selftest()
        return 0
    try:
        data = json.loads(args.data or "null")
        if not isinstance(data, dict):
            raise ValueError("JSON object required")
        print(json.dumps(compute(**data), allow_nan=False))
        return 0
    except (ValueError, TypeError) as exc:
        parser.exit(2, str(exc) + "\n")




if __name__ == "__main__":
    raise SystemExit(main())
