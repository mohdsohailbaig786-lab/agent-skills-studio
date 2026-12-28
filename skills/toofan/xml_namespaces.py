"""Inventory namespace declarations in a saved XML document.
Usage: python3 skills/toofan/xml_namespaces.py < saved.txt
       python3 skills/toofan/xml_namespaces.py --test
Input: UTF-8 saved text on stdin. Output: one JSON object on stdout.
Failure: invalid input produces {"error": "invalid input"} and exit status 2.
Network: none; Python standard library only. Imports perform no I/O.
Limits: Declaration inventory only, not namespace scope resolution or schema validation. Rejects DTD/entities. Trusted-size inputs only; input is held in memory.
"""
import json
import sys

import io
import xml.etree.ElementTree as ET

def inspect(text):
    if "<!DOCTYPE" in text.upper() or "<!ENTITY" in text.upper():
        raise ValueError("DTD/entity declarations unsupported")
    found = []
    try:
        for event, pair in ET.iterparse(io.StringIO(text), events=("start-ns",)):
            prefix, uri = pair
            found.append({"prefix": prefix, "uri": uri})
    except ET.ParseError as exc:
        raise ValueError("invalid XML") from exc
    return {"declarations": found, "count": len(found)}


def selftest():
    assert inspect('<r xmlns="urn:a"/>')["declarations"] == [{"prefix":"", "uri":"urn:a"}]
    assert inspect('<r xmlns:p="urn:a"><p:x xmlns:p="urn:b"/></r>')["count"] == 2
    try:
        inspect('<r xmlns:p="urn:a">')
    except ValueError:
        pass
    else:
        raise AssertionError("accepted incomplete XML")
    print("PASS xml_namespaces: normal, messy, incomplete")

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
          
