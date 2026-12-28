"""Count the first recognizable severity token per nonblank saved log line without emitting messages.
Usage: python3 skills/toofan/log_level_counts.py < input.txt
       python3 skills/toofan/log_level_counts.py --test
Input: trusted-size UTF-8 text on stdin; output: one JSON object.
Failures: invalid input returns JSON error and exit 1; unknown CLI flags exit nonzero.
Network: none; standard library only, imports have no side effects.
Limits: Case-insensitive token heuristic, not a log-format parser; a severity word in message text can be counted. WARN maps to WARNING and FATAL to CRITICAL.
"""

import json
import csv
import re


LEVEL = re.compile(r"\b(TRACE|DEBUG|INFO|WARN|WARNING|ERROR|FATAL|CRITICAL)\b", re.I)


def inspect(text):
    counts = dict.fromkeys(("TRACE", "DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"), 0)
    unclassified = 0
    for line in text.splitlines():
        if not line.strip():
            continue
        match = LEVEL.search(line)
        if match:
            level = match.group(1).upper()
            counts[{"WARN": "WARNING", "FATAL": "CRITICAL"}.get(level, level)] += 1
        else:
            unclassified += 1
    return {"levels": counts, "unclassified": unclassified}


def selftest():
    # Normal.
    r = inspect("INFO ready\nERROR failed")
    assert r["levels"]["INFO"] == 1 and r["levels"]["ERROR"] == 1 and r["unclassified"] == 0
    # Messy: mixed case, aliases, blanks and only first severity counted.
    r = inspect("2026-01-01 [warn] error later\r\n\r\n fatal: stop\nINFOGRAPHIC")
    assert r["levels"]["WARNING"] == r["levels"]["CRITICAL"] == r["unclassified"] == 1
    assert sum(r["levels"].values()) == 2
    # Incomplete line supplies no invented severity.
    r = inspect("2026-01-")
    assert sum(r["levels"].values()) == 0 and r["unclassified"] == 1


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["--test"]:
        selftest()
        print("PASS")
    elif sys.argv[1:]:
        raise SystemExit("Use --test or provide UTF-8 text on stdin")
    else:
        try:
            print(json.dumps(inspect(sys.stdin.read()), ensure_ascii=True))
        except (ValueError, TypeError, csv.Error) as exc:
            print(json.dumps({"error": "invalid input"}))
            raise SystemExit(1)
