"""CHOR v1: offline edit-pattern analysis, not copying footage or caption words.

Usage: python3 vazir_chor.py analyze own.mp4 [--captions own.srt]
       python3 vazir_chor.py --test
Python API: pattern({'duration': 10, 'cuts': [2, 5], 'captions': []}).
Inputs: local MP4/MOV/MKV/WebM, <=20 MiB, video frames <=16 MP, <=600 s;
optional UTF-8 SRT <=20 MiB. ffmpeg/ffprobe are optional for the stdlib core,
required only to inspect a video. No network, paid APIs, keys or temp media.
Output: JSON scene-cut candidates, shot lengths, pacing and caption timings,
never reference caption text. Cuts are sampled at 5 fps, not frame accurate.
Only sidecar or extractable subtitle tracks are measured; burned-in captions
and their typography are unverified. Detection is heuristic, not an edit EDL.
Invalid/incomplete inputs or unavailable tools: JSON error on stderr, exit 2.
Tests are deterministic, stdlib-only and mock every external media command.
"""
import argparse
import json
import math
import re
import statistics
import subprocess
import sys
from pathlib import Path

MAX_BYTES = 20 * 1024**2
MAX_PIXELS = 16_000_000
MAX_SECONDS = 600.0


class ChorError(Exception):
    """Expected validation or local media-tool failure."""


def number(value, name, *, positive=False):
    if (type(value) not in (int, float) or not math.isfinite(value)
            or value < 0 or (positive and value == 0)):
        raise ChorError('Invalid ' + name)
    return float(value)


def local_file(path, extensions=None):
    try:
        path = Path(path).expanduser().resolve()
        if not path.is_file() or path.stat().st_size > MAX_BYTES:
            raise ChorError('Expected a local file of at most 20 MiB')
        if extensions and path.suffix.lower() not in extensions:
            raise ChorError('Unsupported local media extension')
        return path
    except (OSError, ValueError, TypeError, RuntimeError) as exc:
        raise ChorError('Cannot read local file') from exc


def run_tool(args):
    """No shell, no stdin prompt; bounded runtime, explicit failure."""
    try:
        return subprocess.run(args, stdin=subprocess.DEVNULL, capture_output=True,
                              check=True, timeout=60)
    except subprocess.TimeoutExpired as exc:
        raise ChorError('Local media command exceeded 60 seconds') from exc
    except (OSError, subprocess.CalledProcessError) as exc:
        raise ChorError('Local ffmpeg/ffprobe unavailable or failed') from exc


def media_info(path):
    path = local_file(path, {'.mp4', '.mov', '.mkv', '.webm'})
    response = run_tool(['ffprobe', '-v', 'error', '-protocol_whitelist', 'file,pipe',
                         '-show_streams', '-show_format', '-of', 'json', str(path)])
    try:
        data = json.loads(response.stdout)
        video = next(s for s in data['streams'] if s['codec_type'] == 'video')
        width, height = int(video['width']), int(video['height'])
        duration = number(float(data['format']['duration']), 'duration', positive=True)
        if min(width, height) < 1 or width*height > MAX_PIXELS or duration > MAX_SECONDS:
            raise ChorError('Video exceeds 16 MP or 600 seconds')
        return {'path': str(path), 'width': width, 'height': height, 'duration': duration,
                'subtitles': any(s['codec_type'] == 'subtitle' for s in data['streams']),
                'audio': any(s['codec_type'] == 'audio' for s in data['streams'])}
    except (ValueError, TypeError, KeyError, StopIteration) as exc:
        raise ChorError('Incomplete ffprobe metadata') from exc


def parse_srt(text):
    """Strict timing; tolerate CRLF, BOM, multiline cues and optional cue numbers."""
    if not isinstance(text, str) or len(text.encode('utf-8')) > MAX_BYTES:
        raise ChorError('Expected caption text of at most 20 MiB')
    def seconds(value):
        h, m, s, ms = map(int, re.split('[:,.]', value))
        if m >= 60 or s >= 60:
            raise ChorError('Invalid caption timestamp')
        return h*3600 + m*60 + s + ms/1000
    result = []
    for block in re.split(r'\n\s*\n', text.lstrip('\ufeff').replace('\r\n', '\n').strip()):
        if not block.strip():
            continue
        lines = block.splitlines()
        if lines[0].strip().isdigit():
            lines = lines[1:]
        if len(lines) < 2:
            raise ChorError('Incomplete SRT cue')
        match = re.fullmatch(r'(\d{2,}:[0-5]\d:[0-5]\d[,\.]\d{3})\s*-->\s*'
                             r'(\d{2,}:[0-5]\d:[0-5]\d[,\.]\d{3})', lines[0].strip())
        if not match:
            raise ChorError('Invalid SRT timing')
        start, end = map(seconds, match.groups())
        if end <= start or end > MAX_SECONDS:
            raise ChorError('Caption timing out of bounds')
        result.append({'start': start, 'end': end,
                       'characters': len(' '.join(lines[1:]).strip())})
        if len(result) > 10000:
            raise ChorError('Too many captions')
    return result


def pattern(observations):
    """Validate measured observations; extract style timings without media tools."""
    if not isinstance(observations, dict):
        raise ChorError('Expected observations object')
    duration = number(observations.get('duration'), 'duration', positive=True)
    if duration > MAX_SECONDS:
        raise ChorError('Duration exceeds 600 seconds')
    cuts = observations.get('cuts')
    captions = observations.get('captions', [])
    if (not isinstance(cuts, list) or len(cuts) > 10000
            or not isinstance(captions, list) or len(captions) > 10000):
        raise ChorError('Expected bounded cuts and captions lists')
    cuts = sorted(set(number(c, 'cut') for c in cuts))
    if any(c <= 0 or c >= duration for c in cuts):
        raise ChorError('Cut outside video duration')
    lengths = [b-a for a, b in zip([0.0]+cuts, cuts+[duration])]
    cue_lengths, cue_chars = [], []
    for cue in captions:
        if not isinstance(cue, dict):
            raise ChorError('Expected caption object')
        start = number(cue.get('start'), 'caption start')
        end = number(cue.get('end'), 'caption end')
        chars = number(cue.get('characters', 0), 'caption characters')
        if end <= start or end > duration:
            raise ChorError('Caption outside video duration')
        cue_lengths.append(end-start)
        cue_chars.append(chars)
    return {'schema_version': 1, 'duration': duration, 'cuts': cuts,
            'shot_lengths': lengths,
            'pacing': {'mean_seconds': statistics.mean(lengths),
                       'median_seconds': statistics.median(lengths),
                       'cuts_per_minute': len(cuts)*60/duration},
            'captions': {'count': len(captions),
                         'median_seconds': statistics.median(cue_lengths) if cue_lengths else None,
                         'median_characters': statistics.median(cue_chars) if cue_chars else None,
                         'timings': [{'start': c['start'], 'end': c['end']} for c in captions]},
            'warnings': []}


def analyze_video(path, captions=None):
    info = media_info(path)
    process = run_tool(['ffmpeg', '-nostdin', '-hide_banner', '-protocol_whitelist',
                        'file,pipe', '-i', info['path'], '-an', '-sn', '-vf',
                        "fps=5,scale=160:-2,select='gt(scene,0.30)',showinfo",
                        '-t', str(MAX_SECONDS), '-f', 'null', '-'])
    cuts = [float(t) for t in re.findall(r'pts_time:([0-9.]+)',
                                        process.stderr.decode('utf-8', 'replace'))]
    cuts = [t for t in cuts if 0 < t < info['duration']]
    cues = []
    measured = False
    try:
        if captions is not None:
            cues = parse_srt(local_file(captions, {'.srt'}).read_text(encoding='utf-8-sig'))
            measured = True
        elif info['subtitles']:
            extracted = run_tool(['ffmpeg', '-nostdin', '-v', 'error', '-protocol_whitelist',
                                  'file,pipe', '-i', info['path'], '-map', '0:s:0',
                                  '-t', str(MAX_SECONDS), '-f', 'srt', 'pipe:1'])
            if len(extracted.stdout) > MAX_BYTES:
                raise ChorError('Subtitle output exceeds 20 MiB')
            cues = parse_srt(extracted.stdout.decode('utf-8-sig'))
            measured = True
    except (OSError, UnicodeError) as exc:
        raise ChorError('Cannot read UTF-8 captions') from exc
    result = pattern({'duration': info['duration'], 'cuts': cuts, 'captions': cues})
    result['caption_source'] = ('sidecar' if captions else 'subtitle-track') if measured else 'unverified'
    result['warnings'] = ['Scene cuts sampled at 5 fps; verify against the original edit.',
                          'Burned-in captions, font, placement and animation are unverified.']
    return result


def selftest():
    from unittest.mock import patch
    from types import SimpleNamespace
    base = pattern({'duration': 10, 'cuts': [5, 2, 2], 'captions': [
        {'start': 1, 'end': 3, 'characters': 12}]})
    assert base['shot_lengths'] == [2, 3, 5]
    assert base['pacing']['median_seconds'] == 3
    assert base['captions']['count'] == 1 and 'text' not in str(base)
    assert pattern({'duration': 1, 'cuts': []})['shot_lengths'] == [1]
    assert parse_srt('1\r\n00:00:01,000 --> 00:00:02,500\r\nHello\r\nworld\r\n')[0] == {
        'start': 1, 'end': 2.5, 'characters': 11}
    assert parse_srt('') == []
    def fails(fn):
        try:
            fn()
        except ChorError:
            return
        raise AssertionError('Expected ChorError')
    for bad in ({}, {'duration': float('nan'), 'cuts': []},
                {'duration': 1, 'cuts': [2]}, {'duration': 1, 'cuts': 'bad'},
                {'duration': 1, 'cuts': [], 'captions': [{}]}):
        fails(lambda: pattern(bad))
    fails(lambda: parse_srt('1\n00:00:01,000 --> 00:00:00,500\nx'))
    fails(lambda: parse_srt('incomplete'))
    info = {'path': '/tmp/own.mp4', 'width': 100, 'height': 100,
            'duration': 10, 'subtitles': False, 'audio': False}
    with patch(__name__+'.media_info', return_value=info), patch(
            __name__+'.run_tool', return_value=SimpleNamespace(stderr=b'pts_time:2.0 pts_time:5.0')) as run:
        result = analyze_video('own.mp4')
        assert result['cuts'] == [2, 5] and result['caption_source'] == 'unverified'
        assert run.call_args.args[0][0] == 'ffmpeg'
    with patch.object(subprocess, 'run', side_effect=FileNotFoundError()):
        fails(lambda: run_tool(['ffmpeg']))
    with patch.object(subprocess, 'run', side_effect=subprocess.TimeoutExpired('ffmpeg', 60)):
        fails(lambda: run_tool(['ffmpeg']))
    with patch(__name__+'.local_file', return_value=Path('/tmp/own.mp4')), patch(
            __name__+'.run_tool', return_value=SimpleNamespace(stdout=b'{}')):
        fails(lambda: media_info('own.mp4'))
    metadata = {'streams': [{'codec_type': 'video', 'width': 320, 'height': 240}],
                'format': {'duration': '10.0'}}
    with patch(__name__+'.local_file', return_value=Path('/tmp/own.mp4')), patch(
            __name__+'.run_tool') as tool:
        tool.return_value = SimpleNamespace(stdout=json.dumps(metadata).encode())
        assert media_info('own.mp4')['width'] == 320
        metadata['streams'][0]['width'] = 16000001
        tool.return_value = SimpleNamespace(stdout=json.dumps(metadata).encode())
        fails(lambda: media_info('own.mp4'))
        metadata['streams'][0]['width'] = 320
        metadata['format']['duration'] = 'nan'
        tool.return_value = SimpleNamespace(stdout=json.dumps(metadata).encode())
        fails(lambda: media_info('own.mp4'))
    print('CHOR selftest PASS (offline mocked media tools)')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    commands = parser.add_subparsers(dest='command')
    analyze = commands.add_parser('analyze')
    analyze.add_argument('video')
    analyze.add_argument('--captions')
    args = parser.parse_args()
    if args.test:
        selftest()
        return 0
    if not args.command:
        parser.error('choose analyze or --test')
    try:
        print(json.dumps(analyze_video(args.video, args.captions), ensure_ascii=False))
        return 0
    except ChorError as exc:
        print(json.dumps({'error': str(exc)}), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
