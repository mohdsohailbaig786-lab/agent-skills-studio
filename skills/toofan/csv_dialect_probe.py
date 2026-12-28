"""Probe comma, tab, semicolon and pipe delimiters in saved tabular text and report only consistent candidate widths.
Usage: python3 skills/toofan/csv_dialect_probe.py < input.txt
       python3 skills/toofan/csv_dialect_probe.py --test
Input: trusted-size UTF-8 text on stdin; output: one JSON object.
Failures: invalid input returns JSON error and exit 1; unknown CLI flags exit nonzero.
Network: none; standard library only, imports have no side effects.
Limits: Needs at least two nonempty records with equal width greater than one; ambiguous candidates remain unselected. This is a heuristic, not schema validation or automatic conversion.
"""

import json
import csv
import io


def inspect(text):
    candidates = []
    for delimiter in (",", "\t", ";", "|"):
        try:
            rows = [row for row in csv.reader(io.StringIO(text, newline=""), delimiter=delimiter, strict=True) if row]
        except csv.Error:
            continue
        if len(rows) >= 2 and len(rows[0]) > 1 and all(len(row) == len(rows[0]) for row in rows):
            candidates.append({"delimiter": delimiter, "columns": len(rows[0]), "records": len(rows)})
    return {"candidates": candidates, "selected": candidates[0]["delimiter"] if len(candidates) == 1 else None}


def selftest():
    # Normal.
    assert inspect("a,b\n1,2\n") == {"candidates": [{"delimiter": ",", "columns": 2, "records": 2}], "selected": ","}
    # Messy: quoted delimiter, embedded newline, CRLF and empty records.
    assert inspect('a;b\r\n\r\n"x;y\nz";2\r\n')["selected"] == ";"
    # Incomplete, malformed and ambiguous inputs stay unselected.
    for text in ("a,b", '"a,b\n1,2', "a,b;c\n1,2;3"):
        assert inspect(text)["selected"] is None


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
