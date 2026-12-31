"""LANGUAGE companion: strict rich-text fragment parity for localization.

API audit(source, localized) -> {ok, findings}; no text is returned or edited.
CLI stdin: {"source":"<b>Hello</b>","localized":"<b>سلام</b>"}.
Exit 0 parity, 1 mismatch, 2 invalid/unsupported input. --test is offline.
Compares ordered element trees and invariant attributes, ignoring text/tails
and values of title/alt/aria-label (their presence must still match).
XML-style fragments only: close every tag, use <br/>, escape & as &amp;.
Allowed tags: a,b,strong,i,em,u,s,code,br,span,sub,sup,p,ul,ol,li.
No namespaces, comments, declarations or processing instructions. XML entities
only; no DTD/entity expansion. Max 100000 codepoints, depth 32 per fragment.
Differences report child-index paths and kinds, never attribute/text values.
Paths and structure can still be sensitive. This is NOT HTML validation,
sanitization, URL safety, rendering, translation QA or an accessibility audit.
Text moved across equal-shaped siblings cannot be detected. Exact invariant
attribute values are compared after XML decoding; no URL normalization.
Offline stdlib only; no legacy LANGUAGE routes or files are changed.
"""
import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET

TAGS = {'a', 'b', 'strong', 'i', 'em', 'u', 's', 'code', 'br',
        'span', 'sub', 'sup', 'p', 'ul', 'ol', 'li'}
TRANSLATABLE = {'title', 'alt', 'aria-label'}


def _fragment(text):
    if type(text) is not str:
        raise TypeError('fragment must be a string')
    if len(text) > 100000 or '<!' in text or '<?' in text:
        raise ValueError('fragment size or declaration unsupported')
    try:
        root = ET.fromstring('<fragment>' + text + '</fragment>')
    except ET.ParseError:
        raise ValueError('well-formed XML fragment required') from None
    def visit(node, depth):
        if depth > 32:
            raise ValueError('fragment depth exceeds 32')
        if node is not root and node.tag not in TAGS:
            raise ValueError('unsupported tag')
        for key in node.attrib:
            if re.fullmatch(r'[a-zA-Z][a-zA-Z0-9_-]*', key) is None:
                raise ValueError('unsupported attribute name')
        for child in node:
            visit(child, depth + 1)
    visit(root, 0)
    return root


def audit(source, localized):
    """Check a strict ordered markup skeleton; return value-free findings."""
    left, right = _fragment(source), _fragment(localized)
    findings = []
    def walk(a, b, path):
        if a.tag != b.tag:
            findings.append({'path': path, 'kind': 'tag'})
        if a.attrib.keys() != b.attrib.keys():
            findings.append({'path': path, 'kind': 'attribute-presence'})
        if any(a.attrib[k] != b.attrib[k]
               for k in a.attrib.keys() & b.attrib.keys() - TRANSLATABLE):
            findings.append({'path': path, 'kind': 'attribute-value'})
        if len(a) != len(b):
            findings.append({'path': path, 'kind': 'child-count'})
        for index, (x, y) in enumerate(zip(a, b)):
            walk(x, y, path + [index])
    walk(left, right, [])
    return {'ok': not findings, 'findings': findings}


def selftest():
    """Synthetic multilingual, malformed, structural and no-disclosure cases."""
    assert audit('', 'plain سلام')['ok']
    assert audit('<b>Hello</b>!', '<b>سلام</b>!')['ok']
    assert audit('<a href="/?x=1&amp;y=2" title="Open">Hi</a>',
                 '<a title="کھولو" href="/?x=1&amp;y=2">جی</a>')['ok']
    assert audit('<br/>', '<br></br>')['ok']
    assert audit('<b><i>x</i></b>', '<i><b>x</b></i>')['findings'] == [
        {'path': [0], 'kind': 'tag'}, {'path': [0, 0], 'kind': 'tag'}]
    assert audit('<b>x</b><i>y</i>', '<i>ی</i><b>ایکس</b>')['ok'] is False
    assert audit('<b>x</b>', '')['findings'] == [
        {'path': [], 'kind': 'child-count'}]
    assert not audit('<span title="x"/>', '<span/>')['ok']
    result = audit('<a href="PRIVATE-A">SECRET</a>',
                   '<a href="PRIVATE-B">HIDDEN</a>')
    assert result == {'ok': False, 'findings': [
        {'path': [0], 'kind': 'attribute-value'}]}
    assert 'PRIVATE' not in json.dumps(result) and 'SECRET' not in json.dumps(result)
    assert audit('a &amp; b', 'الف اور ب')['ok']
    for bad in (None, 1, [], '<b>', '<B/>', '<br>', '<script/>',
                '<b><i></b></i>', '<!--comment-->', '<?xml version="1.0"?>',
                '<!DOCTYPE x>', '&nbsp;', '<x:b xmlns:x="urn:x"/>',
                '<span xmlns="urn:x"/>', '<span a:b="x" xmlns:a="urn:a"/>',
                'x' * 100001, '<b>' * 33 + '</b>' * 33):
        try:
            audit('', bad)
        except (ValueError, TypeError):
            pass
        else:
            raise AssertionError('invalid fragment accepted')
    assert audit('<b>' * 32 + '</b>' * 32, '<b>' * 32 + '</b>' * 32)['ok']
    print('PASS language_markup_parity: text, structure, attributes, limits, privacy')


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
        return 0
    try:
        request = json.load(sys.stdin)
        if type(request) is not dict or set(request) != {'source', 'localized'}:
            raise ValueError('request fields')
        result = audit(request['source'], request['localized'])
        print(json.dumps(result, ensure_ascii=True, allow_nan=False))
        return 0 if result['ok'] else 1
    except (ValueError, TypeError, UnicodeError, RecursionError):
        print('invalid or unsupported fragment request', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
