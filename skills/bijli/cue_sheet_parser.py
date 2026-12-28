"""Parse a restricted single-file AUDIO CD cue sheet into track offsets.
Usage: python3 skills/bijli/cue_sheet_parser.py input.json; --test for selftests.
Input JSON: {"cue":"FILE song.wav WAVE\nTRACK 01 AUDIO\nINDEX 01 00:00:00"}.
Output JSON: source filename and track offsets in CD frames (75/second) and
seconds. shlex handles quoted filenames, BOM/CRLF and extra whitespace.
Only FILE (WAVE), TRACK (AUDIO), INDEX 01 are accepted, plus ignored REM,
TITLE and PERFORMER metadata. Other directives/multiple files fail closed;
not a general CUE implementation. Missing indexes, nonascending offsets or
track numbers and invalid seconds/frames fail (exit 2). Does not read the
referenced audio or verify its duration/existence. Stdlib-only, offline,
stdout JSON only, no writes or import-time work. Cue length <=1000000 chars.
"""
import shlex


def run(data):
    text = data["cue"]
    if not isinstance(text, str) or not 1 <= len(text) <= 1000000:
        raise ValueError("cue must be nonempty bounded text")
    source, tracks, current = None, [], None
    for line in text.lstrip("\ufeff").splitlines():
        parts = shlex.split(line)
        if not parts:
            continue
        op = parts[0].upper()
        if op in ("REM", "TITLE", "PERFORMER"):
            continue
        if op == "FILE" and len(parts) == 3 and parts[2].upper() == "WAVE" and source is None and not tracks and parts[1]:
            source = parts[1]
        elif op == "TRACK" and len(parts) == 3 and parts[2].upper() == "AUDIO" and source is not None:
            if current is not None and "cd_frames" not in current:
                raise ValueError("track missing INDEX 01")
            number = int(parts[1])
            if not 1 <= number <= 99 or (tracks and number <= tracks[-1]["track"]):
                raise ValueError("track numbers must increase, 1..99")
            current = {"track": number}
            tracks.append(current)
        elif op == "INDEX" and len(parts) == 3 and parts[1] == "01" and current is not None and "cd_frames" not in current:
            stamp = parts[2].split(":")
            if len(stamp) != 3 or any(not x.isascii() or not x.isdigit() for x in stamp):
                raise ValueError("expected MM:SS:FF")
            minutes, seconds, frames = map(int, stamp)
            if not 0 <= seconds < 60 or not 0 <= frames < 75:
                raise ValueError("invalid CD timestamp")
            total = (minutes * 60 + seconds) * 75 + frames
            if len(tracks) > 1 and total <= tracks[-2]["cd_frames"]:
                raise ValueError("track offsets must strictly increase")
            current.update(cd_frames=total, seconds=total / 75)
        else:
            raise ValueError("unsupported or misplaced cue directive: " + op)
    if source is None or not tracks or "cd_frames" not in tracks[-1]:
        raise ValueError("FILE, TRACK and INDEX 01 required")
    return {"source": source, "tracks": tracks}


def selftest():
    # normal: two tracks, precise 75fps conversion
    r = run({"cue": 'FILE song.wav WAVE\nTRACK 01 AUDIO\nINDEX 01 00:00:00\nTRACK 02 AUDIO\nINDEX 01 01:02:03'})
    assert r["source"] == "song.wav" and r["tracks"][1]["cd_frames"] == 4653
    # messy: BOM, CRLF, quotes and whitespace
    r = run({"cue": '\ufeffFILE "my song.wav" WAVE\r\n  REM note\r\n TRACK 01 AUDIO\r\n INDEX 01 00:00:01\r\n'})
    assert r["source"] == "my song.wav" and r["tracks"][0]["cd_frames"] == 1
    # adhura: missing index, invalid frame number, missing cue
    for bad in ({}, {"cue": "FILE a WAVE\nTRACK 01 AUDIO"}, {"cue": "FILE a WAVE\nTRACK 01 AUDIO\nINDEX 01 00:00:75"}):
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
