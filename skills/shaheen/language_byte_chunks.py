"""LANGUAGE companion: lossless UTF-8 byte-budget chunking, not model tokens.

chunk(text, max_bytes=1024) returns ordered {start,end,bytes,text} records.
Offsets are Python Unicode codepoint indices; concatenating texts reconstructs
EXACT input. Prefer the last whitespace inside a full byte window; otherwise
split a long word. No normalization, translation, trimming or overlap. Never
split a codepoint, but grapheme clusters / CRLF / sentences MAY be split.
This is a transport byte limit, NOT a tokenizer or terminal display width.
Reject a limit too small for any single input codepoint before returning data.
Empty text -> []; positive exact int limit required (bool is rejected).
Unpaired surrogates are invalid UTF-8. Results contain original private text.
CLI stdin {"text":"...","max_bytes":1024}; stdout JSON, exit 0 success,
2 invalid input. Offline stdlib only; selftest()/--test use synthetic fixtures.
"""
import argparse
import json
import sys


def chunk(text, max_bytes=1024):
    """Partition text into nonempty byte-bounded slices without data loss."""
    if type(text) is not str or type(max_bytes) is not int:
        raise TypeError('text and exact integer limit required')
    if max_bytes < 1:
        raise ValueError('positive byte limit required')
    widths = [len(char.encode('utf-8')) for char in text]
    if any(width > max_bytes for width in widths):
        raise ValueError('a codepoint exceeds the byte limit')
    result = []
    start = 0
    while start < len(text):
        end, used, boundary = start, 0, None
        while end < len(text) and used + widths[end] <= max_bytes:
            used += widths[end]
            end += 1
            if text[end - 1].isspace():
                boundary = end
        if end < len(text) and boundary is not None:
            end = boundary
        part = text[start:end]
        result.append({'start': start, 'end': end,
                       'bytes': len(part.encode('utf-8')), 'text': part})
        start = end
    return result


def selftest():
    """Check exact reconstruction, offsets, byte limits and invalid requests."""
    assert chunk('') == []
    assert chunk('abc', 3) == [dict(start=0, end=3, bytes=3, text='abc')]
    assert [r['text'] for r in chunk('a bcdef', 4)] == ['a ', 'bcde', 'f']
    assert [r['text'] for r in chunk('abcd', 1)] == list('abcd')
    for text in ('hello world', 'اردو नमस्ते 🙂', 'e\u0301',
                 '  a\t b\r\n\r\nc  ', '🙂🙂🙂', 'x' * 200, '\x00end'):
        for limit in range(4, 20):
            rows = chunk(text, limit)
            assert ''.join(r['text'] for r in rows) == text
            pos = 0
            for row in rows:
                assert row['start'] == pos and row['end'] > pos
                assert row['text'] == text[pos:row['end']]
                assert 0 < row['bytes'] <= limit
                assert row['bytes'] == len(row['text'].encode('utf-8'))
                pos = row['end']
            assert pos == len(text)
    assert chunk('🙂', 4)[0]['bytes'] == 4
    for text, limit in [(None, 4), (123, 4), ('x', True), ('x', 1.5),
                        ('', 0), ('x', -1), ('🙂', 3), ('\ud800', 4)]:
        try:
            chunk(text, limit)
        except (TypeError, ValueError, UnicodeError):
            pass
        else:
            raise AssertionError('invalid request accepted')
    rows = chunk('abc', 2)
    rows[0]['text'] = 'changed'
    assert chunk('abc', 2)[0]['text'] == 'ab'
    print('PASS language_byte_chunks: lossless UTF-8, boundaries, offsets, errors')
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    if parser.parse_args().test:
        selftest()
        return 0
    try:
        request = json.load(sys.stdin)
        if (type(request) is not dict or 'text' not in request
                or set(request) - {'text', 'max_bytes'}):
            raise ValueError('invalid request')
        result = chunk(request['text'], request.get('max_bytes', 1024))
        print(json.dumps(result, ensure_ascii=True, allow_nan=False))
        return 0
    except (TypeError, ValueError, UnicodeError, RecursionError):
        print('invalid byte chunk request', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
