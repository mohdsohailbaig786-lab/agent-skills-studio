"""Create an offline Unicode quote card as SVG (standard library only).
Usage: python3 skills/sitara/quote_card.py 'محنت کامیابی ہے' card.svg --rtl
Inputs: quote, optional --author, --rtl for Urdu/Arabic. Output: UTF-8 SVG.
No network, fonts downloaded, API, PNG rasterization, or guessed attribution.
Urdu shaping/font fallback is the SVG viewer's job; no visual/font guarantee.
Text wraps conservatively at 32 codepoints, max 10 lines, 48-char author.
Failure: blank/control/oversize text rejected; output is exclusive-create,
never overwrite. Imports have no side effects. Run --test offline.
"""
import argparse
from html import escape
from pathlib import Path
import tempfile
import textwrap
import unicodedata
import xml.etree.ElementTree as ET

def clean(text, maximum):
    if not isinstance(text, str) or len(text) > maximum:
        raise ValueError('text exceeds limit')
    if any(unicodedata.category(c) in ('Cc', 'Cs') and c not in '\n\r\t' for c in text):
        raise ValueError('unsupported control character')
    return ' '.join(text.split())

def card(text, author='', rtl=False):
    """Return escaped SVG; explicit RTL preserves Unicode logical order."""
    text = clean(text, 1000)
    author = clean(author, 48)
    if not text:
        raise ValueError('quote is required')
    lines = textwrap.wrap(text, width=32, break_long_words=True, break_on_hyphens=False)
    if len(lines) > 10:
        raise ValueError('quote exceeds ten lines; shorten it')
    direction = 'rtl' if rtl else 'ltr'
    body = ''.join('<text x="540" y="%d" text-anchor="middle" direction="%s" unicode-bidi="plaintext" font-size="40">%s</text>'
                   % (180+i*62, direction, escape(line)) for i, line in enumerate(lines))
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1080" viewBox="0 0 1080 1080">'
            '<title>' + escape(text) + '</title><rect width="1080" height="1080" fill="#172235"/>'
            '<g fill="#fff4df" font-family="Noto Nastaliq Urdu, Noto Sans, sans-serif">' + body +
            '<text x="540" y="930" text-anchor="middle" direction="' + direction +
            '" unicode-bidi="plaintext" font-size="24">' + escape(author) + '</text></g></svg>')

def write_card(path, svg):
    with Path(path).open('x', encoding='utf-8') as out:
        out.write(svg)

def selftest():
    normal = ET.fromstring(card('Keep creating.', 'Sitara'))
    assert normal.attrib['width'] == '1080'
    messy = card('  امید\n اور\tمحنت < & >  ', 'نام & نام', True)
    ET.fromstring(messy)
    assert 'امید اور محنت &lt; &amp; &gt;' in messy and 'direction="rtl"' in messy
    for bad in ('', ' \t\n', '\x00', 'x'*1001, 'x '*300):
        try:
            card(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('incomplete/invalid input accepted')
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / 'card.svg'
        write_card(path, card('Original'))
        try:
            write_card(path, card('Replacement'))
        except FileExistsError:
            pass
        else:
            raise AssertionError('overwrite allowed')
        assert 'Original' in path.read_text(encoding='utf-8')
    print('PASS quote_card: normal, messy Urdu/XML, adhura; no overwrite')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('text', nargs='?')
    parser.add_argument('output', nargs='?')
    parser.add_argument('--author', default='')
    parser.add_argument('--rtl', action='store_true')
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
    else:
        if args.text is None or args.output is None:
            parser.error('text and output required')
        try:
            write_card(args.output, card(args.text, args.author, args.rtl))
        except (OSError, ValueError) as exc:
            parser.exit(2, str(exc) + '\n')
