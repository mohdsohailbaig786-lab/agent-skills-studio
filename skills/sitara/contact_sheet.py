"""Build a PNG grid of fitted thumbnails with filename labels in input order.
Usage: python3 contact_sheet.py out.png a.png b.png --columns 3
Outputs a new file; invalid input or an existing output produces an error.
Offline; requires Pillow for image operations (install separately).
"""
import argparse
from pathlib import Path

def pillow():
    from PIL import Image, ImageColor, ImageDraw, ImageFont, ImageOps
    return Image, ImageColor, ImageDraw, ImageFont, ImageOps

def layout(paths,cols):
    if cols < 1 or not paths:
        raise ValueError('provide images and positive columns')
    return (len(paths)+cols-1)//cols, [(i%cols,i//cols,Path(p).name) for i,p in enumerate(paths)]

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('images',nargs='+',type=Path)
    p.add_argument('--columns',type=int,default=3)
    a = p.parse_args()
    if a.output.exists():
        raise FileExistsError(a.output)
    Image, _, Draw, Font, Ops = pillow()
    rows,cells = layout(a.images,a.columns)
    sheet = Image.new('RGB',(a.columns*200,rows*150),'white')
    draw = Draw.Draw(sheet)
    font = Font.load_default()
    for path,(col,row,label) in zip(a.images,cells):
        x,y = 200*col,150*row
        with Image.open(path) as original:
            im = Ops.exif_transpose(original).convert('RGBA')
            im.thumbnail((190,120),Image.Resampling.LANCZOS)
            sheet.paste(im,(x+(200-im.width)//2,y+(120-im.height)//2),im)
        while draw.textlength(label,font=font)>190:
            label = label[:-1]
        draw.text((x+5,y+125),label,font=font,fill='black')
    sheet.save(a.output,format='PNG')

def selftest():
    rows,cells = layout(['a.png','b.png','c.png','d.png','e.png'],3)
    assert rows == 2 and cells == [(0,0,'a.png'),(1,0,'b.png'),(2,0,'c.png'),(0,1,'d.png'),(1,1,'e.png')]
    assert layout(['a dir/b c.png'],8) == (1,[(0,0,'b c.png')])
    try:
        layout([],3)
    except ValueError:
        pass
    else:
        raise AssertionError('empty input accepted')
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
