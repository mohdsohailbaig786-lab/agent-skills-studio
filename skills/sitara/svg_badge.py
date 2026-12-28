"""Make a standalone SVG badge with a label and hex colors.
Usage: python3 svg_badge.py "A & B" out.svg --background "#172554" --foreground "#ffffff"
Outputs a new file; invalid input or an existing output produces an error.
Offline; standard library only.
"""
import argparse
from pathlib import Path

import re
from xml.sax.saxutils import escape

def badge(label,bg,fg):
    if not all(re.fullmatch(r'#[0-9a-fA-F]{6}',c) for c in (bg,fg)):
        raise ValueError('colors must be six-digit hex')
    if not label.strip() or any(ord(c)<32 and c not in '\t\r\n' for c in label):
        raise ValueError('invalid label')
    width = max(100,24+10*len(label))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="36">'
            f'<rect width="100%" height="100%" rx="6" fill="{bg}"/>'
            f'<text x="50%" y="24" text-anchor="middle" font-family="sans-serif" fill="{fg}">'
            f'{escape(label)}</text></svg>\n')

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('label')
    p.add_argument('output',type=Path)
    p.add_argument('--background',default='#172554')
    p.add_argument('--foreground',default='#ffffff')
    a = p.parse_args()
    data = badge(a.label,a.background,a.foreground)
    with a.output.open('x',encoding='utf-8') as out:
        out.write(data)

def selftest():
    from xml.etree.ElementTree import fromstring
    assert fromstring(badge('Done','#000000','#ffffff'))[1].text == 'Done'
    raw = badge('<A&B>','#000000','#ffffff')
    assert '&lt;A&amp;B&gt;' in raw and fromstring(raw)[1].text == '<A&B>'
    try:
        badge('','#000000','#ffffff')
    except ValueError:
        pass
    else:
        raise AssertionError('empty label accepted')
    print('PASS')

if __name__ == '__main__':
    import sys
    if sys.argv[1:] == ['--test']:
        selftest()
    else:
        try:
            main()
        except (ValueError, OSError, ImportError) as exc:
            raise SystemExit(str(exc)) from exc
