"""Offline vision demo.
Run: python3 skills/vazir/examples/vision_demo.py; add --test for checks.
Input: built-in synthetic fixtures. Output: JSON; assertions/errors exit nonzero.
Standard library only; no network, secrets or persistent outputs.
Synthetic Tesseract TSV fixture; OCR engine/image decoding are mocked.
Real OCR needs local Pillow, Tesseract 5 and language data.
"""
import argparse
import json
import sys
from pathlib import Path


from unittest.mock import patch
import subprocess


def modules():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from vision import vazir_vision
    return vazir_vision


def demo():
    vision = modules()
    tsv = '\t'.join(vision.FIELDS) + '\n'
    tsv += '5\t1\t1\t1\t1\t1\t1\t2\t4\t3\t95\tHello\n'
    with patch.object(vision, 'prepare', return_value=(b'png', (20, 20))), patch.object(
            vision.subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, tsv.encode())):
        return vision.analyze('synthetic.png')


def selftest():
    result = demo()
    assert result['text'] == 'Hello'
    assert result['lines'][0]['box'] == [1, 2, 4, 3]
    assert result['blocks'] and result['schema_version'] == 1
    vision = modules()
    with patch.object(vision, 'prepare', side_effect=vision.VisionError('fixture error')):
        try:
            vision.analyze('synthetic.png')
        except vision.VisionError:
            pass
        else:
            raise AssertionError('OCR failure swallowed')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
        print('vision demo PASS')
    else:
        print(json.dumps(demo(), ensure_ascii=False))


if __name__ == '__main__':
    main()
  
