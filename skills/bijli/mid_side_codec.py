"""Encode stereo L/R to mid/side, or decode mid/side back to stereo.
Usage: python3 skills/bijli/mid_side_codec.py input.json; --test for selftests.
Input JSON: {"mode":"encode","frames":[[0.8,0.2],[-0.2,0.4]]}.
Decode uses the same frames field with [mid,side] pairs. M=(L+R)/2,
S=(L-R)/2; L=M+S, R=M-S. Output JSON frames and mode. Finite numeric pairs,
1..1000000 frames, no implicit padding, clipping, gain or normalization.
Missing/invalid input exits 2. No files written. Stdlib-only, offline, no
network or import side effects. Arrays are in memory; this is not a WAV decoder.
"""
import math


def run(data):
    mode, frames = data["mode"], data["frames"]
    if mode not in ("encode", "decode"):
        raise ValueError("mode must be encode or decode")
    if not isinstance(frames, list) or not 1 <= len(frames) <= 1000000:
        raise ValueError("nonempty bounded frames list required")
    out = []
    for pair in frames:
        if not isinstance(pair, list) or len(pair) != 2 or any(type(x) not in (int, float) or not math.isfinite(x) or abs(x) > 1 for x in pair):
            raise ValueError("each frame needs two finite values in [-1,1]")
        a, b = pair
        out.append([a / 2 + b / 2, a / 2 - b / 2] if mode == "encode" else [a + b, a - b])
    return {"mode": mode, "frames": out}


def selftest():
    # normal: exact round trip
    src = [[0.75, 0.25], [-0.5, 0.5]]
    encoded = run({"mode": "encode", "frames": src})["frames"]
    assert encoded == [[0.5, 0.25], [0.0, -0.5]]
    assert run({"mode": "decode", "frames": encoded})["frames"] == src
    # messy: anti-phase, integers, and mono-compatible sum
    assert run({"mode": "encode", "frames": [[1, -1], [0, 0]]})["frames"] == [[0, 1], [0, 0]]
    # adhura: incomplete pair, missing mode, non-finite sample
    for bad in ({"mode": "encode", "frames": [[1]]}, {"frames": [[0, 0]]}, {"mode": "decode", "frames": [[float("inf"), 0]]}):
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
