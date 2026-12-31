"""MOOD companion: exported entries se tag/mood cross-tab, baghair state badle.

Usage: python3 skills/sitara/mood_tag_breakdown.py --data '{"entries":[{"at":"2026-12-31T09:00:00","mood":"busy","tags":["studio"]}]}'
Tests: python3 skills/sitara/mood_tag_breakdown.py --test
Input: entries from MOOD v3 export_text() decoded one JSON line at a time;
0..10000 entries, optional min_entries integer 1..10000. Legacy missing tags
are untagged. At most 64 tags/entry, 128 characters/tag; trim, deduplicate,
case-sensitive. at must be ISO datetime, not just a date; offset allowed.
Output: per-tag event counts for khush/busy/thaka, distinct local dates and
mood percentages. One event counts once per tag; tag totals overlap.
No ordering assumption or timezone conversion: date means each event's own
wall-calendar date. Duplicated events remain separate observations.
Not time spent, diagnosis, causation, recommendation or mood prediction.
No network, dependencies, imports of stateful MOOD, disk reads/writes or
import-time I/O. Supply explicit exports; never opens MOOD_FILE. Aggregates
still contain personal tags: keep local. Invalid input -> ValueError / exit 2.
"""
import argparse
from datetime import datetime
import json
import unittest

_MOODS = ("khush", "busy", "thaka")


def compute(entries, min_entries=1):
    if not isinstance(entries, list) or len(entries) > 10000:
        raise ValueError("entries must be a list of at most 10000 records")
    if type(min_entries) is not int or not 1 <= min_entries <= 10000:
        raise ValueError("min_entries must be an integer 1..10000")
    groups = {}
    untagged = 0
    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError("each entry must be an object")
        mood, at = entry.get("mood"), entry.get("at")
        if not isinstance(mood, str) or mood not in _MOODS:
            raise ValueError("mood must be khush, busy or thaka")
        if not isinstance(at, str) or not 11 <= len(at) <= 64 or at[10] not in ("T", " "):
            raise ValueError("at must be an ISO datetime")
        day = datetime.fromisoformat(at).date().isoformat()
        tags = entry.get("tags", [])
        if not isinstance(tags, list) or len(tags) > 64:
            raise ValueError("tags must be a list of at most 64 strings")
        clean = set()
        for tag in tags:
            if (not isinstance(tag, str) or not tag.strip() or len(tag) > 128
                    or any(ord(c) < 32 or ord(c) == 127 for c in tag)):
                raise ValueError("tag must be nonblank text without control characters")
            clean.add(tag.strip())
        if not clean:
            untagged += 1
        for tag in clean:
            group = groups.setdefault(tag, {"counts": dict.fromkeys(_MOODS, 0), "days": set()})
            group["counts"][mood] += 1
            group["days"].add(day)
    rows = []
    for tag in sorted(groups):
        group = groups[tag]
        count = sum(group["counts"].values())
        if count >= min_entries:
            rows.append({"tag": tag, "entries": count, "counts": group["counts"],
                         "distinct_days": len(group["days"]),
                         "percent": {m: round(100 * group["counts"][m] / count, 6) for m in _MOODS}})
    return {"total_entries": len(entries), "untagged_entries": untagged,
            "min_entries": min_entries, "tags": rows,
            "excluded_tags": len(groups) - len(rows)}


def selftest():
    class Cases(unittest.TestCase):
        def test_normal(self):
            events = [{"at": "2026-12-30T09:00:00", "mood": "busy", "tags": ["studio"]},
                      {"at": "2026-12-31T09:00:00", "mood": "khush", "tags": ["studio", "walk"]}]
            result = compute(events)
            self.assertEqual(result["tags"][0], {"tag": "studio", "entries": 2,
                "counts": {"khush": 1, "busy": 1, "thaka": 0}, "distinct_days": 2,
                "percent": {"khush": 50, "busy": 50, "thaka": 0}})
            self.assertEqual([r["tag"] for r in compute(events, 2)["tags"]], ["studio"])
            self.assertEqual(compute(events, 2)["excluded_tags"], 1)

        def test_messy(self):
            events = [{"at": "2026-12-31T00:30:00+05:30", "mood": "thaka", "tags": [" art ", "art", "Art"]},
                      {"at": "2026-12-31T23:00:00-04:00", "mood": "busy", "tags": ["art"]},
                      {"at": "2026-12-31T10:00:00", "mood": "khush"}]
            before = json.dumps(events)
            result = compute(events)
            self.assertEqual(result["untagged_entries"], 1)
            self.assertEqual([r["tag"] for r in result["tags"]], ["Art", "art"])
            self.assertEqual(result["tags"][1]["entries"], 2)
            self.assertEqual(result["tags"][1]["distinct_days"], 1)
            self.assertEqual(json.dumps(events), before)
            self.assertEqual(compute([])["tags"], [])
            self.assertEqual(compute(list(reversed(events))), result)

        def test_adhura(self):
            good = {"at": "2026-12-31T09:00:00", "mood": "busy"}
            for bad in ({}, None, [], {**good, "at": "2026-12-31"},
                        {**good, "at": "2026-02-30T09:00:00"}, {**good, "mood": []},
                        {**good, "tags": "work"}, {**good, "tags": [" "]},
                        {**good, "tags": ["a\nb"]}, {**good, "tags": [True]},
                        {**good, "tags": ["x" * 129]}, {**good, "tags": ["x"] * 65}):
                with self.assertRaises(ValueError):
                    compute([bad])
            for bad in (True, 0, 1.5, 10001):
                with self.assertRaises(ValueError):
                    compute([], bad)
            for bad in (None, {}, [good] * 10001):
                with self.assertRaises(ValueError):
                    compute(bad)
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Cases))
    if not result.wasSuccessful():
        raise SystemExit(1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--test", action="store_true")
    group.add_argument("--data")
    args = parser.parse_args()
    if args.test:
        selftest()
        return
    try:
        data = json.loads(args.data)
        if not isinstance(data, dict):
            raise ValueError("JSON object required")
        print(json.dumps(compute(**data), ensure_ascii=True, allow_nan=False))
    except (ValueError, TypeError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
