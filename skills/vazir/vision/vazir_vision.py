"""Vazir Vision v3: offline OCR for a single scanned page or image.




Usage: python3 vazir_vision.py page.png [--lang eng|hin|urd|eng+hin+urd] [--no-cleanup]
Grayscale contrast and mild sharpening help faint or mildly blurred text.
Use --no-cleanup for baseline grayscale OCR; severe blur cannot be recovered.
Tests: python3 vazir_vision.py --test (standard library only).
Input: local PNG, JPEG or single-frame TIFF; max 20 MiB and 16 MP.
Output: JSON with dimensions, text, lines, word boxes and confidence, plus
block/paragraph layout in Tesseract reading order. Install local hin and urd
traineddata for Hindi and Urdu; hi and ur are accepted aliases.
Boxes are [x, y, width, height] in pixels after EXIF orientation correction.
Runtime needs local Pillow, Tesseract 5 and the selected language data.
No network, credentials or paid API. No input or OCR text is written to disk.
Blank OCR is successful with a warning. Invalid input or unavailable OCR
returns a JSON error and exits 2. PDF, handwriting and complex layouts are
outside this module; rasterize PDF pages locally before use.
"""




import argparse
import csv
import io
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path
from unittest.mock import patch




MAX_BYTES = 20 * 1024**2
MAX_PIXELS = 16_000_000
FIELDS = 'level page_num block_num par_num line_num word_num left top width height conf text'.split()








class VisionError(Exception):
    """Expected input or OCR failure."""








def clean_photo(gray):
    """Stretch contrast and sharpen without resizing or cropping."""
    from PIL import ImageFilter, ImageOps

    return ImageOps.autocontrast(gray, cutoff=0.5).filter(
        ImageFilter.UnsharpMask(radius=1.5, percent=120, threshold=3))


def prepare(path, *, cleanup=True):
    """Read and normalize a bounded image without writing temporary files."""
    try:
        from PIL import Image, ImageOps
    except ImportError as exc:
        raise VisionError('Install Pillow for image input') from exc
    try:
        path = Path(path)
        if not path.is_file() or path.stat().st_size > MAX_BYTES:
            raise VisionError('Expected a local image file of at most 20 MiB')
        with path.open('rb') as source:
            data = source.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise VisionError('Image exceeds 20 MiB')
        with Image.open(io.BytesIO(data), formats=['PNG', 'JPEG', 'TIFF']) as im:
            if im.width * im.height > MAX_PIXELS or getattr(im, 'n_frames', 1) != 1:
                raise VisionError('Expected a single frame of at most 16 MP')
            rgba = ImageOps.exif_transpose(im).convert('RGBA')
            bg = Image.new('RGBA', rgba.size, 'white')
            bg.alpha_composite(rgba)
            output = io.BytesIO()
            gray = bg.convert('L')
            if cleanup:
                gray = clean_photo(gray)
            gray.save(output, format='PNG')
            return output.getvalue(), bg.size
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as exc:
        raise VisionError('Cannot decode local image') from exc








def layout_regions(lines):
    """Group contiguous lines by OCR hierarchy without reordering RTL text."""
    blocks = []
    for index, line in enumerate(lines):
        block_id, para_id = line['id'][:2], line['id'][:3]
        if not blocks or blocks[-1]['id'] != block_id:
            blocks.append({'id': block_id, 'paragraphs': [], 'line_indices': []})
        block = blocks[-1]
        paragraphs = block['paragraphs']
        if not paragraphs or paragraphs[-1]['id'] != para_id:
            paragraphs.append({'id': para_id, 'line_indices': []})
        paragraphs[-1]['line_indices'].append(index)
        block['line_indices'].append(index)
    for block in blocks:
        for region in [block, *block['paragraphs']]:
            members = [lines[i] for i in region['line_indices']]
            boxes = [line['box'] for line in members]
            x, y = min(b[0] for b in boxes), min(b[1] for b in boxes)
            region['box'] = [x, y, max(b[0]+b[2] for b in boxes)-x,
                             max(b[1]+b[3] for b in boxes)-y]
            direction = next((d for line in members for ch in line['text']
                              if (d := unicodedata.bidirectional(ch)) in ('L', 'R', 'AL')), None)
            region['direction'] = {'L': 'ltr', 'R': 'rtl', 'AL': 'rtl'}.get(direction)
    return blocks




def parse_layout(tsv, width, height):
    """Group valid Tesseract words in emitted reading order."""
    rows = csv.DictReader(io.StringIO(tsv), delimiter='\t', quoting=csv.QUOTE_NONE)
    if rows.fieldnames != FIELDS:
        raise VisionError('Unexpected OCR layout header')
    lines, skipped = {}, 0
    for row in rows:
        if row['level'] != '5':
            continue
        try:
            text = (row['text'] or '').strip()
            if not text:
                if row['text'] is None:
                    skipped += 1
                continue
            key = tuple(int(row[k]) for k in ('page_num', 'block_num', 'par_num', 'line_num'))
            x, y, w, h = (int(row[k]) for k in ('left', 'top', 'width', 'height'))
            conf = float(row['conf'])
            if not (0 <= x < x+w <= width and 0 <= y < y+h <= height and 0 <= conf <= 100):
                raise ValueError
        except (TypeError, ValueError):
            skipped += 1
            continue
        lines.setdefault(key, []).append({'text': text, 'box': [x,y,w,h], 'confidence': conf})
    result = []
    for key, words in lines.items():
        boxes = [w['box'] for w in words]
        x, y = min(b[0] for b in boxes), min(b[1] for b in boxes)
        right, bottom = max(b[0]+b[2] for b in boxes), max(b[1]+b[3] for b in boxes)
        result.append({'id': list(key), 'text': ' '.join(w['text'] for w in words),
                       'box': [x,y,right-x,bottom-y], 'words': words})
    warnings = ([f'Skipped {skipped} malformed word rows'] if skipped else [])
    if not result:
        warnings.append('No text recognized')
    return {'schema_version': 1, 'width': width, 'height': height,
            'text': '\n'.join(line['text'] for line in result), 'lines': result, 'warnings': warnings, 'blocks': layout_regions(result)}








def analyze(path, lang='eng', *, cleanup=True):
    """Recognize a local page using a bounded, shell-free subprocess."""
    if not re.fullmatch(r'[a-zA-Z0-9_]{1,24}(?:\+[a-zA-Z0-9_]{1,24}){0,3}', lang):
        raise VisionError('Invalid OCR language code')
    aliases = {'hi': 'hin', 'ur': 'urd'}
    lang = '+'.join(aliases.get(code.lower(), code) for code in lang.split('+'))
    png, size = prepare(path, cleanup=cleanup)
    try:
        proc = subprocess.run(['tesseract', 'stdin', 'stdout', '-l', lang, '--psm', '3', 'tsv'],
                              input=png, capture_output=True, check=True, timeout=30)
    except subprocess.TimeoutExpired as exc:
        raise VisionError('OCR exceeded 30 seconds') from exc
    except subprocess.CalledProcessError as exc:
        raise VisionError('OCR failed; check local language data') from exc
    except OSError as exc:
        raise VisionError('Cannot start local Tesseract') from exc
    try:
        return parse_layout(proc.stdout.decode('utf-8'), *size)
    except UnicodeError as exc:
        raise VisionError('OCR output is not UTF-8') from exc








def selftest():
    """Exercise normal, messy, incomplete and failure cases without OCR dependencies."""
    header = '\t'.join(FIELDS) + '\n'
    first = '5\t1\t1\t1\t1\t1\t1\t2\t4\t3\t95.2\tHello\n'
    second = '5\t1\t1\t1\t1\t2\t7\t2\t5\t3\t80\tworld\n'
    third = '5\t1\t1\t1\t2\t1\t1\t8\t4\t3\t70\tNext\n'
    fixture = header + first + second + third
    with patch(__name__ + '.prepare', return_value=(b'png', (20, 20))) as prep, patch.object(
            subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, fixture.encode())) as run:
        result = analyze('unused.png')
        prep.assert_called_once_with('unused.png', cleanup=True)
        assert run.call_args.kwargs['input'] == b'png'
        assert result['text'] == 'Hello world\nNext'
        assert result['lines'][0]['box'] == [1,2,11,3]
        assert result['lines'][0]['words'][0]['confidence'] == 95.2
        assert run.call_args.kwargs['timeout'] == 30
        assert result['schema_version'] == 1
        assert result['blocks'][0]['box'] == [1,2,11,9]
        assert result['blocks'][0]['paragraphs'][0]['line_indices'] == [0, 1]
        mixed = (header + first.replace('Hello', 'سلام')
                 + second.replace('world', 'دنیا')
                 + third.replace('5\t1\t1\t1\t2', '5\t1\t2\t1\t2').replace('Next', 'नमस्ते'))
        run.return_value = subprocess.CompletedProcess([], 0, mixed.encode('utf-8'))
        multilingual = analyze('unused.png', 'eng+hi+ur')
        assert run.call_args.args[0][4] == 'eng+hin+urd'
        assert multilingual['text'] == 'سلام دنیا\nनमस्ते'
        assert [b['direction'] for b in multilingual['blocks']] == ['rtl', 'ltr']
        assert multilingual['blocks'][1]['paragraphs'][0]['line_indices'] == [1]
        assert analyze('unused.png', 'eng+hi+ur', cleanup=False) == multilingual
        prep.assert_called_with('unused.png', cleanup=False)
        for failure in (FileNotFoundError(), subprocess.TimeoutExpired('tesseract', 30),
                        subprocess.CalledProcessError(1, 'tesseract')):
            run.side_effect = failure
            expect_error(lambda: analyze('unused.png'))
    messy = parse_layout(header + first + second.replace('\t80\t', '\tnan\t') + '5\t1\n', 20, 20)
    assert messy['text'] == 'Hello' and messy['warnings'] == ['Skipped 2 malformed word rows']
    assert parse_layout(header, 20, 20)['warnings'] == ['No text recognized']
    expect_error(lambda: parse_layout('garbage', 20, 20))
    expect_error(lambda: analyze('unused.png', '--invalid'))
    print('Vazir Vision selftest PASS (mocked OCR)')








def expect_error(func):
    try:
        func()
    except VisionError:
        return
    raise AssertionError('Expected VisionError')








def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('image', nargs='?')
    parser.add_argument('--lang', default='eng')
    parser.add_argument('--no-cleanup', action='store_true',
                        help='use baseline grayscale without contrast or sharpening')
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
        return 0
    if not args.image:
        parser.error('image is required unless --test is used')
    try:
        print(json.dumps(analyze(args.image, args.lang, cleanup=not args.no_cleanup)))
        return 0
    except VisionError as exc:
        print(json.dumps({'error': str(exc)}), file=sys.stderr)
        return 2








if __name__ == '__main__':
    sys.exit(main())
