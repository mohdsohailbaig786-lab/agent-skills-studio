"""Reorder, duplicate or insert silent channels in interleaved PCM JSON frames.
Usage: python3 skills/bijli/channel_router.py input.json; --test for selftests.
Input: {"frames":[[0.1,0.2],[0.3,0.4]],"map":[1,0,null]}.
map entries are zero-based source channel integers or null for silence.
Output JSON frames. Input 1..100000 frames, fixed width 1..32, map 1..32;
finite numeric samples in [-1,1]. No gain, mixing, normalization or resampling;
channel labels/layout interpretation remains caller responsibility. Not WAV IO.
Invalid/ragged/missing input exits 2. Stdlib only; offline, stdout only, no
writes or import-time effects. Memory grows with frames times output channels.
"""
import math


def run(data):
    frames, mapping = data["frames"], data["map"]
    if not isinstance(frames, list) or not 1 <= len(frames) <= 100000:
        raise ValueError("nonempty bounded frames list required")
    if not isinstance(frames[0], list) or not 1 <= len(frames[0]) <= 32:
        raise ValueError("frame width must be 1..32")
    width = len(frames[0])
    if not isinstance(mapping, list) or not 1 <= len(mapping) <= 32:
        raise ValueError("map needs 1..32 entries")
    if any(x is not None and (type(x) is not int or not 0 <= x < width) for x in mapping):
        raise ValueError("map entries must be valid source indices or null")
    out = []
    for frame in frames:
        if not isinstance(frame, list) or len(frame) != width or any(type(x) not in (int, float) or not math.isfinite(x) or abs(x) > 1 for x in frame):
            raise ValueError("fixed-width finite normalized PCM frames required")
        out.append([0.0 if i is None else frame[i] for i in mapping])
    return {"frames": out}


def selftest():
    # normal: stereo swap
    assert run({"frames": [[0.1, 0.2]], "map": [1, 0]})["frames"] == [[0.2, 0.1]]
    # messy: duplicate mono, silence padding, integer endpoint
    assert run({"frames": [[-1], [1]], "map": [0, None, 0]})["frames"] == [[-1, 0, -1], [1, 0, 1]]
    # adhura: ragged frame, bad index, missing mapping
    for bad in ({"frames": [[0, 1], [0]], "map": [0]}, {"frames": [[0]], "map": [1]}, {"frames": [[0]]}):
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
