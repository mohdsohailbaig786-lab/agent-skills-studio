"""Vazir Vision v18: offline OCR for a single scanned page or image.




Usage: python3 vazir_vision.py page.png [--lang eng|hin|urd|eng+hin+urd] [--no-cleanup]
Grayscale contrast and mild sharpening help faint or mildly blurred text.
Low-light cleanup lifts shadows with a bounded gamma curve before contrast;
normal exposures and near-uniform pages skip this extra step. No pixels move.
Use --no-cleanup to skip tonal cleanup (geometry still runs); severe blur cannot be recovered.
Before cleanup/OCR, low Laplacian variance adds a blur/low-detail warning.
OCR still runs; sharp images get no extra warning. This heuristic is not a
focus guarantee: blank pages also warn; tiny (<3x3) images are not scored.
Optional --binarize applies a global Otsu threshold after normal cleanup;
use it only when needed, since faint ink can disappear. --no-cleanup skips
normal tonal cleanup but does not cancel an explicit --binarize request.
Python helper fit_image(pillow_image) fits caller-owned pixels to 20 MiB/16 MP.
analyze retains strict input bounds. Document classification and handwriting
warnings are heuristics. Column ordering uses clear gutters and spanning bands;
ambiguous layouts retain OCR order. Words within RTL lines are never reversed.
Tests: python3 vazir_vision.py --test (standard library only).
Input: local PNG, JPEG or single-frame TIFF; max 20 MiB and 16 MP.
Output: JSON with dimensions, text, lines, word boxes and confidence, plus
block/paragraph layout in Tesseract reading order. Install local hin and urd
traineddata for Hindi and Urdu; hi and ur are accepted aliases.
EXIF orientation is applied first. After the native blur check, near-uniform
extra borders are auto-cropped using content detection with safety padding;
confident light tilts (<5 degrees) are then corrected before cleanup and OCR.
Blank/tiny/sparse pages or ambiguous borders are not cropped. Low-contrast
content below the adaptive 12-24 grayscale level threshold may not be detected; this
conservative heuristic is not perspective correction or semantic segmentation.
Boxes are [x, y, width, height] in the cropped/corrected image, with white tilt padding;
width/height describe that image, not the original camera coordinates.
Padding that would exceed 16 MP skips tilt correction. Heavy skew, arbitrary
perspective distortion are not corrected.
Runtime needs local Pillow, Tesseract 5 and the selected language data.
All 0, 90, 180 and 270-degree orientations are tried with the selected OCR languages.
A 180-degree candidate wins only with >=2 words, >=6 characters, confidence
>=50 and a >=10 point character-weighted confidence gain; ties, blank and
ambiguous text keep the prepared orientation. This heuristic can miss short
or difficult text. Boxes/layout come from the winning OCR pass, not a remap.
Four orientation probes precede the final OCR on the selected pixels. Each
pass has a 30-second timeout (up to 150 seconds total OCR); failure in any pass
is an explicit error. All processing stays in memory.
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








BLUR_THRESHOLD = 100.0
BLUR_WARNING = ('Photo may be blurry (dhundhli) or low-detail; OCR may be inaccurate. '
                'Try a sharper, well-lit photo.')


def blur_warning(gray):
    """Native-pixel four-neighbour Laplacian variance; at most 40,000 samples.

    No resizing, sharpening or rotation may precede this heuristic. Low detail
    (including blank pages) also scores low; this is advice, never an OCR gate.
    Images smaller than 3x3 have insufficient interior data and are not scored.
    """
    import math

    width, height = gray.size
    if width < 3 or height < 3:
        return None
    step_x = max(1, math.ceil((width - 2) / 200))
    step_y = max(1, math.ceil((height - 2) / 200))
    pixels = gray.load()
    count, mean, moment = 0, 0.0, 0.0
    for y in range(1, height - 1, step_y):
        for x in range(1, width - 1, step_x):
            value = (pixels[x - 1, y] + pixels[x + 1, y]
                     + pixels[x, y - 1] + pixels[x, y + 1]
                     - 4 * pixels[x, y])
            count += 1
            delta = value - mean
            mean += delta / count
            moment += delta * (value - mean)
    return BLUR_WARNING if moment / count < BLUR_THRESHOLD else None


def low_light_lut(histogram):
    """Return a shadow-lifting LUT for dark, non-flat grayscale input, else None.

    Percentiles ignore isolated highlights/noise; a fixed gamma (0.65) avoids
    unbounded gain. This is a heuristic, not recovery of clipped/lost detail.
    Kept pure so offline self-tests need neither Pillow nor Tesseract.
    """
    if len(histogram) != 256 or any(n < 0 for n in histogram):
        raise ValueError('Expected a 256-bin grayscale histogram')
    total = sum(histogram)
    if not total:
        return None

    def percentile(percent):
        count = 0
        for value, frequency in enumerate(histogram):
            count += frequency
            if count * 100 >= total * percent:
                return value
        return 255

    low, median, high = (percentile(p) for p in (5, 50, 95))
    if high - low < 8 or not (high < 160 or (median < 96 and high < 220)):
        return None
    return [round(255 * (value / 255) ** 0.65) for value in range(256)]


def pale_lut(histogram):
    """Stretch a pale narrow tonal range; flat/normal/dark pages are no-ops."""
    if len(histogram) != 256 or any(not isinstance(n, int) or n < 0 for n in histogram):
        raise ValueError('Expected 256 nonnegative histogram counts')
    total = sum(histogram)
    if not total:
        return None
    def percentile(p):
        count = 0
        for i, n in enumerate(histogram):
            count += n
            if count * 100 >= total * p:
                return i
    low, high = percentile(1), percentile(99)
    if low < 128 or not 8 <= high - low <= 96:
        return None
    return [max(0, min(255, round((i-low)*255/(high-low)))) for i in range(256)]


def clean_photo(gray):
    """Lift dark shadows, stretch contrast and sharpen without moving pixels."""
    from PIL import ImageFilter, ImageOps

    histogram = gray.histogram()
    lut = low_light_lut(histogram)
    pale = pale_lut(histogram) if lut is None else None
    if lut is not None:
        gray = gray.point(lut)
    if pale is not None:
        gray = gray.point(pale)
    return sharpen_photo(ImageOps.autocontrast(gray, cutoff=0.5))


def sharpen_photo(gray):
    """Mild unsharp masking; cannot restore lost focus or create text detail."""
    from PIL import ImageFilter
    return gray.filter(ImageFilter.UnsharpMask(radius=1.0, percent=80, threshold=3))


def tilt_angle(points):
    """Conservative projection-profile estimate; points are bounded thumbnail ink."""
    import math

    if len(points) < 80:
        return 0.0

    def score(angle):
        radians = math.radians(angle)
        sine, cosine = math.sin(radians), math.cos(radians)
        rows = {}
        for x, y in points:
            row = math.floor((y * cosine - x * sine) / 2)
            rows[row] = rows.get(row, 0) + 1
        return sum(count * count for count in rows.values())

    baseline = score(0)
    angles = [n / 4 for n in range(-20, 21)]
    best = max(angles, key=lambda angle: (score(angle), -abs(angle)))
    if abs(best) >= 5 or score(best) < baseline * 1.15:
        return 0.0
    return best


def straighten(gray):
    """Correct confident small tilts, preserving all corners on white padding.

    Only a <=600px thumbnail and <=40,000 sampled pixels are searched.
    Blank, sparse, dense, ambiguous and out-of-range pages are left alone.
    """
    from PIL import Image
    import math

    sample = gray.copy()
    sample.thumbnail((600, 600))
    width, height = sample.size
    step = max(1, math.ceil(math.sqrt(width * height / 40000)))
    pixels = sample.load()
    points = [(x, y) for y in range(0, height, step)
              for x in range(0, width, step) if pixels[x, y] < 160]
    sampled = len(range(0, width, step)) * len(range(0, height, step))
    if len(points) > sampled * 0.35:
        return gray
    angle = tilt_angle(points)
    if not angle:
        return gray
    # Bound expanded allocation before rotating, including Pillow rounding slack.
    radians = math.radians(abs(angle))
    w, h = gray.size
    expanded_w = math.ceil(w * math.cos(radians) + h * math.sin(radians)) + 2
    expanded_h = math.ceil(h * math.cos(radians) + w * math.sin(radians)) + 2
    if expanded_w * expanded_h > MAX_PIXELS:
        return gray
    return gray.rotate(angle, resample=Image.Resampling.BICUBIC,
                       expand=True, fillcolor=255)


def auto_crop(gray):
    """Trim only a near-uniform frame, retaining native-pixel content and padding.

    Matching corner patches estimate the background (light or dark). A native
    threshold mask includes EVERY pixel differing by a noise-adaptive 12-24 levels, including
    disconnected marks; noise may prevent cropping, never force a tighter box.
    Ambiguous corners, blank/tiny/sparse images and negligible trims are no-ops.
    This is not document segmentation or perspective correction. Input limits
    are enforced by prepare before the mask allocation (at most 16 MP).
    """
    width, height = gray.size
    if min(width, height) < 32:
        return gray
    pixels = gray.load()
    corners = sorted(pixels[x, y]
                     for y in (0, 1, height - 2, height - 1)
                     for x in (0, 1, width - 2, width - 1))
    if corners[-1] - corners[0] > 16:
        return gray
    background = corners[len(corners) // 2]
    threshold = max(12, min(24, corners[-1] - corners[0] + 8))
    bounds = gray.point([255 if abs(v - background) >= threshold else 0
                         for v in range(256)]).getbbox()
    if bounds is None:
        return gray
    left, top, right, bottom = bounds
    # Do not zoom into an isolated speck / incomplete fragment.
    if (right - left < max(8, width // 10)
            or bottom - top < max(8, height // 10)
            or (right - left) * (bottom - top) < width * height * 0.05):
        return gray
    pad_x, pad_y = max(4, (width + 49) // 50), max(4, (height + 49) // 50)
    box = (max(0, left - pad_x), max(0, top - pad_y),
           min(width, right + pad_x), min(height, bottom + pad_y))
    if (box[2] - box[0]) * (box[3] - box[1]) >= width * height * 0.98:
        return gray
    return gray.crop(box)


def prepare(path, *, cleanup=True, warnings=None, lang='eng', binarize=False):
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
            warning = blur_warning(gray)
            if warning and warnings is not None:
                warnings.append(warning)
            gray = auto_crop(gray)
            gray = straighten(gray)
            if cleanup:
                gray = clean_photo(gray)
            if binarize:
                gray = binarize_photo(gray)
            gray.save(output, format='PNG')
            png = orient_photo(output.getvalue(), gray.size, lang, warnings)
            # Real PNG dimensions follow the selected orientation; mocked fixtures retain size.
            size = gray.size
            if png.startswith(b'\x89PNG\r\n\x1a\n') and len(png) >= 24:
                import struct
                size = struct.unpack('>II', png[16:24])
            return png, size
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




def column_order(lines, width, depth=0):
    """Conservative whitespace XY cut; preserve words and RTL within each line.

    Two lines per column and a >=3% page gutter are required. Spanning headings
    divide vertical bands. Ambiguous/overlapping layouts retain OCR ordering.
    """
    if len(lines) < 4 or depth >= 8:
        return lines
    spans = sorted((line['box'][0], line['box'][0]+line['box'][2]) for line in lines)
    right = spans[0][1]
    gaps = []
    for left, end in spans[1:]:
        if left-right >= max(8, width*0.03):
            gaps.append((left-right, (left+right)/2))
        right = max(right, end)
    for _, split in sorted(gaps, reverse=True):
        left = [line for line in lines if line['box'][0]+line['box'][2] <= split]
        right = [line for line in lines if line['box'][0] >= split]
        if min(len(left), len(right)) >= 2 and len(left)+len(right) == len(lines):
            return (column_order(sorted(left, key=lambda l: l['box'][1]), width, depth+1)
                    + column_order(sorted(right, key=lambda l: l['box'][1]), width, depth+1))
    headings = sorted((line for line in lines if line['box'][2] >= width*0.7),
                      key=lambda l: l['box'][1])
    if headings:
        remaining = [line for line in lines if line not in headings]
        if any(line['box'][1] < heading['box'][1]+heading['box'][3]
               and line['box'][1]+line['box'][3] > heading['box'][1]
               for line in remaining for heading in headings):
            return lines  # overlapping bands do not support a safe reading order
        ordered = []
        for heading in headings:
            above = [line for line in remaining
                     if line['box'][1]+line['box'][3] <= heading['box'][1]]
            ordered.extend(column_order(above, width, depth+1))
            ordered.append(heading)
            remaining = [line for line in remaining if line not in above]
        ordered.extend(column_order(remaining, width, depth+1))
        return ordered
    return lines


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
    result = column_order(result, width)
    warnings = ([f'Skipped {skipped} malformed word rows'] if skipped else [])
    if not result:
        warnings.append('No text recognized')
    return {'schema_version': 1, 'width': width, 'height': height,
            'text': '\n'.join(line['text'] for line in result), 'lines': result, 'warnings': warnings, 'blocks': layout_regions(result)}








def rotate_half_turn(png):
    """Lossless pixel permutation of the already bounded, normalized PNG."""
    from PIL import Image

    try:
        with Image.open(io.BytesIO(png)) as image:
            output = io.BytesIO()
            turned = image.transpose(Image.Transpose.ROTATE_180)
            turned.save(output, format='PNG')
            return output.getvalue()
    except (OSError, ValueError) as exc:
        raise VisionError('Cannot rotate normalized image') from exc


def orientation_score(result):
    """Character-weighted confidence of validated words; no script assumptions."""
    words = [word for line in result['lines'] for word in line['words']]
    letters = sum(len(word['text']) for word in words)
    score = (sum(len(word['text']) * word['confidence'] for word in words)
             / letters if letters else 0.0)
    return score, len(words), letters


def prefer_half_turn(original, turned):
    """Require meaningful text and a clear confidence gain; ties keep the input.

    Confidence is only a heuristic, not proof of orientation. Blank, short or
    ambiguous text stays unchanged. No Latin-only dictionary/RTL reordering.
    """
    before, _, _ = orientation_score(original)
    after, words, letters = orientation_score(turned)
    return words >= 2 and letters >= 6 and after >= 50 and after >= before + 10


def rotate_quarter(png, angle):
    """Exact pixel permutation, no resampling; 90/270 swap dimensions."""
    from PIL import Image
    try:
        with Image.open(io.BytesIO(png)) as image:
            output = io.BytesIO()
            operation = {90: Image.Transpose.ROTATE_90,
                         270: Image.Transpose.ROTATE_270}[angle]
            image.transpose(operation).save(output, format='PNG')
            return output.getvalue()
    except (OSError, ValueError, KeyError) as exc:
        raise VisionError('Cannot rotate normalized image') from exc


def orient_photo(png, size, lang, warnings=None):
    """Probe all four orientations; require the v8 confidence margin."""
    original = recognize(png, size, lang)
    best, best_result, best_angle = png, original, 0
    for angle in (180, 90, 270):
        candidate = (rotate_half_turn(png) if angle == 180
                     else rotate_quarter(png, angle))
        dimensions = size if angle == 180 else size[::-1]
        result = recognize(candidate, dimensions, lang)
        if (prefer_half_turn(original, result)
                and orientation_score(result)[0] > orientation_score(best_result)[0]):
            best, best_result, best_angle = candidate, result, angle
    if best_angle and warnings is not None:
        warnings.append('Upside-down photo corrected (180 degrees)' if best_angle == 180
                        else f'Sideways photo corrected ({best_angle} degrees)')
    return best


def bounded_dimensions(width, height, max_pixels=MAX_PIXELS):
    """Compute a non-upscaling target within 16 MP, without opening a file."""
    import math
    if (type(width) is not int or type(height) is not int or min(width, height) < 1
            or type(max_pixels) is not int or not 1 <= max_pixels <= MAX_PIXELS):
        raise VisionError('Invalid resize dimensions or pixel budget')
    scale = min(1.0, math.sqrt(max_pixels / (width*height)))
    w, h = max(1, int(width*scale)), max(1, int(height*scale))
    if w*h > max_pixels:
        if w >= h:
            w = max(1, max_pixels // h)
        else:
            h = max(1, max_pixels // w)
    return w, h


def fit_image(image, *, max_bytes=MAX_BYTES, max_pixels=MAX_PIXELS):
    """Return bounded PNG bytes and dimensions for a caller-owned Pillow image.

    Explicit helper, not an unbounded file decoder. analyze retains strict input
    limits. Caller owns source decoding; output is <=20 MiB and <=16 MP. Alpha
    is composited on white. No disk/network I/O and no mutation of the source.
    """
    from PIL import Image
    if type(max_bytes) is not int or not 1 <= max_bytes <= MAX_BYTES:
        raise VisionError('Invalid byte budget')
    size = bounded_dimensions(*image.size, max_pixels)
    try:
        for attempt in range(64):
            smaller = image.resize(size).convert('RGBA')
            white = Image.new('RGBA', size, 'white')
            white.alpha_composite(smaller)
            output = io.BytesIO()
            white.convert('RGB').save(output, format='PNG')
            png = output.getvalue()
            if 0 < len(png) <= max_bytes:
                return png, size
            if size == (1, 1):
                break
            size = tuple(max(1, int(n * 0.8)) for n in size)
    except (OSError, ValueError) as exc:
        raise VisionError('Cannot resize image') from exc
    raise VisionError('Image cannot fit the byte budget')


def otsu_threshold(histogram):
    """Global between-class variance threshold, None for empty/flat pages."""
    if len(histogram) != 256 or any(not isinstance(n, int) or n < 0 for n in histogram):
        raise ValueError('Expected 256 nonnegative histogram counts')
    total = sum(histogram)
    weighted = sum(i*n for i, n in enumerate(histogram))
    count = partial = 0
    best, threshold = 0.0, None
    for i, n in enumerate(histogram):
        count += n
        partial += i*n
        if count == 0 or count == total:
            continue
        variance = count*(total-count)*(partial/count - (weighted-partial)/(total-count))**2
        if variance > best:
            best, threshold = variance, i
    return threshold


def binarize_photo(gray):
    """Opt-in Otsu black/white image; global thresholds can lose faint text."""
    threshold = otsu_threshold(gray.histogram())
    return gray if threshold is None else gray.point(
        [0 if value <= threshold else 255 for value in range(256)])


def document_kind(result):
    """OCR-layout heuristic, not a semantic classifier; unknown on sparse text."""
    lines = result['lines']
    score, words, letters = orientation_score(result)
    if len(lines) >= 3 and words >= 6 and letters >= 24 and score >= 55:
        kind = 'document'
    else:
        kind = 'unknown' if words < 2 else 'photo'
    return {'kind': kind, 'method': 'ocr-layout-heuristic',
            'line_count': len(lines), 'word_count': words,
            'confidence': round(score, 2),
            'note': 'Photos with text can resemble documents; sparse documents may be unknown.'}


def handwriting_warning(result):
    """Advisory only: low-confidence multiword OCR may be handwriting/noise."""
    score, words, letters = orientation_score(result)
    if words >= 3 and letters >= 10 and score < 55:
        return ('Possible handwriting or difficult print: OCR confidence is low; '
                'verify every word. This heuristic does not identify handwriting reliably.')
    return None


def analyze(path, lang='eng', *, cleanup=True, binarize=False):
    """Recognize a local page using a bounded, shell-free subprocess."""
    if not re.fullmatch(r'[a-zA-Z0-9_]{1,24}(?:\+[a-zA-Z0-9_]{1,24}){0,3}', lang):
        raise VisionError('Invalid OCR language code')
    aliases = {'hi': 'hin', 'ur': 'urd'}
    lang = '+'.join(aliases.get(code.lower(), code) for code in lang.split('+'))
    warnings = []
    png, size = prepare(path, cleanup=cleanup, warnings=warnings, lang=lang,
                        **({'binarize': True} if binarize else {}))
    result = recognize(png, size, lang)
    result['document'] = document_kind(result)
    advice = handwriting_warning(result)
    if advice:
        warnings.append(advice)
    result['warnings'] = warnings + result['warnings']
    return result


def recognize(png, size, lang):
    """One bounded, shell-free local OCR pass, with the existing error contract."""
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
        result = parse_layout(proc.stdout.decode('utf-8'), *size)
        return result
    except UnicodeError as exc:
        raise VisionError('OCR output is not UTF-8') from exc


def selftest():
    """Exercise normal, messy, incomplete and failure cases without OCR dependencies."""
    def column_line(name, x, y, w=30):
        return {'text': name, 'box': [x, y, w, 5]}
    a, b = column_line('left1', 0, 10), column_line('right1', 60, 10)
    c, d = column_line('left2', 0, 20), column_line('right2', 60, 20)
    assert column_order([a, b, c, d], 100) == [a, c, b, d]
    title = column_line('title', 0, 0, 100)
    assert column_order([title, a, b, c, d], 100) == [title, a, c, b, d]
    assert column_order([a, b], 100) == [a, b]
    over_title = column_line('overlapping title', 0, 10, 100)
    ambiguous = [a, over_title, b, c, d]
    assert column_order(ambiguous, 100) == ambiguous
    overlap = [column_line(str(i), i, i*10, 70) for i in range(4)]
    assert column_order(overlap, 100) == overlap
    # Geometry tests are deterministic and need neither Pillow nor Tesseract.
    import math
    from types import SimpleNamespace
    from unittest.mock import MagicMock

    class Pixels:
        def __init__(self, value):
            self.value = value
            self.reads = 0

        def __getitem__(self, xy):
            self.reads += 1
            return self.value(*xy)

    def photo(size, value):
        pixels = Pixels(value)
        return SimpleNamespace(size=size, load=lambda: pixels), pixels

    for value in (lambda x, y: 255, lambda x, y: 100 + x + y):
        image, _ = photo((20, 20), value)
        assert blur_warning(image) == BLUR_WARNING  # blank or smooth / blurred
    sharp, _ = photo((20, 20), lambda x, y: 255 if (x + y) % 2 else 0)
    assert blur_warning(sharp) is None
    tiny, pixels = photo((2, 20), lambda x, y: 0)
    assert blur_warning(tiny) is None and pixels.reads == 0
    large, pixels = photo((4000, 4000), lambda x, y: 128)
    assert blur_warning(large) == BLUR_WARNING
    assert pixels.reads <= 5 * 40000

    # Native mask fixtures: normal, messy, incomplete and no-op cases.
    def crop_photo(size, value):
        image, pixels = photo(size, value)
        def point(lut):
            width, height = size
            ink = [(x, y) for y in range(height) for x in range(width)
                   if lut[value(x, y)]]
            bounds = ((min(x for x, y in ink), min(y for x, y in ink),
                       max(x for x, y in ink) + 1, max(y for x, y in ink) + 1)
                      if ink else None)
            return SimpleNamespace(getbbox=lambda: bounds)
        image.point = point
        image.crop = MagicMock(return_value='cropped')
        return image

    for background, foreground in ((255, 0), (0, 220), (50, 150)):
        image = crop_photo((100, 80), lambda x, y:
                           foreground if 20 <= x < 80 and 15 <= y < 65 else background)
        assert auto_crop(image) == 'cropped'
        image.crop.assert_called_once_with((16, 11, 84, 69))
    image = crop_photo((100, 80), lambda x, y:
                       239 if 20 <= x < 80 and 15 <= y < 65 else 255)
    assert auto_crop(image) == 'cropped'  # faint document edge on uniform frame
    image.crop.assert_called_once_with((16, 11, 84, 69))
    # Uneven but near-uniform border and a disconnected content mark survive.
    image = crop_photo((100, 80), lambda x, y:
                       0 if (20 <= x < 80 and 15 <= y < 65) or (x, y) == (8, 8)
                       else 245 + (x + y) % 7)
    assert auto_crop(image) == 'cropped'
    image.crop.assert_called_once_with((4, 4, 84, 69))
    # Content touching the left edge is kept, not mistaken for a removable frame.
    image = crop_photo((100, 80), lambda x, y:
                       0 if 0 <= x < 80 and 15 <= y < 65 else 255)
    assert auto_crop(image) == 'cropped'
    image.crop.assert_called_once_with((0, 11, 84, 69))
    for size, value in (
            ((100, 80), lambda x, y: 255),  # blank
            ((100, 80), lambda x, y: 0 if (x, y) == (50, 40) else 255),
            ((100, 80), lambda x, y: 255 if (x + y) % 2 else 0),  # noisy corners
            ((100, 80), lambda x, y: 0 if 2 <= x < 98 and 2 <= y < 78 else 255),
            ((20, 20), lambda x, y: 0),  # insufficient corner evidence
            ((100, 80), lambda x, y: 0 if 20 <= x < 80 and 39 <= y < 41 else 255)):
        image = crop_photo(size, value)
        assert auto_crop(image) is image
        image.crop.assert_not_called()
    # Native mask failures are not silently hidden as a successful crop.
    image = crop_photo((100, 80), lambda x, y: 255)
    image.point = MagicMock(side_effect=OSError('bad pixel data'))
    try:
        auto_crop(image)
    except OSError:
        pass
    else:
        raise AssertionError('Expected crop failure')

    # Normal, dark/dull, messy highlights, incomplete and invalid histograms.
    def histogram(*pairs):
        bins = [0] * 256
        for value, count in pairs:
            bins[value] = count
        return bins

    assert low_light_lut(histogram((0, 50), (255, 50))) is None
    assert low_light_lut([0] * 256) is None
    for value in (0, 80, 255):
        assert low_light_lut(histogram((value, 100))) is None
    assert low_light_lut(histogram((80, 50), (84, 50))) is None
    dark_hist = histogram((20, 30), (70, 69), (255, 1))
    lut = low_light_lut(dark_hist)
    assert lut is not None and lut[0] == 0 and lut[255] == 255
    assert all(a <= b for a, b in zip(lut, lut[1:]))
    assert all(value <= lut[value] <= 255 for value in range(256))
    assert all(value < lut[value] for value in range(1, 200))
    assert low_light_lut(histogram((60, 50), (100, 50))) is not None
    for invalid in ([], [0] * 255, [-1] + [0] * 255):
        try:
            low_light_lut(invalid)
        except ValueError:
            pass
        else:
            raise AssertionError('Expected invalid histogram failure')
    pale = pale_lut(histogram((180, 50), (230, 50)))
    assert pale[180] == 0 and pale[230] == 255
    assert all(a <= b for a, b in zip(pale, pale[1:]))
    assert pale_lut(histogram((200, 100))) is None
    assert pale_lut(histogram((0, 50), (255, 50))) is None
    assert pale_lut(histogram((20, 50), (80, 50))) is None
    try:
        pale_lut([0] * 255)
    except ValueError:
        pass
    else:
        raise AssertionError('Expected histogram failure')
    assert otsu_threshold(histogram((20, 50), (220, 50))) == 20
    assert otsu_threshold(histogram((200, 100))) is None
    assert otsu_threshold([0] * 256) is None
    try:
        otsu_threshold([-1] + [0]*255)
    except ValueError:
        pass
    else:
        raise AssertionError('Expected binarize histogram failure')
    assert bounded_dimensions(4000, 4000) == (4000, 4000)
    assert bounded_dimensions(8000, 4000)[0] * bounded_dimensions(8000, 4000)[1] <= MAX_PIXELS
    assert bounded_dimensions(2, 5) == (2, 5)
    expect_error(lambda: bounded_dimensions(0, 1))
    expect_error(lambda: bounded_dimensions(1, 1, MAX_PIXELS+1))
    resize_api = SimpleNamespace(new=MagicMock())
    with patch.dict(sys.modules, {'PIL': SimpleNamespace(Image=resize_api)}):
        image = MagicMock()
        image.size = (8, 8)
        rgb = resize_api.new.return_value.convert.return_value
        rgb.save.side_effect = lambda stream, **kwargs: stream.write(b'PNG')
        assert fit_image(image, max_pixels=16, max_bytes=3) == (b'PNG', (4, 4))
        expect_error(lambda: fit_image(image, max_bytes=2))
        rgb.save.side_effect = OSError('encode')
        expect_error(lambda: fit_image(image))
    filters = SimpleNamespace(UnsharpMask=MagicMock(return_value='sharpen'))
    ops = SimpleNamespace(autocontrast=MagicMock())
    with patch.dict(sys.modules, {'PIL': SimpleNamespace(
            ImageFilter=filters, ImageOps=ops)}):
        gray = MagicMock()
        gray.histogram.return_value = dark_hist
        assert clean_photo(gray) is ops.autocontrast.return_value.filter.return_value
        gray.point.assert_called_once_with(lut)
        ops.autocontrast.assert_called_once_with(gray.point.return_value, cutoff=0.5)
        ops.autocontrast.return_value.filter.assert_called_once_with('sharpen')
        filters.UnsharpMask.assert_called_with(radius=1.0, percent=80, threshold=3)
        gray.reset_mock()
        ops.autocontrast.reset_mock()
        gray.histogram.return_value = histogram((0, 50), (255, 50))
        clean_photo(gray)
        gray.point.assert_not_called()
        ops.autocontrast.assert_called_once_with(gray, cutoff=0.5)

    for slope in (-0.05, 0.05):
        points = [(x, base + slope * x) for base in (30, 65, 100)
                  for x in range(20, 220)]
        assert abs(tilt_angle(points) - math.degrees(math.atan(slope))) < 0.6
    for degrees in (-2, -1, 1, 2):
        slope = math.tan(math.radians(degrees))
        points = [(x, base + slope*x) for base in (30, 65, 100)
                  for x in range(20, 400)]
        assert abs(tilt_angle(points) - degrees) <= 0.5
    assert tilt_angle([]) == 0
    assert tilt_angle([(1, 1)]) == 0
    assert tilt_angle([(x, y) for y in (30, 65, 100)
                       for x in range(20, 220)]) == 0
    assert tilt_angle([(x, y + 0.2 * x) for y in (30, 65, 100)
                       for x in range(20, 220)]) == 0
    fake_image = SimpleNamespace(Resampling=SimpleNamespace(BICUBIC=3))
    with patch.dict(sys.modules, {'PIL': SimpleNamespace(Image=fake_image)}):
        gray = MagicMock()
        gray.size = (240, 140)
        gray.copy.return_value.size = (240, 140)
        gray.copy.return_value.load.return_value.__getitem__.return_value = 255
        assert straighten(gray) is gray  # blank / incomplete content
        gray.copy.return_value.load.return_value.__getitem__.return_value = 0
        assert straighten(gray) is gray  # dense noise
        gray.copy.return_value.load.return_value.__getitem__.side_effect = (
            lambda xy: 0 if xy[1] in (30, 65, 100) else 255)
        with patch(__name__ + '.tilt_angle', return_value=2.5):
            assert straighten(gray) is gray.rotate.return_value
            gray.rotate.assert_called_once_with(2.5, resample=3,
                                               expand=True, fillcolor=255)
            gray.reset_mock()
            gray.size = (4000, 4000)
            assert straighten(gray) is gray  # padding must not exceed 16 MP
            gray.rotate.assert_not_called()
    import tempfile
    with tempfile.TemporaryDirectory() as directory:
        image_path = Path(directory) / 'page.png'
        image_path.write_bytes(b'fixture')
        image = MagicMock()
        image.width, image.height, image.n_frames = 20, 30, 1
        opened = MagicMock()
        opened.__enter__.return_value = image
        image_api = SimpleNamespace(open=MagicMock(return_value=opened),
                                    new=MagicMock(), DecompressionBombError=type(
                                        'BombError', (Exception,), {}))
        ops = SimpleNamespace(exif_transpose=MagicMock())
        normalized = image_api.new.return_value.convert.return_value
        cropped = MagicMock()
        corrected = MagicMock()
        corrected.size = (22, 32)
        corrected.save.side_effect = lambda stream, **kwargs: stream.write(b'png')
        modules = {'PIL': SimpleNamespace(Image=image_api, ImageOps=ops)}
        with patch.dict(sys.modules, modules), patch(__name__ + '.auto_crop',
                return_value=cropped) as crop, patch(__name__ + '.straighten',
                return_value=corrected) as deskew, patch(__name__ + '.clean_photo',
                side_effect=lambda gray: gray) as clean, patch(
                    __name__ + '.blur_warning', return_value=None) as quality, patch(
                        __name__ + '.orient_photo', side_effect=lambda png, *args: png) as orient:
            assert prepare(image_path) == (b'png', (22, 32))
            orient.assert_called_once_with(b'png', (22, 32), 'eng', None)
            ops.exif_transpose.assert_called_once_with(image)
            image_api.new.return_value.alpha_composite.assert_called_once_with(
                ops.exif_transpose.return_value.convert.return_value)
            quality.assert_called_once_with(normalized)
            crop.assert_called_once_with(normalized)
            deskew.assert_called_once_with(cropped)
            clean.assert_called_once_with(corrected)
            clean.reset_mock()
            assert prepare(image_path, cleanup=False) == (b'png', (22, 32))
            clean.assert_not_called()
            quality.return_value = BLUR_WARNING
            warnings = []
            assert prepare(image_path, cleanup=False, warnings=warnings) == (b'png', (22, 32))
            assert warnings == [BLUR_WARNING]
            assert crop.call_count == 3  # geometry still runs with --no-cleanup
            orient.side_effect = None
            orient.return_value = b'png180'
            assert prepare(image_path, cleanup=False, lang='hin+urd') == (b'png180', (22, 32))
            orient.assert_called_with(b'png', (22, 32), 'hin+urd', None)
            clean.assert_not_called()
            crop.side_effect = OSError('bad crop mask')
            expect_error(lambda: prepare(image_path))
            crop.side_effect = None
            image.n_frames = 2
            expect_error(lambda: prepare(image_path))
            image.n_frames, image.width, image.height = 1, 4001, 4000
            expect_error(lambda: prepare(image_path))
            image_api.open.side_effect = OSError('corrupt image')
            expect_error(lambda: prepare(image_path))
            with patch(__name__ + '.MAX_BYTES', 1):
                expect_error(lambda: prepare(image_path))
    expect_error(lambda: prepare('nonexistent-vazir-image.png'))
    header = '\t'.join(FIELDS) + '\n'
    first = '5\t1\t1\t1\t1\t1\t1\t2\t4\t3\t95.2\tHello\n'
    second = '5\t1\t1\t1\t1\t2\t7\t2\t5\t3\t80\tworld\n'
    third = '5\t1\t1\t1\t2\t1\t1\t8\t4\t3\t70\tNext\n'
    fixture = header + first + second + third
    with patch(__name__ + '.prepare', return_value=(b'png', (20, 20))) as prep, patch.object(
            subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, fixture.encode())) as run:
        result = analyze('unused.png')
        prep.assert_called_once_with('unused.png', cleanup=True, warnings=[], lang='eng')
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
        prep.assert_called_with('unused.png', cleanup=False, warnings=[], lang='eng+hin+urd')
        def blurry_prepare(path, *, cleanup=True, warnings=None, lang='eng'):
            warnings.append(BLUR_WARNING)
            return b'png', (20, 20)

        prep.side_effect = blurry_prepare
        assert analyze('unused.png')['warnings'] == [BLUR_WARNING]
        assert analyze('unused.png', cleanup=False)['warnings'] == [BLUR_WARNING]
        run.return_value = subprocess.CompletedProcess([], 0, header.encode())
        assert analyze('unused.png')['warnings'] == [BLUR_WARNING, 'No text recognized']
        run.return_value = subprocess.CompletedProcess([], 0, b'incomplete')
        expect_error(lambda: analyze('unused.png'))
        prep.side_effect = None
        for failure in (FileNotFoundError(), subprocess.TimeoutExpired('tesseract', 30),
                        subprocess.CalledProcessError(1, 'tesseract')):
            run.side_effect = failure
            expect_error(lambda: analyze('unused.png'))
    messy = parse_layout(header + first + second.replace('\t80\t', '\tnan\t') + '5\t1\n', 20, 20)
    assert messy['text'] == 'Hello' and messy['warnings'] == ['Skipped 2 malformed word rows']
    assert parse_layout(header, 20, 20)['warnings'] == ['No text recognized']
    expect_error(lambda: parse_layout('garbage', 20, 20))
    expect_error(lambda: analyze('unused.png', '--invalid'))
    # v8: normal, upside-down, ties, blank, messy and incomplete candidates.
    normal = parse_layout(fixture, 20, 20)
    weak_tsv = fixture.replace('95.2', '20').replace('\t80\t', '\t15\t').replace('\t70\t', '\t10\t')
    weak = parse_layout(weak_tsv, 20, 20)
    blank = parse_layout(header, 20, 20)
    assert document_kind(normal)['kind'] == 'photo'
    assert document_kind(blank)['kind'] == 'unknown'
    page = dict(normal, lines=normal['lines'] * 3)
    assert document_kind(page)['kind'] == 'document'
    assert handwriting_warning(weak) is not None
    assert handwriting_warning(normal) is None
    assert handwriting_warning(blank) is None
    assert handwriting_warning(parse_layout(header + first, 20, 20)) is None
    assert prefer_half_turn(weak, normal)
    assert not prefer_half_turn(normal, weak)
    assert not prefer_half_turn(normal, normal)
    assert not prefer_half_turn(blank, blank)
    assert not prefer_half_turn(blank, parse_layout(header + first, 20, 20))
    assert not prefer_half_turn(blank, weak)
    assert not prefer_half_turn(normal, parse_layout(
        fixture.replace('95.2', '99').replace('\t80\t', '\t99\t'), 20, 20))
    messy_turned = header + first + second + '5\t1\n'
    assert prefer_half_turn(weak, parse_layout(messy_turned, 20, 20))
    assert not prefer_half_turn(normal, parse_layout(
        header + first.replace('95.2', 'nan') + '5\t1\n', 20, 20))
    with patch(__name__ + '.rotate_half_turn', return_value=b'png180'), patch(
            __name__ + '.rotate_quarter', side_effect=lambda png, angle: str(angle).encode()), patch(
                __name__ + '.recognize') as ocr:
        for angle, candidates in ((0, [normal, weak, weak, weak]),
                                  (180, [weak, normal, weak, weak]),
                                  (90, [weak, weak, normal, weak]),
                                  (270, [weak, weak, weak, normal])):
            ocr.side_effect = candidates
            warnings = []
            expected = {0: b'png', 180: b'png180', 90: b'90', 270: b'270'}[angle]
            assert orient_photo(b'png', (20, 30), 'hin+urd+eng', warnings) == expected
            assert bool(warnings) == bool(angle)
            assert ocr.call_args_list[-1].args[1] == (30, 20)
        for candidates in ([normal] * 4, [blank] * 4):
            ocr.side_effect = candidates
            assert orient_photo(b'png', (20, 30), 'eng') == b'png'
        for bad in (VisionError('incomplete'), VisionError('timeout')):
            ocr.side_effect = [normal, normal, bad]
            expect_error(lambda: orient_photo(b'png', (20, 30), 'eng'))
    # The PNG helper must use an exact half-turn, with no resize/interpolation.
    image_api = SimpleNamespace(open=MagicMock(), Transpose=SimpleNamespace(ROTATE_180=3))
    with patch.dict(sys.modules, {'PIL': SimpleNamespace(Image=image_api)}):
        image = image_api.open.return_value.__enter__.return_value
        image.transpose.return_value.save.side_effect = (
            lambda stream, **kwargs: stream.write(b'rotated'))
        assert rotate_half_turn(b'png') == b'rotated'
        image.transpose.assert_called_once_with(3)
        image.transpose.return_value.save.assert_called_once()
        image_api.open.side_effect = OSError('decode')
        expect_error(lambda: rotate_half_turn(b'bad'))
    print('Vazir Vision selftest PASS (mocked OCR; four orientations)')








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
    parser.add_argument('--binarize', action='store_true', help='Opt-in Otsu black/white OCR')
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
        return 0
    if not args.image:
        parser.error('image is required unless --test is used')
    try:
        print(json.dumps(analyze(args.image, args.lang, cleanup=not args.no_cleanup,
                                         binarize=args.binarize)))
        return 0
    except VisionError as exc:
        print(json.dumps({'error': str(exc)}), file=sys.stderr)
        return 2








if __name__ == '__main__':
    sys.exit(main())
