"""KAAN companion: auditable word-error alignment for supplied transcripts.
Usage: python3 skills/bijli/kaan_word_error.py input.json
Example: {"reference":"hum ghar gaye", "hypothesis":"hum kal ghar gaye"}
Output: JSON substitutions/deletions/insertions, reference_words, errors, wer
and alignment operations with original zero-based token indices (null if absent).
Whitespace tokenization only: punctuation, case and Unicode spelling preserved;
optional casefold:true folds case, not accents, punctuation or transliteration.
Unit edit costs; ties prefer diagonal, then deletion, then insertion. WER may
exceed 1; empty reference gives null unless both texts empty (then 0).
This scores ASR hypotheses; it does NOT recognize audio, verify meaning, compute
character edit distance, or claim a human transcript is correct.
Inputs: strings <=20000 characters and <=512 tokens each; boolean casefold.
Failure: missing/invalid/oversized JSON or I/O -> stderr, exit 2. --test offline.
Stdlib only; O(N*M) bounded memory/time; no network, keys or output-file writes.
"""
import json
import sys


def tokens(value, fold):
    if not isinstance(value,str) or len(value) > 20000:
        raise ValueError('transcript must be a string <=20000 characters')
    result = (value.casefold() if fold else value).split()
    if len(result) > 512:
        raise ValueError('transcript exceeds 512 words')
    return result


def run(data):
    fold = data.get('casefold', False)
    if type(fold) is not bool:
        raise ValueError('casefold must be boolean')
    ref = tokens(data['reference'], fold)
    hyp = tokens(data['hypothesis'], fold)
    n, m = len(ref), len(hyp)
    costs = [[0]*(m+1) for _ in range(n+1)]
    for i in range(n+1):
        costs[i][0] = i
    for j in range(m+1):
        costs[0][j] = j
    for i in range(1,n+1):
        for j in range(1,m+1):
            costs[i][j] = min(costs[i-1][j-1] + (ref[i-1] != hyp[j-1]),
                              costs[i-1][j]+1, costs[i][j-1]+1)
    counts = {'substitutions':0, 'deletions':0, 'insertions':0}
    alignment = []
    i, j = n, m
    while i or j:
        if i and j and costs[i][j] == costs[i-1][j-1] + (ref[i-1] != hyp[j-1]):
            i, j = i-1, j-1
            op = 'equal' if ref[i] == hyp[j] else 'substitute'
            if op == 'substitute':
                counts['substitutions'] += 1
            alignment.append({'op':op, 'reference_index':i, 'hypothesis_index':j})
        elif i and costs[i][j] == costs[i-1][j]+1:
            i -= 1
            counts['deletions'] += 1
            alignment.append({'op':'delete', 'reference_index':i, 'hypothesis_index':None})
        else:
            j -= 1
            counts['insertions'] += 1
            alignment.append({'op':'insert', 'reference_index':None, 'hypothesis_index':j})
    alignment.reverse()
    errors = sum(counts.values())
    return {**counts, 'reference_words':n, 'errors':errors,
            'wer':errors/n if n else (None if m else 0.0), 'alignment':alignment}


def selftest():
    def normal():
        result = run({'reference':'hum ghar gaye', 'hypothesis':'hum kal ghar gaye'})
        assert result['insertions'] == 1 and result['errors'] == 1
        assert result['wer'] == 1/3
        assert result['alignment'][1] == {'op':'insert','reference_index':None,'hypothesis_index':1}
        result = run({'reference':'a b c', 'hypothesis':'a x'})
        assert (result['substitutions'],result['deletions'],result['insertions']) == (1,1,0)
        assert [x['op'] for x in result['alignment']] == ['equal','delete','substitute']
        for text in ('سلام دنیا', 'नमस्ते दुनिया'):
            assert run({'reference':text,'hypothesis':text})['errors'] == 0
    def messy():
        assert run({'reference':'', 'hypothesis':''})['wer'] == 0
        assert run({'reference':'', 'hypothesis':'a b'})['wer'] is None
        assert run({'reference':'a b', 'hypothesis':''})['deletions'] == 2
        assert run({'reference':'a', 'hypothesis':'b c d'})['wer'] == 3
        assert run({'reference':'  A\tB ', 'hypothesis':'a b', 'casefold':True})['errors'] == 0
        assert run({'reference':'A!', 'hypothesis':'a!'})['substitutions'] == 1
        assert run({'reference':'a a', 'hypothesis':'a'})['alignment'][0]['op'] == 'delete'
    def adhura():
        for data in ({}, {'reference':True,'hypothesis':''},
                     {'reference':'a '*513,'hypothesis':''},
                     {'reference':'x'*20001,'hypothesis':''},
                     {'reference':'','hypothesis':None},
                     {'reference':'','hypothesis':'','casefold':1}):
            try:
                run(data)
            except (KeyError, ValueError, TypeError):
                pass
            else:
                raise AssertionError('invalid input accepted')
    normal()
    messy()
    adhura()

def main():
    if sys.argv[1:] == ['--test']:
        selftest()
        print('PASS: normal, messy, adhura')
        return
    try:
        if len(sys.argv) != 2:
            raise ValueError('use input.json or --test')
        with open(sys.argv[1], encoding='utf-8') as source:
            text = source.read(1000001)
        if len(text) > 1000000:
            raise ValueError('JSON exceeds 1000000 characters')
        data = json.loads(text)
        if not isinstance(data, dict):
            raise ValueError('expected JSON object')
        print(json.dumps(run(data), ensure_ascii=False, allow_nan=False))
    except (OSError, ValueError, KeyError, TypeError, OverflowError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)


if __name__ == '__main__':
    main()
