"""Audit saved TSV record widths against its first nonempty record.
Usage: python3 skills/toofan/tsv_width_audit.py < saved.txt
       python3 skills/toofan/tsv_width_audit.py --test
Input: UTF-8 saved text on stdin. Output: one JSON object on stdout.
Failure: invalid input produces {"error": "invalid input"} and exit status 2.
Network: none; Python standard library only. Imports perform no I/O.
Limits: Width check only, not formula/type validation; skips empty records, counts trailing empty cells; reports ending physical line. Trusted-size inputs only; input is held in memory.
"""
import json
import sys

import csv
import io

def inspect(text):
    rows = []
    try:
        reader = csv.reader(io.StringIO(text, newline=""), delimiter="\t", strict=True)
        for row in reader:
            if row:
                rows.append((reader.line_num, len(row)))
    except csv.Error as exc:
        raise ValueError("invalid TSV") from exc
    if not rows:
        raise ValueError("no records")
    width = rows[0][1]
    return {"expected_columns": width, "records": len(rows),
            "mismatches": [{"end_line": line, "columns": size}
                           for line, size in rows[1:] if size != width]}


def selftest():
    assert inspect('a\tb\n1\t2\n')["mismatches"] == []
    r = inspect('\n"a\tb"\tc\r\n1\n2\t3\t4\n')
    assert r["expected_columns"] == 2 and r["mismatches"] == [{"end_line":3,"columns":1},{"end_line":4,"columns":3}]
    try:
        inspect('a\tb\n"unfinished')
    except ValueError:
        pass
    else:
        raise AssertionError("accepted incomplete quoted field")
    print("PASS tsv_width_audit: normal, messy, incomplete")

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
          
