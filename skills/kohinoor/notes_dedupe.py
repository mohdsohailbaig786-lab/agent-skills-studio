"""Group identical notes and flag similar same-deadline notes for review.

Usage: python3 notes_dedupe.py < input.json
       python3 notes_dedupe.py --test
Input: JSON object; notes array of objects with text, optional deadline and source.
Output: JSON on stdout; groups retaining original rows, review pairs indexed from zero, incomplete rows.
Failure: malformed JSON or incompatible field types exit nonzero.
Offline: Python standard library only; no network or file writes.
"""
import argparse
import json
import sys


def run(d):
    if not isinstance(d, dict):
        raise ValueError('expected a JSON object')
    from difflib import SequenceMatcher
    groups = {}
    incomplete = []
    for row in d.get('notes', []):
        text = row.get('text', '')
        if not text.strip():
            incomplete.append(row)
            continue
        groups.setdefault((row.get('deadline'), text), []).append(row)
    keys = list(groups)
    review = [[j,i] for i,(deadline,text) in enumerate(keys) for j,(prior,other) in enumerate(keys[:i]) if deadline == prior and SequenceMatcher(None, text.casefold(), other.casefold(), autojunk=False).ratio() >= .85]
    return dict(groups=list(groups.values()), review=review, incomplete=incomplete)


def selftest():
    r = dict(text='Review the draft',deadline='Monday')
    assert len(run({'notes':[r,r]})['groups'][0]) == 2
    assert run({'notes':[r,dict(r,text='Review the drafts'),dict(r,deadline='Tuesday')]})['review'] == [[0,1]]
    assert run({'notes':[{}]})['incomplete'] == [{}]
    print('PASS (3 cases)')


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--test', action='store_true')
    if parser.parse_args().test:
        selftest()
        return 0
    try:
        print(json.dumps(run(json.load(sys.stdin)), ensure_ascii=True))
    except (ValueError, TypeError, AttributeError, KeyError) as exc:
        print(f'Invalid input: {exc}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
