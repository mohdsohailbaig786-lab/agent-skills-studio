"""Index and search local UTF-8 text offline, with line-level citations.

Usage:
v17: entities(text, limit=50, path=None); CLI entities --text "Ada Lovelace in Delhi".
Returns [{text,type,citation}]. Heuristic multilingual candidates; see entities().
Empty => []; invalid => ValueError, I/O => OSError. Offline stdlib; --test.
v16 API: flashcards(text, limit=5) or flashcards(path="notes.md")
python3 vazir_knowledge.py flashcards --text "API: Application interface"
Returns [{term, definition, citation}] (CLI: {"flashcards": rows}). Explicit
glossary-style definitions in source order; no inferred terms. Skips fenced
code and duplicate pairs; retains unfinished definitions. Display definitions
are whitespace-normalized and capped at 160 characters including ellipsis.
Citations use physical source lines. Empty input returns []; invalid inputs
raise ValueError, file I/O raises OSError, CLI errors exit nonzero. UTF-8
.txt/.md/.rst, MAX_BYTES; offline stdlib. --test includes failure paths.

v15 API: quiz(text, limit=5) or quiz(path="notes.md")
python3 vazir_knowledge.py quiz --text "Water supports life." --limit 5
Returns [{question, answer, citation}] (CLI: {"quiz": rows}). Blanks one
whole keyword, keeps the answer separate and cites the physical source line.
Frequency-ranked full sentences in source order; unfinished tails retained.
Fences, duplicates, existing blanks and no-context rows skipped. Deterministic
lexical practice only; punctuation splitting may split abbreviations/decimals.
Empty input returns []; invalid inputs raise ValueError, I/O raises OSError;
CLI errors exit nonzero. UTF-8 .txt/.md/.rst, MAX_BYTES; offline stdlib only.
--test covers normal, messy, incomplete, Unicode, file/CLI and failure paths.

  v14 API: bullets(text, limit=5) or bullets(path="notes.md")
  python3 vazir_knowledge.py bullets --path notes.md --limit 5
  Returns [{text, citation}] in source order: frequency-ranked sentences
  and short heading-like lines. Each point cites its physical source line.
  Display capped at 160 characters with ellipsis; duplicate points and
  fenced code skipped. Unfinished tails retained. Lexical extraction only;
  abbreviations/decimals may split early. Empty input returns []; invalid
  input raises ValueError, file I/O raises OSError, CLI exits nonzero.
  UTF-8 .txt/.md/.rst, MAX_BYTES bound; offline stdlib. --test covers errors.

  v13 API: outline(text) or outline(path="notes.md")
  python3 vazir_knowledge.py outline --path notes.md
  Returns flat heading, level and citation rows (CLI: {"outline": rows}).
  Markdown # headings and short isolated title-like lines; inferred titles
  have level 1. This heuristic can mistake short prose for a heading.
  Fenced code is skipped. Invalid input raises ValueError; file I/O raises
  OSError; CLI errors exit nonzero. Offline stdlib, no network.

  v12 API: stats(text) or stats(path="notes.md")
  python3 vazir_knowledge.py stats --text "Water flows."
  Returns words, sentences, paragraphs, unique_words, reading_time_minutes
  and citation (<text> or basename plus inclusive token-bearing line range;
  None for no words). Includes numbers/stopwords; NFKC/casefold uniqueness.
  Paragraphs are token-bearing blank-line-separated blocks. Sentence rules
  match brief, including unfinished tails. Reading estimate: ceil(words/200).
  Normal, messy, unfinished, empty and failure paths: --test. Offline stdlib.

  v11 API: compare("shared\nleft", "shared\nright")
  compare(path1="old.md", path2="new.md"); mixed text/file inputs supported.
  python3 vazir_knowledge.py compare --text1 "left" --path2 new.md
  Returns {common, only_first, only_second}: rows with text and citations.
  Exact trimmed nonblank lines; all occurrences cited, common cites both sides.
  v10 API: highlights(text, limit=3) or highlights(path="notes.md", limit=3)
  python3 vazir_knowledge.py highlights --path notes.md --limit 3
  Returns ranked [{text, score, citation}]; keyword-frequency sums, stable ties.
  v9 API: timeline("1947 Independence.\n2020-05-01 Launch")
  python3 vazir_knowledge.py timeline --path notes.md --limit 50
  Timeline returns [{date, event}]; yearless dates sort last, no inferred years.
  v8 API: glossary("Term: definition", limit=50) or glossary(path="notes.md")
  python3 vazir_knowledge.py glossary --text "जल: पानी" --limit 50
  Glossary returns [{term, definition}]; line-based, no inferred definitions.
  v7 folder API: index = build_index('./notes')
  index.search('refunds'); index.answer('refunds?'); index.summarize(limit=3)
  python3 vazir_knowledge.py folder ./notes answer --query 'refunds?' --limit 3
  python3 vazir_knowledge.py folder ./notes summarize --limit 3
  python3 vazir_knowledge.py folder ./notes search --query 'refunds'
  Folder answer/summary return text, citations, sentence attribution and warnings.
  A single recursive in-memory index covers .txt/.md/.rst files; relative paths
  disambiguate duplicate basenames. Per-file failures remain warnings. Empty
  folders give empty results; invalid roots/arguments fail nonzero in the CLI.
  Existing text/single-file APIs and CLI commands retain their return shapes.
  Offline stdlib only; lexical extraction, not generated answers. Each file
  has the existing size/line limits below; total folder size is not bounded.
  API: answer(text, question) or answer(question="refunds?", path="notes.md")
  python3 vazir_knowledge.py answer --text "Refunds take 30 days." --question "Refunds?"
  python3 vazir_knowledge.py search ./notes "refund policy" --limit 5
  python3 vazir_knowledge.py --test
  API: brief(text, limit=3, keyword_limit=10) or brief(path="notes.md")
python3 vazir_knowledge.py brief --path notes.md --limit 3
Brief returns {summary, keywords, stats}; stats contains words, sentences,
and reading_time_minutes (whole minutes at 200 words/minute, zero if empty).
API: build_index(path).search("refund policy")
  API: keywords("climate climate and water", limit=5)
  API: keywords(path="notes.md")
  python3 vazir_knowledge.py keywords --text "climate and water"
  API: summarize("Water matters. Water flows.", limit=1)
  API: summarize(path="notes.md", limit=3)
  python3 vazir_knowledge.py summarize --path notes.md --limit 3

Summary returns up to limit frequency-ranked sentences in source order as
one string (CLI: {"summary": "..."}). Hindi/Urdu/English punctuation and
line breaks split sentences; unfinished tails are kept. No translation.
Empty/stopword-only input returns an empty string. Invalid summary inputs
raise ValueError; file I/O raises OSError; CLI errors exit nonzero. Input
size is limited to 2,000,000 UTF-8 bytes. Abbreviations may split early.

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
import re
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


    def answer(self, question, limit=3):
        """Extract up to limit matching sentences across indexed documents.

        Return {answer, citations, sentences, warnings}; each sentence has a
        filename/line citation. No inference; empty/no-match gives no sentences.
        """
        # Reuse the single-document validator and lexical question semantics.
        answer('', question)
        query = ' '.join(keywords(question, limit=MAX_BYTES))
        hits = self.search(query, max(1, len(self.passages)))
        if type(limit) is not int or limit < 1:
            raise ValueError('limit must be a positive integer')
        rows = []
        for hit in hits:
            result = answer(hit['text'], question)
            if result['answer']:
                line = hit['start_line'] + int(result['citation'].rsplit(':', 1)[1]) - 1
                rows.append({'text': result['answer'], 'citation':
                             Passage(hit['source'], line, line, '').citation()})
                if len(rows) == limit:
                    break
        return {'answer': ' '.join(row['text'] for row in rows),
                'citations': [row['citation'] for row in rows],
                'sentences': rows, 'warnings': self.warnings}

    def summarize(self, limit=3):
        """Frequency-ranked sentences across the index, with source/line citations.

        Rank globally, emit in document order; duplicates within one source
        are omitted. Same text in different files retains separate attribution.
        Limits and sentence boundaries follow summarize(); warnings are retained.
        """
        if type(limit) is not int or limit < 1:
            raise ValueError('limit must be a positive integer')
        candidates, seen = [], set()
        for passage in self.passages:
            for offset, line in enumerate(passage.text.splitlines()):
                pending, sentences = [], []
                for char in line:
                    pending.append(char)
                    if char in '.!?।॥۔؟':
                        sentences.append(''.join(pending))
                        pending = []
                if pending:
                    sentences.append(''.join(pending))
                for sentence in sentences:
                    sentence = ' '.join(sentence.lstrip('\ufeff').split())
                    terms = [term for term in tokens(sentence) if term not in _STOPWORDS
                             and sum(unicodedata.category(c).startswith('L') for c in term) >= 2]
                    key = (passage.source, unicodedata.normalize('NFKC', sentence).casefold())
                    if terms and key not in seen:
                        seen.add(key)
                        number = passage.start_line + offset
                        candidates.append((sentence, terms,
                            Passage(passage.source, number, number, '').citation()))
        counts = Counter(term for _, terms, _ in candidates for term in terms)
        ranked = sorted(range(len(candidates)), key=lambda i: (
            -sum(counts[t] for t in candidates[i][1]) / len(candidates[i][1]), i))[:limit]
        rows = [{'text': candidates[i][0], 'citation': candidates[i][2]}
                for i in sorted(ranked)]
        return {'summary': ' '.join(row['text'] for row in rows),
                'citations': [row['citation'] for row in rows],
                'sentences': rows, 'warnings': self.warnings}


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




def summarize(text=None, limit=3, *, path=None):
    """Return up to limit top sentences as one string in document order.

    Supply text OR path= to one UTF-8 .txt/.md/.rst file (at most MAX_BYTES).
    Score sentences by mean non-stopword token frequency across the document;
    ties prefer the earliest sentence. Duplicate sentences are omitted.
    English .!? plus Hindi danda and Urdu full stop/question mark delimit
    sentences, as do line breaks. Trailing unfinished text is retained.
    Empty/punctuation/stopword-only input returns ''. Invalid inputs raise
    ValueError; file I/O errors propagate as OSError. Offline, stdlib only.
    This is lexical extraction, not translation or semantic summarization;
    abbreviations and decimal points may be split as sentence boundaries.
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
    sentences, pending = [], []
    for char in text.lstrip('\ufeff \t\r\n'):
        pending.append(char)
        if char in '.!?।॥۔؟\r\n':
            sentences.append(''.join(pending))
            pending = []
    if pending:
        sentences.append(''.join(pending))
    candidates, seen = [], set()
    for sentence in sentences:
        sentence = ' '.join(sentence.split())
        key = unicodedata.normalize('NFKC', sentence).casefold()
        terms = [term for term in tokens(sentence)
                 if term not in _STOPWORDS
                 and sum(unicodedata.category(c).startswith('L') for c in term) >= 2]
        if terms and key not in seen:
            seen.add(key)
            candidates.append((sentence, terms))
    counts = Counter(term for _, terms in candidates for term in terms)
    ranked = sorted(range(len(candidates)), key=lambda i: (
        -sum(counts[t] for t in candidates[i][1]) / len(candidates[i][1]), i))[:limit]
    return ' '.join(candidates[i][0] for i in sorted(ranked))


def _summarize_selftest():
    assert summarize('Cats nap. Water matters. Water flows.', 1) == 'Water matters.'
    assert summarize('Cats nap. Water matters. Water flows.', 2) == 'Water matters. Water flows.'
    assert summarize('नीति अच्छी है। नीति जरूरी है। खेल अलग है।', 1) == 'नीति अच्छी है।'
    assert summarize('موسم اچھا ہے۔ موسم بدلا ہے؟ کھیل الگ ہے۔', 1) == 'موسم اچھا ہے۔'
    assert summarize('Climate नीति موسم! Climate नीति موسم?', 1) == 'Climate नीति موسم!'
    assert summarize('  \ufeff  Draft...\r\n\twater water!\n unfinished wat', 2) == 'Draft. water water!'
    assert summarize('water flows. water flows. other topic.', 9) == 'water flows. other topic.'
    assert summarize('Alpha. Beta.', 1) == 'Alpha.'
    assert summarize('unfinished draft') == 'unfinished draft'
    for empty in ('', '  ', '!!! 123', 'the और اور'):
        assert summarize(empty) == ''
    for bad in (None, 42, b'water', ['water']):
        try:
            summarize(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid summary input accepted')
    for limit in (0, -1, True, 1.5, '2'):
        try:
            summarize('water', limit)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid summary limit accepted')
    try:
        summarize('नी' * MAX_BYTES)
    except ValueError:
        pass
    else:
        raise AssertionError('oversized text accepted')
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        note = root / 'note.md'
        note.write_bytes('\ufeffWater matters.\r\nWater flows.'.encode('utf-8'))
        assert summarize(path=note, limit=1) == 'Water matters.'
        note.write_text('', encoding='utf-8')
        assert summarize(path=note) == ''
        for data in (b'\xff', b'x' * (MAX_BYTES + 1)):
            note.write_bytes(data)
            try:
                summarize(path=note)
            except ValueError:
                pass
            else:
                raise AssertionError('invalid summary document accepted')
        for path in (root, root / 'missing.txt', root / 'note.csv', 42):
            try:
                summarize(path=path)
            except ValueError:
                pass
            else:
                raise AssertionError('invalid summary path accepted')
        link = root / 'link.md'
        link.symlink_to(note)
        try:
            summarize(path=link)
        except ValueError:
            pass
        else:
            raise AssertionError('symlink summary accepted')
        try:
            summarize('text', path=note)
        except ValueError:
            pass
        else:
            raise AssertionError('ambiguous summary input accepted')
    from unittest.mock import patch
    with patch.object(Path, 'open', side_effect=OSError('unreadable')):
        with patch.object(Path, 'is_file', return_value=True):
            try:
                summarize(path='unreadable.txt')
            except OSError:
                pass
            else:
                raise AssertionError('I/O failure swallowed')


def brief(text=None, limit=3, *, path=None, keyword_limit=10):
    """Return summary, keywords and stats for one document, offline.

    Supply text OR path= to a regular UTF-8 .txt/.md/.rst file, <= MAX_BYTES.
    limit and keyword_limit are positive integers. Existing summarize/keywords
    rules apply unchanged. Stats count all alphanumeric tokens (including
    numbers/stopwords), nonempty token-bearing sentences, and estimated whole
    reading minutes at 200 words/minute (rounded up; empty text is zero).
    Sentence boundaries match summarize, including newlines and unfinished
    tails; repeated sentences count separately. Abbreviations may split early.
    Invalid inputs raise ValueError; file I/O raises OSError. No network.
    """
    for value in (limit, keyword_limit):
        if type(value) is not int or value < 1:
            raise ValueError('limits must be positive integers')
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
    summary = summarize(text, limit)
    topics = keywords(text, keyword_limit)
    words = sum(1 for _ in tokens(text))
    sentences, pending = 0, []
    for char in text.lstrip('\ufeff \t\r\n'):
        pending.append(char)
        if char in '.!?।॥۔؟\r\n':
            sentences += int(any(tokens(''.join(pending))))
            pending = []
    sentences += int(any(tokens(''.join(pending))))
    return {'summary': summary, 'keywords': topics,
            'stats': {'words': words, 'sentences': sentences,
                      'reading_time_minutes': (words + 199) // 200}}


def _brief_selftest():
    text = 'Water matters. Water flows.'
    result = brief(text, 1, keyword_limit=1)
    assert result == {'summary': summarize(text, 1),
                      'keywords': keywords(text, 1),
                      'stats': {'words': 4, 'sentences': 2,
                                'reading_time_minutes': 1}}
    for text in ('', '  \r\n!!! ... ؟ । '):
        assert brief(text) == {'summary': '', 'keywords': [],
                               'stats': {'words': 0, 'sentences': 0,
                                         'reading_time_minutes': 0}}
    messy = '\ufeffWater!!\r\nनीति नीति। موسم؟ unfinished tail'
    assert brief(messy)['stats'] == {'words': 6, 'sentences': 4,
                                      'reading_time_minutes': 1}
    assert brief(messy)['summary'] == summarize(messy)
    assert brief(messy)['keywords'] == keywords(messy)
    assert brief('the and. 123')['stats']['words'] == 3
    assert brief('the and. 123')['stats']['sentences'] == 2
    assert brief('the and. 123')['summary'] == ''
    assert brief('Water. Water.')['stats']['sentences'] == 2
    for count, minutes in ((200, 1), (201, 2)):
        assert brief('word ' * count)['stats']['reading_time_minutes'] == minutes
    def rejected(**kwargs):
        try:
            brief(**kwargs)
        except ValueError:
            return
        raise AssertionError('invalid brief input accepted')
    for text in (None, 42, b'water', [], 'नी' * MAX_BYTES):
        rejected(text=text)
    for value in (0, -1, True, 1.5, '2', None):
        rejected(text='water', limit=value)
        rejected(text='water', keyword_limit=value)
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        note = root / 'note.md'
        note.write_bytes(messy.encode('utf-8'))
        assert brief(path=note) == brief(messy)
        rejected(text='water', path=note)
        for path in (root, root / 'missing.txt', root / 'note.csv', 42):
            rejected(path=path)
        link = root / 'link.md'
        link.symlink_to(note)
        rejected(path=link)
        for data in (b'\xff', b'x' * (MAX_BYTES + 1)):
            note.write_bytes(data)
            rejected(path=note)
        note.write_text('', encoding='utf-8')
        assert brief(path=note) == brief('')
    from unittest.mock import patch
    with patch.object(Path, 'open', side_effect=OSError('unreadable')):
        with patch.object(Path, 'is_file', return_value=True):
            try:
                brief(path='unreadable.txt')
            except OSError:
                pass
            else:
                raise AssertionError('brief swallowed I/O failure')




def answer(text=None, question=None, *, path=None):
    """Extract the sentence with most distinct question-keyword matches.

    Use answer(text, question) or answer(question=..., path='notes.md').
    CLI: answer --text 'Refunds take 30 days.' --question 'Refunds?'
    Returns {answer, citation}; no lexical match returns empty strings.
    Citations use <text> or the document basename and inclusive 1-based lines.
    Punctuation (.!?।॥۔؟) and newlines split sentences; unfinished tails stay.
    Ties prefer greater keyword density, then source order. No inference or
    translation; abbreviations/decimals can split early. Exactly one UTF-8
    .txt/.md/.rst file or text, at most MAX_BYTES. Invalid input: ValueError;
    file I/O: OSError. Offline, stdlib only; imports have no side effects.
    """
    if not isinstance(question, str):
        raise ValueError('question must be a string')
    if len(question) > MAX_BYTES or len(question.encode('utf-8', errors='replace')) > MAX_BYTES:
        raise ValueError('question exceeds 2,000,000 bytes')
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
    query = set(keywords(question, limit=MAX_BYTES))
    empty = {'answer': '', 'citation': ''}
    if not query:
        return empty
    source = Path(path).name if path is not None else '<text>'
    best, best_rank = empty, (0, 0)
    for number, line in enumerate(text.splitlines(), 1):
        pending = []
        sentences = []
        for char in line:
            pending.append(char)
            if char in '.!?।॥۔؟':
                sentences.append(''.join(pending))
                pending = []
        if pending:
            sentences.append(''.join(pending))
        for sentence in sentences:
            sentence = ' '.join(sentence.lstrip('\ufeff').split())
            terms = set(keywords(sentence, limit=MAX_BYTES))
            overlap = len(query & terms)
            rank = (overlap, overlap / len(terms) if terms else 0)
            if overlap and rank > best_rank:
                best_rank = rank
                best = {'answer': sentence,
                        'citation': Passage(source, number, number, sentence).citation()}
    return best


def _answer_selftest():
    assert answer('Cats nap. Refunds take 30 days.', 'Refunds?') == {
        'answer': 'Refunds take 30 days.', 'citation': '<text>:1'}
    assert answer('alpha beta gamma. alpha beta.', 'alpha beta')['answer'] == 'alpha beta.'
    assert answer('Alpha. Alpha!', 'alpha')['answer'] == 'Alpha.'
    assert answer('  \ufeffDraft...\r\n\tRefunds take 30 days! unfinished refund', 'refund')['citation'] == '<text>:2'
    assert answer('नीति अच्छी है। खेल अलग है।', 'नीति?')['answer'] == 'नीति अच्छी है।'
    assert answer('موسم اچھا ہے۔ کھیل الگ ہے۔', 'موسم؟')['answer'] == 'موسم اچھا ہے۔'
    assert answer('draft unfinished', 'unfinished')['answer'] == 'draft unfinished'
    for text, question in [('', 'water'), ('the and', 'the'), ('water', 'missing'), ('water', ''), ('water', '?!')]:
        assert answer(text, question) == {'answer': '', 'citation': ''}
    for kwargs in ({}, {'text': 3}, {'text': 'ok', 'question': None},
                   {'text': 'x' * (MAX_BYTES + 1)}, {'text': 'ok', 'question': 2},
                   {'text': 'ok', 'question': 'x' * (MAX_BYTES + 1)}):
        options = {'question': 'water'}
        options.update(kwargs)
        try:
            answer(**options)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid answer input accepted')
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        note = root / 'note.md'
        note.write_bytes('\ufeffIntro\r\n\r\nRefunds take 30 days. trailing'.encode('utf-8'))
        assert answer(question='refunds', path=note) == {
            'answer': 'Refunds take 30 days.', 'citation': 'note.md:3'}
        for invalid in (root, root / 'missing.txt', root / 'note.csv'):
            try:
                answer(question='refunds', path=invalid)
            except ValueError:
                pass
            else:
                raise AssertionError('invalid path accepted')
        for data in (b'\xff', b'x' * (MAX_BYTES + 1)):
            note.write_bytes(data)
            try:
                answer(question='refunds', path=note)
            except ValueError:
                pass
            else:
                raise AssertionError('invalid file accepted')
        try:
            answer('text', 'question', path=note)
        except ValueError:
            pass
        else:
            raise AssertionError('ambiguous source accepted')
        from unittest.mock import patch
        with patch.object(Path, 'open', side_effect=OSError('denied')):
            try:
                answer(question='question', path=note)
            except OSError:
                pass
            else:
                raise AssertionError('I/O error swallowed')

def _folder_selftest():
    from unittest.mock import patch
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        (root / 'nested').mkdir()
        (root / 'policy.md').write_bytes(b'\xef\xbb\xbfRefunds take 30 days.\r\n\r\nUnfinished refund')
        (root / 'nested' / 'policy.md').write_text('Refunds need receipts.\nनीति अधूरी', encoding='utf-8')
        (root / 'third.RST').write_text('Refunds require approval!', encoding='utf-8')
        (root / 'ignored.csv').write_text('uniqueignored', encoding='utf-8')
        (root / 'bad.txt').write_bytes(b'\xff')
        (root / 'empty.txt').write_text('', encoding='utf-8')
        index = build_index(root)
        result = index.answer('refunds', limit=10)
        assert {row['citation'].rsplit(':', 1)[0] for row in result['sentences']} == {
            'policy.md', 'nested/policy.md', 'third.RST'}
        assert 'policy.md:1' in result['citations']
        assert 'nested/policy.md:1' in result['citations']
        summary = index.summarize(20)
        assert 'Unfinished refund' in summary['summary']
        assert 'policy.md:3' in summary['citations']
        assert 'nested/policy.md:2' in summary['citations']
        assert summary['warnings'] == index.warnings
        assert result['warnings'] == index.warnings
        assert index.warnings[0]['source'] == 'bad.txt'
        assert not index.answer('uniqueignored')['sentences']
        assert not index.answer('?!')['citations']
        assert len(index.summarize(1)['sentences']) == 1
        assert index.summarize(20) == summary
        for method in (index.summarize, lambda n: index.answer('refunds', n)):
            for bad in (0, -1, True, 1.5, '2', None):
                try:
                    method(bad)
                except ValueError:
                    pass
                else:
                    raise AssertionError('invalid folder limit accepted')
        for bad in (None, 42, b'refunds', 'x' * (MAX_BYTES + 1)):
            try:
                index.answer(bad)
            except ValueError:
                pass
            else:
                raise AssertionError('invalid folder question accepted')
        empty = build_index(root / 'empty.txt')
        assert not empty.answer('refunds')['answer']
        assert not empty.summarize()['summary']
        # Reusing the index never reopens the files.
        with patch.object(Path, 'open', side_effect=OSError('denied')):
            assert index.summarize(20) == summary
            assert index.answer('refunds', 10) == result
            broken = build_index(root / 'policy.md')
            assert broken.warnings and not broken.summarize()['sentences']



def glossary(text=None, limit=50, *, path=None):
    """Extract explicit Term: definition lines in Hindi, Urdu or English.

    Supply text OR path= to one UTF-8 .txt/.md/.rst document, MAX_BYTES max.
    Return a source-ordered list of {term, definition} dictionaries (up to
    limit). ASCII/fullwidth colons are accepted; optional Markdown bullets
    and emphasis around terms are removed. Exact duplicate pairs are omitted.
    Blank/incomplete/non-definition lines are skipped; unfinished definitions
    are retained, without inference, translation or multiline continuation.
    Invalid arguments/documents raise ValueError; I/O errors remain OSError.
    Offline, stdlib only. This is a line-pattern heuristic, not semantic NLP:
    ordinary label/value lines may also be extracted. No folder expansion.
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
    result, seen = [], set()
    for line in text.lstrip('\ufeff').splitlines():
        line = line.strip()
        if line.startswith(('- ', '* ', '+ ', '• ')):
            line = line[2:].strip()
        positions = [pos for sep in (':', '：')
                     if (pos := line.find(sep)) >= 0]
        if not positions:
            continue
        pos = min(positions)
        term = line[:pos].strip().strip('*_').strip()
        definition = line[pos + 1:].strip()
        pair = (term, definition)
        if (not term or not definition or len(term) > 120
                or not any(char.isalpha() for char in term)
                or term.casefold() in {'http', 'https', 'ftp'}
                or definition.startswith('//') or pair in seen):
            continue
        seen.add(pair)
        result.append({'term': term, 'definition': definition})
        if len(result) == limit:
            break
    return result


def _glossary_selftest():
    from unittest.mock import patch
    assert glossary('API: Application programming interface') == [
        {'term': 'API', 'definition': 'Application programming interface'}]
    messy = ('\ufeff  - **जल** ： पानी।\r\n'
             '* علم: جاننا\nAPI: first: second\nAPI: first: second\n'
             'missing colon\nEmpty:   \n: missing term\n12:30\n'
             'https://example.invalid\nTail: unfinished')
    expected = [{'term': 'जल', 'definition': 'पानी।'},
                {'term': 'علم', 'definition': 'جاننا'},
                {'term': 'API', 'definition': 'first: second'},
                {'term': 'Tail', 'definition': 'unfinished'}]
    assert glossary(messy) == expected
    assert glossary(messy, 2) == expected[:2]
    assert glossary('Same: one\nSame: two') == [
        {'term': 'Same', 'definition': 'one'},
        {'term': 'Same', 'definition': 'two'}]
    for empty in ('', '   ', 'Term:', ': definition', 'अधूरा', 'نامکمل'):
        assert glossary(empty) == []
    for bad in (0, -1, True, 1.5, '2', None):
        try:
            glossary('Term: definition', bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid glossary limit accepted')
    for bad in (None, 42, b'text', [], 'x' * (MAX_BYTES + 1),
                '水' * (MAX_BYTES // 3 + 1)):
        try:
            glossary(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid glossary text accepted')
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        note = root / 'note.MD'
        note.write_bytes(messy.encode('utf-8'))
        assert glossary(path=note) == expected
        for kwargs in ({}, {'path': 42}, {'text': 'x', 'path': note},
                       {'path': root}, {'path': root / 'missing.txt'},
                       {'path': root / 'note.csv'}):
            try:
                glossary(**kwargs)
            except ValueError:
                pass
            else:
                raise AssertionError('invalid glossary source accepted')
        with patch.object(Path, 'open', side_effect=OSError('denied')):
            try:
                glossary(path=note)
            except OSError:
                pass
            else:
                raise AssertionError('glossary swallowed I/O error')
        with patch.object(Path, 'is_symlink', return_value=True):
            try:
                glossary(path=note)
            except ValueError:
                pass
            else:
                raise AssertionError('glossary accepted symlink')
        for data in (b'\xff', b'x' * (MAX_BYTES + 1)):
            note.write_bytes(data)
            try:
                glossary(path=note)
            except ValueError:
                pass
            else:
                raise AssertionError('invalid glossary document accepted')


def timeline(text=None, limit=50, *, path=None):
    """Extract dated events from text OR one UTF-8 .txt/.md/.rst document.

    Return [{date, event}] chronologically (year-only before full dates in
    that year); yearless DD Month dates follow all dated years in month/day
    order. Never infer a missing year. Ties preserve source order. Dates are
    normalized as YYYY, YYYY-MM-DD or --MM-DD. English month names and
    abbreviations, ISO dates and standalone four-digit years are supported.
    Event text runs from the date to the next date on the same line (or line
    end), stripped of separators. Dateless and date-only fragments are skipped;
    unfinished event text is retained. Invalid dates are skipped as a whole.
    Pattern-based, not semantic NLP: numeric labels may look like years.
    limit applies after sorting. Same source/size/errors as glossary; offline.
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
    import re
    from datetime import date as calendar_date

    months = ('January February March April May June July August September '
              'October November December').split()
    month_numbers = {name.casefold(): number for number, name in enumerate(months, 1)}
    month_numbers.update({name[:3].casefold(): number
                          for number, name in enumerate(months, 1)})
    month_names = '|'.join(sorted(month_numbers, key=len, reverse=True))
    pattern = re.compile(
        r'(?<![\w./-])(?:'
        r'(?P<iso>[0-9]{4}-[0-9]{2}-[0-9]{2})'
        r'|(?P<day>[0-9]{1,2})\s+(?P<month>' + month_names + r')\b'
        r'(?:[ \t]+(?P<full_year>[0-9]{4})(?![\w./-]))?'
        r'|(?P<year>[0-9]{4}))'
        r'(?![\w./-])', re.IGNORECASE)
    rows = []
    for line in text.lstrip('﻿').splitlines():
        matches = list(pattern.finditer(line))
        for index, found in enumerate(matches):
            try:
                if found['iso']:
                    value = calendar_date.fromisoformat(found['iso'])
                    normalized = value.isoformat()
                    key = (value.year, value.month, value.day)
                elif found['day']:
                    month = month_numbers[found['month'].casefold()]
                    day = int(found['day'])
                    year = int(found['full_year']) if found['full_year'] else 2000
                    value = calendar_date(year, month, day)
                    normalized = (value.isoformat() if found['full_year']
                                  else '--%02d-%02d' % (month, day))
                    key = (year if found['full_year'] else 10000, month, day)
                else:
                    year = int(found['year'])
                    if not 1 <= year <= 9999:
                        continue
                    normalized = '%04d' % year
                    key = (year, 0, 0)
            except ValueError:
                continue
            end = matches[index + 1].start() if index + 1 < len(matches) else len(line)
            event = line[found.end():end].strip(' 	:;,.-–—•')
            if not event or not any(char.isalpha() for char in event):
                continue
            rows.append((key, {'date': normalized, 'event': event}))
    rows.sort(key=lambda row: row[0])
    return [row for _, row in rows[:limit]]


def _timeline_selftest():
    assert timeline('2020-05-01 Launch.\n1947 Independence.\n15 August Holiday') == [
        {'date': '1947', 'event': 'Independence'},
        {'date': '2020-05-01', 'event': 'Launch'},
        {'date': '--08-15', 'event': 'Holiday'}]
    assert timeline('2020 year\n2020-01-01 day', limit=1) == [
        {'date': '2020', 'event': 'year'}]
    assert timeline('15 August 1947 Independence') == [
        {'date': '1947-08-15', 'event': 'Independence'}]
    assert timeline('\ufeff- 2020-05-01: शुरू\r\n1947 — ادھورا\n1947: second') == [
        {'date': '1947', 'event': 'ادھورا'},
        {'date': '1947', 'event': 'second'},
        {'date': '2020-05-01', 'event': 'शुरू'}]
    assert timeline('2021 Later; 1947 Earlier') == [
        {'date': '1947', 'event': 'Earlier'}, {'date': '2021', 'event': 'Later'}]
    assert timeline('29 Feb leap\n1 JAN first') == [
        {'date': '--01-01', 'event': 'first'}, {'date': '--02-29', 'event': 'leap'}]
    assert timeline('2024-02-29 leap\n29 Feb 2023 invalid\n31 April impossible') == [
        {'date': '2024-02-29', 'event': 'leap'}]
    for text in ('', 'no dates here', '1947', '15 August :', '2020-05-',
                 '2020-02-30 invalid', '0000 invalid', 'abc1947 label',
                 '12020 count', '2020/05/01 unsupported'):
        assert timeline(text) == [], text
    for kwargs in ({}, {'text': 42}, {'text': 'x', 'limit': 0},
                   {'text': 'x', 'limit': True}, {'text': 'x', 'limit': 1.5},
                   {'text': 'x' * (MAX_BYTES + 1)},
                   {'text': 'जल' * MAX_BYTES}):
        try:
            timeline(**kwargs)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid timeline argument accepted')
    from unittest.mock import patch
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        note = root / 'events.MD'
        note.write_bytes(b'\xef\xbb\xbf1947: Independence\r\n2020-05-01 unfinished')
        assert timeline(path=note) == timeline('1947: Independence\n2020-05-01 unfinished')
        for kwargs in ({'path': 42}, {'text': 'x', 'path': note},
                       {'path': root}, {'path': root / 'missing.txt'},
                       {'path': root / 'events.csv'}):
            try:
                timeline(**kwargs)
            except ValueError:
                pass
            else:
                raise AssertionError('invalid timeline source accepted')
        with patch.object(Path, 'open', side_effect=OSError('denied')):
            try:
                timeline(path=note)
            except OSError:
                pass
            else:
                raise AssertionError('timeline swallowed I/O error')
        with patch.object(Path, 'is_symlink', return_value=True):
            try:
                timeline(path=note)
            except ValueError:
                pass
            else:
                raise AssertionError('timeline accepted symlink')
        for data in (b'\xff', b'x' * (MAX_BYTES + 1)):
            note.write_bytes(data)
            try:
                timeline(path=note)
            except ValueError:
                pass
            else:
                raise AssertionError('invalid timeline document accepted')


def highlights(text=None, limit=3, *, path=None):
    """Return keyword-frequency-ranked lines with text, score and citation.

    Supply text OR path= to one UTF-8 .txt/.md/.rst document. Scores sum
    document keyword frequencies for every keyword occurrence on the line.
    Ties keep source order; output is ranked, not reordered into source order.
    Blank/stopword-only lines are omitted; unfinished lines remain intact.
    Empty input returns []; invalid inputs raise ValueError and I/O errors
    propagate as OSError. Input is bounded to MAX_BYTES; offline stdlib only.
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
    source = Path(path).name if path is not None else '<text>'
    ranked = []
    for number, line in enumerate(text.splitlines(), 1):
        line = line.strip().lstrip('\ufeff').strip()
        score = sum(counts[term] for term in tokens(line))
        if score:
            ranked.append({'text': line, 'score': score,
                           'citation': Passage(source, number, number, line).citation()})
    return sorted(ranked, key=lambda row: -row['score'])[:limit]


def _highlights_selftest():
    assert highlights('water water\nsoil\nwater', 2) == [
        {'text': 'water water', 'score': 6, 'citation': '<text>:1'},
        {'text': 'water', 'score': 3, 'citation': '<text>:3'}]
    assert [row['text'] for row in highlights('zebra\napple')] == ['zebra', 'apple']
    messy = ' \ufeffＤＲＡＦＴ draft...\r\n\r\n\tunfinished draft'
    assert highlights(messy, 1) == [
        {'text': 'ＤＲＡＦＴ draft...', 'score': 6, 'citation': '<text>:1'}]
    assert highlights('नीति नीति\nموسم موسم', 2)[1]['citation'] == '<text>:2'
    assert highlights('unfinished tail')[0]['text'] == 'unfinished tail'
    for empty in ('', ' \r\n\t', 'the और اور\n123 !!!'):
        assert highlights(empty) == []
    assert len(highlights('alpha\nbeta', 10)) == 2
    for kwargs in ({}, {'text': 42}, {'text': b'water'}, {'text': []},
                   {'text': 'water', 'path': 'note.md'}, {'path': 42},
                   {'text': 'x' * (MAX_BYTES + 1)},
                   {'text': 'जल' * (MAX_BYTES // 3)}):
        try:
            highlights(**kwargs)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid highlights input accepted')
    for limit in (0, -1, True, 1.5, '2', None):
        try:
            highlights('water', limit)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid highlights limit accepted')
    from unittest.mock import patch
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        note = root / 'note.MD'
        note.write_bytes(b'\xef\xbb\xbfwater\r\n\r\nwater water')
        assert highlights(path=note, limit=1) == [
            {'text': 'water water', 'score': 6, 'citation': 'note.MD:3'}]
        for kwargs in ({'path': root}, {'path': root / 'missing.txt'},
                       {'path': root / 'bad.csv'}):
            try:
                highlights(**kwargs)
            except ValueError:
                pass
            else:
                raise AssertionError('invalid highlights path accepted')
        with patch.object(Path, 'is_symlink', return_value=True):
            try:
                highlights(path=note)
            except ValueError:
                pass
            else:
                raise AssertionError('highlights accepted symlink')
        with patch.object(Path, 'open', side_effect=OSError('denied')):
            try:
                highlights(path=note)
            except OSError:
                pass
            else:
                raise AssertionError('highlights swallowed I/O error')
        note.write_text('', encoding='utf-8')
        assert highlights(path=note) == []
        for data in (b'\xff', b'x' * (MAX_BYTES + 1)):
            note.write_bytes(data)
            try:
                highlights(path=note)
            except ValueError:
                pass
            else:
                raise AssertionError('invalid highlights document accepted')


def _compare_source(text, path, label):
    """Load one bounded comparison source and retain physical line numbers."""
    if (text is None) == (path is None):
        raise ValueError('supply exactly one of text or path for each side')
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
        # Keep the supplied path (not just basename) to distinguish documents.
        label = f'{label}({document.as_posix()})'
    if not isinstance(text, str):
        raise ValueError('text must be a string')
    if len(text) > MAX_BYTES or len(text.encode('utf-8', errors='replace')) > MAX_BYTES:
        raise ValueError('text exceeds 2,000,000 bytes')
    lines = {}
    for number, line in enumerate(text.lstrip('\ufeff').splitlines(), 1):
        line = line.strip()
        if line:
            lines.setdefault(line, []).append(
                Passage(label, number, number, line).citation())
    return lines


def compare(text1=None, text2=None, *, path1=None, path2=None):
    """Compare two texts/documents offline, returning common/only_first/only_second.

    Each side requires exactly one text or UTF-8 .txt/.md/.rst path; mixed
    text/file input is supported. Each output row is {text, citations}, with
    every occurrence cited. Common rows cite BOTH sides. Sources are labelled
    first/second (plus supplied paths for files), so identical filenames and
    repeated lines remain unambiguous. Rows retain first-occurrence order;
    duplicates collapse, not a sequence diff. Leading/trailing whitespace,
    an initial BOM and newline style are ignored; case and internal spaces
    are significant. Blank lines are omitted, unfinished lines kept verbatim
    after trimming. Empty inputs yield empty lists. No semantic inference.
    Each input is bounded to MAX_BYTES; invalid arguments/documents raise
    ValueError, file I/O propagates OSError. No network or third-party imports.
    """
    first = _compare_source(text1, path1, 'first')
    second = _compare_source(text2, path2, 'second')
    return {
        'common': [{'text': line, 'citations': refs + second[line]}
                   for line, refs in first.items() if line in second],
        'only_first': [{'text': line, 'citations': refs}
                       for line, refs in first.items() if line not in second],
        'only_second': [{'text': line, 'citations': refs}
                        for line, refs in second.items() if line not in first],
    }


def _compare_selftest():
    empty = {'common': [], 'only_first': [], 'only_second': []}
    assert compare('', '') == empty
    assert compare(' \n\t', '\r\n') == empty
    result = compare('\ufeff  same\r\n\r\nfirst unfinished\r\nsame',
                     'same\nsecond अधूरा\nsame')
    assert result == {
        'common': [{'text': 'same', 'citations':
                    ['first:1', 'first:4', 'second:1', 'second:3']}],
        'only_first': [{'text': 'first unfinished', 'citations': ['first:3']}],
        'only_second': [{'text': 'second अधूरा', 'citations': ['second:2']}],
    }
    assert compare('हवा\nہوا\n!', 'ہوا\nहवा\n!')['only_first'] == []
    assert [r['text'] for r in compare('z\na', 'a\nz')['common']] == ['z', 'a']
    assert compare('Case\na  b', 'case\na b')['common'] == []
    assert compare('', 'tail')['only_second'][0]['citations'] == ['second:1']
    for kwargs in ({}, {'text1': 'x'}, {'text2': 'x'},
                   {'text1': 42, 'text2': ''}, {'text1': '', 'text2': b'x'},
                   {'text1': [], 'text2': ''}, {'text1': '', 'text2': False},
                   {'text1': 'x' * (MAX_BYTES + 1), 'text2': ''},
                   {'text1': '', 'text2': 'नी' * MAX_BYTES}):
        try:
            compare(**kwargs)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid comparison input accepted')
    from unittest.mock import patch
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        first = root / 'one' / 'note.MD'
        second = root / 'two' / 'note.MD'
        first.parent.mkdir()
        second.parent.mkdir()
        first.write_bytes(b'\xef\xbb\xbfsame\r\n\r\nleft')
        second.write_text('same\nright', encoding='utf-8')
        result = compare(path1=first, path2=second)
        assert result['common'] == [{'text': 'same', 'citations':
            [f'first({first.as_posix()}):1', f'second({second.as_posix()}):1']}]
        assert result['only_first'][0]['citations'] == [f'first({first.as_posix()}):3']
        assert compare('same', path2=second)['common'][0]['citations'][0] == 'first:1'
        assert compare(path1=first, text2='same')['common'][0]['citations'][-1] == 'second:1'
        for side in (1, 2):
            other = {'text2': ''} if side == 1 else {'text1': ''}
            for bad in (42, root, root / 'missing.txt', root / 'bad.csv'):
                try:
                    compare(**other, **{f'path{side}': bad})
                except ValueError:
                    pass
                else:
                    raise AssertionError('invalid comparison path accepted')
            try:
                compare(**other, **{f'text{side}': 'x', f'path{side}': first})
            except ValueError:
                pass
            else:
                raise AssertionError('ambiguous comparison source accepted')
            for data in (b'\xff', b'x' * (MAX_BYTES + 1)):
                first.write_bytes(data)
                try:
                    compare(**other, **{f'path{side}': first})
                except ValueError:
                    pass
                else:
                    raise AssertionError('invalid comparison document accepted')
            first.write_text('', encoding='utf-8')
            assert compare(**other, **{f'path{side}': first}) == empty
            with patch.object(Path, 'is_symlink', return_value=True):
                try:
                    compare(**other, **{f'path{side}': first})
                except ValueError:
                    pass
                else:
                    raise AssertionError('comparison accepted symlink')
            with patch.object(Path, 'open', side_effect=OSError('denied')):
                try:
                    compare(**other, **{f'path{side}': first})
                except OSError:
                    pass
                else:
                    raise AssertionError('comparison swallowed I/O failure')



def stats(text=None, *, path=None):
    """Count a text/document and cite its inclusive token-bearing line span.

    Supply text OR path= to a regular UTF-8 .txt/.md/.rst file <= MAX_BYTES.
    Return {words, sentences, paragraphs, unique_words, reading_time_minutes,
    citation}. Words include numbers/stopwords; uniqueness uses tokens()'s
    Unicode NFKC/casefold normalization. Sentence rules match brief():
    .!?।॥۔؟ and CR/LF delimit token-bearing sentences; unfinished tails count.
    Paragraphs are blank-line-separated blocks containing at least one token;
    wrapped nonblank lines stay in one paragraph. Reading time is an estimate
    at 200 words/minute, rounded up (zero for no words), not measured speed.
    Citation is <text>:start-end or basename:start-end, using existing Passage
    formatting; it is None when there are no words (no invented line 1).
    Invalid/ambiguous inputs raise ValueError; file I/O raises OSError.
    Offline stdlib only, no indexing or writes. Abbreviations may split early.
    """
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
    counts = Counter(tokens(text))
    words = sum(counts.values())
    sentences, pending = 0, []
    for char in text.lstrip('\ufeff \t\r\n'):
        pending.append(char)
        if char in '.!?।॥۔؟\r\n':
            sentences += int(any(tokens(''.join(pending))))
            pending = []
    sentences += int(any(tokens(''.join(pending))))
    paragraphs, in_paragraph = 0, False
    start_line = end_line = None
    for number, line in enumerate(text.splitlines(), 1):
        if not line.strip().lstrip('\ufeff').strip():
            in_paragraph = False
        elif any(tokens(line)):
            if not in_paragraph:
                paragraphs += 1
                in_paragraph = True
            if start_line is None:
                start_line = number
            end_line = number
    source = Path(path).name if path is not None else '<text>'
    citation = (Passage(source, start_line, end_line, '').citation()
                if start_line is not None else None)
    return {'words': words, 'sentences': sentences, 'paragraphs': paragraphs,
            'unique_words': len(counts), 'reading_time_minutes': (words + 199) // 200,
            'citation': citation}


def _stats_selftest():
    empty = dict(words=0, sentences=0, paragraphs=0, unique_words=0,
                 reading_time_minutes=0, citation=None)
    assert stats('') == empty
    for text in (' \ufeff\t\r\n', '!!! ...\n\n؟ ।'):
        assert stats(text) == empty
    assert stats('Water flows. Water matters!') == dict(
        words=4, sentences=2, paragraphs=1, unique_words=3,
        reading_time_minutes=1, citation='<text>:1')
    messy = '\ufeff\r\n  ＷＡＴＥＲ water!!\r\nनीति नीति।\r\n \t\r\nموسم؟ unfinished tail\r\n'
    result = stats(messy)
    assert result == dict(words=7, sentences=4, paragraphs=2, unique_words=5,
                          reading_time_minutes=1, citation='<text>:2-5')
    assert stats('one\nwrapped\n!!!\nline')['paragraphs'] == 1
    assert stats('one\n\n!!!\n\ntwo')['paragraphs'] == 2
    assert stats('unfinished tail')['sentences'] == 1
    assert stats('the and. 123')['words'] == 3
    assert stats('Ａ a A １２ 12')['unique_words'] == 2
    for count, minutes in ((1, 1), (200, 1), (201, 2), (400, 2)):
        assert stats('word ' * count)['reading_time_minutes'] == minutes
    # The older brief schema and counting semantics remain unchanged.
    for text in ('', messy, 'Water. Water.', 'unfinished', 'the and. 123'):
        old = brief(text)['stats']
        assert set(old) == {'words', 'sentences', 'reading_time_minutes'}
        assert old == {key: stats(text)[key] for key in old}
    def rejected(**kwargs):
        try:
            stats(**kwargs)
        except ValueError:
            return
        raise AssertionError('invalid stats input accepted')
    for bad in (None, 42, True, b'water', [], {}, 'x' * (MAX_BYTES + 1),
                'नी' * (MAX_BYTES // 3)):
        rejected(text=bad)
    from unittest.mock import patch
    import subprocess
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        note = root / 'note.MD'
        note.write_bytes(messy.encode('utf-8'))
        assert stats(path=note) == dict(result, citation='note.MD:2-5')
        assert stats(path=str(note)) == stats(path=note)
        rejected(text='water', path=note)
        for bad in (root, root / 'missing.txt', root / 'bad.csv', 42, False):
            rejected(path=bad)
        link = root / 'link.md'
        link.symlink_to(note)
        rejected(path=link)
        for data in (b'\xff', b'x' * (MAX_BYTES + 1)):
            note.write_bytes(data)
            rejected(path=note)
        note.write_text('', encoding='utf-8')
        assert stats(path=note) == empty
        with patch.object(Path, 'open', side_effect=OSError('denied')):
            try:
                stats(path=note)
            except OSError:
                pass
            else:
                raise AssertionError('stats swallowed I/O failure')
        # Exercise the actual CLI JSON shape and nonzero failure behavior.
        command = [sys.executable, str(Path(__file__).resolve()), 'stats']
        for args, expected in ((['--text', messy], result),
                               (['--path', str(note)], empty)):
            run = subprocess.run(command + args, capture_output=True, text=True,
                                 check=False, timeout=10)
            assert run.returncode == 0, run.stderr
            assert json.loads(run.stdout) == expected
        for args in ([], ['--text', 'x', '--path', str(note)],
                     ['--path', str(root / 'missing.txt')]):
            run = subprocess.run(command + args, capture_output=True, text=True,
                                 check=False, timeout=10)
            assert run.returncode != 0


def outline(text=None, *, path=None):
    """Return a flat, source-ordered list of heading, level and citation rows."""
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
    source = Path(path).name if path is not None else '<text>'
    lines = text.removeprefix('\ufeff').splitlines()
    rows, fence = [], None
    for i, line in enumerate(lines):
        stripped = line.lstrip(' ')
        indent = len(line) - len(stripped)
        marker = re.match(r'^(\x60{3,}|~{3,})(.*)$', stripped) if indent <= 3 else None
        if fence:
            if marker and marker[1][0] == fence[0][0] and len(marker[1]) >= len(fence[0]) and not marker[2].strip():
                fence = None
            continue
        if marker:
            fence = marker
            continue
        if indent > 3 or stripped.startswith('\t'):
            continue
        explicit = re.fullmatch(r'(#{1,6})[ \t]+(.+)', stripped)
        if explicit:
            heading = re.sub(r'(?:^|[ \t]+)#+[ \t]*$', '', explicit[2]).strip()
            level = len(explicit[1])
        else:
            heading = stripped.strip()
            level = 1
            # A conservative heuristic: short standalone labels, not prose wraps.
            if ((i and lines[i - 1].strip()) or
                    (i + 1 < len(lines) and lines[i + 1].strip()) or
                    not heading or not heading[0].isalnum() or
                    not any(c.isalpha() for c in heading) or len(heading) > 80 or
                    len(heading.split()) > 8 or heading.endswith(tuple('.!?।॥۔؟')) or
                    re.match(r'^\d+[.)]\s', heading)):
                continue
        if heading:
            rows.append({'heading': heading, 'level': level,
                         'citation': Passage(source, i + 1, i + 1, heading).citation()})
    return rows


def _outline_selftest():
    import subprocess

    def row(heading, level, line, source='<text>'):
        return dict(heading=heading, level=level, citation=f'{source}:{line}')

    assert outline('# Intro\nDetails here.\n## Methods ##') == [
        row('Intro', 1, 1), row('Methods', 2, 3)]
    messy = '\ufeff  ### اردو ###\r\n\r\nProject Scope\r\n\r\n~~~py\r\n# Hidden\r\n~~~\r\n    # Indented\r\nWrapped text\r\ncontinues here.'
    assert outline(messy) == [row('اردو', 3, 1), row('Project Scope', 1, 3)]
    assert outline('# Top\n~~~\n## Unclosed') == [row('Top', 1, 1)]
    assert outline('##\n####### invalid\n# ###') == []
    assert outline(' \n\t') == []
    with tempfile.TemporaryDirectory() as root:
        note = Path(root) / 'note.md'
        note.write_text('\ufeff# First\n\nNext Section', encoding='utf-8')
        assert outline(path=note) == [row('First', 1, 1, 'note.md'),
                                      row('Next Section', 1, 3, 'note.md')]
        bad = Path(root) / 'bad.md'
        bad.write_bytes(b'\xff')
        for kwargs in ({}, {'text': 4}, {'text': '', 'path': note},
                       {'path': bad}, {'path': note.with_name('missing.md')},
                       {'text': 'a' * (MAX_BYTES + 1)}):
            try:
                outline(**kwargs)
            except ValueError:
                continue
            raise AssertionError('invalid outline input accepted')
        cmd = [sys.executable, str(Path(__file__).resolve()), 'outline']
        ok = subprocess.run(cmd + ['--path', str(note)], capture_output=True, check=True)
        assert json.loads(ok.stdout) == {'outline': outline(path=note)}
        assert subprocess.run(cmd + ['--path', str(bad)], capture_output=True).returncode != 0



def _document(text=None, *, path=None):
    """Validated Unicode input; shared limits match keywords()."""
    keywords(text, path=path)
    if path is not None:
        with Path(path).open('rb') as stream:
            data = stream.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ValueError('document exceeds MAX_BYTES')
        text = data.decode('utf-8-sig')
    return text.removeprefix('\ufeff'), Path(path).name if path is not None else '<text>'


def entities(text=None, limit=50, *, path=None):
    """v17: cited lexical name/place/date candidates, not statistical NER.

    English capitalized multiword names or honorific names in English/Hindi/
    Urdu; a small multilingual place gazetteer; numeric and month dates.
    Unknown unmarked Hindi/Urdu names may be missed. No inferred identity.
    """
    if type(limit) is not int or limit < 1:
        raise ValueError('limit must be a positive integer')
    text, source = _document(text, path=path)
    places = ('New Delhi', 'Delhi', 'Mumbai', 'London', 'Paris', 'Hyderabad',
              'दिल्ली', 'नई दिल्ली', 'मुंबई', 'हैदराबाद', 'लंदन',
              'دہلی', 'نئی دہلی', 'ممبئی', 'حیدرآباد', 'لندن')
    months = ('January|February|March|April|May|June|July|August|September|October|November|December|'
              'जनवरी|फरवरी|मार्च|अप्रैल|मई|जून|जुलाई|अगस्त|सितंबर|अक्टूबर|नवंबर|दिसंबर|'
              'جنوری|فروری|مارچ|اپریل|مئی|جون|جولائی|اگست|ستمبر|اکتوبر|نومبر|دسمبر')
    patterns = [('date', r'(?<!\w)\d{4}[-/]\d{1,2}[-/]\d{1,2}(?!\w)|(?<!\w)\d{1,2}\s+(?:' + months + r')\s+\d{4}(?!\w)'),
                ('place', r'(?<!\w)(?:' + '|'.join(map(re.escape, sorted(places, key=len, reverse=True))) + r')(?!\w)'),
                ('name', r'(?<!\w)(?:(?:Mr\.?|Ms\.?|Dr\.?|श्री|श्रीमती|डॉ\.?|جناب|محترمہ|ڈاکٹر)\s+[^\W\d_][\w\u0900-\u097f]*(?:\s+[^\W\d_][\w\u0900-\u097f]*)?|[A-Z][a-z]+(?:[ \t]+[A-Z][a-z]+)+)')]
    rows, seen, fence = [], set(), None
    for number, line in enumerate(text.splitlines(), 1):
        marker = re.match(r'^\s*(' + chr(96) + r'{3,}|~{3,})(.*)$', line)
        if fence:
            if marker and marker[1][0] == fence[0] and len(marker[1]) >= len(fence) and not marker[2].strip():
                fence = None
            continue
        if marker:
            fence = marker[1]
            continue
        found, occupied = [], []
        for kind, pattern in patterns:
            for hit in re.finditer(pattern, line):
                if any(hit.start() < end and hit.end() > start for start, end in occupied):
                    continue
                occupied.append(hit.span())
                found.append((hit.start(), kind, hit.group()))
        for _, kind, value in sorted(found):
            key = (kind, value.casefold(), number)
            if key not in seen:
                seen.add(key)
                rows.append({'text': value, 'type': kind,
                             'citation': Passage(source, number, number, '').citation()})
                if len(rows) == limit:
                    return rows
    return rows


def _v17_selftest():
    rows = entities('Ada Lovelace visited Delhi on 2026-12-30.\nश्री राम दिल्ली १ जनवरी २०२६\nجناب علی لندن ۲ جنوری ۲۰۲۶', 50)
    assert {'name', 'place', 'date'} <= {r['type'] for r in rows}
    assert any(r['text'] == 'दिल्ली' and r['citation'] == '<text>:2' for r in rows)
    assert any(r['text'] == 'لندن' and r['citation'] == '<text>:3' for r in rows)
    assert entities('') == []
    assert entities('~~~\nDelhi\n~~~\n\nDelhi')[0]['citation'] == '<text>:5'
    assert entities('unfinished Delhi')[0]['text'] == 'Delhi'
    assert len(entities('Delhi London', 1)) == 1
    for args in ({'text': 3}, {'text': 'Delhi', 'limit': 0}, {'text': 'x', 'path': 'x.md'}, {'text': None}):
        try:
            entities(**args)
        except ValueError:
            pass
        else:
            raise AssertionError('entities accepted invalid input')
    with tempfile.TemporaryDirectory() as temp:
        p = Path(temp) / 'note.md'
        p.write_text('Delhi', encoding='utf-8')
        assert entities(path=p)[0]['citation'] == 'note.md:1'


def selftest():
    _v27_selftest()
    _v26_selftest()
    _v25_selftest()
    _v24_selftest()
    _v23_selftest()
    _v22_selftest()
    _v21_selftest()
    _v20_selftest()
    _v19_selftest()
    _v18_selftest()
    _v17_selftest()
    _flashcards_selftest()
    _quiz_selftest()
    _bullets_selftest()
    _outline_selftest()
    _stats_selftest()
    _compare_selftest()
    _highlights_selftest()
    _timeline_selftest()
    _glossary_selftest()
    _folder_selftest()
    _answer_selftest()
    _brief_selftest()
    _keywords_selftest()
    _summarize_selftest()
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



def bullets(text=None, limit=5, *, path=None):
    """Return short extractive points with physical source-line citations."""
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
    source = Path(path).name if path is not None else '<text>'
    candidates, seen, fence = [], set(), None
    for number, line in enumerate(text.removeprefix('\ufeff').splitlines(), 1):
        line = line.strip()
        marker = re.match(r'^([`]{3,}|~{3,})(.*)$', line)
        if fence:
            if marker and marker[1][0] == fence[0] and len(marker[1]) >= len(fence) and not marker[2].strip():
                fence = None
            continue
        if marker:
            fence = marker[1]
            continue
        line = re.sub(r'^#{1,6}\s+|^(?:[-*+] |\d+[.)]\s+)', '', line)
        line = re.sub(r'\s+#+\s*$', '', line)
        for sentence in re.findall(r'[^.!?।॥۔؟]+[.!?।॥۔؟]?', line):
            sentence = ' '.join(sentence.split())
            terms = [t for t in tokens(sentence) if t not in _STOPWORDS
                     and sum(unicodedata.category(c).startswith('L') for c in t) >= 2]
            if len(sentence) > 160:
                sentence = sentence[:157].rsplit(' ', 1)[0].rstrip() + '...'
            key = unicodedata.normalize('NFKC', sentence).casefold()
            if terms and key not in seen:
                seen.add(key)
                candidates.append((sentence, terms, number))
    counts = Counter(t for _, terms, _ in candidates for t in terms)
    ranked = sorted(range(len(candidates)), key=lambda i: (
        -sum(counts[t] for t in candidates[i][1]) / len(candidates[i][1]), i))[:limit]
    return [{'text': candidates[i][0],
             'citation': Passage(source, candidates[i][2], candidates[i][2], '').citation()}
            for i in sorted(ranked)]


def _bullets_selftest():
    import subprocess
    from unittest.mock import patch
    assert bullets('Cats nap. Water matters. Water flows.', 2) == [
        {'text': 'Water matters.', 'citation': '<text>:1'},
        {'text': 'Water flows.', 'citation': '<text>:1'}]
    messy = '\ufeff# Plan\r\n\r\n- Water matters! Water matters!\r\nनीति जरूरी है।\n~~~py\nHidden water\n~~~\nunfinished draft'
    rows = bullets(messy, 20)
    assert [r['text'] for r in rows] == ['Plan', 'Water matters!', 'नीति जरूरी है।', 'unfinished draft']
    assert [r['citation'] for r in rows] == ['<text>:1', '<text>:3', '<text>:4', '<text>:8']
    assert bullets('موسم اچھا ہے۔')[0]['text'] == 'موسم اچھا ہے۔'
    assert bullets('Draft\n~~~\nhidden') == [{'text': 'Draft', 'citation': '<text>:1'}]
    assert bullets('water ' * 100)[0]['text'].endswith('...')
    assert len(bullets('water ' * 100)[0]['text']) <= 160
    for empty in ('', ' \n\t', '!!! 123', 'the और اور'):
        assert bullets(empty) == []
    def rejected(**kwargs):
        try:
            bullets(**kwargs)
        except ValueError:
            return
        raise AssertionError('invalid bullets input accepted')
    for bad in (None, 42, b'water', []):
        rejected(text=bad)
    for limit in (0, -1, True, 1.5, '2', None):
        rejected(text='water', limit=limit)
    rejected(text='x' * (MAX_BYTES + 1))
    rejected(text='水' * (MAX_BYTES // 3 + 1))
    rejected(path=42)
    with tempfile.TemporaryDirectory() as temp:
        note = Path(temp) / 'note.md'
        note.write_text(messy, encoding='utf-8')
        assert bullets(path=note, limit=20) == [dict(r, citation=r['citation'].replace('<text>', 'note.md')) for r in rows]
        rejected(text='water', path=note)
        rejected(path=Path(temp))
        rejected(path=Path(temp) / 'missing.txt')
        rejected(path=Path(temp) / 'note.csv')
        with patch.object(Path, 'is_symlink', return_value=True):
            rejected(path=note)
        with patch.object(Path, 'open', side_effect=OSError('denied')):
            try:
                bullets(path=note)
            except OSError:
                pass
            else:
                raise AssertionError('bullets swallowed I/O failure')
        cmd = [sys.executable, str(Path(__file__).resolve()), 'bullets']
        result = subprocess.run(cmd + ['--text', 'Water flows.'], capture_output=True, check=True)
        assert json.loads(result.stdout) == {'bullets': bullets('Water flows.')}
        for args in ([], ['--text', 'x', '--path', str(note)], ['--text', 'x', '--limit', '0']):
            assert subprocess.run(cmd + args, capture_output=True).returncode != 0
        for data in (b'\xff', b'x' * (MAX_BYTES + 1)):
            note.write_bytes(data)
            rejected(path=note)
        assert subprocess.run(cmd + ['--path', str(note)], capture_output=True).returncode != 0


def flashcards(text=None, limit=5, *, path=None):
    """Return source-ordered {term, definition, citation} practice cards.

    Explicit glossary-style definitions only, not inferred facts. Skip fenced
    code and duplicate term/definition pairs. Keep unfinished definitions;
    cap display at 160 characters (ellipsis included). Validation and file
    rules match glossary(); citations refer to physical input lines.
    """
    glossary(text, limit, path=path)
    if path is not None:
        with Path(path).open('rb') as stream:
            data = stream.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ValueError('file exceeds 2,000,000 bytes')
        try:
            text = data.decode('utf-8-sig')
        except UnicodeDecodeError as error:
            raise ValueError('document is not valid UTF-8') from error
    source = Path(path).name if path is not None else '<text>'
    rows, seen, fence = [], set(), None
    for number, line in enumerate(text.removeprefix('\ufeff').splitlines(), 1):
        marker = re.match(r'^([\x60]{3,}|~{3,})(.*)$', line.strip())
        if fence:
            if marker and marker[1][0] == fence[0] and len(marker[1]) >= len(fence) and not marker[2].strip():
                fence = None
            continue
        if marker:
            fence = marker[1]
            continue
        for entry in glossary(line, 1):
            pair = (entry['term'], entry['definition'])
            if pair in seen:
                continue
            seen.add(pair)
            definition = ' '.join(entry['definition'].split())
            if len(definition) > 160:
                definition = definition[:159].rstrip() + '…'
            rows.append({'term': entry['term'], 'definition': definition,
                         'citation': Passage(source, number, number, '').citation()})
            if len(rows) == limit:
                return rows
    return rows


def _flashcards_selftest():
    from unittest.mock import patch
    import subprocess
    normal = 'API: Application programming interface'
    expected = [{'term': 'API', 'definition': 'Application programming interface',
                 'citation': '<text>:1'}]
    assert flashcards(normal) == expected
    messy = ('\ufeff\n  - **जल** ： पानी।\r\n* علم: جاننا\n'
             'API: first: second\nAPI: first: second\n'
             'missing colon\nEmpty:   \n: missing term\n12:30\n'
             'https://example.invalid\nTail: unfinished')
    rows = flashcards(messy)
    assert rows == [
        {'term': 'जल', 'definition': 'पानी।', 'citation': '<text>:2'},
        {'term': 'علم', 'definition': 'جاننا', 'citation': '<text>:3'},
        {'term': 'API', 'definition': 'first: second', 'citation': '<text>:4'},
        {'term': 'Tail', 'definition': 'unfinished', 'citation': '<text>:11'}]
    assert flashcards(messy, 2) == rows[:2]
    assert flashcards(messy) == rows
    assert flashcards('Same: one\nSame: two')[1]['definition'] == 'two'
    assert flashcards('Term: ' + 'x' * 200)[0]['definition'] == 'x' * 159 + '…'
    assert flashcards('Term: a   b')[0]['definition'] == 'a b'
    for empty in ('', ' ', 'Term:', ': definition', 'अधूरा', 'نامکمل',
                  '\x60\x60\x60\nHidden: code\n\x60\x60\x60', '~~~\nHidden: unfinished'):
        assert flashcards(empty) == []
    assert flashcards('~~~python\nHidden: code\n~~~\nReal: value')[0]['citation'] == '<text>:4'
    for kwargs in ({}, {'text': 12}, {'text': normal, 'path': 'x.md'},
                   {'text': 'x' * (MAX_BYTES + 1)},
                   {'text': 'जल' * MAX_BYTES}, {'path': 123}):
        try:
            flashcards(**kwargs)
        except ValueError:
            pass
        else:
            raise AssertionError('expected invalid flashcards source')
    for bad in (0, -1, True, 1.5, '2', None):
        try:
            flashcards(normal, bad)
        except ValueError:
            pass
        else:
            raise AssertionError('expected invalid flashcards limit')
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        note = root / 'notes.md'
        note.write_bytes(('\ufeff' + messy.removeprefix('\ufeff')).encode('utf-8'))
        assert flashcards(path=note) == [dict(row, citation=row['citation'].replace('<text>', 'notes.md')) for row in rows]
        for name, data in (('bad.md', b'\xff'), ('large.txt', b'x' * (MAX_BYTES + 1)), ('bad.csv', b'A: B')):
            item = root / name
            item.write_bytes(data)
            try:
                flashcards(path=item)
            except ValueError:
                pass
            else:
                raise AssertionError('expected invalid document')
        for item in (root, root / 'missing.md'):
            try:
                flashcards(path=item)
            except ValueError:
                pass
            else:
                raise AssertionError('expected invalid path')
        link = root / 'link.md'
        link.symlink_to(note)
        try:
            flashcards(path=link)
        except ValueError:
            pass
        else:
            raise AssertionError('expected symlink rejection')
        with patch.object(Path, 'open', side_effect=PermissionError('denied')):
            try:
                flashcards(path=note)
            except OSError:
                pass
            else:
                raise AssertionError('expected file error')
        command = [sys.executable, str(Path(__file__)), 'flashcards']
        result = subprocess.run(command + ['--path', str(note), '--limit', '2'], capture_output=True, text=True)
        assert result.returncode == 0, result.stderr
        assert json.loads(result.stdout)['flashcards'] == flashcards(path=note, limit=2)
    result = subprocess.run(command + ['--text', normal], capture_output=True, text=True)
    assert result.returncode == 0 and json.loads(result.stdout) == {'flashcards': expected}
    for args in ([], ['--text', normal, '--limit', '0'], ['--path', 'missing.md'],
                 ['--text', normal, '--path', 'notes.md']):
        assert subprocess.run(command + args, capture_output=True).returncode != 0


def quiz(text=None, limit=5, *, path=None):
    """Return deterministic {question, answer, citation} fill-in-the-blank rows.

    Rank full sentences by keyword frequency, emit in source order. Blank
    one whole, non-stopword token occurring once in its sentence; preserve
    its original spelling in answer. Skip fences, duplicates, existing
    blanks and sentences without context. Unfinished tails are eligible.
    Validation/file rules match bullets(); no randomness or network.
    """
    # Reuse established validation and bounded UTF-8 file loading semantics.
    # bullets' display truncation must not affect quiz text or answer spans.
    bullets(text, limit, path=path)
    if path is not None:
        with Path(path).open('rb') as stream:
            data = stream.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ValueError('file exceeds 2,000,000 bytes')
        try:
            text = data.decode('utf-8-sig')
        except UnicodeDecodeError as error:
            raise ValueError('document is not valid UTF-8') from error
    source = Path(path).name if path is not None else '<text>'
    candidates, seen, fence = [], set(), None
    for number, line in enumerate(text.removeprefix('\ufeff').splitlines(), 1):
        line = line.strip()
        marker = re.match(r'^([\x60]{3,}|~{3,})(.*)$', line)
        if fence:
            if marker and marker[1][0] == fence[0] and len(marker[1]) >= len(fence) and not marker[2].strip():
                fence = None
            continue
        if marker:
            fence = marker[1]
            continue
        line = re.sub(r'^#{1,6}\s+|^(?:[-*+] |\d+[.)]\s+)', '', line)
        for sentence in re.findall(r'[^.!?।॥۔؟]+[.!?।॥۔؟]?', line):
            sentence = ' '.join(sentence.split())
            key = unicodedata.normalize('NFKC', sentence).casefold()
            if key in seen or '____' in sentence:
                continue
            seen.add(key)
            # Scan original characters so NFKC/casefold expansion never
            # changes the offsets used to remove a word (e.g. Straße).
            spans, start = [], None
            for pos, char in enumerate(sentence + ' '):
                if char.isalnum() or (start is not None and unicodedata.category(char).startswith('M')):
                    if start is None:
                        start = pos
                elif start is not None:
                    spans.append((start, pos, unicodedata.normalize('NFKC', sentence[start:pos]).casefold()))
                    start = None
            frequencies = Counter(term for _, _, term in spans)
            eligible = [(a, b, term) for a, b, term in spans
                        if frequencies[term] == 1 and term not in _STOPWORDS
                        and sum(unicodedata.category(c).startswith('L') for c in term) >= 2]
            if len(spans) >= 2 and eligible:
                terms = [t for _, _, t in spans if t not in _STOPWORDS]
                candidates.append((sentence, terms, eligible, number))
    counts = Counter(t for _, terms, _, _ in candidates for t in terms)
    ranked = sorted(range(len(candidates)), key=lambda i: (
        -sum(counts[t] for t in candidates[i][1]) / len(candidates[i][1]), i))[:limit]
    rows = []
    for i in sorted(ranked):
        sentence, _, eligible, number = candidates[i]
        a, b, _ = min(eligible, key=lambda span: (-counts[span[2]], span[0]))
        rows.append({'question': sentence[:a] + '____' + sentence[b:],
                     'answer': sentence[a:b],
                     'citation': Passage(source, number, number, '').citation()})
    return rows


def _quiz_selftest():
    from unittest.mock import patch
    import subprocess
    normal = 'Water supports life. Water fills lakes.'
    rows = quiz(normal)
    assert rows == [
        {'question': '____ supports life.', 'answer': 'Water', 'citation': '<text>:1'},
        {'question': '____ fills lakes.', 'answer': 'Water', 'citation': '<text>:1'}]
    assert quiz(normal, 1) == rows[:1]
    assert quiz(normal) == quiz(normal)
    messy = '\ufeff# Draft\r\n\r\n- Water supports life. Water supports life.\r\nनीति जरूरी है।\n~~~py\nHidden water\n~~~\nunfinished draft'
    result = quiz(messy, 20)
    assert [r['citation'] for r in result] == ['<text>:3', '<text>:4', '<text>:8']
    assert result[-1]['question'] == '____ draft'
    for sample in ('موسم اچھا ہے۔', 'Straße connects towns.', 'Cafe\u0301 serves tea.', 'Ｗａｔｅｒ supports life.'):
        row = quiz(sample)[0]
        assert row['question'].count('____') == 1
        assert row['question'].replace('____', row['answer']) == sample
    assert quiz('Water water flows.')[0]['answer'] == 'flows'
    long = 'Water ' + 'the ' * 100 + 'flows.'
    row = quiz(long)[0]
    assert row['question'].replace('____', row['answer']) == long
    assert len(row['question']) > 160
    for empty in ('', ' \n\t', '!!! 123', 'the और اور', 'Water', 'water WATER', 'Water ____ flows.', '~~~\nWater flows.'):
        assert quiz(empty) == []
    def rejected(**kwargs):
        try:
            quiz(**kwargs)
        except ValueError:
            return
        raise AssertionError('invalid quiz input accepted')
    for bad in (None, 42, b'water', []):
        rejected(text=bad)
    for limit in (0, -1, True, 1.5, '2', None):
        rejected(text='Water flows.', limit=limit)
    rejected(text='x' * (MAX_BYTES + 1))
    rejected(text='水' * (MAX_BYTES // 3 + 1))
    rejected(path=42)
    with tempfile.TemporaryDirectory() as temp:
        note = Path(temp) / 'note.MD'
        note.write_bytes(messy.encode('utf-8'))
        expected = [dict(r, citation=r['citation'].replace('<text>', 'note.MD')) for r in result]
        assert quiz(path=note, limit=20) == expected
        assert quiz(path=str(note), limit=20) == expected
        rejected(text='Water flows.', path=note)
        for invalid in (Path(temp), Path(temp) / 'missing.txt', Path(temp) / 'note.csv'):
            rejected(path=invalid)
        with patch.object(Path, 'is_symlink', return_value=True):
            rejected(path=note)
        with patch.object(Path, 'open', side_effect=OSError('denied')):
            try:
                quiz(path=note)
            except OSError:
                pass
            else:
                raise AssertionError('quiz swallowed I/O failure')
        cmd = [sys.executable, str(Path(__file__).resolve()), 'quiz']
        for args, expected in ((['--text', normal], rows), (['--path', str(note), '--limit', '20'], expected)):
            run = subprocess.run(cmd + args, capture_output=True, check=True, timeout=10)
            assert json.loads(run.stdout) == {'quiz': expected}
        for args in ([], ['--text', 'x', '--path', str(note)], ['--text', 'x', '--limit', '0'], ['--path', str(Path(temp) / 'missing.txt')]):
            assert subprocess.run(cmd + args, capture_output=True, timeout=10).returncode != 0
        for data in (b'\xff', b'x' * (MAX_BYTES + 1)):
            note.write_bytes(data)
            rejected(path=note)
        assert subprocess.run(cmd + ['--path', str(note)], capture_output=True, timeout=10).returncode != 0
        note.write_text('', encoding='utf-8')
        assert quiz(path=note) == []



def tldr(text=None, *, path=None):
    """v18: one frequency-ranked sentence, whitespace normalized; not generative.

    API tldr(text) / tldr(path='notes.md'); CLI tldr --text 'Water flows.'.
    Returns str, empty input => ''. Same validation/I/O errors as summarize.
    Offline stdlib only; incomplete sentences retained, no inferred facts.
    """
    return summarize(text, 1, path=path)


def _v18_selftest():
    assert tldr('Water flows. Water matters.') == 'Water flows.'
    assert tldr('\ufeff  Water\tflows.\r\nunfinished') == 'Water flows.'
    assert tldr('unfinished draft') == 'unfinished draft'
    assert tldr('') == ''
    for bad in (None, 42, b'bad'):
        try:
            tldr(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid tldr accepted')
    with tempfile.TemporaryDirectory() as temp:
        note = Path(temp) / 'note.md'
        note.write_text('Water flows.', encoding='utf-8')
        assert tldr(path=note) == 'Water flows.'
        try:
            tldr('both', path=note)
        except ValueError:
            pass
        else:
            raise AssertionError('ambiguous tldr source')



def key_sentences(text=None, limit=5, *, path=None):
    """v19: top N full lexical sentences as {text,citation}, source ordered.

    CLI key-sentences --text 'Water flows.' --limit 2; API accepts text OR
    UTF-8 path. Empty => []; invalid => ValueError; I/O => OSError.
    Offline stdlib. Skips fenced code/duplicates; unfinished tails retained.
    Frequency ranking, not semantic inference; punctuation may split abbreviations.
    """
    if type(limit) is not int or limit < 1:
        raise ValueError('limit must be a positive integer')
    text, source = _document(text, path=path)
    rows, seen, fence = [], set(), None
    for number, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        marker = re.match(r'^(`{3,}|~{3,})', stripped)
        if marker:
            char = marker.group()[0]
            if fence is None:
                fence = char
            elif fence == char:
                fence = None
            continue
        if fence:
            continue
        for part in re.findall(r'[^.!?।॥۔؟]+[.!?।॥۔؟]?', line):
            sentence = ' '.join(part.split())
            terms = [t for t in tokens(sentence) if t not in _STOPWORDS and any(c.isalpha() for c in t)]
            key = unicodedata.normalize('NFKC', sentence).casefold()
            if terms and key not in seen:
                seen.add(key)
                rows.append((sentence, terms, f'{source}:{number}'))
    counts = Counter(t for _, terms, _ in rows for t in terms)
    ranked = sorted(range(len(rows)), key=lambda i: (-sum(counts[t] for t in rows[i][1])/len(rows[i][1]), i))[:limit]
    return [{'text': rows[i][0], 'citation': rows[i][2]} for i in sorted(ranked)]


def _v19_selftest():
    assert key_sentences('Cats nap. Water flows. Water matters.', 1)[0]['text'] == 'Water flows.'
    assert key_sentences('\ufeffWater flows.\r\nWater flows.\n~~~py\nHidden secret.\n~~~\nunfinished draft', 9) == [
        {'text': 'Water flows.', 'citation': '<text>:1'}, {'text': 'unfinished draft', 'citation': '<text>:6'}]
    assert key_sentences('') == []
    for bad in (0, True, -1, '2'):
        try:
            key_sentences('Water flows.', bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid limit')
    try:
        key_sentences(None)
    except ValueError:
        pass
    else:
        raise AssertionError('invalid source')



def fuzzy_search(text=None, query='', limit=5, *, path=None, cutoff=0.72):
    """v20: typo-tolerant cited line search, lexical similarity not semantics.

    fuzzy_search(text, query='watre'); CLI fuzzy-search --text ... --query ...
    Returns {text,score,citation} rows, best first. Empty query => [].
    Validated text OR path; limit positive int, cutoff finite 0..1.
    Invalid => ValueError, I/O => OSError; offline stdlib only.
    """
    from difflib import SequenceMatcher
    import math
    if type(limit) is not int or limit < 1:
        raise ValueError('limit must be a positive integer')
    if not isinstance(query, str):
        raise ValueError('query must be a string')
    if type(cutoff) not in (int, float) or not math.isfinite(cutoff) or not 0 <= cutoff <= 1:
        raise ValueError('cutoff must be finite in 0..1')
    text, source = _document(text, path=path)
    wanted = list(dict.fromkeys(tokens(query)))
    if not wanted:
        return []
    rows = []
    for number, line in enumerate(text.splitlines(), 1):
        terms = set(tokens(line))
        if not terms:
            continue
        score = sum(max(SequenceMatcher(None, q, t).ratio() for t in terms) for q in wanted) / len(wanted)
        if score >= cutoff:
            rows.append({'text': line, 'score': round(score, 6), 'citation': f'{source}:{number}'})
    return sorted(rows, key=lambda row: -row['score'])[:limit]


def _v20_selftest():
    assert fuzzy_search('Water flows.\nCats nap.', 'watre')[0]['citation'] == '<text>:1'
    assert fuzzy_search('unfinished watre', 'water')
    assert fuzzy_search('  WATER flows.\r\n水 flows', 'water')[0]['score'] == 1
    assert fuzzy_search('', 'water') == []
    assert fuzzy_search('water', '') == []
    for kwargs in ({'query': None}, {'query':'x','limit':True}, {'query':'x','cutoff':float('nan')}, {'query':'x','cutoff':2}):
        try:
            fuzzy_search('water', **kwargs)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid fuzzy argument')



def true_false_quiz(text=None, limit=5, *, path=None):
    """v21: source-based true/false practice, not a fact checker.

    true_false_quiz(text, limit=5); CLI true-false-quiz --text 'Water flows.'.
    Returns {statement,answer,explanation,citation}. Alternates source assertions
    with explicit logical negations; answer refers only to supplied source.
    Empty => []; invalid => ValueError; I/O => OSError. Offline stdlib.
    """
    rows = key_sentences(text, limit, path=path)
    return [{'statement': row['text'] if i % 2 == 0 else 'It is not the case that: ' + row['text'],
             'answer': i % 2 == 0, 'explanation': 'Source states: ' + row['text'],
             'citation': row['citation']} for i, row in enumerate(rows)]


def _v21_selftest():
    rows = true_false_quiz('Water flows. Plants grow.', 2)
    assert [r['answer'] for r in rows] == [True, False]
    assert rows[1]['statement'].startswith('It is not the case that: ')
    assert rows[1]['citation'] == '<text>:1'
    assert true_false_quiz('unfinished draft')[0]['answer'] is True
    assert true_false_quiz('\ufeff Water flows.\r\nWater flows.') == true_false_quiz('Water flows.')
    assert true_false_quiz('') == []
    for args in ((None, 2), ('Water flows.', 0), (42, 2)):
        try:
            true_false_quiz(*args)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid true/false input')



def fill_blanks(text=None, limit=5, *, path=None):
    """v22: cited cloze rows {question,answer,citation}; uses quiz's policy.

    fill_blanks(text, limit=5); CLI fill-blanks --text 'Water supports life.'.
    One whole keyword blank per sentence, answer kept separate. Existing blanks,
    code fences and no-context rows skipped. Incomplete tails retained.
    Empty => []; invalid => ValueError, I/O => OSError. Offline stdlib only.
    """
    return quiz(text, limit, path=path)


def _v22_selftest():
    sample = 'Water supports life. Water fills lakes.'
    assert fill_blanks(sample) == quiz(sample)
    row = fill_blanks('unfinished draft')[0]
    assert row['question'].replace('____', row['answer']) == 'unfinished draft'
    assert fill_blanks('\ufeffWater supports life.\r\nWater supports life.') == fill_blanks('Water supports life.')
    assert fill_blanks('') == []
    assert fill_blanks('Water ____ flows.') == []
    for text, limit in ((None, 5), ('Water flows.', True), ('Water flows.', -1)):
        try:
            fill_blanks(text, limit)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid cloze input')



def study_plan(text=None, days=7, *, path=None):
    """v23: distribute quiz and flashcard practice over days, without inference.

    study_plan(text, days=7); CLI study-plan --text 'API: Interface' --days 3.
    Returns [{day,quiz,flashcards}]; days positive int <=366. Empty source =>
    daily empty lists. Source/errors follow quiz; offline stdlib only.
    Up to 366 tasks of each kind occur once in round-robin order; no claim of optimal scheduling.
    """
    if type(days) is not int or not 1 <= days <= 366:
        raise ValueError('days must be an integer in 1..366')
    text, source = _document(text, path=path)
    questions = quiz(text, 366)
    cards = flashcards(text, 366)
    for row in questions + cards:
        row['citation'] = row['citation'].replace('<text>:', source + ':', 1)
    return [{'day': d + 1, 'quiz': questions[d::days], 'flashcards': cards[d::days]} for d in range(days)]


def _v23_selftest():
    sample = 'API: Application interface\nWater supports life.\nPlants grow tall.'
    plan = study_plan(sample, 2)
    assert [p['day'] for p in plan] == [1, 2]
    assert sum(len(p['quiz']) for p in plan) == len(quiz(sample))
    assert sum(len(p['flashcards']) for p in plan) == len(flashcards(sample))
    assert study_plan('', 1) == [{'day':1, 'quiz':[], 'flashcards':[]}]
    assert study_plan('unfinished draft', 2)[0]['quiz']
    assert study_plan('\ufeffAPI: Interface\r\n', 1)[0]['flashcards']
    for days in (0, True, -1, 367, '2'):
        try:
            study_plan(sample, days)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid study days')
    with tempfile.TemporaryDirectory() as temp:
        note = Path(temp) / 'note.md'
        note.write_text(sample, encoding='utf-8')
        assert all(r['citation'].startswith('note.md:') for p in study_plan(path=note, days=2) for r in p['quiz'] + p['flashcards'])



def quotes(text=None, limit=5, *, path=None):
    """v24: important source sentences, not invented quotations.

    quotes(text, limit=5); CLI quotes --text 'Water flows.'. Returns
    [{quote,citation}], full normalized sentences ranked as key_sentences.
    No inferred speaker/attribution. Empty => []; invalid => ValueError;
    I/O => OSError. Offline stdlib; fences skipped, unfinished tails retained.
    """
    return [{'quote': row['text'], 'citation': row['citation']}
            for row in key_sentences(text, limit, path=path)]


def _v24_selftest():
    assert quotes('Water flows.')[0] == {'quote':'Water flows.', 'citation':'<text>:1'}
    assert quotes('\ufeff Water\tflows.\r\nWater flows.') == quotes('Water flows.')
    assert quotes('unfinished draft')[0]['quote'] == 'unfinished draft'
    assert quotes('') == []
    for kwargs in ({'text':None}, {'text':'Water flows.', 'limit':0}, {'text':42}):
        try:
            quotes(**kwargs)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid quotes input')



def related_paragraphs(text=None, query='', limit=5, *, path=None):
    """v25: rank blank-line-separated paragraphs by token Jaccard overlap.

    related_paragraphs(text, query='water'); CLI related-paragraphs --text ...
    --query water --limit 3. Returns [{text,score,citation}] best first;
    zero-overlap paragraphs omitted, ties source ordered. No semantic inference.
    Empty query/document => []; invalid => ValueError, I/O => OSError.
    Offline stdlib. Original paragraph text retained; physical line citations.
    """
    if type(limit) is not int or limit < 1:
        raise ValueError('limit must be a positive integer')
    if not isinstance(query, str):
        raise ValueError('query must be a string')
    text, source = _document(text, path=path)
    wanted = set(tokens(query)) - _STOPWORDS
    if not wanted:
        return []
    rows, block, start = [], [], 1
    for number, line in enumerate(text.splitlines() + [''], 1):
        if line.strip():
            if not block:
                start = number
            block.append(line)
        elif block:
            paragraph = '\n'.join(block)
            terms = set(tokens(paragraph)) - _STOPWORDS
            overlap = terms & wanted
            if overlap:
                citation = Passage(source, start, number - 1, paragraph).citation()
                rows.append({'text':paragraph, 'score':len(overlap) / len(terms | wanted), 'citation':citation})
            block = []
    return sorted(rows, key=lambda row: -row['score'])[:limit]


def _v25_selftest():
    rows = related_paragraphs('Water flows.\nWater matters.\n\nCats nap.\n\nWater', 'water', 5)
    assert rows[0]['text'] == 'Water'
    assert rows[1]['text'] == 'Water flows.\nWater matters.'
    assert related_paragraphs('\ufeff Water\r\n\r\nwater', 'WATER', 2)[0]['score'] == 1
    assert related_paragraphs('unfinished water', 'water')
    assert related_paragraphs('', 'water') == []
    assert related_paragraphs('Water', '') == []
    for kwargs in ({'query':None}, {'query':'x','limit':0}, {'query':'x','limit':True}):
        try:
            related_paragraphs('Water', **kwargs)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid related arguments')



def tag_suggestions(text=None, limit=5, *, path=None):
    """v26: deterministic keyword tags, not external taxonomy classification.

    tag_suggestions(text, limit=5); CLI tag-suggestions --text 'Water flows.'.
    Returns normalized keyword strings in keywords() rank order. Empty => [];
    invalid => ValueError; I/O => OSError. Offline stdlib; multilingual tokens.
    """
    return keywords(text, limit, path=path)


def _v26_selftest():
    assert tag_suggestions('Water flows. Water matters.', 1) == ['water']
    assert tag_suggestions('unfinished draft')
    assert tag_suggestions('\ufeff WATER\r\nwater', 1) == ['water']
    assert tag_suggestions('') == []
    for text, limit in ((None,5), ('Water',0), ('Water',True)):
        try:
            tag_suggestions(text,limit)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid tags input')



def reading_time(text=None, words_per_minute=200, *, path=None):
    """v27: estimate reading duration; not a measured reading speed.

    reading_time(text, words_per_minute=200); CLI reading-time --text ...
    --words-per-minute 200. Returns {words,words_per_minute,minutes,seconds,
    citation}; seconds rounded up, minutes unrounded. Word policy as stats().
    Positive finite speed required. Empty => zero duration; invalid =>
    ValueError; I/O => OSError. Offline stdlib, multilingual lexical estimate.
    """
    import math
    if type(words_per_minute) not in (int, float) or not math.isfinite(words_per_minute) or words_per_minute <= 0:
        raise ValueError('words_per_minute must be positive and finite')
    result = stats(text, path=path)
    minutes = result['words'] / words_per_minute
    return {'words':result['words'], 'words_per_minute':words_per_minute,
            'minutes':minutes, 'seconds':math.ceil(minutes * 60), 'citation':result['citation']}


def _v27_selftest():
    row = reading_time('Water flows.', 120)
    assert row['words'] == 2 and row['seconds'] == 1 and row['minutes'] == 2/120
    assert reading_time('')['seconds'] == 0
    assert reading_time('unfinished draft')['words'] == 2
    assert reading_time('\ufeff Water\tflows.\r\n')['words'] == 2
    for speed in (0, -1, True, '200', float('nan'), float('inf')):
        try:
            reading_time('Water', speed)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid reading speed')
    try:
        reading_time(None)
    except ValueError:
        pass
    else:
        raise AssertionError('invalid reading source')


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
    summary = commands.add_parser('summarize')
    summary_source = summary.add_mutually_exclusive_group(required=True)
    summary_source.add_argument('--text')
    summary_source.add_argument('--path')
    summary.add_argument('--limit', type=int, default=3)
    overview = commands.add_parser('brief')
    brief_source = overview.add_mutually_exclusive_group(required=True)
    brief_source.add_argument('--text')
    brief_source.add_argument('--path')
    overview.add_argument('--limit', type=int, default=3)
    overview.add_argument('--keyword-limit', type=int, default=10)
    qa = commands.add_parser('answer')
    qa_source = qa.add_mutually_exclusive_group(required=True)
    qa_source.add_argument('--text')
    qa_source.add_argument('--path')
    qa.add_argument('--question', required=True)
    folder = commands.add_parser('folder')
    folder.add_argument('path')
    folder.add_argument('operation', choices=('search', 'answer', 'summarize'))
    folder.add_argument('--query', default='')
    folder.add_argument('--limit', type=int, default=3)
    terms = commands.add_parser('glossary')
    term_source = terms.add_mutually_exclusive_group(required=True)
    term_source.add_argument('--text')
    term_source.add_argument('--path')
    terms.add_argument('--limit', type=int, default=50)
    events = commands.add_parser('timeline')
    event_source = events.add_mutually_exclusive_group(required=True)
    event_source.add_argument('--text')
    event_source.add_argument('--path')
    events.add_argument('--limit', type=int, default=50)
    marks = commands.add_parser('highlights')
    mark_source = marks.add_mutually_exclusive_group(required=True)
    mark_source.add_argument('--text')
    mark_source.add_argument('--path')
    marks.add_argument('--limit', type=int, default=3)
    comparison = commands.add_parser('compare')
    first_source = comparison.add_mutually_exclusive_group(required=True)
    first_source.add_argument('--text1')
    first_source.add_argument('--path1')
    second_source = comparison.add_mutually_exclusive_group(required=True)
    second_source.add_argument('--text2')
    second_source.add_argument('--path2')
    metrics = commands.add_parser('stats')
    metrics_source = metrics.add_mutually_exclusive_group(required=True)
    metrics_source.add_argument('--text')
    metrics_source.add_argument('--path')
    cards = commands.add_parser('flashcards')
    card_source = cards.add_mutually_exclusive_group(required=True)
    card_source.add_argument('--text')
    card_source.add_argument('--path')
    cards.add_argument('--limit', type=int, default=5)
    practice = commands.add_parser('quiz')
    quiz_source = practice.add_mutually_exclusive_group(required=True)
    quiz_source.add_argument('--text')
    quiz_source.add_argument('--path')
    practice.add_argument('--limit', type=int, default=5)
    points = commands.add_parser('bullets')
    point_source = points.add_mutually_exclusive_group(required=True)
    point_source.add_argument('--text')
    point_source.add_argument('--path')
    points.add_argument('--limit', type=int, default=5)
    headings = commands.add_parser('outline')
    heading_source = headings.add_mutually_exclusive_group(required=True)
    heading_source.add_argument('--text')
    heading_source.add_argument('--path')
    new = commands.add_parser('entities')
    inp = new.add_mutually_exclusive_group(required=True)
    inp.add_argument('--text')
    inp.add_argument('--path')
    new.add_argument('--limit', type=int, default=5)
    tiny = commands.add_parser('tldr')
    tiny_source = tiny.add_mutually_exclusive_group(required=True)
    tiny_source.add_argument('--text')
    tiny_source.add_argument('--path')
    ext = commands.add_parser('key-sentences')
    ext_source = ext.add_mutually_exclusive_group(required=True)
    ext_source.add_argument('--text')
    ext_source.add_argument('--path')
    ext.add_argument('--limit', type=int, default=5)
    ext = commands.add_parser('fuzzy-search')
    ext_source = ext.add_mutually_exclusive_group(required=True)
    ext_source.add_argument('--text')
    ext_source.add_argument('--path')
    ext.add_argument('--query', required=True)
    ext.add_argument('--limit', type=int, default=5)
    ext = commands.add_parser('true-false-quiz')
    ext_source = ext.add_mutually_exclusive_group(required=True)
    ext_source.add_argument('--text')
    ext_source.add_argument('--path')
    ext.add_argument('--limit', type=int, default=5)
    ext = commands.add_parser('fill-blanks')
    ext_source = ext.add_mutually_exclusive_group(required=True)
    ext_source.add_argument('--text')
    ext_source.add_argument('--path')
    ext.add_argument('--limit', type=int, default=5)
    ext = commands.add_parser('study-plan')
    ext_source = ext.add_mutually_exclusive_group(required=True)
    ext_source.add_argument('--text')
    ext_source.add_argument('--path')
    ext.add_argument('--days', type=int, default=7)
    ext = commands.add_parser('quotes')
    ext_source = ext.add_mutually_exclusive_group(required=True)
    ext_source.add_argument('--text')
    ext_source.add_argument('--path')
    ext.add_argument('--limit', type=int, default=5)
    ext = commands.add_parser('related-paragraphs')
    ext_source = ext.add_mutually_exclusive_group(required=True)
    ext_source.add_argument('--text')
    ext_source.add_argument('--path')
    ext.add_argument('--query', required=True)
    ext.add_argument('--limit', type=int, default=5)
    ext = commands.add_parser('tag-suggestions')
    ext_source = ext.add_mutually_exclusive_group(required=True)
    ext_source.add_argument('--text')
    ext_source.add_argument('--path')
    ext.add_argument('--limit', type=int, default=5)
    ext = commands.add_parser('reading-time')
    ext_source = ext.add_mutually_exclusive_group(required=True)
    ext_source.add_argument('--text')
    ext_source.add_argument('--path')
    ext.add_argument('--words-per-minute', type=float, default=200)
    args = parser.parse_args()
    if args.test:
        selftest()
    elif args.command == 'tldr':
        try:
            result = tldr(args.text, path=args.path)
        except (OSError, ValueError) as error:
            parser.error(str(error))
        print(json.dumps({'tldr': result}, ensure_ascii=True))
    elif args.command == 'key-sentences':
        try:
            result = key_sentences(args.text, path=args.path, limit=args.limit)
        except (OSError, ValueError) as error:
            parser.error(str(error))
        print(json.dumps({'key_sentences': result}, ensure_ascii=True))
    elif args.command == 'fuzzy-search':
        try:
            result = fuzzy_search(args.text, path=args.path, query=args.query, limit=args.limit)
        except (OSError, ValueError) as error:
            parser.error(str(error))
        print(json.dumps({'fuzzy_search': result}, ensure_ascii=True))
    elif args.command == 'true-false-quiz':
        try:
            result = true_false_quiz(args.text, path=args.path, limit=args.limit)
        except (OSError, ValueError) as error:
            parser.error(str(error))
        print(json.dumps({'true_false_quiz': result}, ensure_ascii=True))
    elif args.command == 'fill-blanks':
        try:
            result = fill_blanks(args.text, path=args.path, limit=args.limit)
        except (OSError, ValueError) as error:
            parser.error(str(error))
        print(json.dumps({'fill_blanks': result}, ensure_ascii=True))
    elif args.command == 'study-plan':
        try:
            result = study_plan(args.text, path=args.path, days=args.days)
        except (OSError, ValueError) as error:
            parser.error(str(error))
        print(json.dumps({'study_plan': result}, ensure_ascii=True))
    elif args.command == 'quotes':
        try:
            result = quotes(args.text, path=args.path, limit=args.limit)
        except (OSError, ValueError) as error:
            parser.error(str(error))
        print(json.dumps({'quotes': result}, ensure_ascii=True))
    elif args.command == 'related-paragraphs':
        try:
            result = related_paragraphs(args.text, path=args.path, query=args.query, limit=args.limit)
        except (OSError, ValueError) as error:
            parser.error(str(error))
        print(json.dumps({'related_paragraphs': result}, ensure_ascii=True))
    elif args.command == 'tag-suggestions':
        try:
            result = tag_suggestions(args.text, path=args.path, limit=args.limit)
        except (OSError, ValueError) as error:
            parser.error(str(error))
        print(json.dumps({'tag_suggestions': result}, ensure_ascii=True))
    elif args.command == 'reading-time':
        try:
            result = reading_time(args.text, path=args.path, words_per_minute=args.words_per_minute)
        except (OSError, ValueError) as error:
            parser.error(str(error))
        print(json.dumps({'reading_time': result}, ensure_ascii=True))
    elif args.command == 'entities':
        try:
            result = entities(args.text, args.limit, path=args.path)
        except (OSError, ValueError) as error:
            parser.error(str(error))
        print(json.dumps({'entities': result}, ensure_ascii=True))
    elif args.command == 'flashcards':
        try:
            result = flashcards(args.text, args.limit, path=args.path)
        except (OSError, ValueError) as error:
            parser.error(str(error))
        print(json.dumps({'flashcards': result}, ensure_ascii=True))
    elif args.command == 'quiz':
        try:
            result = quiz(args.text, args.limit, path=args.path)
        except (OSError, ValueError) as error:
            parser.error(str(error))
        print(json.dumps({'quiz': result}, ensure_ascii=True))
    elif args.command in ('bullets', 'outline'):
        try:
            result = (bullets(args.text, args.limit, path=args.path)
                      if args.command == 'bullets' else outline(args.text, path=args.path))
        except (OSError, ValueError) as error:
            parser.error(str(error))
        print(json.dumps({args.command: result}, ensure_ascii=True))
    elif args.command == 'stats':
        try:
            result = stats(args.text, path=args.path)
        except (OSError, ValueError) as error:
            parser.error(str(error))
        print(json.dumps(result, ensure_ascii=True))
    elif args.command == 'compare':
        try:
            result = compare(args.text1, args.text2, path1=args.path1, path2=args.path2)
        except (OSError, ValueError) as error:
            parser.error(str(error))
        print(json.dumps(result, ensure_ascii=True))
    elif args.command == 'highlights':
        try:
            result = highlights(args.text, args.limit, path=args.path)
        except (OSError, ValueError) as error:
            parser.error(str(error))
        print(json.dumps({'highlights': result}, ensure_ascii=True))
    elif args.command == 'timeline':
        try:
            result = timeline(args.text, args.limit, path=args.path)
        except (OSError, ValueError) as error:
            parser.error(str(error))
        print(json.dumps({'timeline': result}, ensure_ascii=True))
    elif args.command == 'glossary':
        try:
            result = glossary(args.text, args.limit, path=args.path)
        except (OSError, ValueError) as error:
            parser.error(str(error))
        print(json.dumps({'glossary': result}, ensure_ascii=True))
    elif args.command == 'folder':
        try:
            index = build_index(args.path)
            if args.operation == 'search':
                result = {'hits': index.search(args.query, args.limit), 'warnings': index.warnings}
            elif args.operation == 'answer':
                result = index.answer(args.query, args.limit)
            else:
                result = index.summarize(args.limit)
        except (OSError, ValueError) as error:
            parser.error(str(error))
        print(json.dumps(result, ensure_ascii=True))
    elif args.command == 'answer':
        try:
            result = answer(args.text, args.question, path=args.path)
        except (OSError, ValueError) as error:
            parser.error(str(error))
        print(json.dumps(result, ensure_ascii=True))
    elif args.command == 'brief':
        try:
            result = brief(args.text, args.limit, path=args.path,
                           keyword_limit=args.keyword_limit)
        except (OSError, ValueError) as error:
            parser.error(str(error))
        print(json.dumps(result, ensure_ascii=True))
    elif args.command == 'summarize':
        try:
            result = summarize(args.text, args.limit, path=args.path)
        except (OSError, ValueError) as error:
            parser.error(str(error))
        print(json.dumps({'summary': result}, ensure_ascii=True))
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
