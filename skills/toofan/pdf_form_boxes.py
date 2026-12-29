"""Audit PDF form label/entry rectangles from saved JSON (not a PDF parser).
Usage: python3 pdf_form_boxes.py fields.json ; or --test.
Input: upstream form_fields JSON, at most 1000 fields; finite ordered boxes.
Output: JSON messages; exit 1 for invalid input or geometric failures.
No network or dependencies; no PDF writing. Touching edges do not overlap.
Source: https://github.com/anthropics/skills
Upstream commit: 2c5958ecac7cee2b583967a2c4981d0f4a75c579
Credit: Anthropic and upstream contributors. License: Apache-2.0.
License notice: Licensed under the Apache License, Version 2.0;
you may not use this file except in compliance with the License.
Obtain it at https://www.apache.org/licenses/LICENSE-2.0 .
Distributed on an AS IS BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND.
See ANTHROPIC_APACHE_LICENSE.txt for the complete terms.
Modified by Toofan: compact offline adaptation, validation, CLI and selftests.
Upstream path: skills/pdf/scripts/check_bounding_boxes.py
"""
from dataclasses import dataclass
import json
import sys




@dataclass
class RectAndField:
    rect: list[float]
    rect_type: str
    field: dict


def get_bounding_box_messages(fields_json_stream) -> list[str]:
    messages = []
    fields = json.load(fields_json_stream)
    messages.append(f"Read {len(fields['form_fields'])} fields")

    def rects_intersect(r1, r2):
        disjoint_horizontal = r1[0] >= r2[2] or r1[2] <= r2[0]
        disjoint_vertical = r1[1] >= r2[3] or r1[3] <= r2[1]
        return not (disjoint_horizontal or disjoint_vertical)

    rects_and_fields = []
    for f in fields["form_fields"]:
        rects_and_fields.append(RectAndField(f["label_bounding_box"], "label", f))
        rects_and_fields.append(RectAndField(f["entry_bounding_box"], "entry", f))

    has_error = False
    for i, ri in enumerate(rects_and_fields):
        for j in range(i + 1, len(rects_and_fields)):
            rj = rects_and_fields[j]
            if ri.field["page_number"] == rj.field["page_number"] and rects_intersect(ri.rect, rj.rect):
                has_error = True
                if ri.field is rj.field:
                    messages.append(f"FAILURE: intersection between label and entry bounding boxes for `{ri.field['description']}` ({ri.rect}, {rj.rect})")
                else:
                    messages.append(f"FAILURE: intersection between {ri.rect_type} bounding box for `{ri.field['description']}` ({ri.rect}) and {rj.rect_type} bounding box for `{rj.field['description']}` ({rj.rect})")
                if len(messages) >= 20:
                    messages.append("Aborting further checks; fix bounding boxes and try again")
                    return messages
        if ri.rect_type == "entry":
            if "entry_text" in ri.field:
                font_size = ri.field["entry_text"].get("font_size", 14)
                entry_height = ri.rect[3] - ri.rect[1]
                if entry_height < font_size:
                    has_error = True
                    messages.append(f"FAILURE: entry bounding box height ({entry_height}) for `{ri.field['description']}` is too short for the text content (font size: {font_size}). Increase the box height or decrease the font size.")
                    if len(messages) >= 20:
                        messages.append("Aborting further checks; fix bounding boxes and try again")
                        return messages

    if not has_error:
        messages.append("SUCCESS: All bounding boxes are valid")
    return messages



def inspect(data):
    import io
    import math
    if not isinstance(data, dict) or not isinstance(data.get("form_fields"), list):
        raise ValueError("form_fields must be a list")
    if len(data["form_fields"]) > 1000:
        raise ValueError("at most 1000 fields")
    for f in data["form_fields"]:
        if not isinstance(f, dict) or not isinstance(f.get("description"), str):
            raise ValueError("description must be text")
        if type(f.get("page_number")) is not int or f["page_number"] < 1:
            raise ValueError("page_number must be a positive integer")
        for k in ("label_bounding_box", "entry_bounding_box"):
            r = f.get(k)
            if not isinstance(r, list) or len(r) != 4 or not all(type(x) in (int, float) and math.isfinite(x) for x in r):
                raise ValueError("box must contain four finite numbers")
            if r[0] >= r[2] or r[1] >= r[3]:
                raise ValueError("box must have positive width and height")
        if "entry_text" in f:
            e = f["entry_text"]
            if not isinstance(e, dict):
                raise ValueError("entry_text must be an object")
            size = e.get("font_size", 14)
            if type(size) not in (int, float) or not math.isfinite(size) or size <= 0:
                raise ValueError("font_size must be positive and finite")
    return get_bounding_box_messages(io.StringIO(json.dumps(data)))


def selftest():
    import copy
    f = {"description": "test", "page_number": 1,
         "label_bounding_box": [0, 0, 10, 20], "entry_bounding_box": [10, 0, 30, 20]}
    assert inspect({"form_fields": []})[-1].startswith("SUCCESS")
    assert inspect({"form_fields": [f]})[-1].startswith("SUCCESS")
    bad = copy.deepcopy(f)
    bad["entry_bounding_box"][0] = 9
    assert any("intersection" in x for x in inspect({"form_fields": [bad]}))
    other = copy.deepcopy(f)
    other["page_number"] = 2
    assert inspect({"form_fields": [f, other]})[-1].startswith("SUCCESS")
    small = copy.deepcopy(f)
    small["entry_text"] = {"font_size": 21}
    assert any("too short" in x for x in inspect({"form_fields": [small]}))
    for invalid in ({}, {"form_fields": [{}]}, {"form_fields": [dict(f, label_bounding_box=[0, 0, 0, 1])]}, {"form_fields": [dict(f, page_number=True)]}, {"form_fields": [dict(f, entry_text={"font_size": float("nan")})]}):
        try:
            inspect(invalid)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid input accepted")
    print("PASS pdf_form_boxes")


if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        selftest()
    else:
        try:
            if len(sys.argv) != 2:
                raise ValueError("usage: pdf_form_boxes.py fields.json | --test")
            with open(sys.argv[1], encoding="utf-8") as stream:
                messages = inspect(json.load(stream))
            print(json.dumps({"messages": messages}))
            sys.exit(int(any(x.startswith("FAILURE") for x in messages)))
        except (ValueError, OSError, TypeError, KeyError) as exc:
            print(json.dumps({"error": str(exc)}))
            sys.exit(1)
