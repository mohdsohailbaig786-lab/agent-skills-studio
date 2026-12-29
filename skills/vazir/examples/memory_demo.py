"""Offline memory demo.
Run: python3 skills/vazir/examples/memory_demo.py; add --test for checks.
Input: built-in synthetic fixtures. Output: JSON; assertions/errors exit nonzero.
Standard library only; no network, secrets or persistent outputs.
Uses a disposable directory; memory is plaintext and single-writer.
"""
import argparse
import json
import sys
from pathlib import Path


import tempfile


def modules():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from memory import vazir_memory
    return vazir_memory


def demo():
    with tempfile.TemporaryDirectory() as tmp:
        memory = modules().Memory(Path(tmp) / 'memory.json')
        memory.save('preferences', 'language', 'Hindi')
        value = memory.recall('preferences', 'language')
        removed = memory.forget('preferences', 'language')
        return {'recalled': value, 'removed': removed,
                'after_forget': memory.recall('preferences', 'language')}


def selftest():
    result = demo()
    assert result['recalled'] == 'Hindi'
    assert result['removed'] and result['after_forget'] is None
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / 'broken.json'
        path.write_text('{broken', encoding='utf-8')
        try:
            modules().Memory(path).recall('preferences', 'language')
        except ValueError:
            pass
        else:
            raise AssertionError('corrupt memory accepted')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
        print('memory demo PASS')
    else:
        print(json.dumps(demo(), ensure_ascii=False))


if __name__ == '__main__':
    main()
  
