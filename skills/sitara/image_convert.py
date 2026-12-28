"""Convert to PNG, JPEG or WebP from the output extension; flatten JPEG transparency.
Usage: python3 image_convert.py in.png out.jpg --background white
Outputs a new file; invalid input or an existing output produces an error.
Offline; requires Pillow for image operations (install separately).
"""
import argparse
from pathlib import Path

def pillow():
    from PIL import Image, ImageColor, ImageDraw, ImageFont, ImageOps
    return Image, ImageColor, ImageDraw, ImageFont, ImageOps

def target(path):
    fmt = {'.png':'PNG','.jpg':'JPEG','.jpeg':'JPEG','.webp':'WEBP'}.get(Path(path).suffix.lower())
    if not fmt:
        raise ValueError('output must be PNG, JPEG or WebP')
    return fmt

def convert(im,fmt,bg,Image):
    rgba = im.convert('RGBA')
    if fmt != 'JPEG':
        return rgba
    canvas = Image.new('RGB',rgba.size,bg)
    canvas.paste(rgba,mask=rgba.getchannel('A'))
    return canvas

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('input', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('--background',default='white')
    a = p.parse_args()
    if a.output.exists():
        raise FileExistsError(a.output)
    fmt = target(a.output)
    Image, _, _, _, Ops = pillow()
    with Image.open(a.input) as im:
        convert(Ops.exif_transpose(im),fmt,a.background,Image).save(a.output,format=fmt)

def selftest():
    assert target('a.png') == 'PNG' and target('a.webp') == 'WEBP'
    assert target('a.JPeg') == 'JPEG'
    try:
        target('a')
    except ValueError:
        pass
    else:
        raise AssertionError('missing extension accepted')
    try:
        Image, *_ = pillow()
    except ImportError:
        print('Pillow integration check not run')
    else:
        im = Image.new('RGBA',(1,1),(255,0,0,0))
        assert convert(im,'JPEG','blue',Image).getpixel((0,0)) == (0,0,255)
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
