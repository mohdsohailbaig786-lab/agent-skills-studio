"""Overlay a text watermark and write lossless PNG; zero opacity preserves RGBA pixels.
Usage: python3 watermark_overlay.py in.png out.png "Sample" --opacity 0.5 --corner br --margin 10
Outputs a new file; invalid input or an existing output produces an error.
Offline; requires Pillow for image operations (install separately).
"""
import argparse
from pathlib import Path

def pillow():
    from PIL import Image, ImageColor, ImageDraw, ImageFont, ImageOps
    return Image, ImageColor, ImageDraw, ImageFont, ImageOps

def settings(opacity,corner,margin):
    if not 0 <= opacity <= 1 or corner not in ('tl','tr','bl','br') or margin < 0:
        raise ValueError('invalid opacity, corner or margin')
    return round(opacity*255)

def overlay(im,text,opacity,corner,margin):
    alpha = settings(opacity,corner,margin)
    base = im.convert('RGBA')
    if not alpha or not text:
        return base
    Image, _, Draw, Font, _ = pillow()
    layer = Image.new('RGBA',base.size)
    draw = Draw.Draw(layer)
    font = Font.load_default()
    l,t,r,b = draw.textbbox((0,0),text,font=font)
    x = margin if corner[1]=='l' else base.width-margin-(r-l)
    y = margin if corner[0]=='t' else base.height-margin-(b-t)
    draw.text((x-l,y-t),text,font=font,fill=(255,255,255,alpha))
    return Image.alpha_composite(base,layer)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('input', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('text')
    p.add_argument('--opacity',type=float,default=.5)
    p.add_argument('--corner',default='br')
    p.add_argument('--margin',type=int,default=10)
    a = p.parse_args()
    if a.output.exists():
        raise FileExistsError(a.output)
    Image, *_ = pillow()
    with Image.open(a.input) as im:
        overlay(im,a.text,a.opacity,a.corner,a.margin).save(a.output,format='PNG')

def selftest():
    assert settings(.5,'br',10) == 128
    assert settings(0,'tl',0) == 0
    try:
        settings(float('nan'),'tl',0)
    except ValueError:
        pass
    else:
        raise AssertionError('invalid opacity accepted')
    try:
        Image, *_ = pillow()
    except ImportError:
        print('Pillow integration check not run')
    else:
        im = Image.new('RGBA',(30,30),(7,8,9,0))
        assert overlay(im,'X',0,'br',3).tobytes() == im.tobytes()
        assert overlay(im,'X',1,'tl',0).tobytes() != im.tobytes()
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
