"""Convert selected wide record fields into explicit long-form observations.

Usage: echo '{"records":[{"id":"a","x":3}],"id_field":"id","fields":["x"]}' | python3 skills/kohinoor/record_unpivot.py
Input: the JSON object shown; output: JSON list on stdout.
Failure: invalid/incomplete JSON or required fields -> stderr and exit 2.
Network: none; standard library only. No writes or import-time operations.
Exact field names; unique nonblank string IDs and distinct selected fields required. Missing selected values fail; null values are preserved. No matrix transpose, projection, aggregation or file reads.
Run offline tests: python3 skills/kohinoor/record_unpivot.py --test
"""
import json
import sys


def run(data):
    if not isinstance(data, dict) or not isinstance(data.get("records"), list):
        raise ValueError("records list required")
    key, fields = data.get("id_field"), data.get("fields")
    if not isinstance(key, str) or not key.strip() or not isinstance(fields, list):
        raise ValueError("id_field string and fields list required")
    if any(not isinstance(f, str) or not f.strip() for f in fields):
        raise ValueError("nonblank field names required")
    if len(set(fields)) != len(fields) or key in fields:
        raise ValueError("distinct value fields excluding id_field required")
    result, ids = [], set()
    for record in data["records"]:
        if not isinstance(record, dict) or any(f not in record for f in [key] + fields):
            raise ValueError("record lacks required fields")
        ident = record[key]
        if not isinstance(ident, str) or not ident.strip() or ident in ids:
            raise ValueError("unique nonblank string IDs required")
        ids.add(ident)
        for field in fields:
            result.append({"id": ident, "field": field, "value": record[field]})
    return result


def selftest():
    def rejects(value):
        try:
            run(value)
        except ValueError:
            return
        raise AssertionError("invalid input accepted")

    # Normal, messy, and incomplete input (all deterministic and offline).
    assert run({"records":[{"id":"a","x":3}],"id_field":"id","fields":["x"]}) == [{"id":"a","field":"x","value":3}]
    assert run({"records":[{"id":" a ","x":None,"y":"","ignored":9}],"id_field":"id","fields":["y","x"]}) == [{"id":" a ","field":"y","value":""},{"id":" a ","field":"x","value":None}]
    rejects({"records":[{"id":"a"}],"id_field":"id","fields":["x"]})
    rejects(None)
    assert run({"records": [], "id_field": "id", "fields": []}) == []
    print("PASS record_unpivot")


def main():
    if sys.argv[1:] == ["--test"]:
        selftest()
        return 0
    if sys.argv[1:]:
        print("usage: stdin JSON or --test", file=sys.stderr)
        return 2
    try:
        result = run(json.load(sys.stdin))
        print(json.dumps(result, ensure_ascii=True, allow_nan=False))
        return 0
    except (ValueError, TypeError) as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
  
