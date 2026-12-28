"""Inventory heading start tags and levels from saved HTML without returning heading text.
Usage: python3 skills/toofan/html_heading_outline.py < input.txt
Tests: python3 skills/toofan/html_heading_outline.py --test
Input: trusted-size UTF-8 stdin text. Output: JSON on stdout.
Failure: invalid input emits a generic JSON error and exits 1; no input echoed.
Network: none. Standard library only. Importing has no side effects.
"""
import json
import sys
from html.parser import HTMLParser

def inspect(text):
    class Parser(HTMLParser):
        def __init__(self):
            super().__init__()
            self.levels = []
        def handle_starttag(self, tag, attrs):
            if tag in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6'):
                self.levels.append(int(tag[1]))
    p = Parser()
    p.feed(text)
    p.close()
    return p.levels


def selftest():
    # Normal input
    assert inspect('<h1>A</h1><h3>B</h3>') == [1, 3]
    # Messy input
    assert inspect('<!-- <h1> --> <H2 class="x">X</H2>') == [2]
    # Incomplete / empty input
    assert inspect('<h1>unfinished<h2') == [1]
    print('PASS html_heading_outline')


if __name__ == "__main__":
    if sys.argv[1:] == ['--test']:
        selftest()
    else:
        try:
            if sys.argv[1:]:
                raise ValueError('unexpected arguments')
            result = inspect(sys.stdin.read())
            print(json.dumps(result, ensure_ascii=True, allow_nan=False))
        except (ValueError, TypeError, RecursionError) as exc:
            print(json.dumps({'error': 'invalid or unsupported input'}))
            sys.exit(1)
          
