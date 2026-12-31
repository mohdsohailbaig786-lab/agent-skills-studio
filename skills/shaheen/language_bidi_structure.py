"""LANGUAGE companion: structural pairing preflight for explicit bidi controls.

Usage: python3 skills/shaheen/language_bidi_structure.py < text.txt
       python3 skills/shaheen/language_bidi_structure.py --test
API: audit(text) -> {balanced, pairs, issues, overrides}. Offsets are zero-based
Unicode codepoint indices, not bytes or rendered columns. No source text echoed.
PDF closes only the top embedding; it never crosses an isolate. PDI closes the
nearest isolate and implicitly closes embeddings inside it. Unclosed openers
are reported at paragraph boundaries (Unicode bidi class B) and end of input.
RLO/LRO positions are listed even when paired. Direction marks are not errors.
This is syntactic preflight, NOT a UAX #9 renderer, overflow-depth simulation,
spoof detector, sanitizer or proof of safe display. Text is never rewritten.
Unlike unicode_controls.py, this checks matching and isolate scope, not merely
invisible-character locations. Empty input is balanced. Non-str -> TypeError.
CLI: JSON stdout; 0 balanced, 1 structural findings, 2 invalid usage/input.
Offline, stdlib only; no files written, network, models or import-time work.
"""
import argparse
import json
import sys
import unicodedata

EMBEDDINGS = {'\u202a', '\u202b', '\u202d', '\u202e'}
ISOLATES = {'\u2066', '\u2067', '\u2068'}


def audit(text):
    """Return deterministic structural diagnostics without echoing input text."""
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    stack, pairs, issues, overrides = [], [], [], []

    def close(entry, offset, implicit=False):
        char, start = entry
        pairs.append({'open': start, 'close': offset,
                      'kind': unicodedata.name(char), 'implicit': implicit})

    def flush(boundary):
        for char, start in stack:
            issues.append({'offset': start, 'kind': 'unclosed',
                           'control': unicodedata.name(char), 'boundary': boundary})
        stack.clear()

    for offset, char in enumerate(text):
        if unicodedata.bidirectional(char) == 'B':
            flush(offset)
        elif char in EMBEDDINGS | ISOLATES:
            stack.append((char, offset))
            if char in {'\u202d', '\u202e'}:
                overrides.append(offset)
        elif char == '\u202c':
            if stack and stack[-1][0] in EMBEDDINGS:
                close(stack.pop(), offset)
            else:
                issues.append({'offset': offset, 'kind': 'unmatched-PDF'})
        elif char == '\u2069':
            isolate = next((i for i in range(len(stack) - 1, -1, -1)
                            if stack[i][0] in ISOLATES), None)
            if isolate is None:
                issues.append({'offset': offset, 'kind': 'unmatched-PDI'})
            else:
                while len(stack) > isolate + 1:
                    close(stack.pop(), offset, implicit=True)
                close(stack.pop(), offset)
    flush(len(text))
    pairs.sort(key=lambda row: row['open'])
    issues.sort(key=lambda row: row['offset'])
    return {'balanced': not issues, 'pairs': pairs, 'issues': issues,
            'overrides': overrides}


def selftest():
    """Normal, multilingual, nested, paragraph, incomplete and failure paths."""
    assert audit('') == {'balanced': True, 'pairs': [], 'issues': [], 'overrides': []}
    assert audit('اردو Hindi 🙂\u200f')['balanced']
    out = audit('a\u2067اردو\u202aABC\u2069z')
    assert out['balanced'] and len(out['pairs']) == 2
    assert out['pairs'][0] == {'open': 1, 'close': 10,
                              'kind': 'RIGHT-TO-LEFT ISOLATE', 'implicit': False}
    assert out['pairs'][1]['implicit'] is True
    assert audit('\u202eabc\u202c')['overrides'] == [0]
    assert audit('\u202eabc\u202c')['balanced']
    out = audit('\u202a\u2066\u202c\u2069\u202c')
    assert [r['kind'] for r in out['issues']] == ['unmatched-PDF']
    assert [(r['open'], r['close']) for r in out['pairs']] == [(0, 4), (1, 3)]
    out = audit('\u202a\u2069\u202c')
    assert out['issues'] == [{'offset': 1, 'kind': 'unmatched-PDI'}]
    for boundary in ('\n', '\r\n', '\u2029', '\u0085'):
        out = audit('\u2068x' + boundary + '\u2069')
        assert out['issues'][0]['boundary'] == 2
        assert [r['kind'] for r in out['issues']] == ['unclosed', 'unmatched-PDI']
    assert audit('\u202a')['issues'][0]['boundary'] == 1
    assert audit('🙂\u202c')['issues'][0]['offset'] == 1
    assert audit('\u2066\u2067x\u2069\u2069')['balanced']
    assert audit('\u202a\u202b\u202c\u202c')['balanced']
    assert audit('abc') == audit('abc')
    for bad in (None, 1, True, b'x', [], {}):
        try:
            audit(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('invalid type accepted')
    print('LANGUAGE bidi structure selftests PASS')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
        return
    try:
        result = audit(sys.stdin.read())
    except (TypeError, ValueError, UnicodeError):
        parser.error('invalid text input')
    print(json.dumps(result, ensure_ascii=True))
    return 0 if result['balanced'] else 1


if __name__ == '__main__':
    sys.exit(main())
