"""Inventory saved HTML form-control structure without field values.
Usage: python3 skills/toofan/html_form_fields.py < saved.txt
       python3 skills/toofan/html_form_fields.py --test
Input: UTF-8 saved text on stdin. Output: one JSON object on stdout.
Failure: invalid input produces {"error": "invalid input"} and exit status 2.
Network: none; Python standard library only. Imports perform no I/O.
Limits: No JS, browser validation, form association or option extraction; tolerant HTML parser. Names may be sensitive. Trusted-size inputs only; input is held in memory.
"""
import json
import sys

from html.parser import HTMLParser

class Inventory(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.controls = []
    def handle_starttag(self, tag, attrs):
        if tag not in {"input", "select", "textarea", "button"}:
            return
        attrs = dict(attrs)
        self.controls.append({"tag": tag, "name": attrs.get("name"),
                              "type": attrs.get("type", "text" if tag == "input" else None),
                              "required": "required" in attrs,
                              "disabled": "disabled" in attrs})
    handle_startendtag = handle_starttag

def inspect(text):
    parser = Inventory()
    parser.feed(text)
    parser.close()
    return {"controls": parser.controls, "count": len(parser.controls)}


def selftest():
    r = inspect('<form><input name="q" required value="secret"></form>')
    assert r["controls"] == [{"tag":"input", "name":"q", "type":"text", "required":True, "disabled":False}]
    assert inspect('<INPUT NAME=x DISABLED><textarea name="note">hidden</textarea>')["count"] == 2
    # Incomplete HTML is tolerated; an unfinished tag is not invented.
    assert inspect('<form><input name="x"')["count"] == 0
    print("PASS html_form_fields: normal, messy, incomplete")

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
          
