"""Render images to plain ASCII offline, dependency-free for P3 PPM.
Usage: python3 skills/sitara/ascii_render.py image.ppm --width 80
Inputs: same formats/limits as sibling img_palette.py; optional Pillow for PNG/JPEG.
Output: ASCII on stdout; nearest-neighbor sampling, luminance ramp, 0.5
character-aspect correction. No network or output files; bad/incomplete input
exits nonzero. Keep img_palette.py beside this module. Imports do no I/O.
Selftest: --test covers normal, messy parameters and adhura input.
"""
import argparse
import math
from img_palette import read_image, parse_ppm, MAX_PIXELS

RAMP = '@%#*+=-:. '

def render(width, height, pixels, columns=80, aspect=0.5, invert=False):
    """Return bounded, deterministic ASCII rows without hidden ANSI codes."""
    if type(width) is not int or type(height) is not int or width < 1 or height < 1:
        raise ValueError('positive integer dimensions required')
    if width*height > MAX_PIXELS or len(pixels) != width*height:
        raise ValueError('incomplete or excessive pixel data')
    if type(columns) is not int or not 1 <= columns <= 240:
        raise ValueError('columns must be 1..240')
    if not isinstance(aspect, (int, float)) or not math.isfinite(aspect) or not 0.1 <= aspect <= 2:
        raise ValueError('aspect must be finite, 0.1..2')
    for pixel in pixels:
        if len(pixel) != 3 or any(type(c) is not int or not 0 <= c <= 255 for c in pixel):
            raise ValueError('expected RGB channels 0..255')
    columns = min(columns, width)
    rows = max(1, round(height / width * columns * aspect))
    if rows > 1000:
        raise ValueError('output too tall; reduce width or aspect')
    ramp = RAMP[::-1] if invert else RAMP
    result = []
    for y in range(rows):
        line = []
        sy = min(height-1, int((y+0.5)*height/rows))
        for x in range(columns):
            sx = min(width-1, int((x+0.5)*width/columns))
            r, g, b = pixels[sy*width+sx]
            luminance = (2126*r + 7152*g + 722*b) / 10000
            line.append(ramp[round(luminance/255*(len(ramp)-1))])
        result.append(''.join(line))
    return '\n'.join(result)

def selftest():
    assert render(2, 1, [(0, 0, 0), (255, 255, 255)], 2) == '@ '
    w, h, pixels = parse_ppm(b'P3\n# messy\n2 1 15\n0 0 0 15 15 15')
    assert render(w, h, pixels, 200, invert=True) == ' @'
    assert render(1, 1, [(0, 0, 0)], 1) == '@'
    cases = [(2, 1, [(0, 0, 0)], 2, .5),
             (1, 1, [(0, 0, 0)], 0, .5),
             (1, 1, [(0, 0, 0)], 1, float('nan')),
             (1, 1, [(256, 0, 0)], 1, .5)]
    for args in cases:
        try:
            render(*args)
        except ValueError:
            pass
        else:
            raise AssertionError('incomplete/invalid input accepted')
    print('PASS ascii_render: normal, messy, adhura')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('image', nargs='?')
    parser.add_argument('--width', type=int, default=80)
    parser.add_argument('--aspect', type=float, default=.5)
    parser.add_argument('--invert', action='store_true')
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
    else:
        if not args.image:
            parser.error('image required')
        try:
            print(render(*read_image(args.image), columns=args.width,
                         aspect=args.aspect, invert=args.invert))
        except (OSError, ValueError) as exc:
            parser.exit(2, str(exc) + '\n')
