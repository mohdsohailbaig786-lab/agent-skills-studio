"""Report spreadsheet formula-like CSV cells without executing or rewriting them. Heuristic, not a sanitizer.
Usage: python3 skills/toofan/csv_formula_audit.py < input.txt
Example input: name,value
Input: UTF-8 text on stdin. Output: JSON on stdout.
Failure: malformed/empty input raises ValueError; CLI exits 2 with stderr.
Network: none; standard library only. No files are written.
Self-test: python3 skills/toofan/csv_formula_audit.py --test (normal, messy, incomplete).
"""
import json
import sys

import csv
import io


def parse(text):
    if not text.strip():
        raise ValueError('empty CSV')
    try:
        rows = list(csv.reader(io.StringIO(text.lstrip('\ufeff')), strict=True))
    except csv.Error as exc:
        raise ValueError('invalid CSV') from exc
    width = len(rows[0])
    if not width or any(len(row) != width for row in rows):
        raise ValueError('ragged CSV')
    cells = []
    for r, row in enumerate(rows, 1):
        for c, value in enumerate(row, 1):
            stripped = value.lstrip()
            if stripped.startswith(('=', '+', '-', '@')):
                cells.append({'row': r, 'column': c, 'prefix': stripped[0]})
    return {'rows': len(rows), 'columns': width, 'suspect_cells': cells}


def selftest():
    assert parse('name,value\na,5')['suspect_cells'] == []
    assert parse('\ufeffname,value\r\na,"  =SUM(1,2)"\r\n')['suspect_cells'] == [{'row': 2, 'column': 2, 'prefix': '='}]
    for bad in ['', 'a,b\nc', 'a,"unfinished']:
        try:
            parse(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('incomplete CSV accepted')

if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        selftest()
        print("PASS: normal, messy, incomplete")
    else:
        try:
            if len(sys.argv) != 1:
                raise ValueError("use stdin or --test")
            print(json.dumps(parse(sys.stdin.read()), ensure_ascii=False))
        except (ValueError, TypeError) as exc:
            print(str(exc), file=sys.stderr)
            sys.exit(2)
          
