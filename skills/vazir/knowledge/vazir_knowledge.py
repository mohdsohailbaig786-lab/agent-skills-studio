"""Index and search local UTF-8 text offline, with line-level citations.

Usage:
  python3 vazir_knowledge.py search ./notes "refund policy" --limit 5
  python3 vazir_knowledge.py --test
  API: build_index(path).search("refund policy")
  API: keywords("climate climate and water", limit=5)
  API: keywords(path="notes.md")
  python3 vazir_knowledge.py keywords --text "climate and water"

Keywords accepts text or one UTF-8 document and returns normalized Hindi,
Urdu and English words, ranked by frequency then alphabetical tie-break.
Stopwords, numbers and one-letter fragments are omitted. Invalid keyword
inputs raise ValueError; file errors raise OSError (CLI exits nonzero).

Input is one .txt/.md/.rst file or a directory of such files. Output is
JSON with ranked passages, scores, relative source paths and inclusive
1-based line ranges, plus warnings for unreadable or oversized files.
Each hit includes a display-ready citation (e.g. docs/policy.md:3-4).
A bad root exits nonzero; empty/no-match queries return no hits. Only
regular, non-symlink files are indexed. No network or dependencies.
The index is in-memory, lexical only; lines over 4,000 characters are
truncated for indexing and display, with a warning.
"""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
import json
import math
from pathlib import Path
import sys
import tempfile
import unicodedata


MAX_BYTES = 2_000_000
SUFFIXES = {'.txt', '.md', '.rst'}


def tokens(text):
    word = []
    for char in unicodedata.normalize('NFKC', text).casefold():
        if char.isalnum() or (word and unicodedata.category(char).startswith('M')):
            word.append(char)
        elif word:
            yield ''.join(word)
            word.clear()
    if word:
        yield ''.join(word)


@dataclass(frozen=True)
class Passage:
    source: str
    start_line: int
    end_line: int
    text: str

    def citation(self):
        """Format the source and inclusive line range for display."""
        if self.start_line == self.end_line:
            return f'{self.source}:{self.start_line}'
        return f'{self.source}:{self.start_line}-{self.end_line}'


class KnowledgeIndex:
    def __init__(self, passages, warnings):
        self.passages = tuple(passages)
        self.warnings = tuple(warnings)
        self._postings = defaultdict(list)
        for index, passage in enumerate(self.passages):
            counts = Counter(tokens(passage.text))
            norm = math.sqrt(sum((1 + math.log(n)) ** 2 for n in counts.values()))
            for term, count in counts.items():
                self._postings[term].append((index, (1 + math.log(count)) / norm))

    def search(self, query, limit=5):
        """Rank by normalized log-TF times smoothed IDF; ties use source order."""
        if type(limit) is not int or limit < 1:
            raise ValueError('limit must be a positive integer')
        scores = defaultdict(float)
        for term in sorted(set(tokens(query))):
            postings = self._postings.get(term, ())
            idf = 1 + math.log((1 + len(self.passages)) / (1 + len(postings)))
            for index, tf in postings:
                scores[index] += tf * idf
        ranked = sorted(scores, key=lambda i: (-scores[i], i))[:limit]
        return [{'source': self.passages[i].source,
                 'start_line': self.passages[i].start_line,
                 'end_line': self.passages[i].end_line,
                 'text': self.passages[i].text,
                 'score': round(scores[i], 6),
                 'citation': self.passages[i].citation()} for i in ranked]


def _passages(source, lines):
    start, block = 1, []
    for number, line in enumerate(lines, 1):
        if not line.strip() or len(block) == 8:
            if block:
                yield Passage(source, start, number - 1, '\n'.join(block))
                block = []
        if line.strip():
            if not block:
                start = number
            block.append(line[:4000])
    if block:
        yield Passage(source, start, start + len(block) - 1, '\n'.join(block))


def build_index(path):
    """Build a reusable index; keep per-file failures separate from hits."""
    root = Path(path)
    if root.is_symlink():
        raise ValueError('symlink roots are not supported')
    if root.is_dir():
        base = root
        files = sorted(root.rglob('*'))
    elif root.is_file() and root.suffix.lower() in SUFFIXES:
        base, files = root.parent, [root]
    else:
        raise ValueError('expected an existing directory or .txt/.md/.rst file')
    passages, warnings = [], []
    for file in files:
        if file.suffix.lower() not in SUFFIXES or file.is_symlink() or not file.is_file():
            continue
        source = file.relative_to(base).as_posix()
        try:
            with file.open('rb') as stream:
                data = stream.read(MAX_BYTES + 1)
            if len(data) > MAX_BYTES:
                raise ValueError('file exceeds 2,000,000 bytes')
            lines = data.decode('utf-8-sig').splitlines()
            if any(len(line) > 4000 for line in lines):
                warnings.append({'source': source, 'reason': 'long lines truncated'})
            passages.extend(_passages(source, lines))
        except UnicodeDecodeError:
            warnings.append({'source': source, 'reason': 'not valid UTF-8'})
        except (OSError, ValueError) as error:
            warnings.append({'source': source, 'reason': str(error)})
    return KnowledgeIndex(passages, warnings)


# Deliberately small stopword lists: lexical topics, not translation or stemming.
_STOPWORDS = frozenset('''a an the and or but of to in on for with is are was were
be been being this that these those it its as at by from not you your we our i
है हैं था थी थे और या का की के को में से पर एक यह वह भी तो लिए
ہے ہیں تھا تھی تھے اور یا کا کی کے کو میں سے پر ایک یہ وہ بھی تو لیے'''.split())


def keywords(text=None, limit=10, *, path=None):
    """Return up to limit normalized keywords, frequency first then alphabetic.

    Supply Unicode text OR path= to one UTF-8 .txt/.md/.rst document.
    Empty/stopword-only input returns []; invalid inputs raise ValueError.
    File I/O errors propagate as OSError. No network, stemming or translation.
    """
    if type(limit) is not int or limit < 1:
        raise ValueError('limit must be a positive integer')
    if (text is None) == (path is None):
        raise ValueError('supply exactly one of text or path')
    if path is not None:
        if not isinstance(path, (str, Path)):
            raise ValueError('path must be a string or Path')
        document = Path(path)
        if document.is_symlink() or document.suffix.lower() not in SUFFIXES:
            raise ValueError('expected a regular .txt/.md/.rst document')
        if not document.is_file():
            raise ValueError('document does not exist or is not a regular file')
        with document.open('rb') as stream:
            data = stream.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ValueError('file exceeds 2,000,000 bytes')
        try:
            text = data.decode('utf-8-sig')
        except UnicodeDecodeError as error:
            raise ValueError('document is not valid UTF-8') from error
    if not isinstance(text, str):
        raise ValueError('text must be a string')
    if len(text) > MAX_BYTES or len(text.encode('utf-8', errors='replace')) > MAX_BYTES:
        raise ValueError('text exceeds 2,000,000 bytes')
    counts = Counter(term for term in tokens(text)
                     if term not in _STOPWORDS
                     and sum(unicodedata.category(c).startswith('L') for c in term) >= 2)
    return sorted(counts, key=lambda term: (-counts[term], term))[:limit]


def _keywords_selftest():
    assert keywords('The climate climate and water!') == ['climate', 'water']
    assert keywords('नीति नीति और शिक्षा') == ['नीति', 'शिक्षा']
    assert keywords('موسم موسم اور تعلیم') == ['موسم', 'تعلیم']
    assert keywords('  ＡＩ ai...\nwater 123 _ ! ', 1) == ['ai']
    assert keywords('draft... climate? incomplete cli') == ['cli', 'climate', 'draft', 'incomplete']
    for empty in ('', '  !!! 123 ', 'the और اور'):
        assert keywords(empty) == []
    assert keywords('zebra apple') == keywords('apple zebra') == ['apple', 'zebra']
    for bad in (None, 42, b'water', ['water']):
        try:
            keywords(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid keyword input accepted')
    for limit in (0, -1, True, 1.5, '2'):
        try:
            keywords('water', limit)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid keyword limit accepted')
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        note = root / 'note.md'
        note.write_bytes('\ufeffClimate\r\nclimate और नीति'.encode('utf-8'))
        assert keywords(path=note) == ['climate', 'नीति']
        note.write_text('', encoding='utf-8')
        assert keywords(path=note) == []
        for data in (b'\xff', b'x' * (MAX_BYTES + 1)):
            note.write_bytes(data)
            try:
                keywords(path=note)
            except ValueError:
                pass
            else:
                raise AssertionError('invalid document accepted')
        for path in (root, root / 'missing.txt', root / 'note.csv'):
            try:
                keywords(path=path)
            except ValueError:
                pass
            else:
                raise AssertionError('invalid document path accepted')
        try:
            keywords('text', path=note)
        except ValueError:
            pass
        else:
            raise AssertionError('ambiguous input accepted')


def selftest():
    _keywords_selftest()
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        (root / 'docs').mkdir()
        (root / 'docs' / 'policy.md').write_bytes(
            '\ufeffIntro\r\n\r\nRefund policy: 30 days.\r\nReturn receipt.\r\n\r\nनीति विवरण'.encode('utf-8'))
        (root / 'noise.txt').write_text('policy for unrelated travel and expenses', encoding='utf-8')
        (root / 'broken.txt').write_bytes(b'\xff')
        (root / 'large.txt').write_bytes(b'x' * (MAX_BYTES + 1))
        (root / 'blank.rst').write_text('  \n', encoding='utf-8')
        (root / 'skip.csv').write_text('uniqueignored', encoding='utf-8')
        index = build_index(root)
        hits = index.search('REFUND, policy!', limit=1)
        assert len(hits) == 1
        hit = hits[0]
        assert (hit['source'], hit['start_line'], hit['end_line']) == ('docs/policy.md', 3, 4)
        assert hit['text'] == 'Refund policy: 30 days.\nReturn receipt.'
        assert hit['citation'] == 'docs/policy.md:3-4'
        assert index.search('नीति')[0]['citation'] == 'docs/policy.md:6'
        assert index.search('policy nonexistent')[0]['citation'].startswith(
            index.search('policy nonexistent')[0]['source'] + ':')
        assert index.search('uniqueignored') == []
        assert index.search('policy nonexistent')[0]['source'] in {'docs/policy.md', 'noise.txt'}
        assert not index.search('?!') and not index.search('uniqueignored')
        assert {w['source'] for w in index.warnings} == {'broken.txt', 'large.txt'}
        assert not build_index(root / 'blank.rst').search('anything')
        assert [_p.end_line for _p in _passages('x', ['test'] * 9)] == [8, 9]
        for invalid in (root / 'missing', root / 'skip.csv'):
            try:
                build_index(invalid)
            except ValueError:
                pass
            else:
                raise AssertionError('invalid root accepted')
        try:
            index.search('refund', limit=0)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid limit accepted')
    print('PASS: Vazir knowledge selftests')


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--test', action='store_true')
    commands = parser.add_subparsers(dest='command')
    search = commands.add_parser('search')
    search.add_argument('path')
    search.add_argument('query')
    search.add_argument('--limit', type=int, default=5)
    topics = commands.add_parser('keywords')
    source = topics.add_mutually_exclusive_group(required=True)
    source.add_argument('--text')
    source.add_argument('--path')
    topics.add_argument('--limit', type=int, default=10)
    args = parser.parse_args()
    if args.test:
        selftest()
    elif args.command == 'keywords':
        try:
            result = keywords(args.text, args.limit, path=args.path)
        except (OSError, ValueError) as error:
            parser.error(str(error))
        print(json.dumps({'keywords': result}, ensure_ascii=True))
    elif args.command == 'search':
        try:
            index = build_index(args.path)
            hits = index.search(args.query, args.limit)
        except (OSError, ValueError) as error:
            parser.error(str(error))
        json.dump({'hits': hits, 'warnings': index.warnings}, sys.stdout, ensure_ascii=True)
        print()
    else:
        parser.error('use search or --test')


if __name__ == '__main__':
    main()
