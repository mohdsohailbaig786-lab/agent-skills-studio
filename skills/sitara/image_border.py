"""Add a solid border and write a PNG.
Usage: python3 image_border.py in.png out.png 10 --color black
Outputs a new file; invalid input or an existing output produces an error.
Offline; requires Pillow for image operations (install separately).
"""
import argparse
from pathlib import Path

def pillow():
    from PIL import Image, ImageColor, ImageDraw, ImageFont, ImageOps
    return Image, ImageColor, ImageDraw, ImageFont, ImageOps

def dimensions(w,h,n):
    if n < 0:
        raise ValueError('border must be nonnegative')
    return w+2*n,h+2*n

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('input', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('pixels', type=int)
    p.add_argument('--color', default='black')
    a = p.parse_args()
    if a.output.exists():
        raise FileExistsError(a.output)
    Image, _, _, _, Ops = pillow()
    with Image.open(a.input) as im:
        dimensions(*im.size,a.pixels)
        Ops.expand(im.convert('RGBA'),border=a.pixels,fill=a.color).save(a.output,format='PNG')

def selftest():
    assert dimensions(100,80,10) == (120,100)
    assert dimensions(1,1,0) == (1,1)
    try:
        dimensions(1,1,-1)
    except ValueError:
        pass
    else:
        raise AssertionError('negative border accepted')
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
