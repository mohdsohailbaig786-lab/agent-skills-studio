"""Offline Hindi, Urdu and Hinglish text analysis and ranked lexical search.

Examples:
  python3 vazir_language.py analyze "Kal موسم kaisa hai?"
  python3 vazir_language.py search "mausam" "आज का मौसम" "آج کا موسم"
  python3 vazir_language.py romanize "नमस्ते دنیا"
  python3 vazir_language.py --test

Inputs are Unicode strings. Commands emit JSON. Empty/tokenless queries give
no results; invalid CLI usage exits nonzero, and invalid API types raise
TypeError. No dependencies, network, files, or models are required. Script
counts are not language identification. Romanization is lossy, not translation.
"""

import argparse
from collections import Counter
import json
import unicodedata as ud


URDU = dict(zip('اآبپتٹثجچحخدڈذرڑزژسشصضطظعغفقکگلمںنوهہھءیئےۃ',
                'a aa b p t t s j ch h kh d d z r r z zh s sh s z t z a gh f q k g l m n n w h h h a y y e h'.split()))
DEV_CONSONANTS = dict(zip('कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसह',
                           'k kh g gh ng ch chh j jh ny t th d dh n t th d dh n p ph b bh m y r l v sh sh s h'.split()))
DEV_VOWELS = dict(zip('अआइईउऊऋएऐओऔािीुूृेैोौंँः',
                      'a aa i ee u oo ri e ai o au aa i ee u oo ri e ai o au n n h'.split()))
ALIASES = [
    ('mausam', 'mosam', 'موسم', 'मौसम'),
    ('khana', 'khaana', 'کھانا', 'खाना'),
    ('pani', 'paani', 'پانی', 'पानी'),
    ('kitab', 'kitaab', 'کتاب', 'किताब'),
    ('dost', 'دوست', 'दोस्त'), ('duniya', 'دنیا', 'दुनिया'),
    ('aaj', 'aj', 'آج', 'आज'), ('kal', 'کل', 'कल'),
    ('kya', 'kia', 'کیا', 'क्या'), ('kaisa', 'کیسا', 'कैसा'),
    ('shukriya', 'شکریہ', 'शुक्रिया'), ('salam', 'salaam', 'سلام', 'सलाम'),
    ('namaste', 'نمستے', 'नमस्ते'), ('khoj', 'تلاش', 'तलाश', 'talash'),
]
FOLD = str.maketrans({'ي': 'ی', 'ك': 'ک', 'ى': 'ی', 'ـ': '',
                      '\u200c': '', '\u200d': '', '\u200e': '', '\u200f': ''})


def normalize(text):
    """Fold compatibility forms, case, common Urdu variants and vowel marks."""
    if not isinstance(text, str):
        raise TypeError('expected a string')
    text = ud.normalize('NFKC', text).casefold().translate(FOLD)
    return ''.join(c for c in text if not (ud.category(c).startswith('M')
                   and 'ARABIC' in ud.name(c, '')))


def tokens(text):
    out, word = [], ''
    for c in normalize(text):
        kind = ud.category(c)[0]
        if kind in 'LN' or (kind == 'M' and word):
            word += c
        elif word:
            out.append(word)
            word = ''
    return out + ([word] if word else [])


def romanize(text):
    """Approximate script-to-Roman conversion; leave unknown characters intact."""
    text = normalize(text)
    out = []
    i = 0
    while i < len(text):
        c = text[i]
        if c in DEV_CONSONANTS:
            out.append(DEV_CONSONANTS[c])
            following = text[i + 1:i + 2]
            if following == '़':
                i += 1
                following = text[i + 1:i + 2]
            if following == '्':
                i += 1
            elif following and following in 'ािीुूृेैोौ':
                out.append(DEV_VOWELS[following])
                i += 1
            elif following and '\u0900' <= following <= '\u097f':
                out.append('a')
        else:
            out.append(URDU.get(c, DEV_VOWELS.get(c, c)))
        i += 1
    return ''.join(out)


def _key(word):
    for group in ALIASES:
        if word in group:
            return group[0]
    return romanize(word)


def analyze(text):
    """Return script hints, tokens, search keys and approximate Roman text."""
    words = tokens(text)
    counts = Counter()
    for c in normalize(text):
        if ud.category(c).startswith('L'):
            name = ud.name(c, '')
            counts[next((s.lower() for s in ('LATIN', 'DEVANAGARI', 'ARABIC')
                         if name.startswith(s)), 'other')] += 1
    return {'tokens': words, 'keys': [_key(w) for w in words],
            'scripts': dict(counts), 'romanized': romanize(text)}


def search(query, documents):
    """Rank exact, cross-script and prefix token matches, in that order."""
    words = list(dict.fromkeys(tokens(query)))
    if isinstance(documents, (str, bytes)):
        raise TypeError('documents must be an iterable of strings')
    result = []
    for index, text in enumerate(documents):
        doc = tokens(text)
        keys = [_key(w) for w in doc]
        matched, score = [], 0
        for w in words:
            k = _key(w)
            points = (4 if w in doc else 3 if k in keys else
                      1 if len(k) >= 3 and any(x.startswith(k) for x in keys) else 0)
            if points:
                matched.append(w)
                score += points
        if score:
            result.append({'index': index, 'text': text, 'score': score,
                           'matched': matched})
    return sorted(result, key=lambda hit: (-len(hit['matched']), -hit['score'], hit['index']))


def selftest():
    assert tokens('  KYA?! آج، नमस्ते  ') == ['kya', 'آج', 'नमस्ते']
    assert tokens('كِتاب، کـتاب') == ['کتاب', 'کتاب']
    assert analyze('Kal موسم कैसा?')['scripts'] == {'latin': 3, 'arabic': 4, 'devanagari': 2}
    assert romanize('नमस्ते') == 'namaste'
    assert romanize('سلام') == 'slam'
    hits = search('MAUSAM', ['آج کا موسم', 'मौसम', 'mausam', 'kitab'])
    assert [h['index'] for h in hits] == [2, 0, 1]
    assert search('mau', ['موسم'])[0]['score'] == 1
    assert search('m', ['मौसम']) == []
    assert search('paani kitab', ['पानी', 'کتاب اور پانی'])[0]['index'] == 1
    assert search('pani pani', ['पानी'])[0]['score'] == 3
    assert search('???', ['पानी']) == search('dost', []) == []
    for fn, args in ((analyze, (None,)), (search, ('x', 'x')), (search, ('x', [1]))):
        try:
            fn(*args)
        except TypeError:
            continue
        raise AssertionError('invalid input did not fail')
    print('Vazir language selftests PASS')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--test', action='store_true')
    sub = parser.add_subparsers(dest='command')
    for name in ('analyze', 'romanize'):
        sub.add_parser(name).add_argument('text')
    find = sub.add_parser('search')
    find.add_argument('query')
    find.add_argument('documents', nargs='+')
    args = parser.parse_args(argv)
    if args.test:
        selftest()
        return
    if args.command == 'search':
        result = search(args.query, args.documents)
    elif args.command == 'analyze':
        result = analyze(args.text)
    elif args.command == 'romanize':
        result = romanize(args.text)
    else:
        parser.error('specify a command or --test')
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
