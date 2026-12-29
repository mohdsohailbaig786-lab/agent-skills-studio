"""Offline knowledge demo.
Run: python3 skills/vazir/examples/knowledge_demo.py; add --test for checks.
Input: built-in synthetic fixtures. Output: JSON; assertions/errors exit nonzero.
Standard library only; no network, secrets or persistent outputs.
Lexical retrieval with line citations, not semantic fact verification.
"""
import argparse
import json
import sys
from pathlib import Path


import tempfile


def modules():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from knowledge import vazir_knowledge
    return vazir_knowledge


def demo():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / 'policy.txt').write_text('Refund policy: 30 days.\n', encoding='utf-8')
        index = modules().build_index(root)
        return {'hits': index.search('refund'), 'empty': index.search('?!'),
                'warnings': index.warnings}


def selftest():
    result = demo()
    hit = result['hits'][0]
    assert hit['source'] == 'policy.txt'
    assert hit['start_line'] == hit['end_line'] == 1
    assert result['empty'] == [] and result['warnings'] == []
    with tempfile.TemporaryDirectory() as tmp:
        try:
            modules().build_index(Path(tmp) / 'missing')
        except ValueError:
            pass
        else:
            raise AssertionError('missing root accepted')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
        print('knowledge demo PASS')
    else:
        print(json.dumps(demo(), ensure_ascii=False))


if __name__ == '__main__':
    main()
  
