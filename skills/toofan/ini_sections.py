"""Inventory INI sections and explicitly declared option names without values.
Usage: python3 skills/toofan/ini_sections.py < saved.txt
       python3 skills/toofan/ini_sections.py --test
Input: UTF-8 saved text on stdin. Output: one JSON object on stdout.
Failure: invalid input produces {"error": "invalid input"} and exit status 2.
Network: none; Python standard library only. Imports perform no I/O.
Limits: ConfigParser syntax; case-sensitive keys, duplicate exact names rejected; no shell expansion. Uses stdlib internal section mapping to omit inherited keys. Trusted-size inputs only; input is held in memory.
"""
import json
import sys

import configparser

def inspect(text):
    parser = configparser.ConfigParser(interpolation=None, strict=True, allow_no_value=True)
    parser.optionxform = str
    try:
        parser.read_string(text.lstrip("\ufeff"))
    except configparser.Error as exc:
        raise ValueError("invalid INI") from exc
    # _sections is used deliberately to avoid inherited DEFAULT options.
    return {"defaults": list(parser.defaults()),
            "sections": [{"name": name, "keys": list(parser._sections[name])}
                         for name in parser.sections()]}


def selftest():
    assert inspect('[app]\nPort=80')["sections"] == [{"name":"app", "keys":["Port"]}]
    r = inspect('\ufeff; note\n[DEFAULT]\nbase=x\n[ app ]\nflag\nvalue = 100%')
    assert r["defaults"] == ["base"] and r["sections"][0]["keys"] == ["flag", "value"]
    try:
        inspect('[broken')
    except ValueError:
        pass
    else:
        raise AssertionError("accepted invalid INI")
    print("PASS ini_sections: normal, messy, incomplete")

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
          
