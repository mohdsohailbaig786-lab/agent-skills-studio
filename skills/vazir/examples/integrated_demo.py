"""Offline integrated demo.
Run: python3 skills/vazir/examples/integrated_demo.py; add --test for checks.
Input: built-in synthetic fixtures. Output: JSON; assertions/errors exit nonzero.
Standard library only; no network, secrets or persistent outputs.
Calls vazir.run for all six routes; Vision alone uses an explicitly mocked
OCR result. Other routes use real modules and disposable local fixtures.
"""
import argparse
import json
import sys
from pathlib import Path


import tempfile
from unittest.mock import patch


def modules():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import vazir
    return vazir


def demo():
    vazir = modules()
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / 'policy.txt').write_text('Refund policy: 30 days.', encoding='utf-8')
        fields = dict(path=root / 'memory.json', category='preferences', key='language')
        vazir.run('memory', action='save', value='Hindi', **fields)
        result = {
            'planner': vazir.run('planner', goal='Draft; Review'),
            'language': vazir.run('language', text='Hello नमस्ते'),
            'memory': vazir.run('memory', action='recall', **fields),
            'knowledge': vazir.run('knowledge', path=root, query='refund'),
            'voice': vazir.run('voice', text='Hello'),
        }
        with patch.dict(vazir.ROUTES, vision=lambda path: {'text': 'Synthetic OCR', 'mocked': True}):
            result['vision'] = vazir.run('vision', path='synthetic.png')
        return result


def selftest():
    result = demo()
    assert set(result) == {'planner', 'language', 'memory', 'knowledge', 'voice', 'vision'}
    assert len(result['planner']['tasks']) == 2
    assert result['language']['tokens'] and result['memory'] == 'Hindi'
    assert result['knowledge']['hits'][0]['source'] == 'policy.txt'
    assert result['voice'] and result['vision']['mocked']
    assert modules().run('language', text='')['tokens'] == []
    try:
        modules().run('unknown')
    except ValueError:
        pass
    else:
        raise AssertionError('unknown route accepted')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
        print('integrated demo PASS')
    else:
        print(json.dumps(demo(), ensure_ascii=False))


if __name__ == '__main__':
    main()
  
