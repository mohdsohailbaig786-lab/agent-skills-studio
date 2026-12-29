"""Inspect XLSX cached error cells and count formulas without recalculation.
Usage: python3 xlsx_cached_errors.py workbook.xlsx ; or --test.
Input: saved XLSX ZIP, <=2000 members, <=20 MiB total uncompressed.
Output: JSON formula count and error cell locations; invalid input exits 1.
Offline stdlib only. Never executes formulas or changes files. Cached values
can be stale; no errors is NOT proof formulas are correct. Trusted-size files.
Source: https://github.com/anthropics/skills
Upstream commit: 2c5958ecac7cee2b583967a2c4981d0f4a75c579
Credit: Anthropic and upstream contributors. License: Apache-2.0.
License notice: Licensed under the Apache License, Version 2.0;
you may not use this file except in compliance with the License.
Obtain it at https://www.apache.org/licenses/LICENSE-2.0 .
Distributed on an AS IS BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND.
See ANTHROPIC_APACHE_LICENSE.txt for the complete terms.
Modified by Toofan: compact offline adaptation, validation, CLI and selftests.
Upstream path: skills/xlsx/scripts/recalc.py (error-inventory concept).
Rewritten with zipfile/XML instead of openpyxl and LibreOffice; not a recalc port.
"""
import io
import json
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def inspect(source):
    result = {"total_formulas": 0, "total_errors": 0, "errors": []}
    with zipfile.ZipFile(source) as archive:
        items = archive.infolist()
        if len(items) > 2000 or sum(x.file_size for x in items) > 20 * 1024 * 1024:
            raise ValueError("archive exceeds limits")
        names = [x.filename for x in items]
        if len(set(names)) != len(names):
            raise ValueError("duplicate archive members")
        if "xl/workbook.xml" not in names:
            raise ValueError("not an XLSX workbook")
        sheets = sorted(n for n in names if re.fullmatch(r"xl/worksheets/[^/]+[.]xml", n))
        if not sheets:
            raise ValueError("no worksheets")
        for name in sheets:
            xml = archive.read(name)
            if b"<!DOCTYPE" in xml.upper() or b"<!ENTITY" in xml.upper() or b"\x00" in xml:
                raise ValueError("DTD/entities and non-UTF8 XML are unsupported")
            root = ET.fromstring(xml)
            if root.tag != NS + "worksheet":
                raise ValueError("unsupported worksheet namespace")
            for cell in root.iter(NS + "c"):
                if cell.find(NS + "f") is not None:
                    result["total_formulas"] += 1
                if cell.get("t") == "e":
                    result["total_errors"] += 1
                    value = cell.find(NS + "v")
                    result["errors"].append({"part": name, "cell": cell.get("r"), "error": value.text if value is not None else None})
    return result


def selftest():
    def fixture(xml, workbook=True):
        data = io.BytesIO()
        with zipfile.ZipFile(data, "w") as z:
            if workbook:
                z.writestr("xl/workbook.xml", "<workbook/>")
            z.writestr("xl/worksheets/sheet1.xml", xml)
        data.seek(0)
        return data
    wrap = lambda s: '<worksheet xmlns="' + NS[1:-1] + '"><sheetData><row>' + s + '</row></sheetData></worksheet>'
    normal = inspect(fixture(wrap('<c r="A1"><f>1+1</f><v>2</v></c><c r="B1" t="e"><v>#DIV/0!</v></c>')))
    assert normal["total_formulas"] == 1 and normal["total_errors"] == 1
    assert normal["errors"][0]["cell"] == "B1"
    assert inspect(fixture(wrap('')))["errors"] == []
    assert inspect(fixture(wrap('<c t="inlineStr"><is><t>#REF!</t></is></c>')))["total_errors"] == 0
    assert inspect(fixture(wrap('<c t="e"/>')))["errors"][0]["error"] is None
    for source in (io.BytesIO(b"bad"), fixture("<broken"), fixture(wrap(""), False), fixture('<!DOCTYPE x><x/>')):
        try:
            inspect(source)
        except (ValueError, zipfile.BadZipFile, ET.ParseError):
            pass
        else:
            raise AssertionError("invalid input accepted")
    print("PASS xlsx_cached_errors")


if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        selftest()
    else:
        try:
            if len(sys.argv) != 2:
                raise ValueError("usage: xlsx_cached_errors.py workbook.xlsx | --test")
            print(json.dumps(inspect(sys.argv[1])))
        except (ValueError, OSError, zipfile.BadZipFile, ET.ParseError, RuntimeError) as exc:
            print(json.dumps({"error": str(exc)}))
            sys.exit(1)
