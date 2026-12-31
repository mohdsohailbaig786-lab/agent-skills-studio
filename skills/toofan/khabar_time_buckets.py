"""KHABAR publication histogram over an explicit half-open UTC window.
Usage: python3 skills/toofan/khabar_time_buckets.py < saved.json
Input: {"edition":{"headlines":[{"published":"2026-12-31T00:00:00Z"}]},
        "start":"2026-12-31T00:00:00Z", "end":"2027-01-01T00:00:00Z",
        "bucket_seconds":3600}
Offline stdlib; no fetch/cache writes. Counts supplied rows, not unique stories.
Zero buckets describe this edition only, NOT publication silence or completeness.
Missing and invalid/naive datelines remain explicit one-based unknown positions.
ISO or RFC aware datelines accepted; boundaries normalize to UTC. --test offline.
"""
import copy
import json
import sys
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime


def _time(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("aware timestamp required")
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        try:
            dt = parsedate_to_datetime(value)
        except (ValueError, TypeError, OverflowError) as exc:
            raise ValueError("invalid timestamp") from exc
    if dt.tzinfo is None or dt.utcoffset() is None:
        raise ValueError("timezone required")
    return dt.astimezone(timezone.utc)


def analyze(data):
    if not isinstance(data, dict):
        raise ValueError("object required")
    edition = data.get("edition")
    if not isinstance(edition, dict) or ("ok" in edition and edition["ok"] is not True):
        raise ValueError("successful edition required")
    rows = edition.get("headlines")
    if not isinstance(rows, list) or len(rows) > 10000:
        raise ValueError("headlines list up to 10000 required")
    start, end = _time(data.get("start")), _time(data.get("end"))
    width = data.get("bucket_seconds")
    if type(width) is not int or not 1 <= width <= 31536000 or end <= start:
        raise ValueError("positive window and integer bucket_seconds 1..31536000 required")
    step = timedelta(seconds=width)
    count = (end - start) // step + bool((end - start) % step)
    if count > 1000:
        raise ValueError("at most 1000 buckets")
    bins = []
    for i in range(count):
        left = start + i * step
        right = left + min(step, end - left)
        bins.append({"start": left.isoformat(), "end": right.isoformat(), "positions": []})
    out = {"buckets": bins, "missing": [], "invalid": [], "before": [], "at_or_after_end": []}
    for pos, row in enumerate(rows, 1):
        if not isinstance(row, dict):
            raise ValueError("headline objects required")
        value = row.get("published")
        if value is None or (isinstance(value, str) and not value.strip()):
            out["missing"].append(pos)
            continue
        try:
            stamp = _time(value)
        except (ValueError, OverflowError):
            out["invalid"].append(pos)
            continue
        if stamp < start:
            out["before"].append(pos)
        elif stamp >= end:
            out["at_or_after_end"].append(pos)
        else:
            bins[(stamp - start) // step]["positions"].append(pos)
    for bucket in bins:
        bucket["count"] = len(bucket["positions"])
    out["counted"] = sum(b["count"] for b in bins)
    return out


def selftest():
    d = {"edition": {"ok": True, "headlines": [{"published": x} for x in [
        "2026-12-31T00:00:00Z", "Thu, 31 Dec 2026 01:00:00 +0100",
        "2026-12-31T01:00:00Z", "2026-12-31T02:30:00Z",
        "2026-12-30T23:59:59Z", None, "bad", "2026-12-31T00:30:00", " "]]},
        "start": "2026-12-31T00:00:00Z", "end": "2026-12-31T02:30:00Z", "bucket_seconds": 3600}
    old = copy.deepcopy(d)
    r = analyze(d)
    assert [b["count"] for b in r["buckets"]] == [2, 1, 0]
    assert r["buckets"][0]["positions"] == [1, 2]
    assert r["buckets"][-1]["end"] == "2026-12-31T02:30:00+00:00"
    assert (r["before"], r["at_or_after_end"], r["missing"], r["invalid"]) == ([5], [4], [6, 9], [7, 8])
    assert d == old
    empty = copy.deepcopy(d)
    empty["edition"] = {"headlines": []}
    assert analyze(empty)["counted"] == 0
    for key, value in [("bucket_seconds", True), ("bucket_seconds", 0), ("bucket_seconds", 1),
                       ("start", d["end"]), ("end", "bad"), ("edition", {"ok": False, "headlines": []}),
                       ("edition", {"headlines": [3]}), ("edition", {"headlines": None})]:
        bad = copy.deepcopy(d)
        bad[key] = value
        try:
            analyze(bad)
        except ValueError:
            pass
        else:
            raise AssertionError((key, value))
    assert analyze(empty)["buckets"][0]["count"] == 0
    print("khabar_time_buckets selftest PASS")
    return True


def main():
    if sys.argv[1:] == ["--test"]:
        selftest()
        return 0
    try:
        if sys.argv[1:]:
            raise ValueError("use stdin JSON or --test")
        raw = sys.stdin.read(2000001)
        if len(raw) > 2000000:
            raise ValueError("input too large")
        print(json.dumps(analyze(json.loads(raw)), ensure_ascii=False))
        return 0
    except (ValueError, TypeError, OverflowError) as exc:
        print(json.dumps({"error": str(exc)}))
        return 2


if __name__ == "__main__":
    sys.exit(main())
