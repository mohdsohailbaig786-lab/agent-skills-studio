"""Map a constant-tempo musical grid to sample-accurate edit markers.
Usage: python3 skills/bijli/beat_grid.py input.json; --test for selftests.
Input JSON: {"bpm":120,"sample_rate":48000,"beats":4,"offset_seconds":0}.
Output JSON markers with beat number (1-based), seconds, nearest sample using
round-half-up for nonnegative positions. Compute each marker independently to
avoid cumulative rounding drift. bpm 1..1000, rate 1..384000, beats 1..100000;
offset 0..86400 seconds. No tempo changes, time signatures or beat detection.
Invalid/missing fields exit 2. Stdlib-only, fully offline; stdout JSON, no file
writes or import-time work. Input is a JSON file, not audio.
"""
import math


def run(data):
    bpm, rate, beats = data["bpm"], data["sample_rate"], data["beats"]
    offset = data.get("offset_seconds", 0)
    if type(bpm) not in (int, float) or not math.isfinite(bpm) or not 1 <= bpm <= 1000:
        raise ValueError("bpm must be finite, 1..1000")
    if type(rate) is not int or not 1 <= rate <= 384000:
        raise ValueError("sample_rate must be an integer, 1..384000")
    if type(beats) is not int or not 1 <= beats <= 100000:
        raise ValueError("beats must be an integer, 1..100000")
    if type(offset) not in (int, float) or not math.isfinite(offset) or not 0 <= offset <= 86400:
        raise ValueError("offset_seconds must be finite, 0..86400")
    out = []
    for i in range(beats):
        seconds = offset + i * 60 / bpm
        out.append({"beat": i + 1, "seconds": seconds, "sample": math.floor(seconds * rate + 0.5)})
    return {"markers": out}


def selftest():
    # normal: 120 bpm at 48kHz
    r = run({"bpm": 120, "sample_rate": 48000, "beats": 3})
    assert [x["sample"] for x in r["markers"]] == [0, 24000, 48000]
    # messy: fractional tempo/rate placement, offset and no drift
    r = run({"bpm": 137.5, "sample_rate": 44100, "beats": 1000, "offset_seconds": 0.125})
    assert r["markers"][0]["sample"] == 5513
    assert r["markers"][-1]["sample"] == math.floor((0.125 + 999 * 60 / 137.5) * 44100 + 0.5)
    # adhura: missing rate and invalid tempo/count
    for bad in ({"bpm": 120, "beats": 2}, {"bpm": 0, "sample_rate": 1, "beats": 2}, {"bpm": 120, "sample_rate": 48000, "beats": True}):
        try:
            run(bad)
        except (KeyError, ValueError, TypeError):
            pass
        else:
            raise AssertionError("invalid input accepted")

if __name__ == "__main__":
    import argparse
    import json
    import sys
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", nargs="?", help="UTF-8 JSON file")
    p.add_argument("--test", action="store_true")
    args = p.parse_args()
    if args.test:
        selftest()
        print("PASS: normal, messy, adhura")
    elif not args.input:
        p.error("input JSON file required (or --test)")
    else:
        try:
            with open(args.input, encoding="utf-8-sig") as stream:
                result = run(json.load(stream))
            print(json.dumps(result, allow_nan=False, ensure_ascii=False))
        except (ValueError, TypeError, KeyError, OSError, OverflowError) as exc:
            p.exit(2, "error: " + str(exc) + "\n")
