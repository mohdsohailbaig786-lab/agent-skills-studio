"""Extract title, meta fields and canonical hrefs from saved HTML source. No JavaScript rendering or URL resolution; not a completeness validator.
Usage: python3 skills/toofan/html_metadata.py < input.txt
Example input: <title>Example</title>
Input: UTF-8 text on stdin. Output: JSON on stdout.
Failure: malformed/empty input raises ValueError; CLI exits 2 with stderr.
Network: none; standard library only. No files are written.
Self-test: python3 skills/toofan/html_metadata.py --test (normal, messy, incomplete).
"""
import json
import sys

from html.parser import HTMLParser


class Metadata(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title_depth = 0
        self.title_parts = []
        self.meta = {}
        self.canonicals = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'title':
            self.title_depth += 1
        elif tag == 'meta':
            key = attrs.get('name') or attrs.get('property')
            if key and attrs.get('content') is not None:
                self.meta.setdefault(key.lower(), []).append(attrs['content'])
        elif tag == 'link' and 'canonical' in (attrs.get('rel') or '').lower().split():
            if attrs.get('href'):
                self.canonicals.append(attrs['href'])

    def handle_endtag(self, tag):
        if tag == 'title':
            self.title_depth = max(0, self.title_depth - 1)

    def handle_data(self, data):
        if self.title_depth:
            self.title_parts.append(data)


def parse(text):
    parser = Metadata()
    parser.feed(text)
    parser.close()
    title = ' '.join(''.join(parser.title_parts).split())
    if parser.title_depth:
        raise ValueError('unclosed title')
    if not title and not parser.meta and not parser.canonicals:
        raise ValueError('no metadata')
    return {'title': title or None, 'meta': parser.meta, 'canonical_hrefs': parser.canonicals}


def selftest():
    assert parse('<title>Example</title>')['title'] == 'Example'
    result = parse('<TITLE> A &amp; B </TITLE><META NAME="Description" content="one"><meta name="description" content="two"><link rel="alternate canonical" href="/a">')
    assert result == {'title': 'A & B', 'meta': {'description': ['one', 'two']}, 'canonical_hrefs': ['/a']}
    for bad in ['', '<meta name="description">', '<title>unfinished']:
        try:
            parse(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('incomplete metadata accepted')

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
          
