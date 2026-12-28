"""Inventory timing ranges in saved WebVTT caption text without caption bodies.
Usage: python3 skills/toofan/webvtt_cues.py < saved.txt
       python3 skills/toofan/webvtt_cues.py --test
Input: UTF-8 saved text on stdin. Output: one JSON object on stdout.
Failure: invalid input produces {"error": "invalid input"} and exit status 2.
Network: none; Python standard library only. Imports perform no I/O.
Limits: Timing-line scanner, not full WebVTT grammar; NOTE blocks skipped, cue text/settings not validated; no overlap policy. Trusted-size inputs only; input is held in memory.
"""
import json
import sys

import re

STAMP = re.compile(r"^(?:(\d{2,}):)?([0-5]\d):([0-5]\d)\.(\d{3})$")

def milliseconds(value):
    match = STAMP.fullmatch(value)
    if not match:
        raise ValueError("timestamp")
    hours, minutes, seconds, fraction = match.groups()
    return ((int(hours or 0)*60 + int(minutes))*60 + int(seconds))*1000 + int(fraction)

def inspect(text):
    lines = text.lstrip("\ufeff").splitlines()
    if not lines or not re.fullmatch(r"WEBVTT(?:[ \t].*)?", lines[0]):
        raise ValueError("missing header")
    cues = []
    errors = []
    in_note = False
    for number, line in enumerate(lines[1:], 2):
        if not line.strip():
            in_note = False
        if line == "NOTE" or line.startswith(("NOTE ", "NOTE\t")):
            in_note = True
        if in_note or "-->" not in line:
            continue
        try:
            left, right = line.split("-->")
            start = milliseconds(left.strip())
            end = milliseconds(right.strip().split()[0])
            if end < start:
                raise ValueError("reversed range")
            cues.append({"line": number, "start_ms": start, "end_ms": end})
        except (ValueError, IndexError):
            errors.append(number)
    return {"cues": cues, "invalid_timing_lines": errors}


def selftest():
    assert inspect('WEBVTT\n\n00:01.000 --> 00:02.500\nHi')["cues"] == [{"line":3,"start_ms":1000,"end_ms":2500}]
    r = inspect('\ufeffWEBVTT demo\r\n\r\nNOTE ignore --> this\r\n\r\nid\r\n01:00:00.000 --> 01:00:02.000 align:start\r\ntext')
    assert len(r["cues"]) == 1 and r["invalid_timing_lines"] == []
    assert inspect('WEBVTT\n\n00:01.000 -->')["invalid_timing_lines"] == [3]
    print("PASS webvtt_cues: normal, messy, incomplete")

if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        selftest()
    else:
        try:
            if sys.argv[1:]:
                raise ValueError("arguments")
            print(json.dumps(inspect(sys.stdin.read()), ensure_ascii=True))
        except (ValueError, TypeError, RecursionError):
            print(json.dumps({"error": "invalid input"}))
            sys.exit(2)
          
