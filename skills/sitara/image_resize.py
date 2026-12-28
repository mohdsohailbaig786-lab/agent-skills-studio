"""Fit an image inside width and height without stretching or upscaling.
Usage: python3 image_resize.py in.png out.png 800 800
Outputs a new file; invalid input or an existing output produces an error.
Offline; requires Pillow for image operations (install separately).
"""
import argparse
from pathlib import Path

def pillow():
    from PIL import Image, ImageColor, ImageDraw, ImageFont, ImageOps
    return Image, ImageColor, ImageDraw, ImageFont, ImageOps

def fit(w,h,mw,mh):
    if min(w,h,mw,mh) <= 0:
        raise ValueError('dimensions must be positive')
    if w <= mw and h <= mh:
        return w,h
    if mw*h <= mh*w:
        return mw,max(1,h*mw//w)
    return max(1,w*mh//h),mh

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('input', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('width', type=int)
    p.add_argument('height', type=int)
    a = p.parse_args()
    if a.output.exists():
        raise FileExistsError(a.output)
    Image, _, _, _, Ops = pillow()
    with Image.open(a.input) as original:
        im = Ops.exif_transpose(original).convert('RGBA')
        im.resize(fit(*im.size,a.width,a.height),Image.Resampling.LANCZOS).save(a.output, format='PNG')

def selftest():
    assert fit(1600,900,800,800) == (800,450)
    assert fit(1,9999,1,2) == (1,2)
    try:
        fit(1,1,0,1)
    except ValueError:
        pass
    else:
        raise AssertionError('invalid bounds accepted')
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
