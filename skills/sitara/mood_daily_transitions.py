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
No network, dependencies, writes or import-time I/O. Personal data stays local.
"""
import argparse
from datetime import datetime, timezone
import json
import unittest

_MOODS = ("khush", "busy", "thaka")


def compute(entries, max_gap_days=1):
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
    return {"calendar": "UTC" if aware_mode else "naive-wall", "days_recorded": len(days),
            "daily": [{"day": d.isoformat(), "mood": daily[d][1], "entry_index": daily[d][2]} for d in days],
            "counts": counts, "probabilities": probabilities, "skipped_gaps": skipped,
            "transition_count": sum(sum(row.values()) for row in counts.values())}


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
