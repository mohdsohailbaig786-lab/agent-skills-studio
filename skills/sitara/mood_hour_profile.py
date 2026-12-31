"""MOOD companion: observed mood counts by local clock-hour bucket.
Usage: python3 skills/sitara/mood_hour_profile.py --data '{"entries":[{"at":"2026-12-31T09:00:00","mood":"busy"}],"bin_hours":6}'
Tests: python3 skills/sitara/mood_hour_profile.py --test
Input: 0..10000 decoded MOOD export entries; bin_hours divides 24, min_days
is 1..10000 (default 1). Each timestamp uses its OWN wall-clock hour and date,
including aware offsets: no UTC conversion or cross-entry ordering. Mixed
awareness is allowed because this is clock-label aggregation, not elapsed time.
For travel/offset changes, normalize exports externally if one zone is wanted.
Buckets are half-open [start_hour,end_hour); 24 closes the last bucket.
Output: every bucket's event counts, mood percentages, distinct local dates,
minimum-day sufficiency flag, and busiest bucket (earliest hour breaks ties).
Empty buckets have null percentages; empty input has no busiest bucket.
Counts describe logged samples, not time spent, causality, diagnoses or advice.
Tags/extra fields are ignored. Never reads MOOD_FILE or writes private state.
Stdlib/offline; imports have no I/O. Invalid input -> ValueError / CLI exit 2.
Keep supplied exports and reports private; no data is sent anywhere.
"""
import argparse
from datetime import datetime
import json
import unittest

_MOODS = ("khush", "busy", "thaka")


def compute(entries, bin_hours=6, min_days=1):
    if not isinstance(entries, list) or len(entries) > 10000:
        raise ValueError("entries must be a list of 0..10000 events")
    if type(bin_hours) is not int or bin_hours <= 0 or 24 % bin_hours:
        raise ValueError("bin_hours must be a positive integer divisor of 24")
    if type(min_days) is not int or not 1 <= min_days <= 10000:
        raise ValueError("min_days must be an integer 1..10000")
    buckets = [{"start_hour": h, "end_hour": h + bin_hours,
                "counts": {m: 0 for m in _MOODS}, "days": set()}
               for h in range(0, 24, bin_hours)]
    all_days = set()
    for event in entries:
        if not isinstance(event, dict):
            raise ValueError("each event must be an object")
        at, mood = event.get("at"), event.get("mood")
        if not isinstance(at, str) or not ("T" in at or " " in at):
            raise ValueError("at must be an ISO datetime including clock time")
        try:
            stamp = datetime.fromisoformat(at.strip())
        except ValueError as exc:
            raise ValueError("invalid ISO datetime") from exc
        if not isinstance(mood, str) or mood not in _MOODS:
            raise ValueError("mood must be khush, busy or thaka")
        bucket = buckets[stamp.hour // bin_hours]
        bucket["counts"][mood] += 1
        bucket["days"].add(stamp.date())
        all_days.add(stamp.date())
    for bucket in buckets:
        total = sum(bucket["counts"].values())
        bucket["total"] = total
        bucket["days_recorded"] = len(bucket.pop("days"))
        bucket["enough_days"] = bucket["days_recorded"] >= min_days
        bucket["percentages"] = {m: (100 * n / total if total else None)
                                 for m, n in bucket["counts"].items()}
    busiest = max(buckets, key=lambda b: b["total"]) if entries else None
    return {"total": len(entries), "days_recorded": len(all_days),
            "bin_hours": bin_hours, "min_days": min_days,
            "time_basis": "event-local wall clock", "buckets": buckets,
            "busiest_start_hour": busiest["start_hour"] if busiest else None}


def selftest():
    import contextlib
    import copy
    import io

    def event(at, mood="busy"):
        return {"at": at, "mood": mood}

    class Tests(unittest.TestCase):
        def test_normal(self):
            entries = [event("2026-12-30T06:00:00"), event("2026-12-31T11:59:59", "khush"),
                       event("2026-12-31T12:00:00", "thaka"), event("2026-12-31T05:59:59")]
            result = compute(entries, min_days=2)
            self.assertEqual([b["total"] for b in result["buckets"]], [1, 2, 1, 0])
            self.assertEqual(result["busiest_start_hour"], 6)
            self.assertEqual(result["days_recorded"], 2)
            bucket = result["buckets"][1]
            self.assertEqual(bucket["percentages"], {"khush": 50, "busy": 50, "thaka": 0})
            self.assertTrue(bucket["enough_days"])
            self.assertFalse(result["buckets"][0]["enough_days"])
            self.assertIsNone(result["buckets"][3]["percentages"]["busy"])
            for width in (1, 2, 3, 4, 6, 8, 12, 24):
                self.assertEqual(len(compute([], width)["buckets"]), 24 // width)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(main(["--data", '{"entries":[]}']), 0)
            self.assertEqual(json.loads(out.getvalue())["total"], 0)

        def test_messy(self):
            entries = [event("2026-12-31T23:59:59-05:00", "thaka"),
                       event("2026-12-31T00:00:00+14:00", "khush"),
                       event("2026-12-31 00:01:00", "busy")]
            entries[0]["tags"] = ["private", "private"]
            before = copy.deepcopy(entries)
            result = compute(entries)
            self.assertEqual(result["days_recorded"], 1)
            self.assertEqual([b["total"] for b in result["buckets"]], [2, 0, 0, 1])
            self.assertEqual(entries, before)
            self.assertEqual(compute(entries[::-1]), result)
            self.assertEqual(compute([event("2026-12-31T18:00:00"), event("2026-12-31T06:00:00")])["busiest_start_hour"], 6)
            self.assertIsNone(compute([])["busiest_start_hour"])
            many = compute([event("2026-12-31T09:00:00")] * 10000)
            self.assertEqual(many["buckets"][1]["days_recorded"], 1)
            self.assertEqual(many["total"], 10000)

        def test_adhura(self):
            for bad in (None, {}, "[]", [None], [{}], [event("2026-12-31")],
                        [event("bad")], [event("2026-02-30T00:00:00")],
                        [event("2026-12-31T24:00:00")], [event("2026-12-31T09:00:00", [])],
                        [event("2026-12-31T09:00:00", "sad")], [event("2026-12-31T09:00:00")] * 10001):
                with self.assertRaises(ValueError):
                    compute(bad)
            for bad in (True, 0, -1, 5, 25, 1.0, "6", None):
                with self.assertRaises(ValueError):
                    compute([], bin_hours=bad)
            for bad in (False, 0, 10001, 1.0, None):
                with self.assertRaises(ValueError):
                    compute([], min_days=bad)
            for payload in ('{}', '[]', '{"entries":[],"unknown":1}', 'null', '{bad'):
                with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as cm:
                    main(["--data", payload])
                self.assertEqual(cm.exception.code, 2)

    return unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests)).wasSuccessful()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--test", action="store_true")
    group.add_argument("--data", help="JSON object with decoded MOOD entries")
    args = parser.parse_args(argv)
    if args.test:
        return 0 if selftest() else 1
    try:
        data = json.loads(args.data)
        if not isinstance(data, dict):
            raise ValueError("JSON object required")
        print(json.dumps(compute(**data), allow_nan=False))
    except (ValueError, TypeError, OverflowError) as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
