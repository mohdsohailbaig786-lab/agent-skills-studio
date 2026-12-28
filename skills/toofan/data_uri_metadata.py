"""Report media type, base64 flag and decoded byte length from a supplied data URI, without returning payload.
Usage: python3 skills/toofan/data_uri_metadata.py < input.txt
       python3 skills/toofan/data_uri_metadata.py --test
Input: trusted-size UTF-8 text on stdin; output: one JSON object.
Failures: invalid input returns JSON error and exit 1; unknown CLI flags exit nonzero.
Network: none; standard library only, imports have no side effects.
Limits: Strict base64 and percent escapes; no content sniffing, URL fetching or attachment-safety claims. Parameter values omitted.
"""

import json
import csv
import re
import base64
import binascii
from urllib.parse import unquote_to_bytes


def inspect(text):
    text = text.strip()
    if not text[:5].lower() == "data:" or "," not in text:
        raise ValueError("data URI required")
    header, payload = text[5:].split(",", 1)
    parts = header.split(";")
    media_type = parts.pop(0).lower() or "text/plain"
    if not re.fullmatch(r"[a-z0-9!#$&^_.+-]+/[a-z0-9!#$&^_.+-]+", media_type):
        raise ValueError("invalid media type")
    encoded = bool(parts and parts[-1].lower() == "base64")
    if encoded:
        parts.pop()
    if any("=" not in p or not p.split("=", 1)[0] for p in parts):
        raise ValueError("invalid parameter")
    if re.search(r"%(?![0-9a-fA-F]{2})", payload):
        raise ValueError("invalid percent escape")
    data = unquote_to_bytes(payload)
    if encoded:
        try:
            data = base64.b64decode(data, validate=True)
        except (ValueError, binascii.Error) as exc:
            raise ValueError("invalid base64") from exc
    return {"media_type": media_type, "base64": encoded, "bytes": len(data), "parameters": len(parts)}


def selftest():
    # Normal: omitted media type defaults to text/plain.
    assert inspect("data:,hello%20world") == dict(media_type="text/plain", base64=False, bytes=11, parameters=0)
    # Messy: surrounding whitespace, mixed case and parameter.
    assert inspect("  DATA:TEXT/PLAIN;charset=UTF-8;base64,aGk=\n") == dict(media_type="text/plain", base64=True, bytes=2, parameters=1)
    # Incomplete or malformed payloads fail closed.
    for text in ("data:text/plain", "data:;base64,?", "data:,%2"):
        try:
            inspect(text)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid input accepted")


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
