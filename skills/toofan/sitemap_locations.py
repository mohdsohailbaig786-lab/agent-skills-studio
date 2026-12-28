"""Extract HTTP(S) loc entries from a saved XML sitemap or sitemap index, preserving order. No crawling.
Usage: python3 skills/toofan/sitemap_locations.py < input.txt
Example input: <urlset><url><loc>https://example.org/a</loc></url></urlset>
Input: UTF-8 text on stdin. Output: JSON on stdout.
Failure: malformed/empty input raises ValueError; CLI exits 2 with stderr.
Network: none; standard library only. No files are written.
Self-test: python3 skills/toofan/sitemap_locations.py --test (normal, messy, incomplete).
"""
import json
import sys

import xml.etree.ElementTree as ET
from urllib.parse import urlsplit


def parse(text):
    if '<!DOCTYPE' in text.upper() or '<!ENTITY' in text.upper():
        raise ValueError('DTD/entities not supported')
    try:
        root = ET.fromstring(text)
    except ET.ParseError as exc:
        raise ValueError('invalid XML') from exc
    local = lambda tag: tag.rsplit('}', 1)[-1]
    kind = local(root.tag)
    if kind not in ('urlset', 'sitemapindex'):
        raise ValueError('expected sitemap root')
    child_tag = 'url' if kind == 'urlset' else 'sitemap'
    urls = []
    for item in root:
        if local(item.tag) != child_tag:
            continue
        locs = [node for node in item if local(node.tag) == 'loc']
        if len(locs) != 1:
            raise ValueError('entry must have one loc')
        url = (locs[0].text or '').strip()
        parts = urlsplit(url)
        if parts.scheme not in ('http', 'https') or not parts.hostname or parts.username or any(c.isspace() for c in url):
            raise ValueError('invalid HTTP location')
        if url not in urls:
            urls.append(url)
    if not urls:
        raise ValueError('no locations')
    return {'kind': kind, 'locations': urls}


def selftest():
    assert parse('<urlset><url><loc>https://example.org/a</loc></url></urlset>')['locations'] == ['https://example.org/a']
    assert parse('<sitemapindex xmlns="urn:test"> <sitemap><loc> https://example.org/map?a=1&amp;b=2 </loc></sitemap></sitemapindex>')['locations'] == ['https://example.org/map?a=1&b=2']
    for bad in ['', '<urlset><url/></urlset>', '<urlset>']:
        try:
            parse(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('incomplete sitemap accepted')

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
            
