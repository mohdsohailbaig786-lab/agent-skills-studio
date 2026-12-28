"""Dominant RGB colors, offline; no API or keys.
Usage: python3 skills/sitara/img_palette.py image.ppm --colors 5
Inputs: P3 ASCII PPM (comments/whitespace allowed), or Pillow-readable images
when optional Pillow is installed. Outputs: JSON exact-color counts and fractions.
Limits: 1M pixels, 20MB input, RGB only for P3; no quantization/clustering.
Bad/incomplete images raise ValueError; CLI exits nonzero without partial output.
Run --test for deterministic normal, messy and adhura tests. Imports do no I/O.
"""
import argparse
from collections import Counter
import io
import json
from pathlib import Path
import re

MAX_PIXELS = 1_000_000
MAX_BYTES = 20_000_000

def parse_ppm(data):
    """Decode bounded P3 RGB data with exact token-count and channel checks."""
    if len(data) > MAX_BYTES:
        raise ValueError('image exceeds byte limit')
    try:
        tokens = re.sub(r'#[^\r\n]*', '', data.decode('ascii')).split()
        if len(tokens) < 4 or tokens[0] != 'P3':
            raise ValueError('expected P3 PPM header')
        w, h, maximum = map(int, tokens[1:4])
        if w < 1 or h < 1 or w*h > MAX_PIXELS or not 1 <= maximum <= 65535:
            raise ValueError('invalid dimensions or maximum')
        if len(tokens) != 4 + w*h*3:
            raise ValueError('incomplete image or trailing samples')
        values = list(map(int, tokens[4:]))
        if any(v < 0 or v > maximum for v in values):
            raise ValueError('sample outside declared range')
        values = [(v*255 + maximum//2)//maximum for v in values]
        return w, h, [tuple(values[i:i+3]) for i in range(0, len(values), 3)]
    except (UnicodeError, OverflowError) as exc:
        raise ValueError('invalid P3 data') from exc

def read_image(path):
    """Read P3 directly, otherwise use optional Pillow with bounded dimensions."""
    with Path(path).open('rb') as stream:
        data = stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError('image exceeds byte limit')
    if data.startswith(b'P3'):
        return parse_ppm(data)
    try:
        from PIL import Image
    except ImportError as exc:
        raise ValueError('non-P3 images require optional Pillow') from exc
    with Image.open(io.BytesIO(data)) as image:
        w, h = image.size
        if w < 1 or h < 1 or w*h > MAX_PIXELS:
            raise ValueError('image exceeds pixel limit')
        if 'A' in image.getbands() or 'transparency' in image.info:
            raise ValueError('composite transparency explicitly before analysis')
        return w, h, list(image.convert('RGB').getdata())

def dominant(pixels, colors=5):
    """Rank exact colors by count, RGB tuple as stable tie-break."""
    if not isinstance(colors, int) or isinstance(colors, bool) or not 1 <= colors <= 256:
        raise ValueError('colors must be 1..256')
    if not pixels or len(pixels) > MAX_PIXELS:
        raise ValueError('empty or excessive pixel list')
    for pixel in pixels:
        if len(pixel) != 3 or any(type(c) is not int or not 0 <= c <= 255 for c in pixel):
            raise ValueError('expected RGB integer triples')
    return [{'hex': '#%02x%02x%02x' % rgb, 'count': count,
             'fraction': count / len(pixels)}
            for rgb, count in sorted(Counter(pixels).items(), key=lambda x: (-x[1], x[0]))[:colors]]

def selftest():
    normal = parse_ppm(b'P3 3 1 255 255 0 0 255 0 0 0 0 255')
    assert dominant(normal[2], 1)[0]['count'] == 2
    messy = parse_ppm(b'P3\r\n# comment\n2 1\t15\n15 0 0 # red\n0 0 15')
    assert messy[2] == [(255, 0, 0), (0, 0, 255)]
    assert dominant(messy[2])[0]['hex'] == '#0000ff'
    for bad in (b'', b'P3 1 1 255 0 0', b'P3 0 1 255',
                b'P3 1 1 255 -1 0 0', b'P3 1 1 255 0 0 256',
                b'P3 1 1 255 0 0 0 7'):
        try:
            parse_ppm(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid image accepted')
    print('PASS img_palette: normal, messy, adhura')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('image', nargs='?')
    parser.add_argument('--colors', type=int, default=5)
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
    else:
        if not args.image:
            parser.error('image required')
        try:
            print(json.dumps(dominant(read_image(args.image)[2], args.colors), indent=2))
        except (OSError, ValueError) as exc:
            parser.exit(2, str(exc) + '\n')
