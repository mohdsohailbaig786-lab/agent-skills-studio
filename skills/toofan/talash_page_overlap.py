"""Audit saved TALASH pagination for repeated exact URLs and missing page numbers.
stdin: {"query":"water", "provider":"wikipedia", "pages":[
{"page":1,"ok":true,"results":[{"url":"https://example.org/a"}]}]}
Caller must label comparable pages of one query/provider; no pagination is fetched.
Failed pages are unknown, not empty successes. Sorted numeric pages; URLs retain
exact spelling. Ratios count unique new URLs / unique page URLs; empty -> null.
No canonicalization, quality score, end-of-results claim or network calls. --test.
"""
import copy
import json
import sys
from urllib.parse import urlsplit


def _url(value):
    if not isinstance(value, str) or not value or len(value) > 8000:
        raise ValueError("URL string required")
    if any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in value):
        raise ValueError("URL whitespace/control rejected")
    try:
        u = urlsplit(value)
        port = u.port
        if u.scheme not in ("http", "https") or not u.hostname or u.username is not None or u.password is not None:
            raise ValueError("HTTP(S) URL without credentials required")
    except ValueError as exc:
        raise ValueError("malformed HTTP(S) URL") from exc
    return value


def analyze(data):
    if not isinstance(data, dict):
        raise ValueError("object required")
    for name in ("query", "provider"):
        if not isinstance(data.get(name), str) or not data[name].strip() or len(data[name]) > 4000:
            raise ValueError("explicit query and provider required")
    pages = data.get("pages")
    if not isinstance(pages, list) or len(pages) > 100:
        raise ValueError("pages list up to 100 required")
    numbers = set()
    total = 0
    for page in pages:
        if not isinstance(page, dict) or type(page.get("page")) is not int or not 1 <= page["page"] <= 10000:
            raise ValueError("integer page number 1..10000 required")
        if page["page"] in numbers or type(page.get("ok")) is not bool:
            raise ValueError("unique pages with explicit boolean ok required")
        numbers.add(page["page"])
        if page["ok"]:
            rows = page.get("results")
            if not isinstance(rows, list) or len(rows) > 1000:
                raise ValueError("successful results list up to 1000 required")
            total += len(rows)
            if total > 10000:
                raise ValueError("at most 10000 successful result rows")
            for row in rows:
                if not isinstance(row, dict):
                    raise ValueError("result objects required")
                _url(row.get("url"))
    seen = {}
    output = []
    failed = []
    for page in sorted(pages, key=lambda p: p["page"]):
        number = page["page"]
        if not page["ok"]:
            failed.append(number)
            output.append({"page": number, "status": "unknown"})
            continue
        local = {}
        repeats = []
        within = []
        new = 0
        for pos, row in enumerate(page["results"], 1):
            url = row["url"]
            if url in local:
                within.append({"url": url, "position": pos, "first_position": local[url]})
                continue
            local[url] = pos
            if url in seen:
                repeats.append({"url": url, "position": pos, "first_page": seen[url][0], "first_position": seen[url][1]})
            else:
                seen[url] = (number, pos)
                new += 1
        output.append({"page": number, "status": "observed", "unique_urls": len(local),
                       "new_urls": new, "new_fraction": new / len(local) if local else None,
                       "cross_page_repeats": repeats, "within_page_duplicates": within})
    missing = sorted(set(range(1, max(numbers, default=0) + 1)) - numbers)
    return {"query": data["query"], "provider": data["provider"], "pages": output,
            "unique_urls": len(seen), "failed_pages": failed, "missing_pages": missing}


def selftest():
    def page(n, *urls):
        return {"page": n, "ok": True, "results": [{"url": "https://e.example/" + u} for u in urls]}
    d = {"query": "water", "provider": "saved", "pages": [page(3, "a", "c", "c"), page(1, "a", "b"), {"page": 4, "ok": False}, page(5)]}
    old = copy.deepcopy(d)
    r = analyze(d)
    assert r["missing_pages"] == [2] and r["failed_pages"] == [4]
    assert r["unique_urls"] == 3 and d == old
    p = r["pages"][1]
    assert p["new_fraction"] == 0.5 and p["new_urls"] == 1
    assert p["cross_page_repeats"][0]["first_page"] == 1
    assert p["within_page_duplicates"][0]["position"] == 3
    assert r["pages"][2] == {"page": 4, "status": "unknown"}
    assert r["pages"][3]["new_fraction"] is None
    empty = {"query": "q", "provider": "p", "pages": []}
    assert analyze(empty)["missing_pages"] == []
    exact = dict(empty, pages=[page(1, "a", "a#fragment"), page(2, "a")])
    assert analyze(exact)["pages"][1]["new_fraction"] == 0
    assert analyze(exact)["unique_urls"] == 2
    for pages in [[page(1), page(1)], [{"page": True, "ok": True, "results": []}],
                  [{"page": 1, "ok": 1, "results": []}], [{"page": 1, "ok": True}],
                  [{"page": 1, "ok": True, "results": [None]}]]:
        try:
            analyze(dict(empty, pages=pages))
        except ValueError:
            pass
        else:
            raise AssertionError(pages)
    for u in ["/relative", "https://user:pass@e.example/", "https://e.example:bad/", "https://e.example/a b", "ftp://e.example/", ""]:
        try:
            _url(u)
        except ValueError:
            pass
        else:
            raise AssertionError(u)
    print("talash_page_overlap selftest PASS")
    return True


def main():
    if sys.argv[1:] == ["--test"]:
        selftest()
        return 0
    try:
        if sys.argv[1:]:
            raise ValueError("use stdin JSON or --test")
        raw = sys.stdin.read(2000001)
        if len(raw) > 2000000:
            raise ValueError("input too large")
        print(json.dumps(analyze(json.loads(raw)), ensure_ascii=False))
        return 0
    except (ValueError, TypeError, OverflowError) as exc:
        print(json.dumps({"error": str(exc)}))
        return 2


if __name__ == "__main__":
    sys.exit(main())
