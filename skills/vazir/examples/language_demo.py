"""Offline language demo.
Run: python3 skills/vazir/examples/language_demo.py; add --test for checks.
Input: built-in synthetic fixtures. Output: JSON; assertions/errors exit nonzero.
Standard library only; no network, secrets or persistent outputs.
Script hints and lossy romanization are not translation.
"""
import argparse
import json
import sys
from pathlib import Path


def modules():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from language import vazir_language
    return vazir_language


def demo():
    return modules().analyze('Kal मौसम موسم')


def selftest():
    result = demo()
    assert set(result['scripts']) == {'latin', 'devanagari', 'arabic'}
    assert result['tokens'] and result['romanized']
    assert modules().analyze('')['tokens'] == []
    try:
        modules().analyze(None)
    except TypeError:
        pass
    else:
        raise AssertionError('non-text accepted')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
        print('language demo PASS')
    else:
        print(json.dumps(demo(), ensure_ascii=False))


if __name__ == '__main__':
    main()
    
