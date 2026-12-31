"""Offline Hindi, Urdu and Hinglish text analysis and ranked lexical search.

V17 sentences(text)/CLI sentences TEXT returns cleaned sentence strings with terminal punctuation; Roman Urdu and Urdu supported. Empty/no-letter input returns []; wrong types raise TypeError. Newline is a boundary; abbreviations/decimals are heuristic, not linguistic parsing.

V18 word_frequency(text)/CLI word-frequency TEXT returns casefolded Unicode word counts (no stopwords removed). Empty input returns {}; invalid types raise TypeError. Offline deterministic lexical counting.

V19 stem(word)/CLI stem WORD returns a light Urdu/Hindi/Roman suffix stem. It is not a dictionary lemma; multiword and unknown forms are not guessed. Empty -> empty; non-str -> TypeError. Offline stdlib only.

V20 ngrams(text, n=2)/CLI ngrams TEXT counts contiguous phrases within sentences. Returns a phrase/count dict; empty -> {}. n must be an int in 1..5; bad types/ranges raise TypeError/ValueError. Offline lexical heuristic.

V21 readability(text)/CLI readability TEXT returns heuristic ease (0..100), label and word/sentence statistics. Unknown/empty input has score 0 and label unknown. Not a validated school grade or cross-language ranking. Non-str raises TypeError; offline only.

V22 tokenize(text)/CLI tokenize TEXT returns Unicode word tokens for Roman Urdu, retaining case, digits, combining marks and internal apostrophes. Empty -> []; invalid types raise TypeError. Opt-in, offline, and separate from legacy tokens().

V23 normalize_spelling(text)/CLI normalize-spelling TEXT canonicalizes explicit Roman Urdu chat variants (aa/a, h/he, hy/hai, nhi/nahi). Returns a string, retaining layout/case; empty unchanged, invalid types TypeError. Lossy opt-in allowlist, not autocorrect; offline.

V24 formality(text)/CLI formality TEXT returns address level: formal (aap), familiar (tum), intimate (tu), mixed, or neutral. Lexical cues are not a politeness judgment. Empty -> neutral; invalid types TypeError. Offline only; tone_check unchanged.

V25 is_question(text)/CLI is-question TEXT returns a boolean from question marks and whole interrogative words in Roman Urdu/Urdu/Hindi/English. Empty -> false; invalid types TypeError. Lexical heuristic, not grammar or intent analysis; offline.

V26 dedupe_sentences(text)/CLI dedupe-sentences TEXT returns first-occurrence unique cleaned sentences as a list. Case and punctuation variants dedupe, but questions stay distinct from statements. Empty -> []; bad types TypeError. Lexical, not semantic; offline.

V27 detect_mixed_language(text)/CLI detect-mixed-language TEXT returns mixed:boolean plus Roman Urdu, English and unknown word counts. A small disjoint lexicon requires at least one cue of each kind. Empty gives false/zero counts; non-str TypeError. Heuristic, not general language ID; offline.

Examples:
  python3 vazir_language.py analyze "Kal موسم kaisa hai?"
  python3 vazir_language.py search "mausam" "आज का मौसम" "آج کا موسم"
  python3 vazir_language.py romanize "नमस्ते دنیا"
  python3 vazir_language.py --test

Inputs are Unicode strings. Commands emit JSON. Empty/tokenless queries give
no results; invalid CLI usage exits nonzero, and invalid API types raise
TypeError. No dependencies, network, files, or models are required. Script
counts are not language identification. V2 adds conservative language hints,
normalized Roman spellings, Urdu transliteration and heuristic intent; all old
analyze keys and search scoring remain unchanged. Try transliterate "Kya haal hai?"
or intent "pani lao?". Intent labels: sawal, command, statement. Romanization is lossy, not translation.
V3 adds detect_sentiment(text), analyze["sentiment"] and CLI sentiment "achha!".
Labels: positive, negative, neutral. Whole-word Hinglish/Urdu votes only;
ties/unknown/empty text are neutral, not proof of an emotion.
V4 adds bounded negation: nahi/mat/nah (and Urdu equivalents) flip the
nearest mood vote within three tokens in the same clause; ties attach left.
Repeated negators cancel in pairs. Punctuation and contrast words end scope.
This is a lexical heuristic, not sarcasm or grammatical understanding.
Existing analyze values and other commands are unchanged.
V6 adds detect_language(text, with_confidence=True) and CLI detect-language
"Hello world": {"language": "english", "confidence": 0.85}. The score is
heuristic, not calibrated; unknown/ambiguous input returns unknown/0.0.
Urdu-script identifies Arabic-script text, not Urdu versus Arabic/Persian.
Roman Urdu/Hindi are grouped; short, mixed or unseen vocabulary is unreliable.
Default detect_language(text) and analyze retain their legacy string hints.
V16 adds opt-in title(text) and CLI title TEXT: an extractive heading of at
most six words for English, Roman Urdu and Urdu. Original script/order remain;
empty or tokenless text returns ''; non-str raises TypeError. Lexical heuristic,
not guaranteed semantic summarization; see title's limits. Existing APIs and
Vazir routing are unchanged. Example: title "School library needs new books".
V15 adds opt-in expand(text) and CLI expand TEXT: u -> you, plz/pls ->
please, thx -> thanks. Conservative whole-token English chat only; see
expand's docstring for language/reference abstention and ambiguity limits.
V14 adds opt-in shorten(text) and CLI shorten TEXT: conservative English
filler removal; see its docstring for allowlist and abstention limits.
Roman Urdu/Urdu is not translated; previous APIs/routes remain unchanged.
V13 adds opt-in simplify(text) and CLI simplify "Utilize this purchase".
Returns "Use this buy" (CLI: JSON string). Four explicit English words only:
utilize -> use, purchase -> buy, approximately -> about, sufficient -> enough.
Roman Urdu/Urdu and unknown words are not guessed or translated. Case and
formatting are kept; empty input returns ''; non-strings raise TypeError.
Offline stdlib-only; all previous APIs and Vazir routing remain unchanged.
V12 adds opt-in fix_typos(text) and CLI fix-typos "teh tehk recieve".
Returns "the theek receive" (CLI: JSON string). Small explicit allowlist only;
unknown Roman Urdu words are not guessed. Ambiguous teh means English the.
Case and formatting are retained; empty input stays empty, wrong types raise
TypeError. Offline stdlib-only; legacy APIs and Vazir routes are unchanged.
V11 adds opt-in fill_template(template, values) and CLI fill-template:
  python3 vazir_language.py fill-template 'Hi {name}' '{"name":"Sana"}'
Returns a string (CLI: JSON string). Missing names raise KeyError; malformed
or unsupported fields raise ValueError; wrong argument types raise TypeError.
Extra dict values are ignored. Use {{ / }} for literal braces. Offline stdlib
only; no legacy API or Vazir route calls template filling implicitly.
V10 adds opt-in tone_check(text) and CLI tone-check "aap kripya":
formal/casual/neutral, using address, slang, emoji and chat Hinglish cues.
Ties/unknown/empty input are neutral; not a politeness or intent judgment.
Existing analyze output, commands and Vazir integration remain unchanged.
V9 adds opt-in redact(text) and CLI redact: sensitive email/URL/number spans
become [REDACTED]. Unicode digits work in Hindi/Urdu/English text; this is a
heuristic, not guaranteed anonymization. No legacy API applies it implicitly.

V8 adds opt-in clean_text(text), e.g. clean_text('  haiii 😂 ') -> 'hai'.
It removes emoji/chat noise and repeated punctuation, collapses whitespace and
letter runs of 3+; legitimate triples may be shortened. Case, doubles and
Hindi/Urdu marks are retained. Empty input returns ''; non-strings raise
TypeError. Existing APIs, CLI and Vazir integration are unchanged.

V7 adds sentiment_score(text): a signed float in [-1, 1], with weighted
mood words, immediate intensity modifiers and bounded negation. Unknown or
empty text returns 0.0; this is a heuristic, not a probability. Use the Python
API sentiment_score('bahut achha') -> 0.75; existing CLI/output is unchanged.
V5 upgrades romanize/CLI romanize with whole-word Urdu readings and aspirate
fallbacks (کھانا -> khana). Missing vowels and ambiguous readings remain lossy;
analyze and search retain legacy romanization for compatibility.
"""

import argparse
from collections import Counter
import json
import re
import unicodedata as ud


def sentences(text):
    """Split Roman Urdu/Urdu text, keeping endings; e.g. 'Salam! Kya?' -> two.

    Whitespace collapses; unfinished fragments survive. Decimal dots between
    digits stay intact. Abbreviations may split; this is not a grammar parser.
    Empty/no-letter text returns []; non-str raises TypeError. Offline only.
    """
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    parts = re.split(r'((?<!\d)\.(?:[.!?۔؟]*)|\.(?!\d)[.!?۔؟]*|[!?۔؟]+|[\r\n]+)', text)
    result = []
    for index in range(0, len(parts), 2):
        piece = parts[index]
        if index + 1 < len(parts) and not parts[index + 1].isspace():
            piece += parts[index + 1]
        piece = ' '.join(piece.split())
        if any(ud.category(c).startswith('L') for c in piece):
            result.append(piece)
    return result


def word_frequency(text):
    """Count Unicode letter-bearing tokens, case-insensitively.

    word_frequency('Kitab kitab!') -> {'kitab': 2}. Urdu/Hindi marks
    survive legacy token normalization; digits alone are excluded. No stemming
    or stopword filtering. Empty -> {}; wrong type -> TypeError. Offline.
    """
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    return dict(Counter(word.casefold() for word in tokens(text)
                        if any(ud.category(c).startswith('L') for c in word)))


def stem(word):
    """Light suffix stemming, not lemmatization: کتابوں -> کتاب, किताबों -> किताब.

    One word only. Strip whitespace and casefold Latin; phrases/punctuation
    return unchanged after stripping. Remove one longest listed plural/oblique
    suffix, only if at least three letters remain. Roman suffixes are a tiny
    allowlist. Exceptions and irregular roots need a dictionary; do not use
    this for translation. Empty -> ''; non-str -> TypeError. Offline.
    """
    if not isinstance(word, str):
        raise TypeError('word must be a string')
    word = word.strip()
    if not word or any(ud.category(c)[0] not in 'LM' for c in word):
        return word
    word = word.casefold()
    suffixes = ('یوں', 'وں', 'یں', 'ों', 'ें', 'ाएँ', 'ाएं', 'ain', 'ein', 'on')
    for suffix in sorted(suffixes, key=len, reverse=True):
        if word.endswith(suffix):
            root = word[:-len(suffix)]
            if sum(ud.category(c).startswith('L') for c in root) >= 3:
                return root
    return word


def ngrams(text, n=2):
    """Count contiguous n-word phrases; e.g. ngrams('aaj kal aaj kal').

    Default bigrams, Python n=1..5. Casefolded Unicode word tokens; numbers
    alone excluded; never cross sentences/newlines. Punctuation within a
    sentence separates words but does not break the phrase. No stopwords
    removed. Returns a dict in first-appearance order, not a ranking.
    Empty -> {}; wrong types -> TypeError, n outside 1..5 -> ValueError.
    Offline stdlib only; no legacy tokenizer or output changes.
    """
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    if not isinstance(n, int) or isinstance(n, bool):
        raise TypeError('n must be an integer')
    if not 1 <= n <= 5:
        raise ValueError('n must be between 1 and 5')
    counts = Counter()
    for sentence in sentences(text):
        words = [w.casefold() for w in tokens(sentence)
                 if any(ud.category(c).startswith('L') for c in w)]
        counts.update(' '.join(words[i:i + n])
                      for i in range(len(words) - n + 1))
    return dict(counts)


def readability(text):
    """Estimate surface ease from sentence length and letters per word.

    readability('Aaj din acha hai.') yields an easy label. Returns score,
    label (easy/medium/difficult/unknown), words, sentences, average_word_length
    and average_sentence_length. Score = clamp(100 - 1.5*words_per_sentence
    - 5*max(0, letters_per_word-4), 0, 100), rounded to two decimals.
    Labels: easy >=70; medium >=40; otherwise difficult. Unicode marks are
    not extra letters. Numbers alone excluded. Not Flesch, a school grade,
    comprehension testing, or a calibrated comparison between scripts.
    Empty/no-letter text -> unknown with zero statistics. TypeError on
    non-string input. Deterministic/offline; no legacy outputs change.
    """
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    rows = [[w for w in tokens(s)
             if any(ud.category(c).startswith('L') for c in w)]
            for s in sentences(text)]
    rows = [row for row in rows if row]
    words = [word for row in rows for word in row]
    if not words:
        return {'score': 0.0, 'label': 'unknown', 'words': 0, 'sentences': 0,
                'average_word_length': 0.0, 'average_sentence_length': 0.0}
    wl = sum(sum(ud.category(c).startswith('L') for c in w)
             for w in words) / len(words)
    sl = len(words) / len(rows)
    score = round(max(0.0, min(100.0, 100 - 1.5 * sl - 5 * max(0, wl - 4))), 2)
    return {'score': score,
            'label': 'easy' if score >= 70 else 'medium' if score >= 40 else 'difficult',
            'words': len(words), 'sentences': len(rows),
            'average_word_length': round(wl, 2),
            'average_sentence_length': round(sl, 2)}


def tokenize(text):
    """Tokenize Roman Urdu words, without translation or spelling changes.

    tokenize("Aap kaise hain?") -> ['Aap', 'kaise', 'hain'].
    NFC-normalized Unicode letters/digits and attached marks are words;
    internal straight/curly apostrophes survive (don't, aap's). Hyphens,
    underscores, emoji and other punctuation separate tokens. Leading/trailing
    apostrophes and unattached marks are ignored. Urdu/Hindi words work too.
    This is a lexical tokenizer, not morpheme segmentation or language ID.
    Empty -> []; non-str -> TypeError. Offline; legacy tokens() is untouched.
    """
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    text = ud.normalize('NFC', text)
    result, word = [], []
    for index, char in enumerate(text):
        kind = ud.category(char)[0]
        if kind in 'LN' or (kind == 'M' and word):
            word.append(char)
        elif (char in "'’" and word and index + 1 < len(text)
              and ud.category(text[index - 1])[0] in 'LM'
              and ud.category(text[index + 1])[0] == 'L'):
            word.append(char)
        elif word:
            result.append(''.join(word))
            word = []
    if word:
        result.append(''.join(word))
    return result


def normalize_spelling(text):
    """Normalize a small, explicit Roman Urdu spelling allowlist.

    normalize_spelling('aa h nhi') -> 'a he nahi'. Full map: aa->a,
    h->he, hy/hey->hai, nhi->nahi, acha/accha->achha. Lowercase,
    titlecase and uppercase are retained; mixed-case replacements lowercase.
    Unknown tokens, Urdu/Hindi script, punctuation and whitespace stay intact.
    Apostrophe-adjacent tokens and tokens with combining marks are left alone.
    Whole tokens only: aap, khabar are never shortened by substring rules.
    Ambiguous aa/h/hey may have other meanings: this is deliberately lossy,
    opt-in chat normalization, not general spell checking or translation.
    Empty -> ''; non-str -> TypeError. Offline; no existing API calls it.
    """
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    mapping = {'aa': 'a', 'h': 'he', 'hy': 'hai', 'hey': 'hai',
               'nhi': 'nahi', 'acha': 'achha', 'accha': 'achha'}
    def replace(match):
        start, end = match.span()
        if ((start and ud.category(text[start - 1])[0] == 'M') or
                (end < len(text) and ud.category(text[end])[0] == 'M')):
            return match.group()
        word = match.group()
        value = mapping[word.casefold()]
        if word.isupper():
            return value.upper()
        if word.istitle():
            return value.title()
        return value
    return re.sub(r"(?<![\w'’])(?:aa|h|hy|hey|nhi|acha|accha)(?![\w'’])",
                  replace, text, flags=re.IGNORECASE)


def formality(text):
    """Detect address level, not social intent or politeness.

    formality('aap kaise hain') -> 'formal'. Whole-token Roman Urdu,
    Urdu and Hindi address/possessive cues only. Labels: formal (aap),
    familiar (tum), intimate (tu), mixed (multiple levels), neutral (no cues).
    Urdu plain تو is ambiguous and deliberately excluded; vocalized تُو works.
    Quoted speech/multiple addressees can produce mixed; unknown vocabulary
    abstains. No grammatical, regional, sarcasm or respect inference.
    Empty -> neutral; wrong type -> TypeError. Offline; tone_check unchanged.
    """
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    words = {w.casefold() for w in tokenize(text)}
    groups = {
        'formal': set('aap aapka aapki aapke آپ आप आपका आपकी आपके'.split()),
        'familiar': set('tum tumhara tumhari tumhare تم تمہارا تمہاری تمہارے तुम तुम्हारा तुम्हारी तुम्हारे'.split()),
        'intimate': set('tu tera teri tere تُو तू तेरा तेरी तेरे'.split()),
    }
    found = [label for label, cues in groups.items() if words & cues]
    return found[0] if len(found) == 1 else 'mixed' if found else 'neutral'


def is_question(text):
    """Return whether punctuation or an interrogative word signals a question.

    is_question('Aap kahan hain') -> True; is_question('Aaj acha din hai')
    -> False. ASCII ? and Urdu ؟ count even alone. Word cues work anywhere,
    case-insensitively, in Roman Urdu, Urdu, Hindi and English. No substring
    matches. Reported/rhetorical questions and URLs with ? can be false
    positives; unmarked yes/no questions can be missed. This is not grammar
    understanding. Empty -> False; non-str -> TypeError. Offline only;
    legacy detect_intent() and analyze() outputs are unchanged.
    """
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    if '?' in text or '؟' in text:
        return True
    cues = set(('kya kyun kyon kaise kahan kidhar kab kaun kis kitna kitni kitne '
                'کیا کیوں کیسے کہاں کب کون کس کتنا کتنی کتنے '
                'क्या क्यों कैसे कहाँ कब कौन किस कितना कितनी कितने '
                'what why where when who whom whose which how').split())
    return bool({w.casefold() for w in tokenize(text)} & cues)


def dedupe_sentences(text):
    """Remove lexical duplicate sentences, preserving first occurrence/order.

    dedupe_sentences('Salam! salam. Kal milo.') -> ['Salam!', 'Kal milo.'].
    Use sentences() whitespace cleanup and splitting; compare casefolded
    tokenize() words, ignoring punctuation except question status (?/؟).
    Thus 'Ready?' and 'Ready.' remain distinct, as do negated/changed words.
    Not fuzzy/semantic deduplication: synonyms and spelling variants survive.
    Like sentences(), numeric-only/punctuation-only pieces are excluded;
    abbreviations may split. First spelling/script/ending are retained.
    Empty -> []; non-str -> TypeError. Offline; no legacy API changes.
    """
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    result, seen = [], set()
    for sentence in sentences(text):
        key = (tuple(w.casefold() for w in tokenize(sentence)),
               '?' in sentence or '؟' in sentence)
        if key not in seen:
            seen.add(key)
            result.append(sentence)
    return result


def detect_mixed_language(text):
    """Detect Roman Urdu + English lexical mixing, not script mixing.

    detect_mixed_language('aaj meeting hai') returns mixed=True, with two
    roman_urdu_words, one english_words and zero unknown_words. Counts are
    occurrences, not unique words. Casefolded tokenize() words with letters
    are compared to small disjoint cue sets. At least one cue of each kind
    is required; all other letter-bearing tokens count as unknown_words.
    Digits/punctuation alone do not vote. Empty -> false with zero counts;
    non-str -> TypeError. Offline stdlib only; detect_language is unchanged.
    This is evidence of lexical mixing, not certainty about a language:
    borrowed words, names, quoted words and short/unseen vocabulary can
    mislead. Ambiguous main/to/is are intentionally not cues. Urdu-script
    plus English is NOT Roman Urdu mixing and is not classified as such.
    """
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    roman = set(('aaj kal kya kaise kyun kyon kahan kab kaun aap tum tu '
                 'mujhe hum hai hain hoon karna karo nahi nahin acha accha '
                 'achha shukriya salam kitab pani paani chahiye duniya').split())
    english = set(('hello world meeting schedule project deadline file office '
                   'please thanks thank you computer software report email '
                   'today tomorrow work good morning evening book school '
                   'send reply update task review ready').split())
    counts = {'mixed': False, 'roman_urdu_words': 0,
              'english_words': 0, 'unknown_words': 0}
    for word in tokenize(text):
        if not any(ud.category(c).startswith('L') for c in word):
            continue
        word = word.casefold()
        field = ('roman_urdu_words' if word in roman else
                 'english_words' if word in english else 'unknown_words')
        counts[field] += 1
    counts['mixed'] = counts['roman_urdu_words'] > 0 and counts['english_words'] > 0
    return counts


def title(text):
    """Return an extractive title of at most six words (a JSON string in CLI).

    Example: title('Aaj hum school ki taleem par baat karenge.') returns
    'Aaj school taleem baat karenge'. English, Roman Urdu and Urdu words
    retain their spelling, case, order and script; no translation is done.
    Offline stdlib-only. Empty/punctuation-only input returns ''; non-str
    raises TypeError. Messy whitespace is collapsed; fragments are accepted.
    Select the sentence with the most recurring content words (earliest tie),
    drop a small stopword list, then keep a six-word keyword phrase. Negation
    words are never stopwords and take priority over other words on overflow.
    This deterministic lexical heading is not a grammatical summary: context,
    irony, multiple topics and long negation scopes can lose nuance. Review
    headings for consequential uses. No existing API applies this implicitly.
    """
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    stop = set(('a an the this that these those is are was were be been being '
                'to of in on at for from with and or as by it its we our '
                'i you your my me hum ham main mein mai mujhe aap tum '
                'ka ki ke ko se par aur hai hain ho hun hoon yeh ye woh wo '
                'ek bhi toh to humari hamari '
                'کا کی کے کو سے پر اور ہے ہیں ہو ہوں یہ وہ ایک بھی '
                'میں ہم آپ تم مجھے ہماری').split())
    negation = set('not no never without nahi nahin nhi na mat nah نہیں نہ مت بغیر'.split())
    # Unicode categories retain Urdu combining marks, unlike ASCII tokenizers.
    sentences = []
    for sentence in re.split(r'[.!?۔؟؛;\n\r]+', text):
        words, current = [], []
        for char in sentence + ' ':
            if ud.category(char)[0] in 'LNM':
                current.append(char)
            elif current:
                word = ''.join(current)
                if any(ud.category(c)[0] in 'LN' for c in word):
                    words.append(word)
                current = []
        if words:
            content = [w for w in words if w.casefold() not in stop]
            sentences.append(content or words)
    if not sentences:
        return ''
    frequency = Counter(w.casefold() for row in sentences for w in set(row)
                        if w.casefold() not in stop | negation)
    # Normalize by length so a verbose aside cannot win just by being long.
    chosen = max(sentences, key=lambda row: sum(frequency[w.casefold()]
                 for w in row) / len(row))
    indices = list(range(min(6, len(chosen))))
    for index, word in enumerate(chosen):
        if word.casefold() in negation and index not in indices:
            replaceable = [i for i in indices if chosen[i].casefold() not in negation]
            if replaceable:
                indices.remove(replaceable[-1])
                indices.append(index)
    return ' '.join(chosen[i] for i in sorted(indices))


def expand(text):
    """Expand four English chat tokens: u/you, plz/please, pls/please, thx/thanks.

    Example: expand('u, plz reply; thx!') == 'you, please reply; thanks!'.
    CLI: expand TEXT emits a JSON string. Offline, stdlib-only and opt-in;
    analyze() and Vazir's language route never apply this transformation.
    Empty/unknown/incomplete tokens stay as supplied; non-str raises TypeError.
    Whole tokens only; lower/title/upper case and spacing are preserved.
    Ambiguous r/ur/b4/etc. are deliberately not guessed. Non-ASCII letters or
    marks (including Urdu), known Roman Urdu cues, and code/link-like input
    cause whole-input abstention. Emoji and ordinary punctuation stay intact.
    Roman Urdu detection is a conservative cue heuristic, not language proof;
    unknown code-switching and the English-chat sense of 'u' remain ambiguous.
    No translation, grammar rewriting or automatic cleanup is attempted.
    """
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    if any(not c.isascii() and ud.category(c)[0] in 'LM' for c in text):
        return text
    # Leave references, quoted text, identifiers and code-like input untouched.
    if re.search(r"[\"'@/\\_`{}<>=]|https?:|www\.", text):
        return text
    words = set(re.findall(r'[a-z]+', text.lower()))
    words.update(tokens(normalize_roman(text)))
    roman = set(ROMAN_URDU) - {'please'}
    roman |= set('kya kia mera meri mere hum ham aaj kal bohat bahut shukriya salam salaam dost chahiye nahi nahin nhi nai ap mujhay mujhy kr kro hn hy han acha achha theek thik'.split())
    if words & roman:
        return text
    replacements = {'u': 'you', 'plz': 'please', 'pls': 'please', 'thx': 'thanks'}

    def replace(match):
        word = match[0]
        full = replacements.get(word.lower())
        if full is None:
            return word
        if word.islower():
            return full
        if word.isupper():
            return full.upper()
        if word.istitle():
            return full.capitalize()
        return word

    # Preserve domain references, but allow sentence-final punctuation.
    if re.search(r'(?:[\w-]+\.)+[A-Za-z]{2,}', text):
        return text
    return re.sub(r'(?<![\w-])[A-Za-z]+(?![\w-])', replace, text)


def shorten(text):
    """Conservatively remove English padding; return a string, offline.

    Example: shorten('Basically, we need this in order to save time.')
    returns 'we need this to save time.'. CLI: shorten TEXT emits JSON.
    Only leading 'basically,'/'actually,' and 'in order to' before an
    allowlisted English verb are eligible. Actually without a comma can
    signal contrast; basically inside a clause can qualify meaning: keep both.
    Empty/incomplete/uncertain input is unchanged; non-str raises TypeError.
    No summary, truncation, translation or global whitespace normalization.
    ASCII English evidence is required; known Roman Urdu cues, non-ASCII,
    quotes, URLs, addresses, paths and code-like text cause abstention.
    Language evidence is heuristic, not a guarantee for unseen code-switching.
    Opt-in only: no existing API or integration route calls this function.
    """
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    if not text or not text.isascii():
        return text
    if re.search(r"[\"'@/\\_\x60{}<>]|https?:|www\.", text):
        return text
    words = set(tokens(normalize_roman(text)))
    roman = set(ROMAN_URDU) - {'please'}
    roman |= set('kya kia mera meri mere hum ham aaj kal bohat bahut shukriya salam salaam dost chahiye'.split())
    if words & roman:
        return text
    evidence = _language_confidence(text)
    if evidence['language'] != 'english' or evidence['confidence'] < 0.65:
        return text
    # Do not consume paragraph boundaries or remove a filler-only fragment.
    text = re.sub(
        r'\A([ \t]*)(?:basically|actually),[ \t]+(?=[A-Za-z])',
        r'\1', text, flags=re.IGNORECASE)
    # Whole phrases only, not identifiers/joined words; no incomplete purpose.
    return re.sub(
        r'(?<![\w.-])in[ \t]+order[ \t]+to(?=[ \t]+(?:save|help|make|keep|find|learn|reduce|improve|avoid|complete|finish|use|read|write|open|close)\b)',
        lambda m: 'TO' if m[0].isupper() else 'To' if m[0][0].isupper() else 'to',
        text, flags=re.IGNORECASE)


def simplify(text):
    """Replace only four explicit English words with easier words.

    Example: simplify('Utilize this purchase') == 'Use this buy'.
    Returns a string; empty input stays empty; non-strings raise TypeError.
    Offline stdlib only. Unknown words, Roman Urdu and Urdu stay unchanged.
    No translation, stemming or guessing: utilize/use, purchase/buy,
    approximately/about and sufficient/enough are the entire allowlist.
    Lower/title/upper case and formatting are retained; mixed case, URLs,
    emails, paths, domains, identifiers and joined words are left alone.
    This is opt-in and never changes analyze() or Vazir routing.
    """
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    replacements = {
        'utilize': 'use', 'purchase': 'buy',
        'approximately': 'about', 'sufficient': 'enough',
    }
    pattern = re.compile(
        r'(?:[A-Za-z][A-Za-z0-9+.-]*://|www\.)[^\s]+'
        r'|[\w.+-]+@[\w.-]+\.[\w-]+'
        r'|[\w./\\:-]*[/\\][\w./\\:-]*'
        r'|(?:[\w-]+\.)+[A-Za-z]{2,}(?:[/?#][^\s]*)?'
        r"|[\w\u0300-\u036f\u0900-\u097f\u0600-\u06ff]+(?:['’-][\w]+)*"
    )

    def replace(match):
        word = match.group()
        easy = replacements.get(word.lower())
        if easy is None:
            return word
        if word.islower():
            return easy
        if word.isupper():
            return easy.upper()
        if word.istitle():
            return easy.capitalize()
        return word

    return pattern.sub(replace, text)


def fix_typos(text):
    """Fix a small allowlist of English/Hinglish typos; return a string.

    Opt-in and offline: no fuzzy spelling, translation or whitespace cleanup.
    Unknown words (including Roman Urdu) and mixed-case tokens are unchanged.
    Lower/title/upper case is retained. URLs, emails, paths, identifiers and
    hyphenated/apostrophized words are left alone. Ambiguous 'teh' is always
    read as English 'the'; 'tehk' becomes Hinglish 'theek'. This is not a
    general spellchecker. Empty input stays empty; non-strings raise TypeError.
    """
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    corrections = {
        'teh': 'the', 'tehk': 'theek', 'recieve': 'receive',
        'recieved': 'received', 'recieving': 'receiving',
        'definately': 'definitely', 'seperate': 'separate',
        'becuase': 'because', 'adress': 'address', 'tommorow': 'tomorrow',
        'thier': 'their', 'wierd': 'weird', 'plese': 'please',
    }
    pattern = re.compile(
        r'(?:[A-Za-z][A-Za-z0-9+.-]*://|www\.)[^\s]+'
        r'|[\w.+-]+@[\w.-]+\.[\w-]+'
        r'|[\w./\\:-]*[/\\][\w./\\:-]*'
        r"|[\w\u0300-\u036f\u0900-\u097f\u0600-\u06ff]+(?:['’-][\w]+)*"
    )

    def replace(match):
        word = match.group()
        fixed = corrections.get(word.lower())
        if fixed is None:
            return word
        if word.islower():
            return fixed
        if word.isupper():
            return fixed.upper()
        if word.istitle():
            return fixed.capitalize()
        return word

    return pattern.sub(replace, text)


def tone_check(text):
    """Return 'formal', 'casual' or 'neutral' from explicit register cues.

    Offline lexical heuristic, not a politeness judgment or language detector.
    Whole-word aap/tum equivalents (Roman, Hindi, Urdu) count two votes;
    honorific requests, slang and chat-style Hinglish count one. Any emoji
    contributes one casual vote (not one per code point). Higher score wins;
    ties, empty and cue-free/incomplete input are neutral. Ordinary Hinglish
    words such as hai/kya alone do not imply casual tone. Non-str: TypeError.
    Example: tone_check('Aap kripya bhejiye') == 'formal'.
    analyze(), all legacy APIs and Vazir routing are deliberately unchanged.
    """
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    words = tokens(normalize_roman(text))
    formal_address = {'aap', 'आप', 'آپ'}
    casual_address = {'tum', 'tu', 'तुम', 'तू', 'تم', 'تو'}
    polite = {'kripya', 'kripaya', 'kijiye', 'kariye', 'bataye', 'bhejiye',
              'ji', 'sir', 'madam', 'regards', 'sincerely', 'kindly',
              'कृपया', 'कीजिए', 'बताइए', 'जी', 'براہ', 'فرمائیں', 'کیجیے', 'جناب'}
    chat = {'yaar', 'yar', 'bro', 'dude', 'lol', 'lmao', 'haha', 'hey',
            'arre', 'arey', 'mast', 'bindaas', 'bindass', 'jugaad', 'chill',
            'btw', 'idk', 'thx', 'cya',
            'यार', 'अरे', 'मस्त', 'یار', 'ارے'}
    # Keep raw chat abbreviations: normalize_roman maps plz to please.
    raw_words = tokens(text)
    formal = sum(2 if w in formal_address else int(w in polite) for w in words)
    casual = sum(2 if w in casual_address else int(w in chat) for w in words)
    casual += sum(w in {'plz', 'pls'} for w in raw_words)
    emoji = re.search(
        r'[#*0-9]\ufe0f?\u20e3|[\U0001f000-\U0001faff\u2600-\u27bf'
        r'\u2b50\u2b55\u3030\u303d\u3297\u3299]', text)
    casual += int(emoji is not None)
    return 'formal' if formal > casual else 'casual' if casual > formal else 'neutral'


def redact(text):
    """Replace likely sensitive spans with [REDACTED], without other cleanup.

    Opt-in, offline stdlib heuristic, not a guarantee of anonymization. Covers
    emails, scheme/www URLs, and numeric runs with 10+ Unicode decimal digits
    (phones, Aadhaar and cards), including spaces, hyphens and parentheses.
    No checksum validation: privacy takes priority over numeric false positives.
    Short/incomplete numbers, bare domains and obfuscated addresses may remain.
    Numbers embedded in word identifiers are left alone. Surrounding text and
    punctuation are preserved; empty strings stay empty; non-str raises TypeError.
    Example: redact('mail a@example.invalid') == 'mail [REDACTED]'.
    """
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    pattern = re.compile(
        r"(?P<url>(?:[a-z][a-z0-9+.-]*://|www\.)[^\s<>\"'،؛؟۔]+)"
        r"|(?P<email>[\w.!#$%&'*+/=?^\x60{|}~-]+@(?:[\w-]+\.)+[\w-]{2,})"
        r"|(?P<number>(?<!\w)\+?\(?\d(?:[\d \t\u00a0\u202f().-]*\d)?(?!\w))",
        re.IGNORECASE)

    def replace(match):
        value = match[0]
        if match.lastgroup == 'number':
            if sum(c.isdecimal() for c in value) < 10:
                return value
        if match.lastgroup == 'url':
            # Keep sentence punctuation and unmatched closing delimiters.
            tail = ''
            while value and (value[-1] in '.,!?;:' or
                             (value[-1] in ')]}' and
                              value.count(value[-1]) >
                              value.count({')': '(', ']': '[', '}': '{'}[value[-1]]))):
                tail = value[-1] + tail
                value = value[:-1]
            return '[REDACTED]' + tail
        return '[REDACTED]'

    return pattern.sub(replace, text)


def clean_text(text):
    """Clean chat noise without translation or changing legacy analysis APIs.

    Return NFC text with collapsed whitespace, emoji removed, runs of three
    or more identical letters shortened to one, and repeated punctuation
    shortened to one. Preserve case, digits, ordinary doubles (book/paani),
    Hindi vowel marks and Urdu diacritics. This is conservative cleanup, not
    spelling correction: expressive and genuine triple letters are ambiguous.
    Non-string input raises TypeError; empty/noise-only input returns ''.
    """
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    text = ud.normalize('NFC', text)
    # Keycaps must be removed before their digit/variation-selector parts.
    text = re.sub(r'[#*0-9]\ufe0f?\u20e3', ' ', text)
    text = re.sub(r'[\U0001f000-\U0001faff\u2600-\u27bf\u2300-\u23ff\u2b50\u2b55\u3030\u303d\u3297\u3299]', ' ', text)
    # Drop emoji presentation/joining/tag remnants; keep Indic/Urdu marks.
    text = re.sub(r'[\ufe0e\ufe0f\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff\U000e0020-\U000e007f]', '', text)
    text = ''.join(' ' if ud.category(c) == 'Cc' else c for c in text)
    text = re.sub(r'(.)\1{2,}',
                  lambda m: m[1] if ud.category(m[1]).startswith('L') else m[0], text)
    text = re.sub(r'([!?.,،؛؟۔…])\1+', r'\1', text)
    return ' '.join(text.split())


def sentiment_score(text):
    """Return a deterministic sentiment strength in [-1.0, 1.0].

    V7 offline lexical heuristic, not confidence or sarcasm detection. Ordinary
    Hinglish/Urdu mood words have strength 0.5; zabardast/behtareen/nafrat have
    strength 0.9. An immediately preceding bahut/bohat/very (or Urdu equivalent)
    multiplies strength by 1.5; thoda/thori/slightly by 0.5, capped at 1.0.
    Average signed mood strengths, ignoring unknown words; no moods gives 0.0.
    Negation follows detect_sentiment's nearest-within-three-token rule, ties
    left, double negation cancels, punctuation/contrast ends scope. This new
    API does not change analyze or the legacy categorical sentiment API.
    Example: sentiment_score('bahut achha') == 0.75. Non-str raises TypeError.
    """
    positive = {'achha', 'acha', 'accha', 'achhi', 'achi', 'achhe', 'ache',
                'badhiya', 'badiya', 'khush', 'khushi', 'zabardast', 'behtareen',
                'اچھا', 'اچھی', 'اچھے', 'بڑھیا', 'خوش', 'خوشی', 'زبردست', 'بہترین'}
    negative = {'bura', 'buri', 'bure', 'gussa', 'ghussa', 'udaas', 'udas',
                'kharab', 'nafrat', 'برا', 'بری', 'برے', 'غصہ', 'غصّہ',
                'اداس', 'خراب', 'نفرت'}
    negators = {'nahi', 'mat', 'nah', 'نہیں', 'نہ', 'مت'}
    strong = {'zabardast', 'behtareen', 'nafrat', 'زبردست', 'بہترین', 'نفرت'}
    intensifiers = {'bahut', 'bohat', 'bahot', 'very', 'بہت'}
    diminishers = {'thoda', 'thori', 'thodi', 'slightly', 'تھوڑا', 'تھوڑی'}
    votes = []
    clauses = re.split(r'[.,!?;:\n\r،؛؟۔]+|\b(?:lekin|magar|but|لیکن|مگر)\b',
                       normalize_roman(text))
    for clause in clauses:
        words = tokens(clause)
        moods = {i: (word in positive) - (word in negative)
                 for i, word in enumerate(words)
                 if word in positive or word in negative}
        flips = Counter()
        for i, word in enumerate(words):
            if word in negators and moods:
                nearest = min(moods, key=lambda j: (abs(j - i), j))
                if abs(nearest - i) <= 3:
                    flips[nearest] += 1
        for i, vote in moods.items():
            strength = 0.9 if words[i] in strong else 0.5
            previous = words[i - 1] if i else ''
            if previous in intensifiers:
                strength *= 1.5
            elif previous in diminishers:
                strength *= 0.5
            votes.append((-vote if flips[i] % 2 else vote) * min(1.0, strength))
    return max(-1.0, min(1.0, round(sum(votes) / len(votes), 6))) if votes else 0.0


def detect_sentiment(text):
    """Return positive, negative or neutral using whole-word mood votes.

    Offline V4 heuristic for Roman Hinglish and Urdu (not a language model).
    Case, Urdu marks and punctuation are normalized; ties, unknown words and
    empty/fragments without mood words are neutral. Each mood token votes once
    per occurrence. Each negator flips only the nearest mood within three
    tokens (ties attach left), never across punctuation or contrast words.
    Double negation cancels. Sarcasm and broader context are not interpreted.
    Example: detect_sentiment('bahut achha!') == 'positive'.
    Non-string inputs raise TypeError; no files or network are used.
    """
    positive = {'achha', 'acha', 'accha', 'achhi', 'achi', 'achhe', 'ache',
                'badhiya', 'badiya', 'khush', 'khushi', 'zabardast', 'behtareen',
                'اچھا', 'اچھی', 'اچھے', 'بڑھیا', 'خوش', 'خوشی', 'زبردست', 'بہترین'}
    negative = {'bura', 'buri', 'bure', 'gussa', 'ghussa', 'udaas', 'udas',
                'kharab', 'nafrat', 'برا', 'بری', 'برے', 'غصہ', 'غصّہ',
                'اداس', 'خراب', 'نفرت'}
    negators = {'nahi', 'mat', 'nah', 'نہیں', 'نہ', 'مت'}
    score = 0
    # Split before tokenization so negation cannot leak into another clause.
    clauses = re.split(r'[.,!?;:\n\r،؛؟۔]+|\b(?:lekin|magar|but|لیکن|مگر)\b',
                       normalize_roman(text))
    for clause in clauses:
        words = tokens(clause)
        moods = {i: (word in positive) - (word in negative)
                 for i, word in enumerate(words)
                 if word in positive or word in negative}
        flips = Counter()
        for i, word in enumerate(words):
            if word in negators and moods:
                nearest = min(moods, key=lambda j: (abs(j - i), j))
                if abs(nearest - i) <= 3:
                    flips[nearest] += 1
        score += sum(-vote if flips[i] % 2 else vote
                     for i, vote in moods.items())
    return 'positive' if score > 0 else 'negative' if score < 0 else 'neutral'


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
                      'ة': 'ہ', 'ۀ': 'ہ', '\u2066': '', '\u2067': '', '\u2068': '', '\u2069': '',
                      '\u202a': '', '\u202b': '', '\u202c': '', '\ufeff': '',
                      '\u200c': '', '\u200d': '', '\u200e': '', '\u200f': ''})


def normalize(text):
    """Fold compatibility forms, case, common Urdu variants and vowel marks."""
    if not isinstance(text, str):
        raise TypeError('expected a string')
    text = ud.normalize('NFKC', text).casefold().translate(FOLD)
    return ''.join(c for c in text if not (ud.category(c).startswith('M')
                   and 'ARABIC' in ud.name(c, '')))


# Conservative word aliases: do not collapse arbitrary repeated Latin letters.
ROMAN_WORDS = {
    'ap': 'aap', 'aap': 'aap', 'mein': 'main', 'mai': 'main',
    'mujhey': 'mujhe', 'mujhay': 'mujhe', 'mje': 'mujhe',
    'nhi': 'nahi', 'nahin': 'nahi', 'han': 'haan',
    'kyun': 'kyon', 'kyu': 'kyon', 'q': 'kyon',
    'kesay': 'kaise', 'kaisey': 'kaise', 'kese': 'kaise',
    'btao': 'batao', 'bataiye': 'bataye', 'plz': 'please',
    'kr': 'kar', 'kro': 'karo', 'kren': 'karen',
}
ROMAN_URDU = {
    'aap': 'آپ', 'main': 'میں', 'mujhe': 'مجھے', 'nahi': 'نہیں',
    'haan': 'ہاں', 'kyon': 'کیوں', 'kaise': 'کیسے', 'batao': 'بتاؤ',
    'bataye': 'بتائیں', 'please': 'پلیز', 'kar': 'کر', 'karo': 'کرو',
    'karen': 'کریں', 'hai': 'ہے', 'hain': 'ہیں', 'ho': 'ہو',
    'hun': 'ہوں', 'hoon': 'ہوں', 'tum': 'تم', 'ye': 'یہ', 'yeh': 'یہ',
    'woh': 'وہ', 'wo': 'وہ', 'aur': 'اور', 'ka': 'کا', 'ki': 'کی',
    'ke': 'کے', 'ko': 'کو', 'se': 'سے', 'par': 'پر', 'kahan': 'کہاں',
    'kab': 'کب', 'kaun': 'کون', 'kitna': 'کتنا', 'likho': 'لکھو',
    'khol': 'کھول', 'kholo': 'کھولو', 'padho': 'پڑھو', 'bhejo': 'بھیجو',
    'chalao': 'چلاؤ', 'band': 'بند', 'kijiye': 'کیجیے', 'do': 'دو',
    'mujh': 'مجھ', 'acha': 'اچھا', 'achha': 'اچھا', 'theek': 'ٹھیک',
}
for _group in ALIASES:
    _urdu = next((w for w in _group if any('ARABIC' in ud.name(c, '')
                                         for c in w)), None)
    if _urdu:
        for _word in _group:
            if _word.isascii():
                ROMAN_URDU[_word] = _urdu


def normalize_roman(text):
    """Canonicalize known Roman spellings, retaining punctuation and unknown words."""
    return re.sub(r'[a-z]+', lambda m: ROMAN_WORDS.get(m[0], m[0]), normalize(text))


def detect_script(text):
    """Script hint, not language ID; Arabic letters need not actually be Urdu."""
    scripts = set()
    for c in normalize(text):
        if ud.category(c).startswith('L'):
            name = ud.name(c, '')
            scripts.add(next((label for prefix, label in
                             (('LATIN', 'roman'), ('ARABIC', 'urdu'),
                              ('DEVANAGARI', 'devanagari'))
                             if name.startswith(prefix)), 'other'))
    return next(iter(scripts)) if len(scripts) == 1 else 'mixed' if scripts else 'unknown'


def _language_confidence(text):
    """Return uncalibrated lexical/script evidence, never a probability."""
    normalized = normalize_roman(text)
    letters = [c for c in normalized if ud.category(c).startswith('L')]
    if not letters:
        return {'language': 'unknown', 'confidence': 0.0}
    arabic = sum(ud.name(c, '').startswith('ARABIC') for c in letters)
    if arabic / len(letters) >= 0.6:
        # Arabic script is shared by several languages: label the script only.
        return {'language': 'urdu-script',
                'confidence': round(0.8 * arabic / len(letters), 3)}
    english = set(('the is are am you your this that these those hello world '
                   'hello thanks thank good morning evening how what where '
                   'when why with for from have has was were will would '
                   'could should can not yes no it its an and of to in '
                   'please open close read write file book water today '
                   'tomorrow weather my we they she he').split())
    # Shared English words must not become Roman Urdu evidence merely because
    # they also occur in the transliteration dictionary (main, do, band, ...).
    roman = (set(ROMAN_URDU) | set(('kya kia mera meri mere tumhara tumhari '
                                  'hum ham aaj kal bahut bohat shukriya '
                                  'salam salaam namaste dost chahiye').split()))
    roman -= english | {'main', 'do', 'band', 'me', 'us', 'hi', 'or', 'so', 'par', 'se'}
    words = tokens(normalized)
    r = sum(w in roman for w in words)
    e = sum(w in english for w in words)
    recognized = r + e
    latin = sum(ud.name(c, '').startswith('LATIN') for c in letters)
    if not recognized or latin / len(letters) < 0.6 or r == e:
        return {'language': 'unknown', 'confidence': 0.0}
    winner = max(r, e)
    coverage = winner / max(len(words), 1)
    margin = abs(r - e) / recognized
    # One-word fragments stay weak; repetitions cannot create high confidence.
    distinct = len({w for w in words if w in (roman if r > e else english)})
    confidence = min(0.95, 0.35 + 0.4 * coverage * margin
                     + 0.05 * min(distinct, 4)) * latin / len(letters)
    return {'language': 'roman-hinglish-urdu' if r > e else 'english',
            'confidence': round(confidence, 3)}


def detect_language(text, with_confidence=False):
    """Language hint; opt into V6 evidence with with_confidence=True.

    Default string results preserve the V2 API and analyze/integration output.
    Opt-in returns {language, confidence}; confidence is an uncalibrated score
    in [0, 1], not statistical certainty. Unsupported/ambiguous text abstains.
    Roman Hindi/Urdu are grouped, not distinguished. Non-strings raise TypeError.
    """
    if not isinstance(with_confidence, bool):
        raise TypeError('with_confidence must be a bool')
    if with_confidence:
        return _language_confidence(text)
    script = detect_script(text)
    if script == 'urdu':
        return 'urdu-script'
    if script == 'devanagari':
        return 'devanagari'
    words = tokens(normalize_roman(text))
    if any(w in ROMAN_URDU and w != 'please' for w in words):
        return 'roman-hinglish-urdu' if script == 'roman' else 'mixed'
    return 'mixed' if script == 'mixed' else 'unknown'


# Longest digraph first; a deterministic lossy fallback, not a dictionary/model.
ROMAN_LETTERS = dict(zip('abcdefghijklmnopqrstuvwxyz',
                         'ا ب ک د ے ف گ ہ ی ج ک ل م ن و پ ق ر س ت و و و کس ی ز'.split()))
ROMAN_DIGRAPHS = {'kh': 'خ', 'gh': 'غ', 'sh': 'ش', 'ch': 'چ',
                  'th': 'تھ', 'dh': 'دھ', 'ph': 'پھ', 'bh': 'بھ',
                  'aa': 'ا', 'ee': 'ی', 'ii': 'ی', 'oo': 'و', 'ai': 'ے',
                  'au': 'و', 'zh': 'ژ'}


def transliterate(text, *, mapped_only=False, diacritics=False):
    """Roman se Urdu badlo; default purana lossy fallback rakhta hai.

    diacritics=True sirf teashuda aeraab ke saath mapped mode chunta hai.
    mapped_only=True sirf bari lughat aur ASCII hindse badalta hai. Anjaan
    alfaz, unka case aur faasle mehfooz hain; yeh tarjuma nahin hai.
    Misal: transliterate('kitab 123', mapped_only=True) -> 'کتاب ۱۲۳'.
    """
    if mapped_only or diacritics:
        return _mapped_conversion(text, True, diacritics=diacritics)
    def word(match):
        value = match[0]
        if value in ROMAN_URDU:
            return ROMAN_URDU[value]
        out, i = [], 0
        while i < len(value):
            pair = value[i:i + 2]
            if pair in ROMAN_DIGRAPHS:
                out.append(ROMAN_DIGRAPHS[pair])
                i += 2
            else:
                out.append(ROMAN_LETTERS[value[i]])
                i += 1
        return ''.join(out)
    return re.sub(r'[a-z]+', word, normalize_roman(text))


def detect_intent(text):
    """Return sawal, command or statement. Questions take precedence.

    Punctuation/questions are heuristic; fragments default to statement.
    Quoted speech, negation and indirect requests need contextual understanding.
    """
    normalized = normalize_roman(text)
    words = tokens(normalized)
    questions = {'kya', 'kia', 'kyon', 'kaise', 'kaisa', 'kahan', 'kab',
                 'kaun', 'kitna', 'what', 'why', 'how', 'where', 'when',
                 'کیا', 'کیوں', 'کیسے', 'کیسا', 'کہاں', 'کب', 'کون', 'کتنا',
                 'क्या', 'कैसे', 'कहाँ', 'कब', 'कौन'}
    commands = {'karo', 'karen', 'batao', 'bataye', 'likho', 'kholo',
                'padho', 'bhejo', 'chalao', 'kijiye', 'please',
                'بتاؤ', 'بتائیں', 'کرو', 'کریں', 'لکھو', 'کھولو', 'بھیجو',
                'करो', 'बताओ', 'लिखो', 'खोलो'}
    if '?' in normalized or '؟' in normalized or (words and words[0] in questions):
        return 'sawal'
    if any(w in commands for w in words):
        return 'command'
    return 'statement'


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


def _legacy_romanize(text):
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


# Explicit whole-word readings recover vowels which Urdu normally omits.
# First spelling wins where the forward table contains Roman synonyms.
URDU_ROMAN = {}
for _roman, _script in ROMAN_URDU.items():
    URDU_ROMAN.setdefault(normalize(_script), _roman)
URDU_ROMAN.update({'اچھا': 'achha', 'ہوں': 'hoon', 'یہ': 'yeh', 'وہ': 'woh',
                   'نہیں': 'nahi', 'کھانا': 'khana', 'سلام': 'salam',
                   'خوش': 'khush', 'خراب': 'kharab', 'برا': 'bura'})
URDU_ASPIRATES = {'بھ': 'bh', 'پھ': 'ph', 'تھ': 'th', 'ٹھ': 'th',
                  'جھ': 'jh', 'چھ': 'chh', 'دھ': 'dh', 'ڈھ': 'dh',
                  'ڑھ': 'rh', 'کھ': 'kh', 'گھ': 'gh'}


def romanize(text, *, mapped_only=False, diacritics=False):
    """Urdu se Roman badlo; default purana lossy fallback rakhta hai.

    mapped_only=True sirf bari lughat aur Urdu hindse badalta hai. Anjaan
    alfaz aur faasle mehfooz hain. Khali input khali; ghair-string TypeError.
    Misal: romanize('کتاب ۱۲۳', mapped_only=True) -> 'kitab 123'.
    """
    if mapped_only or diacritics:
        return _mapped_conversion(text, False, diacritics=diacritics)
    if not isinstance(text, str):
        raise TypeError('expected a string')

    def word(match):
        value = normalize(match[0])
        if value in URDU_ROMAN:
            return URDU_ROMAN[value]
        out, i = [], 0
        while i < len(value):
            pair = value[i:i + 2]
            if pair in URDU_ASPIRATES:
                out.append(URDU_ASPIRATES[pair])
                i += 2
            else:
                out.append(URDU.get(value[i], value[i]))
                i += 1
        return ''.join(out)

    text = ud.normalize('NFKC', text)
    text = re.sub(r'[\u0620-\u065f\u066e-\u06d3\u06d5-\u06ed\u06fa-\u06ff\u0750-\u077f\u08a0-\u08ff\u200c-\u200f\u202a-\u202c\u2066-\u2069\ufeff]+', word, text)
    return re.sub(r'[\u0900-\u097f]+', lambda m: _legacy_romanize(m[0]), text)



# Sirf opt-in mode ki lughat; purani tables ko tabdeel nahin karte.
MAPPED_ROMAN_URDU = dict(ROMAN_URDU)
MAPPED_ROMAN_URDU.update({
    'kitab': 'کتاب', 'qalam': 'قلم', 'kaghaz': 'کاغذ',
    'darwaza': 'دروازہ', 'khirki': 'کھڑکی', 'kursi': 'کرسی',
    'mez': 'میز', 'kamra': 'کمرہ', 'makan': 'مکان',
    'shehar': 'شہر', 'gaon': 'گاؤں', 'rasta': 'راستہ',
    'safar': 'سفر', 'musafir': 'مسافر', 'manzil': 'منزل',
    'subah': 'صبح', 'shaam': 'شام', 'raat': 'رات',
    'dopahar': 'دوپہر', 'waqt': 'وقت', 'lamha': 'لمحہ',
    'hafta': 'ہفتہ', 'mahina': 'مہینہ', 'saal': 'سال',
    'suraj': 'سورج', 'chand': 'چاند', 'sitara': 'ستارہ',
    'aasman': 'آسمان', 'zameen': 'زمین', 'badal': 'بادل',
    'barish': 'بارش', 'hawa': 'ہوا', 'dhoop': 'دھوپ',
    'darakht': 'درخت', 'phool': 'پھول', 'patta': 'پتہ',
    'darya': 'دریا', 'samandar': 'سمندر', 'pahar': 'پہاڑ',
    'roti': 'روٹی', 'chawal': 'چاول', 'doodh': 'دودھ',
    'chai': 'چائے', 'namak': 'نمک', 'cheeni': 'چینی',
    'dost': 'دوست', 'dosti': 'دوستی', 'mehmaan': 'مہمان',
    'ustad': 'استاد', 'talib': 'طالب', 'sabaq': 'سبق',
    'sawal': 'سوال', 'jawab': 'جواب', 'ilm': 'علم',
    'zuban': 'زبان', 'lafz': 'لفظ', 'jumla': 'جملہ',
    'kahani': 'کہانی', 'khabar': 'خبر', 'akhbar': 'اخبار',
    'madad': 'مدد', 'mehnat': 'محنت', 'umeed': 'امید',
    'khushi': 'خوشی', 'gham': 'غم', 'sukoon': 'سکون',
    'sehat': 'صحت', 'dawa': 'دوا', 'bimar': 'بیمار',
    'bazaar': 'بازار', 'dukan': 'دکان', 'qeemat': 'قیمت',
    'sasta': 'سستا', 'mehnga': 'مہنگا', 'paisa': 'پیسہ',
    'naya': 'نیا', 'purana': 'پرانا', 'chhota': 'چھوٹا',
    'bara': 'بڑا', 'saaf': 'صاف', 'ganda': 'گندا',
    'tez': 'تیز', 'ahista': 'آہستہ', 'qareeb': 'قریب',
    'door': 'دور', 'andar': 'اندر', 'bahar': 'باہر',
    'upar': 'اوپر', 'neeche': 'نیچے', 'pehle': 'پہلے',
    'baad': 'بعد', 'hamesha': 'ہمیشہ', 'kabhi': 'کبھی',
    'zaroor': 'ضرور', 'shayad': 'شاید', 'shukriya': 'شکریہ',
})
# V3 ki izafi lughat sirf opt-in conversion mein istemal hoti hai.
MAPPED_ROMAN_URDU.update({
    'mohabbat': 'محبت', 'zindagi': 'زندگی', 'khwab': 'خواب',
    'khayal': 'خیال', 'yaad': 'یاد', 'dil': 'دل', 'aankh': 'آنکھ',
    'haath': 'ہاتھ', 'paon': 'پاؤں', 'sar': 'سر', 'chehra': 'چہرہ',
    'bachcha': 'بچہ', 'bachche': 'بچے', 'walid': 'والد', 'walida': 'والدہ',
    'bhai': 'بھائی', 'behen': 'بہن', 'beti': 'بیٹی', 'beta': 'بیٹا',
    'khandan': 'خاندان', 'rishta': 'رشتہ', 'insaan': 'انسان',
    'kitabein': 'کتابیں', 'maktab': 'مکتب', 'dars': 'درس',
    'talim': 'تعلیم', 'taleem': 'تعلیم', 'imtihaan': 'امتحان',
    'safha': 'صفحہ', 'harf': 'حرف', 'maani': 'معنی', 'tarjuma': 'ترجمہ',
    'khana': 'کھانا', 'nashta': 'ناشتہ', 'sabzi': 'سبزی', 'phal': 'پھل',
    'seb': 'سیب', 'aam': 'آم', 'gosht': 'گوشت', 'anda': 'انڈا',
    'machhli': 'مچھلی', 'mirch': 'مرچ', 'tel': 'تیل', 'aata': 'آٹا',
    'daal': 'دال', 'plate': 'پلیٹ', 'chamach': 'چمچ',
    'hospital': 'ہسپتال', 'doctor': 'ڈاکٹر', 'mareez': 'مریض',
    'ilaaj': 'علاج', 'bukhar': 'بخار', 'dard': 'درد', 'aaram': 'آرام',
    'zaroorat': 'ضرورت', 'ijazat': 'اجازت', 'maafi': 'معافی',
    'mubarak': 'مبارک', 'khair': 'خیر', 'khuda': 'خدا', 'hafiz': 'حافظ',
    'alaikum': 'علیکم', 'wazahat': 'وضاحت', 'misaal': 'مثال',
    'mashwara': 'مشورہ', 'faisla': 'فیصلہ', 'zimmedari': 'ذمہ داری',
    'kaam': 'کام', 'aaj': 'آج', 'kal': 'کل', 'phir': 'پھر',
})
# Lambi ibarat pehle milti hai; sirf darmiyani space/tab qabool hain.
MAPPED_PHRASES = {
    'aap kaise hain': 'آپ کیسے ہیں',
    'kaise ho': 'کیسے ہو', 'kya haal hai': 'کیا حال ہے',
    'khuda hafiz': 'خدا حافظ', 'assalam alaikum': 'السلام علیکم',
    'bohat shukriya': 'بہت شکریہ', 'phir milenge': 'پھر ملیں گے',
}
# Teashuda aeraab hi lagao; anjaan lafz par koi andaza nahin.
MAPPED_DIACRITICS = {
    'کتاب': 'کِتاب', 'قلم': 'قَلَم', 'علم': 'عِلْم',
    'محبت': 'مُحَبَّت', 'خدا': 'خُدا', 'شکریہ': 'شُکْرِیہ',
    'صبح': 'صُبْح', 'دل': 'دِل', 'تم': 'تُم', 'خوشی': 'خُوشی',
}

MAPPED_URDU_ROMAN = dict(URDU_ROMAN)
for _roman, _script in MAPPED_ROMAN_URDU.items():
    MAPPED_URDU_ROMAN.setdefault(normalize(_script), _roman)


def _mapped_conversion(text, to_urdu, *, diacritics=False):
    """Lughat, lambi ibarat aur hindse badlo; anjaan matn mehfooz rakho.

    Roman ka case nazarandaz aur Urdu ke aeraab normalize hote hain.
    Ibarat sirf space/tab par milti hai, punctuation ya newline par nahin.
    Pehle sab se lambi ibarat milti hai. Barabar lafzon wali ibarat ke
    faasle asal rehte hain; warna lughat ka teashuda faasla aata hai.
    diacritics=True mapped mode chunta hai aur sirf maloom Urdu alfaz par
    teashuda zer, zabar, pesh, sukoon aur shadda lagata hai. Yeh aam
    vocalizer ya tarjuma nahin. Default aeraab nahin lagata; purane
    be-flag APIs waise hi rehte hain. Ghair-string par TypeError hai.
    """
    if not isinstance(text, str):
        raise TypeError('expected a string')
    table = MAPPED_ROMAN_URDU if to_urdu else MAPPED_URDU_ROMAN
    key = str.casefold if to_urdu else normalize
    phrases = (MAPPED_PHRASES if to_urdu else
               {normalize(v): k for k, v in MAPPED_PHRASES.items()})
    # Har lafz aur har separator alag rakho taake formatting na kho jaye.
    parts, word = [], []
    for char in text:
        if ud.category(char)[0] in 'LMN' or char == '_':
            word.append(char)
        else:
            if word:
                parts.append(''.join(word))
                word = []
            parts.append(char)
    if word:
        parts.append(''.join(word))
    patterns = sorted(((k.split(), v) for k, v in phrases.items()),
                      key=lambda pair: len(pair[0]), reverse=True)
    out, i = [], 0
    while i < len(parts):
        found = False
        for words, replacement in patterns:
            j, gaps = i, []
            for n, expected in enumerate(words):
                if j >= len(parts) or key(parts[j]) != expected:
                    break
                j += 1
                if n < len(words) - 1:
                    gap = ''
                    while j < len(parts) and parts[j] in (' ', '\t'):
                        gap += parts[j]
                        j += 1
                    if not gap:
                        break
                    gaps.append(gap)
            else:
                targets = replacement.split()
                if len(targets) == len(words):
                    replacement = targets[0] + ''.join(
                        gap + target for gap, target in zip(gaps, targets[1:]))
                out.append(replacement)
                i, found = j, True
                break
        if not found:
            out.append(table.get(key(parts[i]), parts[i]))
            i += 1
    result = ''.join(out)
    if to_urdu and diacritics:
        result = re.sub(r'[\u0620-\u065f\u066e-\u06d3]+',
                        lambda m: MAPPED_DIACRITICS.get(normalize(m[0]), m[0]), result)
    source, target = ('0123456789', '۰۱۲۳۴۵۶۷۸۹')
    if not to_urdu:
        source, target = target, source
    return result.translate(str.maketrans(source, target))


def _key(word):
    for group in ALIASES:
        if word in group:
            return group[0]
    return _legacy_romanize(word)


def fill_template(template, values):
    """Fill simple {name} fields once; return text, ignoring unused values.

    template must be str and values a dict. Used values are converted with str.
    Names must be identifiers (case-sensitive); {{ and }} mean literal braces.
    Missing names raise KeyError. Broken braces, positional fields, attribute/
    index access, conversions and format specs raise ValueError. No evaluation,
    recursive substitution or implicit cleaning; values are never modified.
    """
    from string import Formatter
    if not isinstance(template, str):
        raise TypeError('template must be a string')
    if not isinstance(values, dict):
        raise TypeError('values must be a dict')
    parts = list(Formatter().parse(template))
    for _, name, spec, conversion in parts:
        if name is not None:
            if not name.isidentifier() or spec or conversion is not None:
                raise ValueError('only simple named placeholders are supported')
            if name not in values:
                raise KeyError(name)
    return ''.join(literal + (str(values[name]) if name is not None else '')
                   for literal, name, _, _ in parts)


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
            'scripts': dict(counts), 'romanized': _legacy_romanize(text),
            'normalized': normalize_roman(text), 'script': detect_script(text),
            'language_hint': detect_language(text), 'urdu': transliterate(text),
            'intent': detect_intent(text), 'sentiment': detect_sentiment(text)}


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
    # V3: ibarat, naye alfaz, aeraab aur purane defaults ke alag cases.
    assert transliterate('KAISE  ho?', mapped_only=True) == 'کیسے  ہو?'
    assert romanize('کیسے\tہو؟', mapped_only=True) == 'kaise\tho؟'
    assert transliterate('aap kaise hain', mapped_only=True) == 'آپ کیسے ہیں'
    assert romanize('پھر ملیں گے', mapped_only=True) == 'phir milenge'
    assert transliterate('phir milenge', mapped_only=True) == 'پھر ملیں گے'
    assert transliterate('phir, milenge', mapped_only=True) == 'پھر, milenge'
    assert transliterate('phir\nmilenge', mapped_only=True) == 'پھر\nmilenge'
    assert transliterate('xphir milenge_foo', mapped_only=True) == 'xphir milenge_foo'
    assert transliterate('mohabbat zindagi imtihaan', mapped_only=True) == 'محبت زندگی امتحان'
    assert romanize('محبت زندگی امتحان', mapped_only=True) == 'mohabbat zindagi imtihaan'
    assert transliterate('qalam ilm dil', diacritics=True) == 'قَلَم عِلْم دِل'
    assert transliterate('kitab mohabbat', mapped_only=True, diacritics=True) == 'کِتاب مُحَبَّت'
    assert romanize('کِتاب مُحَبَّت', diacritics=True) == 'kitab mohabbat'
    assert transliterate('qalam ilm dil', mapped_only=True) == 'قلم علم دل'
    assert transliterate('Unknown_foo 123!', diacritics=True) == 'Unknown_foo ۱۲۳!'
    for fn in (transliterate, romanize):
        for sample in ('Kya haal hai?', 'کھانا', 'Xyz 123', ''):
            assert fn(sample) == fn(sample, diacritics=False)
        assert fn('', diacritics=True) == ''
        for bad in (None, 7, [], {}):
            try:
                fn(bad, diacritics=True)
            except TypeError:
                pass
            else:
                raise AssertionError('aeraab mode ghair-string qabool hua')
    # Naye mode ki lughat, hindse, anjaan alfaz aur purane defaults jaancho.
    assert transliterate('Kitab qalam darwaza', mapped_only=True) == 'کتاب قلم دروازہ'
    assert romanize('کتاب قلم دروازہ', mapped_only=True) == 'kitab qalam darwaza'
    assert transliterate('0123456789', mapped_only=True) == '۰۱۲۳۴۵۶۷۸۹'
    assert romanize('۰۱۲۳۴۵۶۷۸۹', mapped_only=True) == '0123456789'
    assert transliterate('kitab 123 + ۴۵', mapped_only=True) == 'کتاب ۱۲۳ + ۴۵'
    assert romanize('کتاب ۱۲۳ + 45', mapped_only=True) == 'kitab 123 + 45'
    for fn in (romanize, transliterate):
        assert fn('', mapped_only=True) == ''
        assert fn('XyZ_foo CAFÉ अज्ञात ژژژِّ!  \n', mapped_only=True) == 'XyZ_foo CAFÉ अज्ञात ژژژِّ!  \n'
        for bad in (None, 1, [], {}, b'text'):
            try:
                fn(bad, mapped_only=True)
            except TypeError:
                pass
            else:
                raise AssertionError('mapped-only ghair-string qabool hua')
        for sample in ('Kya haal hai?', 'کھانا', 'Xyz 123', 'کتاب ۱۲۳', ''):
            assert fn(sample) == fn(sample, mapped_only=False)
    assert romanize('کھانا') == 'khana'
    assert transliterate('Kya haal hai?') == transliterate('Kya haal hai?', mapped_only=False)
    import contextlib
    import io
    for command, sample, expected in (
            ('romanize', 'کتاب ۱۲۳', 'kitab 123'),
            ('transliterate', 'kitab 123', 'کتاب ۱۲۳')):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            main([command, '--mapped-only', sample])
        assert json.loads(output.getvalue()) == expected
    for command, sample, expected in (
            ('transliterate', 'qalam ilm', 'قَلَم عِلْم'),
            ('romanize', 'قَلَم عِلْم', 'qalam ilm')):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            main([command, '--diacritics', sample])
        assert json.loads(output.getvalue()) == expected
    print('Vazir language mapped v3 selftests PASS')
    assert detect_mixed_language('aaj meeting hai') == {
        'mixed': True, 'roman_urdu_words': 2, 'english_words': 1, 'unknown_words': 0}
    assert detect_mixed_language('  AAJ\t MEETING\n hai!')['mixed'] is True
    assert detect_mixed_language('hello duniya')['mixed'] is True
    assert detect_mixed_language('aaj aaj meeting')['roman_urdu_words'] == 2
    assert detect_mixed_language('hello world')['mixed'] is False
    assert detect_mixed_language('aaj kal')['mixed'] is False
    assert detect_mixed_language('سلام meeting')['mixed'] is False
    assert detect_mixed_language('سلام meeting')['unknown_words'] == 1
    assert detect_mixed_language('aaj mee...')['mixed'] is False
    assert detect_mixed_language('main to is')['unknown_words'] == 3
    assert detect_mixed_language('') == detect_mixed_language('۱۲۳ !!!')
    assert detect_mixed_language('')['mixed'] is False
    for sample in ('aaj meeting hai', 'سلام دنیا', 'hello world', ''):
        old_functions = (analyze, transliterate, romanize, detect_intent,
                         detect_sentiment, sentiment_score, detect_language,
                         clean_text, redact, tone_check, fix_typos, simplify,
                         shorten, expand, title)
        before = [fn(sample) for fn in old_functions]
        for fn in (sentences, word_frequency, stem, ngrams, readability,
                   tokenize, normalize_spelling, formality, is_question,
                   dedupe_sentences, detect_mixed_language):
            fn(sample)
        assert [fn(sample) for fn in old_functions] == before
        assert fill_template('{text}', {'text': sample}) == sample
    for bad in (None, 1, True, b'text', [], {}):
        try:
            detect_mixed_language(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('v27 invalid input accepted')
    import contextlib
    import io
    for sample in ('', 'Aaj ka din acha hai?'):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            main(['detect-mixed-language', sample])
        assert json.loads(output.getvalue()) == detect_mixed_language(sample)
    with contextlib.redirect_stderr(io.StringIO()):
        try:
            main(['detect-mixed-language'])
        except SystemExit as exc:
            assert exc.code != 0
        else:
            raise AssertionError('missing CLI input accepted')

    assert dedupe_sentences('Salam! salam. Kal milo.') == ['Salam!', 'Kal milo.']
    assert dedupe_sentences('  Aaj\t milo!\n AAJ milo.') == ['Aaj milo!']
    assert dedupe_sentences('سلام دنیا۔ سلام دنیا!') == ['سلام دنیا۔']
    assert dedupe_sentences('Ready? ready. READY؟') == ['Ready?', 'ready.']
    assert dedupe_sentences('jao. mat jao.') == ['jao.', 'mat jao.']
    assert dedupe_sentences('adhura\nadhura') == ['adhura']
    assert dedupe_sentences('۱۲۳ !!!') == []
    assert dedupe_sentences('') == []
    sample = 'Salam. salam! Kal.'
    once = dedupe_sentences(sample)
    assert dedupe_sentences(' '.join(once)) == once
    for bad in (None, 1, True, b'text', [], {}):
        try:
            dedupe_sentences(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('v26 invalid input accepted')
    import contextlib
    import io
    for sample in ('', 'Aaj ka din acha hai?'):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            main(['dedupe-sentences', sample])
        assert json.loads(output.getvalue()) == dedupe_sentences(sample)
    with contextlib.redirect_stderr(io.StringIO()):
        try:
            main(['dedupe-sentences'])
        except SystemExit as exc:
            assert exc.code != 0
        else:
            raise AssertionError('missing CLI input accepted')

    assert is_question('Aap kahan hain') is True
    assert is_question('KYA\t haal\n hai') is True
    assert is_question('آپ کیسے ہیں؟') is True
    assert is_question('आप कहाँ हैं') is True
    assert is_question('Where is the book') is True
    assert is_question('chai?') is True
    assert is_question('؟') is True
    assert is_question('kya...') is True
    assert is_question('Aaj acha din hai.') is False
    assert is_question('somewhere showroom') is False
    assert is_question('') is False
    assert is_question('!!!') is False
    for bad in (None, 1, True, b'text', [], {}):
        try:
            is_question(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('v25 invalid input accepted')
    import contextlib
    import io
    for sample in ('', 'Aaj ka din acha hai?'):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            main(['is-question', sample])
        assert json.loads(output.getvalue()) == is_question(sample)
    with contextlib.redirect_stderr(io.StringIO()):
        try:
            main(['is-question'])
        except SystemExit as exc:
            assert exc.code != 0
        else:
            raise AssertionError('missing CLI input accepted')

    assert formality('aap kaise hain') == 'formal'
    assert formality('Tu idhar aa') == 'intimate'
    assert formality('  TUM!\n tumhara') == 'familiar'
    assert formality('آپ کیسے ہیں؟') == 'formal'
    assert formality('तू कैसा है') == 'intimate'
    assert formality('تُو') == 'intimate'
    assert formality('تو') == 'neutral'
    assert formality('aap aur tum') == 'mixed'
    assert formality('aap...') == 'formal'
    assert formality('tumult aapartment') == 'neutral'
    assert formality('') == 'neutral'
    assert formality('!!!') == 'neutral'
    for bad in (None, 1, True, b'text', [], {}):
        try:
            formality(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('v24 invalid input accepted')
    import contextlib
    import io
    for sample in ('', 'Aaj ka din acha hai?'):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            main(['formality', sample])
        assert json.loads(output.getvalue()) == formality(sample)
    with contextlib.redirect_stderr(io.StringIO()):
        try:
            main(['formality'])
        except SystemExit as exc:
            assert exc.code != 0
        else:
            raise AssertionError('missing CLI input accepted')

    assert normalize_spelling('aa h nhi acha') == 'a he nahi achha'
    assert normalize_spelling('  AA\t Hy!\n accha') == '  A\t Hai!\n achha'
    assert normalize_spelling('a he hai nahi achha') == 'a he hai nahi achha'
    assert normalize_spelling('aap khabar hmmm') == 'aap khabar hmmm'
    assert normalize_spelling('سلام है') == 'سلام है'
    assert normalize_spelling('h\u0301') == 'h\u0301'
    assert normalize_spelling("h's") == "h's"
    assert normalize_spelling('adhura h...') == 'adhura he...'
    assert normalize_spelling('') == ''
    sample = 'aa H hy NHI accha'
    assert normalize_spelling(normalize_spelling(sample)) == normalize_spelling(sample)
    for bad in (None, 1, True, b'text', [], {}):
        try:
            normalize_spelling(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('v23 invalid input accepted')
    import contextlib
    import io
    for sample in ('', 'Aaj ka din acha hai?'):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            main(['normalize-spelling', sample])
        assert json.loads(output.getvalue()) == normalize_spelling(sample)
    with contextlib.redirect_stderr(io.StringIO()):
        try:
            main(['normalize-spelling'])
        except SystemExit as exc:
            assert exc.code != 0
        else:
            raise AssertionError('missing CLI input accepted')

    assert tokenize('Aap kaise hain?') == ['Aap', 'kaise', 'hain']
    assert tokenize("  'Salam'\t aap-ka\n don't 🙂 ۱۲۳") == ['Salam', 'aap', 'ka', "don't", '۱۲۳']
    assert tokenize('آپ کیسے ہیں؟') == ['آپ', 'کیسے', 'ہیں']
    assert tokenize('کتابوں پر اِعراب') == ['کتابوں', 'پر', 'اِعراب']
    assert tokenize('kaise...') == ['kaise']
    assert tokenize('e\u0301') == ['é']
    assert tokenize('') == []
    assert tokenize('?! 🙂') == []
    for bad in (None, 1, True, b'text', [], {}):
        try:
            tokenize(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('v22 invalid input accepted')
    import contextlib
    import io
    for sample in ('', 'Aaj ka din acha hai?'):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            main(['tokenize', sample])
        assert json.loads(output.getvalue()) == tokenize(sample)
    with contextlib.redirect_stderr(io.StringIO()):
        try:
            main(['tokenize'])
        except SystemExit as exc:
            assert exc.code != 0
        else:
            raise AssertionError('missing CLI input accepted')

    assert readability('Aaj din acha hai.')['label'] == 'easy'
    assert readability('  Aaj\t din!\n Kal din?')['sentences'] == 2
    assert readability('سلام دنیا۔')['words'] == 2
    assert readability('adhura')['sentences'] == 1
    assert readability('') == readability('۱۲۳ !!!')
    assert readability('')['label'] == 'unknown'
    assert readability('cat. dog.')['score'] > readability('cat dog')['score']
    assert readability(' '.join(['internationalization'] * 100))['score'] == 0.0
    assert 0 <= readability('چھوٹی بات')['score'] <= 100
    for bad in (None, 1, True, b'text', [], {}):
        try:
            readability(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('v21 invalid input accepted')
    import contextlib
    import io
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        main(['readability', ''])
    assert json.loads(output.getvalue()) == readability('')
    with contextlib.redirect_stderr(io.StringIO()):
        try:
            main(['readability'])
        except SystemExit as exc:
            assert exc.code != 0
        else:
            raise AssertionError('missing CLI input accepted')

    assert ngrams('aaj kal aaj kal') == {'aaj kal': 2, 'kal aaj': 1}
    assert ngrams('  Aaj\t kal!\n Aaj kal') == {'aaj kal': 2}
    assert ngrams('سلام دنیا۔ سلام دنیا') == {'سلام دنیا': 2}
    assert ngrams('aaj. kal') == {}
    assert ngrams('adhura') == {}
    assert ngrams('a b c', 3) == {'a b c': 1}
    assert ngrams('') == {}
    for invalid in (0, 6, -1):
        try:
            ngrams('a b', invalid)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid n accepted')
    for invalid in (True, 2.0, '2', None):
        try:
            ngrams('a b', invalid)
        except TypeError:
            pass
        else:
            raise AssertionError('non-integer n accepted')
    for bad in (None, 1, True, b'text', [], {}):
        try:
            ngrams(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('v20 invalid input accepted')
    import contextlib
    import io
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        main(['ngrams', ''])
    assert json.loads(output.getvalue()) == ngrams('')
    with contextlib.redirect_stderr(io.StringIO()):
        try:
            main(['ngrams'])
        except SystemExit as exc:
            assert exc.code != 0
        else:
            raise AssertionError('missing CLI input accepted')

    assert stem('کتابوں') == 'کتاب'
    assert stem('किताबों') == 'किताब'
    assert stem('  KITABAIN  ') == 'kitab'
    assert stem('کتاب') == 'کتاب'
    assert stem('adhur') == 'adhur'
    assert stem('do lafz') == 'do lafz'
    assert stem('on') == 'on'
    assert stem('!!!') == '!!!'
    assert stem('') == ''
    for bad in (None, 1, True, b'text', [], {}):
        try:
            stem(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('v19 invalid input accepted')
    import contextlib
    import io
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        main(['stem', ''])
    assert json.loads(output.getvalue()) == stem('')
    with contextlib.redirect_stderr(io.StringIO()):
        try:
            main(['stem'])
        except SystemExit as exc:
            assert exc.code != 0
        else:
            raise AssertionError('missing CLI input accepted')

    assert word_frequency('Kitab kitab! kal') == {'kitab': 2, 'kal': 1}
    assert word_frequency('  سلام، سلام!\n') == {'سلام': 2}
    assert word_frequency('kitab adhuri') == {'kitab': 1, 'adhuri': 1}
    assert word_frequency('۱۲۳ !!!') == {}
    assert word_frequency('') == {}
    for bad in (None, 1, True, b'text', [], {}):
        try:
            word_frequency(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('v18 invalid input accepted')
    import contextlib
    import io
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        main(['word-frequency', ''])
    assert json.loads(output.getvalue()) == word_frequency('')
    with contextlib.redirect_stderr(io.StringIO()):
        try:
            main(['word-frequency'])
        except SystemExit as exc:
            assert exc.code != 0
        else:
            raise AssertionError('missing CLI input accepted')

    assert sentences('Salam! Kya haal hai?') == ['Salam!', 'Kya haal hai?']
    assert sentences('سلام۔ آپ کیسے ہیں؟') == ['سلام۔', 'آپ کیسے ہیں؟']
    assert sentences('  Aaj\t mausam\n acha...  kal') == ['Aaj mausam', 'acha...', 'kal']
    assert sentences('Price 3.14 hai.') == ['Price 3.14 hai.']
    assert sentences('adhura') == ['adhura']
    assert sentences(' !!! ۱۲۳ ') == []
    assert sentences('') == []
    for bad in (None, 1, True, b'text', [], {}):
        try:
            sentences(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('v17 invalid input accepted')

    # V16: normal, messy, incomplete, multilingual and failure paths.
    title_cases = (
        ('The school library needs new books for children',
         'school library needs new books children'),
        ('Aaj hum school ki taleem par baat karenge.',
         'Aaj school taleem baat karenge'),
        ('ہم بچوں کی تعلیم کے لیے نئی کتابیں لائیں گے',
         'بچوں تعلیم لیے نئی کتابیں لائیں'),
        ('  School,\t library   books! 🙂 ', 'School library books'),
        ('کتابوں پر اِعراب', 'کتابوں اِعراب'),
        ('School library', 'School library'),
        ('', ''), (' \t\n', ''), ('!!! 🙂 ۔ ؟', ''),
        ('school books...', 'school books'),
        ('School library needs new books students nahi',
         'School library needs new books nahi'),
        ('کتابیں خریدنا نہیں', 'کتابیں خریدنا نہیں'),
        ('Do not close school library', 'Do not close school library'),
        ('the and', 'the and'),
        ('Weather forecast. Library books library books.',
         'Library books library books'),
    )
    legacy = (analyze, transliterate, romanize, detect_intent,
              detect_sentiment, sentiment_score, detect_language, clean_text,
              redact, tone_check, fix_typos, simplify, shorten, expand)
    for text, expected in title_cases:
        before = [fn(text) for fn in legacy]
        assert title(text) == expected, (text, title(text))
        assert len(title(text).split()) <= 6
        assert title(text) == title(text)
        assert [fn(text) for fn in legacy] == before
        assert fill_template('{text}', {'text': text}) == text
        assert 'title' not in analyze(text)
    for bad in (None, 1, True, 1.5, b'text', [], {}):
        try:
            title(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('title must reject non-strings')

    # V15: normal, messy, incomplete, abstention and failure paths.
    expand_cases = (
        ('u plz thx', 'you please thanks'),
        ('pls help u', 'please help you'),
        ('Plz reply, thx.', 'Please reply, thanks.'),
        ('mai u plz', 'mai u plz'),
        ('u par plz', 'u par plz'),
        ('u do thx', 'u do thx'),
        ('  U,\tPLZ reply; Thx!\n', '  YOU,\tPLEASE reply; Thanks!\n'),
        ('plz help u! 🙂', 'please help you! 🙂'),
        ('', ''), ('  \t\n', '  \t\n'), ('pl th...', 'pl th...'),
        ('r ur b4 idk', 'r ur b4 idk'), ('pLz tHx', 'pLz tHx'),
        ('supply thxful u2 plz123', 'supply thxful u2 plz123'),
        ('u-turn thx.invalid plz.txt', 'u-turn thx.invalid plz.txt'),
        ('user_u u', 'user_u u'), ('u = 1', 'u = 1'),
        ('https://example.invalid/u plz', 'https://example.invalid/u plz'),
        ('u@example.invalid thx', 'u@example.invalid thx'),
        ('/tmp/u plz', '/tmp/u plz'), ('"u" plz', '"u" plz'),
        ('kya u kal aao plz', 'kya u kal aao plz'),
        ('plz mujhy batao thx', 'plz mujhy batao thx'),
        ('plz آپ کیسے ہیں thx', 'plz آپ کیسے ہیں thx'),
        ('नमस्ते u', 'नमस्ते u'), ('é u', 'é u'),
    )
    preserved = (analyze, transliterate, romanize, detect_intent,
                 detect_sentiment, sentiment_score, detect_language,
                 clean_text, redact, tone_check, fix_typos, simplify, shorten)
    for text, expected in expand_cases:
        before = [fn(text) for fn in preserved]
        template_before = fill_template('Hi {name}', {'name': text})
        assert expand(text) == expected, (text, expand(text))
        assert expand(expected) == expected
        assert [fn(text) for fn in preserved] == before
        assert fill_template('Hi {name}', {'name': text}) == template_before
        assert 'expand' not in analyze(text)
    for bad in (None, 1, True, 1.5, b'u', [], {}):
        try:
            expand(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('expand must reject non-strings')

    # V14: opt-in shortening, normal/messy/incomplete and failure paths.
    shorten_cases = (
        ('Basically, we need this in order to save time.', 'we need this to save time.'),
        ('Actually, we need this file.', 'we need this file.'),
        ('  Basically,\twe need this in  order\tto save time!\n',
         '  we need this to save time!\n'),
        ('We need this IN ORDER TO SAVE time.', 'We need this TO SAVE time.'),
        ('In order to save time, we need this.', 'To save time, we need this.'),
        ('', ''), ('  \n', '  \n'), ('Basically,', 'Basically,'),
        ('We need this in order to', 'We need this in order to'),
        ('We actually need this file.', 'We actually need this file.'),
        ('This is basically correct.', 'This is basically correct.'),
        ('Actually this is not the file.', 'Actually this is not the file.'),
        ('Basically, aap ko yeh file chahiye', 'Basically, aap ko yeh file chahiye'),
        ('Actually, we need this file kal', 'Actually, we need this file kal'),
        ('یہ فائل اصل میں ضروری ہے۔', 'یہ فائل اصل میں ضروری ہے۔'),
        ('Actually, we need this فائل', 'Actually, we need this فائل'),
        ('Basically, xyz...', 'Basically, xyz...'),
        ('https://example.invalid/in/order/to', 'https://example.invalid/in/order/to'),
        ('We need this in-order-to save time.', 'We need this in-order-to save time.'),
        ('We need this in order to unknown.', 'We need this in order to unknown.'),
        ('We need "in order to save" in this file.', 'We need "in order to save" in this file.'),
    )
    for text, expected in shorten_cases:
        assert shorten(text) == expected, (text, shorten(text))
        assert shorten(expected) == expected
    for bad in (None, 1, True, 1.5, b'Basically,', [], {}):
        try:
            shorten(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('shorten must reject non-strings')

    # V13: normal, messy, incomplete, unchanged-language and failure paths.
    simplify_cases = (
        ('utilize purchase approximately sufficient', 'use buy about enough'),
        ('Utilize PURCHASE! Approximately Sufficient.', 'Use BUY! About Enough.'),
        ('  utilize,\t purchase?!\n', '  use,\t buy?!\n'),
        ('aap mujhe paani dein, kya haal hai?', 'aap mujhe paani dein, kya haal hai?'),
        ('یہ کافی ہے، پانی خریدیں۔', 'یہ کافی ہے، پانی خریدیں۔'),
        ('aap utilize karo؛ یہ purchase ہے', 'aap use karo؛ یہ buy ہے'),
        ('', ''), ('utili purch...', 'utili purch...'),
        ('xyz sesquipedalian purchases utilized', 'xyz sesquipedalian purchases utilized'),
        ('uTiLiZe pUrChAsE', 'uTiLiZe pUrChAsE'),
        ('purchase_id utilize2 repurchase pre-utilize purchase\'s',
         'purchase_id utilize2 repurchase pre-utilize purchase\'s'),
        ('utilizeپانی پانیpurchase utilize\u0301', 'utilizeپانی پانیpurchase utilize\u0301'),
        ('https://example.invalid/purchase purchase@example.invalid /tmp/utilize',
         'https://example.invalid/purchase purchase@example.invalid /tmp/utilize'),
        ('www.purchase.invalid utilize.invalid C:\\purchase',
         'www.purchase.invalid utilize.invalid C:\\purchase'),
        ('🙂 purchase ۱۲۳، sufficient!', '🙂 buy ۱۲۳، enough!'),
    )
    preserved = (analyze, transliterate, romanize, detect_intent,
                 detect_sentiment, sentiment_score, detect_language,
                 clean_text, redact, tone_check, fix_typos)
    for text, expected in simplify_cases:
        before = [fn(text) for fn in preserved]
        template_before = fill_template('Hi {name}', {'name': text})
        assert simplify(text) == expected, (text, simplify(text))
        assert simplify(simplify(text)) == expected
        assert [fn(text) for fn in preserved] == before
        assert fill_template('Hi {name}', {'name': text}) == template_before
    for bad in (None, 1, True, 1.5, b'purchase', [], {}):
        try:
            simplify(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('simplify must reject non-strings')
    # V12: opt-in typo fixes; normal, messy, incomplete and failure paths.
    typo_cases = (
        ('teh tehk recieve', 'the theek receive'),
        ('Teh TEHK RECIEVE', 'The THEEK RECEIVE'),
        ('  plese,\trecieve!!\n😂', '  please,\treceive!!\n😂'),
        ('kal tehk hai, mujhe recieve hua', 'kal theek hai, mujhe receive hua'),
        ('aap tum hum main mein hai hain nahi nahin acha achha theek paani',
         'aap tum hum main mein hai hain nahi nahin acha achha theek paani'),
        ('te recie...', 'te recie...'), ('', ''), ('  \n', '  \n'),
        ('یہ ठीक ہے 中文', 'یہ ठीक ہے 中文'),
        ('tehreer tehzeeb tehkhana', 'tehreer tehzeeb tehkhana'),
        ('TeH reCieve teh_id teh2 pre-teh teh\u0301',
         'TeH reCieve teh_id teh2 pre-teh teh\u0301'),
        ('https://teh.invalid/recieve teh@example.invalid /tmp/teh',
         'https://teh.invalid/recieve teh@example.invalid /tmp/teh'),
        ('recieved recieving definately seperate becuase adress tommorow thier wierd',
         'received receiving definitely separate because address tomorrow their weird'),
    )
    old_functions = (analyze, transliterate, romanize, detect_intent,
                     detect_sentiment, sentiment_score, detect_language,
                     clean_text, redact, tone_check)
    for text, expected in typo_cases:
        before = [fn(text) for fn in old_functions]
        template_before = fill_template('Hi {name}', {'name': text})
        assert fix_typos(text) == expected, (text, fix_typos(text))
        assert fix_typos(expected) == expected
        assert [fn(text) for fn in old_functions] == before
        assert fill_template('Hi {name}', {'name': text}) == template_before
    for bad in (None, 1, True, 1.5, b'teh', [], {}):
        try:
            fix_typos(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('fix_typos must reject non-strings')

    # V11: normal, messy, incomplete and failure cases; keep legacy tests.
    data = {'name': 'Sana', 'city': 'دہلی', 'date': '2026-12-29', 'extra': 99}
    snapshot = data.copy()
    assert fill_template('{name} / {city} / {date}', data) == 'Sana / دہلی / 2026-12-29'
    assert fill_template('  Hi {name}!\n{name} 😂 ', data) == '  Hi Sana!\nSana 😂 '
    assert fill_template('{{name}} {name}', data) == '{name} Sana'
    assert fill_template('{name}', {'name': '{city}', 'city': 'Delhi'}) == '{city}'
    assert fill_template('{n}', {'n': 0}) == '0'
    assert fill_template('{नाम}', {'नाम': 'دنیا'}) == 'دنیا'
    assert fill_template('', data) == ''
    assert fill_template('unchanged', {}) == 'unchanged'
    assert fill_template('{name}', {'name': ''}) == ''
    assert data == snapshot
    for template, values, error in (
        ('{missing}', data, KeyError), ('{Name}', data, KeyError),
        ('{name} {city}', {'name': 'x'}, KeyError),
        ('{name', data, ValueError), ('name}', data, ValueError),
        ('{}', data, ValueError), ('{0}', data, ValueError),
        ('{name.upper}', data, ValueError), ('{name[0]}', data, ValueError),
        ('{name!r}', data, ValueError), ('{name:>10}', data, ValueError),
        ('{name:{city}}', data, ValueError),
        (None, data, TypeError), (b'x', data, TypeError),
        ('x', None, TypeError), ('x', [], TypeError),
    ):
        try:
            fill_template(template, values)
        except error:
            pass
        else:
            raise AssertionError('invalid template request did not fail')


    # V10: normal, messy, incomplete, mixed, Unicode and failure cases.
    tone_cases = (
        ('Aap kripya bhejiye', 'formal'), ('tum kal aana', 'casual'),
        ('AAP, kindly reply.', 'formal'), ('  TuM!! yaar 😂 ', 'casual'),
        ('आप कृपया बताइए', 'formal'), ('آپ کیجیے', 'formal'),
        ('तुम यार', 'casual'), ('تم یار', 'casual'),
        ('aap tum', 'neutral'), ('aap bro 😂', 'neutral'),
        ('aap 🙂', 'formal'), ('aap 🙂🙂🙂', 'formal'),
        ('hello 👩🏽‍💻', 'casual'), ('❤️', 'casual'), ('🇮🇳', 'casual'),
        ('1️⃣', 'casual'), ('  PLZ\tfile bhejo...', 'casual'),
        ('pls', 'casual'), ('mast jugaad bro', 'casual'),
        ('', 'neutral'), ('  \t\n', 'neutral'), ('...', 'neutral'),
        ('123', 'neutral'), ('mujhe...', 'neutral'), ('aa...', 'neutral'),
        ('kya hai', 'neutral'), ('中文', 'neutral'),
        ('aapka tumhara broccoli lolly', 'neutral'),
        ('ＡＡＰ kindly', 'formal'),
    )
    legacy_functions = (analyze, transliterate, romanize, detect_intent,
                        detect_sentiment, sentiment_score, detect_language,
                        clean_text, redact)
    for text, expected in tone_cases:
        before = [fn(text) for fn in legacy_functions]
        assert tone_check(text) == expected, (text, tone_check(text))
        assert [fn(text) for fn in legacy_functions] == before
        assert 'tone' not in analyze(text)
    for bad in (None, 1, 1.5, True, b'aap', [], {}):
        try:
            tone_check(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('tone_check must reject non-strings')

    # V9: synthetic data only; normal, messy, incomplete and failure paths.
    cases = (
        ('Call +91 98765-43210!', 'Call [REDACTED]!'),
        ('फोन: ९८७६५४३२१०', 'फोन: [REDACTED]'),
        ('رابطہ: ۰۱۲۳۴۵۶۷۸۹', 'رابطہ: [REDACTED]'),
        ('Aadhaar 2345 6789 0123', 'Aadhaar [REDACTED]'),
        ('card 4111-1111-1111-1111', 'card [REDACTED]'),
        ('tel (202) 555-0123', 'tel [REDACTED]'),
        ('mail a+b@example.invalid، ठीक', 'mail [REDACTED]، ठीक'),
        ('دیکھو https://example.invalid/a?x=1۔', 'دیکھو [REDACTED]۔'),
        ('(https://example.invalid/a).', '([REDACTED]).'),
        ('www.example.invalid, ftp://example.invalid/a', '[REDACTED], [REDACTED]'),
        ('a@example.invalid https://example.invalid/9876543210', '[REDACTED] [REDACTED]'),
        ('', ''), ('  नमस्ते دنیا!  ', '  नमस्ते دنیا!  '),
        ('12345 a@ https://', '12345 a@ https://'),
        ('2026-12-29 idABC1234567890', '2026-12-29 idABC1234567890'),
        ('[REDACTED]', '[REDACTED]'),
    )
    for original, expected in cases:
        assert redact(original) == expected, (original, redact(original))
        assert redact(redact(original)) == expected
    for bad in (None, 1, True, b'abc', [], {}):
        try:
            redact(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('redact must reject non-strings')

    # V8: cleanup is explicit/opt-in; the existing pipeline remains untouched.
    clean_cases = (
        ('Hello world', 'Hello world'),
        ('  kya\t haal\n haiii!!! 😂 ', 'kya haal hai!'),
        ('नमस्ते   दुनिया 😊', 'नमस्ते दुनिया'),
        ('  کیا   حال ہےےے؟؟ 😍 ', 'کیا حال ہے؟'),
        ('book coffee paani अच्छा اللّٰہ', 'book coffee paani अच्छा اللّٰہ'),
        ('mujhe...', 'mujhe.'), ('haiii', 'hai'), ('', ''),
        ('   \t\n', ''), ('👩🏽‍💻 🇮🇳 1️⃣ ❤️', ''),
        ('hello😂world', 'hello world'), ('111 1000', '111 1000'),
        ('hi\x00there\u200b', 'hi there'),
    )
    for messy, expected in clean_cases:
        assert clean_text(messy) == expected, repr(messy)
        assert clean_text(clean_text(messy)) == expected
    for bad in (None, 7, 1.5, b'hai', [], {}, True):
        try:
            clean_text(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('invalid clean_text input did not fail')

    # V7: normal, messy, incomplete, scoped negation and failure cases.
    score_cases = (
        ('achha', 0.5), ('bura', -0.5), ('zabardast', 0.9),
        ('nafrat', -0.9), ('bahut achha', 0.75), ('thoda bura', -0.25),
        ('bahut zabardast', 1.0), ('bohat nafrat', -1.0),
        ('  BOHAT   ACHHA!!! 🙂 ', 0.75), ('achha nhi', -0.5),
        ('achha nahin nahi', 0.5), ('bura nahi', 0.5),
        ('achha nahi bura', -0.5), ('nahi x y z achha', 0.5),
        ('achha! nahi', 0.5), ('nahi lekin achha', 0.5),
        ('اچھا نہیں', -0.5), ('بہت خُوش', 0.75), ('نفرت نہیں', 0.9),
        ('نہیں، اچھا', 0.5), ('برا', -0.5), ('تھوڑی خوشی', 0.25),
        ('achha bura', 0.0), ('achha ' * 100, 0.5),
        ('', 0.0), ('... 123 🙂', 0.0), ('mujhe...', 0.0),
        ('nahi', 0.0), ('ach', 0.0), ('achhapan', 0.0), ('中文', 0.0))
    legacy_keys = {'tokens', 'keys', 'scripts', 'romanized', 'normalized',
                   'script', 'language_hint', 'urdu', 'intent', 'sentiment'}
    for text, expected in score_cases:
        before = analyze(text)
        actual = sentiment_score(text)
        assert isinstance(actual, float) and -1.0 <= actual <= 1.0
        assert actual == expected, (text, actual, expected)
        assert sentiment_score(text) == actual
        assert analyze(text) == before and set(before) == legacy_keys
    for bad in (None, 1, True, 1.5, b'achha', [], {}):
        try:
            sentiment_score(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('invalid V7 input did not fail')
    # V6: opt-in detection leaves every legacy call/result unchanged.
    cases = (
        ('آپ کیسے ہیں؟', 'urdu-script'), ('  کِـتاب پانی! ', 'urdu-script'),
        ('KYA haal hai?', 'roman-hinglish-urdu'),
        ('  MJE   PAANI  CHAHIYE!!! ', 'roman-hinglish-urdu'),
        ('namaste dost', 'roman-hinglish-urdu'),
        ('Hello world!', 'english'), ('Please open the file', 'english'),
        ('HOW are YOU today?', 'english'), ('hello', 'english'),
        ('mujhe...', 'roman-hinglish-urdu'),
        ('', 'unknown'), ('... 123 🙂', 'unknown'), ('中文', 'unknown'),
        ('नमस्ते', 'unknown'), ('xyz qwerty', 'unknown'),
        ('main do band', 'unknown'), ('hello kya', 'unknown'),
        ('hello 中文 中文', 'unknown'))
    for text, label in cases:
        result = detect_language(text, with_confidence=True)
        assert set(result) == {'language', 'confidence'}
        assert result['language'] == label, (text, result)
        assert isinstance(result['confidence'], float)
        assert 0.0 <= result['confidence'] <= 1.0
        assert (result['confidence'] == 0.0) == (label == 'unknown')
        assert result == detect_language(text, with_confidence=True)
        assert isinstance(detect_language(text), str)
        assert analyze(text)['language_hint'] == detect_language(text)
    assert detect_language('hello', True)['confidence'] < 0.9
    assert detect_language('hello ' * 100, True)['confidence'] < 0.9
    for bad in (None, 1, b'abc', [], {}):
        try:
            detect_language(bad, with_confidence=True)
        except TypeError:
            pass
        else:
            raise AssertionError('invalid V6 text did not fail')
    for bad in (None, 1, 'yes', []):
        try:
            detect_language('hello', with_confidence=bad)
        except TypeError:
            pass
        else:
            raise AssertionError('invalid V6 option did not fail')
    import contextlib
    import io
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        main(['detect-language', 'Hello world'])
    assert json.loads(output.getvalue()) == detect_language('Hello world', True)
    # V5 normal, messy, incomplete, unknown and failure paths.
    for text, expected in (
        ('کھانا', 'khana'), ('پانی کتاب', 'pani kitab'),
        ('آپ کیسے ہیں؟', 'aap kaise hain؟'),
        ('  کِـتاب  کھانا!  ', '  kitab  khana!  '),
        ('كِتاب', 'kitab'), ('ﮐﮭﺎﻧﺎ', 'khana'),
        ('API کھانا 123، ۱۲۳!', 'API khana 123، ۱۲۳!'),
        ('کھ', 'kh'), ('بھگھ', 'bhgh'), ('ژژ', 'zhzh'),
        ('کت', 'kt'), ('', ''), ('... 123', '... 123'),
        ('Hello WORLD', 'Hello WORLD'), ('中文 🙂', '中文 🙂'),
        ('खाना', 'khaanaa')):
        assert romanize(text) == expected, (text, romanize(text), expected)
    assert analyze('سلام کھانا')['romanized'] == _legacy_romanize('سلام کھانا')
    assert analyze('ژژ')['keys'] == [_legacy_romanize('ژژ')]
    for bad in (None, 1, b'abc', [], {}):
        try:
            romanize(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('invalid romanize input did not fail')
    # V4 normal, messy, incomplete and bounded-scope cases.
    for text, expected in (
        ('achha nahi', 'negative'), ('nahi achha', 'negative'),
        ('bura nahi', 'positive'), ('mat khush ho', 'negative'),
        ('khush mat ho', 'negative'), ('nah bura', 'positive'),
        ('  ACHHA   NHI  ', 'negative'), ('achha nahin hai', 'negative'),
        ('اچھا نہیں', 'negative'), ('بُرا نَہیں', 'positive'),
        ('مت خوش', 'negative'), ('نہ خراب', 'positive'),
        ('achha nahi nahi', 'positive'), ('nahi nahi bura', 'negative'),
        ('achha hai bilkul nahi', 'negative'),
        ('achha hai aaj bhi nahi', 'positive'),
        ('achha nahi bura', 'negative'), ('achha bura nahi', 'positive'),
        ('achha. nahi', 'positive'), ('nahi! bura', 'negative'),
        ('achha\nnahi', 'positive'), ('اچھا، نہیں', 'positive'),
        ('achha lekin nahi', 'positive'), ('nahi but khush', 'positive'),
        ('nahi mat nah', 'neutral'), ('achh nahi', 'neutral'),
        ('nahinwala achha', 'positive'), ('matlab bura', 'negative'),
        ('', 'neutral'), ('nahi...', 'neutral')):
        assert detect_sentiment(text) == expected, (text, expected)
        assert analyze(text)['sentiment'] == expected
    # Existing V3 and V1/V2 regression checks remain unchanged.
    for text, expected in (
        ('achha badhiya', 'positive'), ('bura gussa', 'negative'),
        ('  ACHHA!!، 123', 'positive'), ('خُوش! اچھا', 'positive'),
        ('غُصّہ، بُرا', 'negative'), ('achha bura', 'neutral'),
        ('achha achha bura', 'positive'), ('badhiya خراب', 'neutral'),
        ('', 'neutral'), ('!!! 123', 'neutral'), ('mujhe...', 'neutral'),
        ('achh', 'neutral'), ('burai gussawala', 'neutral')):
        assert detect_sentiment(text) == expected, (text, expected)
    for bad in (None, 1, b'achha', [], {}):
        try:
            detect_sentiment(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('invalid sentiment input did not fail')
    assert tokens('  KYA?! آج، नमस्ते  ') == ['kya', 'آج', 'नमस्ते']
    assert tokens('كِتاب، کـتاب') == ['کتاب', 'کتاب']
    assert analyze('Kal موسم कैसा?')['scripts'] == {'latin': 3, 'arabic': 4, 'devanagari': 2}
    assert romanize('नमस्ते') == 'namaste'
    assert _legacy_romanize('سلام') == 'slam'
    assert romanize('سلام') == 'salam'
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
    # V2 normal, messy, incomplete and failure paths; legacy checks above stay.
    assert normalize_roman('  AAP mujhey PAANI plz!  ') == '  aap mujhe paani please!  '
    assert normalize(normalize('كِتاب‏')) == 'کتاب'
    assert normalize_roman(normalize_roman('MJE NHI')) == 'mujhe nahi'
    assert detect_script('ABC') == 'roman'
    assert detect_script('آج کا موسم') == 'urdu'
    assert detect_script('Kal موسم') == 'mixed'
    assert detect_script('123 !!!') == 'unknown'
    assert detect_script('नमस्ते') == 'devanagari'
    assert detect_script('中文') == 'other'
    assert detect_language('Hello world') == 'unknown'
    assert detect_language('AAP kaise hain') == 'roman-hinglish-urdu'
    assert detect_language('یہ كتاب') == 'urdu-script'
    assert transliterate('KYA paani hai?') == 'کیا پانی ہے?'
    assert transliterate('  SALAAM، دنیا 123!') == '  سلام، دنیا 123!'
    assert transliterate('khghshch') == 'خغشچ'
    assert transliterate('xyz') == 'کسیز'
    assert transliterate('') == ''
    assert transliterate('??? ۱۲۳') == '??? ۱۲۳'
    assert transliterate('नमस्ते') == 'नमस्ते'
    assert detect_intent('KYA haal hai') == 'sawal'
    assert detect_intent('آپ کیسے ہیں؟') == 'sawal'
    assert detect_intent('btao?') == 'sawal'
    assert detect_intent('plz kitab kholo') == 'command'
    assert detect_intent('لکھو') == 'command'
    for text in ('', '!!!', 'mujhe...', 'kal', 'aaj mausam acha hai'):
        assert detect_intent(text) == 'statement'
    result = analyze('Kal موسم कैसा?')
    assert set(('tokens', 'keys', 'scripts', 'romanized')).issubset(result)
    assert result['intent'] == 'sawal' and result['script'] == 'mixed'
    assert analyze('')['tokens'] == []
    assert analyze('')['urdu'] == ''
    for fn in (normalize_roman, detect_script, detect_language, transliterate, detect_intent):
        for bad in (None, 1, b'abc', [], {}):
            try:
                fn(bad)
            except TypeError:
                pass
            else:
                raise AssertionError('invalid V2 input did not fail')
    import contextlib
    import io
    for args in (['expand'], ['expand', 'a', 'b'], ['simplify'], ['simplify', 'a', 'b'], ['fix-typos'], ['fix-typos', 'a', 'b'], ['fill-template'], ['fill-template', '{name}', '{}'], ['fill-template', '{name', '{}'], ['fill-template', 'x', '[]'], ['fill-template', 'x', 'bad json'], [], ['romanize'], ['romanize', 'a', 'b'], ['intent'], ['transliterate'], ['sentiment'], ['sentiment', 'a', 'b'], ['unknown'], ['redact'], ['redact', 'a', 'b'], ['tone-check'], ['tone-check', 'a', 'b']):
        with contextlib.redirect_stderr(io.StringIO()):
            try:
                main(args)
            except SystemExit as exc:
                assert exc.code != 0
            else:
                raise AssertionError('invalid CLI did not fail')
    for args, expected in ((['expand', 'u plz thx'], 'you please thanks'),
                           (['expand', ''], ''),
                           (['title', 'The school library needs books'], 'school library needs books'),
                           (['title', ''], ''),
                           (['shorten', 'Basically, we need this file.'], 'we need this file.'),
                           (['shorten', ''], ''),
                           (['simplify', 'Utilize this purchase'], 'Use this buy'),
                           (['simplify', ''], ''),
                           (['fix-typos', 'teh tehk recieve'], 'the theek receive'),
                           (['fix-typos', ''], ''),
                           (['fill-template', 'Hi {name}', '{"name":"Sana","extra":1}'], 'Hi Sana'),
                           (['tone-check', 'aap'], 'formal'),
                           (['tone-check', 'bro 😂'], 'casual'),
                           (['tone-check', ''], 'neutral'),
                           (['redact', 'a@example.invalid'], '[REDACTED]'),
                           (['romanize', 'کھانا'], 'khana'),
                           (['transliterate', 'salam'], 'سلام'),
                           (['intent', 'Kya?'], 'sawal'),
                           (['sentiment', 'BADHIYA!'], 'positive'),
                           (['sentiment', 'achha nahi'], 'negative'),
                           (['sentiment', 'bura nahi'], 'positive'),
                           (['analyze', 'achha'], analyze('achha'))):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            main(args)
        assert json.loads(output.getvalue()) == expected
    assert analyze('achha')['sentiment'] == 'positive'
    print('Vazir language v27 selftests PASS')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--test', action='store_true')
    sub = parser.add_subparsers(dest='command')
    for name in ('analyze', 'romanize', 'transliterate', 'intent', 'sentiment', 'detect-language', 'redact', 'tone-check', 'fix-typos', 'simplify', 'shorten', 'expand', 'word-frequency', 'stem', 'ngrams', 'title', 'sentences', 'readability', 'tokenize', 'normalize-spelling', 'formality', 'is-question', 'dedupe-sentences', 'detect-mixed-language'):
        command = sub.add_parser(name)
        command.add_argument('text')
        if name in ('romanize', 'transliterate'):
            command.add_argument('--mapped-only', action='store_true',
                                 help='sirf lughat aur hindse badlo')
            command.add_argument('--diacritics', action='store_true',
                                 help='mapped mode mein teashuda aeraab istemal karo')
    fill = sub.add_parser('fill-template')
    fill.add_argument('template')
    fill.add_argument('values', help='JSON object of replacement values')
    find = sub.add_parser('search')
    find.add_argument('query')
    find.add_argument('documents', nargs='+')
    args = parser.parse_args(argv)
    if args.test:
        selftest()
        return

V17 sentences(text)/CLI sentences TEXT returns cleaned sentence strings with terminal punctuation; Roman Urdu and Urdu supported. Empty/no-letter input returns []; wrong types raise TypeError. Newline is a boundary; abbreviations/decimals are heuristic, not linguistic parsing.

V18 word_frequency(text)/CLI word-frequency TEXT returns casefolded Unicode word counts (no stopwords removed). Empty input returns {}; invalid types raise TypeError. Offline deterministic lexical counting.

V19 stem(word)/CLI stem WORD returns a light Urdu/Hindi/Roman suffix stem. It is not a dictionary lemma; multiword and unknown forms are not guessed. Empty -> empty; non-str -> TypeError. Offline stdlib only.

V20 ngrams(text, n=2)/CLI ngrams TEXT counts contiguous phrases within sentences. Returns a phrase/count dict; empty -> {}. n must be an int in 1..5; bad types/ranges raise TypeError/ValueError. Offline lexical heuristic.

V21 readability(text)/CLI readability TEXT returns heuristic ease (0..100), label and word/sentence statistics. Unknown/empty input has score 0 and label unknown. Not a validated school grade or cross-language ranking. Non-str raises TypeError; offline only.

V22 tokenize(text)/CLI tokenize TEXT returns Unicode word tokens for Roman Urdu, retaining case, digits, combining marks and internal apostrophes. Empty -> []; invalid types raise TypeError. Opt-in, offline, and separate from legacy tokens().

V23 normalize_spelling(text)/CLI normalize-spelling TEXT canonicalizes explicit Roman Urdu chat variants (aa/a, h/he, hy/hai, nhi/nahi). Returns a string, retaining layout/case; empty unchanged, invalid types TypeError. Lossy opt-in allowlist, not autocorrect; offline.

V24 formality(text)/CLI formality TEXT returns address level: formal (aap), familiar (tum), intimate (tu), mixed, or neutral. Lexical cues are not a politeness judgment. Empty -> neutral; invalid types TypeError. Offline only; tone_check unchanged.

V25 is_question(text)/CLI is-question TEXT returns a boolean from question marks and whole interrogative words in Roman Urdu/Urdu/Hindi/English. Empty -> false; invalid types TypeError. Lexical heuristic, not grammar or intent analysis; offline.

V26 dedupe_sentences(text)/CLI dedupe-sentences TEXT returns first-occurrence unique cleaned sentences as a list. Case and punctuation variants dedupe, but questions stay distinct from statements. Empty -> []; bad types TypeError. Lexical, not semantic; offline.

V27 detect_mixed_language(text)/CLI detect-mixed-language TEXT returns mixed:boolean plus Roman Urdu, English and unknown word counts. A small disjoint lexicon requires at least one cue of each kind. Empty gives false/zero counts; non-str TypeError. Heuristic, not general language ID; offline.

Examples:
  python3 vazir_language.py analyze "Kal موسم kaisa hai?"
  python3 vazir_language.py search "mausam" "आज का मौसम" "آج کا موسم"
  python3 vazir_language.py romanize "नमस्ते دنیا"
  python3 vazir_language.py --test

Inputs are Unicode strings. Commands emit JSON. Empty/tokenless queries give
no results; invalid CLI usage exits nonzero, and invalid API types raise
TypeError. No dependencies, network, files, or models are required. Script
counts are not language identification. V2 adds conservative language hints,
normalized Roman spellings, Urdu transliteration and heuristic intent; all old
analyze keys and search scoring remain unchanged. Try transliterate "Kya haal hai?"
or intent "pani lao?". Intent labels: sawal, command, statement. Romanization is lossy, not translation.
V3 adds detect_sentiment(text), analyze["sentiment"] and CLI sentiment "achha!".
Labels: positive, negative, neutral. Whole-word Hinglish/Urdu votes only;
ties/unknown/empty text are neutral, not proof of an emotion.
V4 adds bounded negation: nahi/mat/nah (and Urdu equivalents) flip the
nearest mood vote within three tokens in the same clause; ties attach left.
Repeated negators cancel in pairs. Punctuation and contrast words end scope.
This is a lexical heuristic, not sarcasm or grammatical understanding.
Existing analyze values and other commands are unchanged.
V6 adds detect_language(text, with_confidence=True) and CLI detect-language
"Hello world": {"language": "english", "confidence": 0.85}. The score is
heuristic, not calibrated; unknown/ambiguous input returns unknown/0.0.
Urdu-script identifies Arabic-script text, not Urdu versus Arabic/Persian.
Roman Urdu/Hindi are grouped; short, mixed or unseen vocabulary is unreliable.
Default detect_language(text) and analyze retain their legacy string hints.
V16 adds opt-in title(text) and CLI title TEXT: an extractive heading of at
most six words for English, Roman Urdu and Urdu. Original script/order remain;
empty or tokenless text returns ''; non-str raises TypeError. Lexical heuristic,
not guaranteed semantic summarization; see title's limits. Existing APIs and
Vazir routing are unchanged. Example: title "School library needs new books".
V15 adds opt-in expand(text) and CLI expand TEXT: u -> you, plz/pls ->
please, thx -> thanks. Conservative whole-token English chat only; see
expand's docstring for language/reference abstention and ambiguity limits.
V14 adds opt-in shorten(text) and CLI shorten TEXT: conservative English
filler removal; see its docstring for allowlist and abstention limits.
Roman Urdu/Urdu is not translated; previous APIs/routes remain unchanged.
V13 adds opt-in simplify(text) and CLI simplify "Utilize this purchase".
Returns "Use this buy" (CLI: JSON string). Four explicit English words only:
utilize -> use, purchase -> buy, approximately -> about, sufficient -> enough.
Roman Urdu/Urdu and unknown words are not guessed or translated. Case and
formatting are kept; empty input returns ''; non-strings raise TypeError.
Offline stdlib-only; all previous APIs and Vazir routing remain unchanged.
V12 adds opt-in fix_typos(text) and CLI fix-typos "teh tehk recieve".
Returns "the theek receive" (CLI: JSON string). Small explicit allowlist only;
unknown Roman Urdu words are not guessed. Ambiguous teh means English the.
Case and formatting are retained; empty input stays empty, wrong types raise
TypeError. Offline stdlib-only; legacy APIs and Vazir routes are unchanged.
V11 adds opt-in fill_template(template, values) and CLI fill-template:
  python3 vazir_language.py fill-template 'Hi {name}' '{"name":"Sana"}'
Returns a string (CLI: JSON string). Missing names raise KeyError; malformed
or unsupported fields raise ValueError; wrong argument types raise TypeError.
Extra dict values are ignored. Use {{ / }} for literal braces. Offline stdlib
only; no legacy API or Vazir route calls template filling implicitly.
V10 adds opt-in tone_check(text) and CLI tone-check "aap kripya":
formal/casual/neutral, using address, slang, emoji and chat Hinglish cues.
Ties/unknown/empty input are neutral; not a politeness or intent judgment.
Existing analyze output, commands and Vazir integration remain unchanged.
V9 adds opt-in redact(text) and CLI redact: sensitive email/URL/number spans
become [REDACTED]. Unicode digits work in Hindi/Urdu/English text; this is a
heuristic, not guaranteed anonymization. No legacy API applies it implicitly.

V8 adds opt-in clean_text(text), e.g. clean_text('  haiii 😂 ') -> 'hai'.
It removes emoji/chat noise and repeated punctuation, collapses whitespace and
letter runs of 3+; legitimate triples may be shortened. Case, doubles and
Hindi/Urdu marks are retained. Empty input returns ''; non-strings raise
TypeError. Existing APIs, CLI and Vazir integration are unchanged.

V7 adds sentiment_score(text): a signed float in [-1, 1], with weighted
mood words, immediate intensity modifiers and bounded negation. Unknown or
empty text returns 0.0; this is a heuristic, not a probability. Use the Python
API sentiment_score('bahut achha') -> 0.75; existing CLI/output is unchanged.
V5 upgrades romanize/CLI romanize with whole-word Urdu readings and aspirate
fallbacks (کھانا -> khana). Missing vowels and ambiguous readings remain lossy;
analyze and search retain legacy romanization for compatibility.
"""

import argparse
from collections import Counter
import json
import re
import unicodedata as ud


def sentences(text):
    """Split Roman Urdu/Urdu text, keeping endings; e.g. 'Salam! Kya?' -> two.

    Whitespace collapses; unfinished fragments survive. Decimal dots between
    digits stay intact. Abbreviations may split; this is not a grammar parser.
    Empty/no-letter text returns []; non-str raises TypeError. Offline only.
    """
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    parts = re.split(r'((?<!\d)\.(?:[.!?۔؟]*)|\.(?!\d)[.!?۔؟]*|[!?۔؟]+|[\r\n]+)', text)
    result = []
    for index in range(0, len(parts), 2):
        piece = parts[index]
        if index + 1 < len(parts) and not parts[index + 1].isspace():
            piece += parts[index + 1]
        piece = ' '.join(piece.split())
        if any(ud.category(c).startswith('L') for c in piece):
            result.append(piece)
    return result


def word_frequency(text):
    """Count Unicode letter-bearing tokens, case-insensitively.

    word_frequency('Kitab kitab!') -> {'kitab': 2}. Urdu/Hindi marks
    survive legacy token normalization; digits alone are excluded. No stemming
    or stopword filtering. Empty -> {}; wrong type -> TypeError. Offline.
    """
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    return dict(Counter(word.casefold() for word in tokens(text)
                        if any(ud.category(c).startswith('L') for c in word)))


def stem(word):
    """Light suffix stemming, not lemmatization: کتابوں -> کتاب, किताबों -> किताब.

    One word only. Strip whitespace and casefold Latin; phrases/punctuation
    return unchanged after stripping. Remove one longest listed plural/oblique
    suffix, only if at least three letters remain. Roman suffixes are a tiny
    allowlist. Exceptions and irregular roots need a dictionary; do not use
    this for translation. Empty -> ''; non-str -> TypeError. Offline.
    """
    if not isinstance(word, str):
        raise TypeError('word must be a string')
    word = word.strip()
    if not word or any(ud.category(c)[0] not in 'LM' for c in word):
        return word
    word = word.casefold()
    suffixes = ('یوں', 'وں', 'یں', 'ों', 'ें', 'ाएँ', 'ाएं', 'ain', 'ein', 'on')
    for suffix in sorted(suffixes, key=len, reverse=True):
        if word.endswith(suffix):
            root = word[:-len(suffix)]
            if sum(ud.category(c).startswith('L') for c in root) >= 3:
                return root
    return word


def ngrams(text, n=2):
    """Count contiguous n-word phrases; e.g. ngrams('aaj kal aaj kal').

    Default bigrams, Python n=1..5. Casefolded Unicode word tokens; numbers
    alone excluded; never cross sentences/newlines. Punctuation within a
    sentence separates words but does not break the phrase. No stopwords
    removed. Returns a dict in first-appearance order, not a ranking.
    Empty -> {}; wrong types -> TypeError, n outside 1..5 -> ValueError.
    Offline stdlib only; no legacy tokenizer or output changes.
    """
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    if not isinstance(n, int) or isinstance(n, bool):
        raise TypeError('n must be an integer')
    if not 1 <= n <= 5:
        raise ValueError('n must be between 1 and 5')
    counts = Counter()
    for sentence in sentences(text):
        words = [w.casefold() for w in tokens(sentence)
                 if any(ud.category(c).startswith('L') for c in w)]
        counts.update(' '.join(words[i:i + n])
                      for i in range(len(words) - n + 1))
    return dict(counts)


def readability(text):
    """Estimate surface ease from sentence length and letters per word.

    readability('Aaj din acha hai.') yields an easy label. Returns score,
    label (easy/medium/difficult/unknown), words, sentences, average_word_length
    and average_sentence_length. Score = clamp(100 - 1.5*words_per_sentence
    - 5*max(0, letters_per_word-4), 0, 100), rounded to two decimals.
    Labels: easy >=70; medium >=40; otherwise difficult. Unicode marks are
    not extra letters. Numbers alone excluded. Not Flesch, a school grade,
    comprehension testing, or a calibrated comparison between scripts.
    Empty/no-letter text -> unknown with zero statistics. TypeError on
    non-string input. Deterministic/offline; no legacy outputs change.
    """
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    rows = [[w for w in tokens(s)
             if any(ud.category(c).startswith('L') for c in w)]
            for s in sentences(text)]
    rows = [row for row in rows if row]
    words = [word for row in rows for word in row]
    if not words:
        return {'score': 0.0, 'label': 'unknown', 'words': 0, 'sentences': 0,
                'average_word_length': 0.0, 'average_sentence_length': 0.0}
    wl = sum(sum(ud.category(c).startswith('L') for c in w)
             for w in words) / len(words)
    sl = len(words) / len(rows)
    score = round(max(0.0, min(100.0, 100 - 1.5 * sl - 5 * max(0, wl - 4))), 2)
    return {'score': score,
            'label': 'easy' if score >= 70 else 'medium' if score >= 40 else 'difficult',
            'words': len(words), 'sentences': len(rows),
            'average_word_length': round(wl, 2),
            'average_sentence_length': round(sl, 2)}


def tokenize(text):
    """Tokenize Roman Urdu words, without translation or spelling changes.

    tokenize("Aap kaise hain?") -> ['Aap', 'kaise', 'hain'].
    NFC-normalized Unicode letters/digits and attached marks are words;
    internal straight/curly apostrophes survive (don't, aap's). Hyphens,
    underscores, emoji and other punctuation separate tokens. Leading/trailing
    apostrophes and unattached marks are ignored. Urdu/Hindi words work too.
    This is a lexical tokenizer, not morpheme segmentation or language ID.
    Empty -> []; non-str -> TypeError. Offline; legacy tokens() is untouched.
    """
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    text = ud.normalize('NFC', text)
    result, word = [], []
    for index, char in enumerate(text):
        kind = ud.category(char)[0]
        if kind in 'LN' or (kind == 'M' and word):
            word.append(char)
        elif (char in "'’" and word and index + 1 < len(text)
              and ud.category(text[index - 1])[0] in 'LM'
              and ud.category(text[index + 1])[0] == 'L'):
            word.append(char)
        elif word:
            result.append(''.join(word))
            word = []
    if word:
        result.append(''.join(word))
    return result


def normalize_spelling(text):
    """Normalize a small, explicit Roman Urdu spelling allowlist.

    normalize_spelling('aa h nhi') -> 'a he nahi'. Full map: aa->a,
    h->he, hy/hey->hai, nhi->nahi, acha/accha->achha. Lowercase,
    titlecase and uppercase are retained; mixed-case replacements lowercase.
    Unknown tokens, Urdu/Hindi script, punctuation and whitespace stay intact.
    Apostrophe-adjacent tokens and tokens with combining marks are left alone.
    Whole tokens only: aap, khabar are never shortened by substring rules.
    Ambiguous aa/h/hey may have other meanings: this is deliberately lossy,
    opt-in chat normalization, not general spell checking or translation.
    Empty -> ''; non-str -> TypeError. Offline; no existing API calls it.
    """
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    mapping = {'aa': 'a', 'h': 'he', 'hy': 'hai', 'hey': 'hai',
               'nhi': 'nahi', 'acha': 'achha', 'accha': 'achha'}
    def replace(match):
        start, end = match.span()
        if ((start and ud.category(text[start - 1])[0] == 'M') or
                (end < len(text) and ud.category(text[end])[0] == 'M')):
            return match.group()
        word = match.group()
        value = mapping[word.casefold()]
        if word.isupper():
            return value.upper()
        if word.istitle():
            return value.title()
        return value
    return re.sub(r"(?<![\w'’])(?:aa|h|hy|hey|nhi|acha|accha)(?![\w'’])",
                  replace, text, flags=re.IGNORECASE)


def formality(text):
    """Detect address level, not social intent or politeness.

    formality('aap kaise hain') -> 'formal'. Whole-token Roman Urdu,
    Urdu and Hindi address/possessive cues only. Labels: formal (aap),
    familiar (tum), intimate (tu), mixed (multiple levels), neutral (no cues).
    Urdu plain تو is ambiguous and deliberately excluded; vocalized تُو works.
    Quoted speech/multiple addressees can produce mixed; unknown vocabulary
    abstains. No grammatical, regional, sarcasm or respect inference.
    Empty -> neutral; wrong type -> TypeError. Offline; tone_check unchanged.
    """
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    words = {w.casefold() for w in tokenize(text)}
    groups = {
        'formal': set('aap aapka aapki aapke آپ आप आपका आपकी आपके'.split()),
        'familiar': set('tum tumhara tumhari tumhare تم تمہارا تمہاری تمہارے तुम तुम्हारा तुम्हारी तुम्हारे'.split()),
        'intimate': set('tu tera teri tere تُو तू तेरा तेरी तेरे'.split()),
    }
    found = [label for label, cues in groups.items() if words & cues]
    return found[0] if len(found) == 1 else 'mixed' if found else 'neutral'


def is_question(text):
    """Return whether punctuation or an interrogative word signals a question.

    is_question('Aap kahan hain') -> True; is_question('Aaj acha din hai')
    -> False. ASCII ? and Urdu ؟ count even alone. Word cues work anywhere,
    case-insensitively, in Roman Urdu, Urdu, Hindi and English. No substring
    matches. Reported/rhetorical questions and URLs with ? can be false
    positives; unmarked yes/no questions can be missed. This is not grammar
    understanding. Empty -> False; non-str -> TypeError. Offline only;
    legacy detect_intent() and analyze() outputs are unchanged.
    """
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    if '?' in text or '؟' in text:
        return True
    cues = set(('kya kyun kyon kaise kahan kidhar kab kaun kis kitna kitni kitne '
                'کیا کیوں کیسے کہاں کب کون کس کتنا کتنی کتنے '
                'क्या क्यों कैसे कहाँ कब कौन किस कितना कितनी कितने '
                'what why where when who whom whose which how').split())
    return bool({w.casefold() for w in tokenize(text)} & cues)


def dedupe_sentences(text):
    """Remove lexical duplicate sentences, preserving first occurrence/order.

    dedupe_sentences('Salam! salam. Kal milo.') -> ['Salam!', 'Kal milo.'].
    Use sentences() whitespace cleanup and splitting; compare casefolded
    tokenize() words, ignoring punctuation except question status (?/؟).
    Thus 'Ready?' and 'Ready.' remain distinct, as do negated/changed words.
    Not fuzzy/semantic deduplication: synonyms and spelling variants survive.
    Like sentences(), numeric-only/punctuation-only pieces are excluded;
    abbreviations may split. First spelling/script/ending are retained.
    Empty -> []; non-str -> TypeError. Offline; no legacy API changes.
    """
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    result, seen = [], set()
    for sentence in sentences(text):
        key = (tuple(w.casefold() for w in tokenize(sentence)),
               '?' in sentence or '؟' in sentence)
        if key not in seen:
            seen.add(key)
            result.append(sentence)
    return result


def detect_mixed_language(text):
    """Detect Roman Urdu + English lexical mixing, not script mixing.

    detect_mixed_language('aaj meeting hai') returns mixed=True, with two
    roman_urdu_words, one english_words and zero unknown_words. Counts are
    occurrences, not unique words. Casefolded tokenize() words with letters
    are compared to small disjoint cue sets. At least one cue of each kind
    is required; all other letter-bearing tokens count as unknown_words.
    Digits/punctuation alone do not vote. Empty -> false with zero counts;
    non-str -> TypeError. Offline stdlib only; detect_language is unchanged.
    This is evidence of lexical mixing, not certainty about a language:
    borrowed words, names, quoted words and short/unseen vocabulary can
    mislead. Ambiguous main/to/is are intentionally not cues. Urdu-script
    plus English is NOT Roman Urdu mixing and is not classified as such.
    """
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    roman = set(('aaj kal kya kaise kyun kyon kahan kab kaun aap tum tu '
                 'mujhe hum hai hain hoon karna karo nahi nahin acha accha '
                 'achha shukriya salam kitab pani paani chahiye duniya').split())
    english = set(('hello world meeting schedule project deadline file office '
                   'please thanks thank you computer software report email '
                   'today tomorrow work good morning evening book school '
                   'send reply update task review ready').split())
    counts = {'mixed': False, 'roman_urdu_words': 0,
              'english_words': 0, 'unknown_words': 0}
    for word in tokenize(text):
        if not any(ud.category(c).startswith('L') for c in word):
            continue
        word = word.casefold()
        field = ('roman_urdu_words' if word in roman else
                 'english_words' if word in english else 'unknown_words')
        counts[field] += 1
    counts['mixed'] = counts['roman_urdu_words'] > 0 and counts['english_words'] > 0
    return counts


def title(text):
    """Return an extractive title of at most six words (a JSON string in CLI).

    Example: title('Aaj hum school ki taleem par baat karenge.') returns
    'Aaj school taleem baat karenge'. English, Roman Urdu and Urdu words
    retain their spelling, case, order and script; no translation is done.
    Offline stdlib-only. Empty/punctuation-only input returns ''; non-str
    raises TypeError. Messy whitespace is collapsed; fragments are accepted.
    Select the sentence with the most recurring content words (earliest tie),
    drop a small stopword list, then keep a six-word keyword phrase. Negation
    words are never stopwords and take priority over other words on overflow.
    This deterministic lexical heading is not a grammatical summary: context,
    irony, multiple topics and long negation scopes can lose nuance. Review
    headings for consequential uses. No existing API applies this implicitly.
    """
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    stop = set(('a an the this that these those is are was were be been being '
                'to of in on at for from with and or as by it its we our '
                'i you your my me hum ham main mein mai mujhe aap tum '
                'ka ki ke ko se par aur hai hain ho hun hoon yeh ye woh wo '
                'ek bhi toh to humari hamari '
                'کا کی کے کو سے پر اور ہے ہیں ہو ہوں یہ وہ ایک بھی '
                'میں ہم آپ تم مجھے ہماری').split())
    negation = set('not no never without nahi nahin nhi na mat nah نہیں نہ مت بغیر'.split())
    # Unicode categories retain Urdu combining marks, unlike ASCII tokenizers.
    sentences = []
    for sentence in re.split(r'[.!?۔؟؛;\n\r]+', text):
        words, current = [], []
        for char in sentence + ' ':
            if ud.category(char)[0] in 'LNM':
                current.append(char)
            elif current:
                word = ''.join(current)
                if any(ud.category(c)[0] in 'LN' for c in word):
                    words.append(word)
                current = []
        if words:
            content = [w for w in words if w.casefold() not in stop]
            sentences.append(content or words)
    if not sentences:
        return ''
    frequency = Counter(w.casefold() for row in sentences for w in set(row)
                        if w.casefold() not in stop | negation)
    # Normalize by length so a verbose aside cannot win just by being long.
    chosen = max(sentences, key=lambda row: sum(frequency[w.casefold()]
                 for w in row) / len(row))
    indices = list(range(min(6, len(chosen))))
    for index, word in enumerate(chosen):
        if word.casefold() in negation and index not in indices:
            replaceable = [i for i in indices if chosen[i].casefold() not in negation]
            if replaceable:
                indices.remove(replaceable[-1])
                indices.append(index)
    return ' '.join(chosen[i] for i in sorted(indices))


def expand(text):
    """Expand four English chat tokens: u/you, plz/please, pls/please, thx/thanks.

    Example: expand('u, plz reply; thx!') == 'you, please reply; thanks!'.
    CLI: expand TEXT emits a JSON string. Offline, stdlib-only and opt-in;
    analyze() and Vazir's language route never apply this transformation.
    Empty/unknown/incomplete tokens stay as supplied; non-str raises TypeError.
    Whole tokens only; lower/title/upper case and spacing are preserved.
    Ambiguous r/ur/b4/etc. are deliberately not guessed. Non-ASCII letters or
    marks (including Urdu), known Roman Urdu cues, and code/link-like input
    cause whole-input abstention. Emoji and ordinary punctuation stay intact.
    Roman Urdu detection is a conservative cue heuristic, not language proof;
    unknown code-switching and the English-chat sense of 'u' remain ambiguous.
    No translation, grammar rewriting or automatic cleanup is attempted.
    """
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    if any(not c.isascii() and ud.category(c)[0] in 'LM' for c in text):
        return text
    # Leave references, quoted text, identifiers and code-like input untouched.
    if re.search(r"[\"'@/\\_`{}<>=]|https?:|www\.", text):
        return text
    words = set(re.findall(r'[a-z]+', text.lower()))
    words.update(tokens(normalize_roman(text)))
    roman = set(ROMAN_URDU) - {'please'}
    roman |= set('kya kia mera meri mere hum ham aaj kal bohat bahut shukriya salam salaam dost chahiye nahi nahin nhi nai ap mujhay mujhy kr kro hn hy han acha achha theek thik'.split())
    if words & roman:
        return text
    replacements = {'u': 'you', 'plz': 'please', 'pls': 'please', 'thx': 'thanks'}

    def replace(match):
        word = match[0]
        full = replacements.get(word.lower())
        if full is None:
            return word
        if word.islower():
            return full
        if word.isupper():
            return full.upper()
        if word.istitle():
            return full.capitalize()
        return word

    # Preserve domain references, but allow sentence-final punctuation.
    if re.search(r'(?:[\w-]+\.)+[A-Za-z]{2,}', text):
        return text
    return re.sub(r'(?<![\w-])[A-Za-z]+(?![\w-])', replace, text)


def shorten(text):
    """Conservatively remove English padding; return a string, offline.

    Example: shorten('Basically, we need this in order to save time.')
    returns 'we need this to save time.'. CLI: shorten TEXT emits JSON.
    Only leading 'basically,'/'actually,' and 'in order to' before an
    allowlisted English verb are eligible. Actually without a comma can
    signal contrast; basically inside a clause can qualify meaning: keep both.
    Empty/incomplete/uncertain input is unchanged; non-str raises TypeError.
    No summary, truncation, translation or global whitespace normalization.
    ASCII English evidence is required; known Roman Urdu cues, non-ASCII,
    quotes, URLs, addresses, paths and code-like text cause abstention.
    Language evidence is heuristic, not a guarantee for unseen code-switching.
    Opt-in only: no existing API or integration route calls this function.
    """
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    if not text or not text.isascii():
        return text
    if re.search(r"[\"'@/\\_\x60{}<>]|https?:|www\.", text):
        return text
    words = set(tokens(normalize_roman(text)))
    roman = set(ROMAN_URDU) - {'please'}
    roman |= set('kya kia mera meri mere hum ham aaj kal bohat bahut shukriya salam salaam dost chahiye'.split())
    if words & roman:
        return text
    evidence = _language_confidence(text)
    if evidence['language'] != 'english' or evidence['confidence'] < 0.65:
        return text
    # Do not consume paragraph boundaries or remove a filler-only fragment.
    text = re.sub(
        r'\A([ \t]*)(?:basically|actually),[ \t]+(?=[A-Za-z])',
        r'\1', text, flags=re.IGNORECASE)
    # Whole phrases only, not identifiers/joined words; no incomplete purpose.
    return re.sub(
        r'(?<![\w.-])in[ \t]+order[ \t]+to(?=[ \t]+(?:save|help|make|keep|find|learn|reduce|improve|avoid|complete|finish|use|read|write|open|close)\b)',
        lambda m: 'TO' if m[0].isupper() else 'To' if m[0][0].isupper() else 'to',
        text, flags=re.IGNORECASE)


def simplify(text):
    """Replace only four explicit English words with easier words.

    Example: simplify('Utilize this purchase') == 'Use this buy'.
    Returns a string; empty input stays empty; non-strings raise TypeError.
    Offline stdlib only. Unknown words, Roman Urdu and Urdu stay unchanged.
    No translation, stemming or guessing: utilize/use, purchase/buy,
    approximately/about and sufficient/enough are the entire allowlist.
    Lower/title/upper case and formatting are retained; mixed case, URLs,
    emails, paths, domains, identifiers and joined words are left alone.
    This is opt-in and never changes analyze() or Vazir routing.
    """
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    replacements = {
        'utilize': 'use', 'purchase': 'buy',
        'approximately': 'about', 'sufficient': 'enough',
    }
    pattern = re.compile(
        r'(?:[A-Za-z][A-Za-z0-9+.-]*://|www\.)[^\s]+'
        r'|[\w.+-]+@[\w.-]+\.[\w-]+'
        r'|[\w./\\:-]*[/\\][\w./\\:-]*'
        r'|(?:[\w-]+\.)+[A-Za-z]{2,}(?:[/?#][^\s]*)?'
        r"|[\w\u0300-\u036f\u0900-\u097f\u0600-\u06ff]+(?:['’-][\w]+)*"
    )

    def replace(match):
        word = match.group()
        easy = replacements.get(word.lower())
        if easy is None:
            return word
        if word.islower():
            return easy
        if word.isupper():
            return easy.upper()
        if word.istitle():
            return easy.capitalize()
        return word

    return pattern.sub(replace, text)


def fix_typos(text):
    """Fix a small allowlist of English/Hinglish typos; return a string.

    Opt-in and offline: no fuzzy spelling, translation or whitespace cleanup.
    Unknown words (including Roman Urdu) and mixed-case tokens are unchanged.
    Lower/title/upper case is retained. URLs, emails, paths, identifiers and
    hyphenated/apostrophized words are left alone. Ambiguous 'teh' is always
    read as English 'the'; 'tehk' becomes Hinglish 'theek'. This is not a
    general spellchecker. Empty input stays empty; non-strings raise TypeError.
    """
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    corrections = {
        'teh': 'the', 'tehk': 'theek', 'recieve': 'receive',
        'recieved': 'received', 'recieving': 'receiving',
        'definately': 'definitely', 'seperate': 'separate',
        'becuase': 'because', 'adress': 'address', 'tommorow': 'tomorrow',
        'thier': 'their', 'wierd': 'weird', 'plese': 'please',
    }
    pattern = re.compile(
        r'(?:[A-Za-z][A-Za-z0-9+.-]*://|www\.)[^\s]+'
        r'|[\w.+-]+@[\w.-]+\.[\w-]+'
        r'|[\w./\\:-]*[/\\][\w./\\:-]*'
        r"|[\w\u0300-\u036f\u0900-\u097f\u0600-\u06ff]+(?:['’-][\w]+)*"
    )

    def replace(match):
        word = match.group()
        fixed = corrections.get(word.lower())
        if fixed is None:
            return word
        if word.islower():
            return fixed
        if word.isupper():
            return fixed.upper()
        if word.istitle():
            return fixed.capitalize()
        return word

    return pattern.sub(replace, text)


def tone_check(text):
    """Return 'formal', 'casual' or 'neutral' from explicit register cues.

    Offline lexical heuristic, not a politeness judgment or language detector.
    Whole-word aap/tum equivalents (Roman, Hindi, Urdu) count two votes;
    honorific requests, slang and chat-style Hinglish count one. Any emoji
    contributes one casual vote (not one per code point). Higher score wins;
    ties, empty and cue-free/incomplete input are neutral. Ordinary Hinglish
    words such as hai/kya alone do not imply casual tone. Non-str: TypeError.
    Example: tone_check('Aap kripya bhejiye') == 'formal'.
    analyze(), all legacy APIs and Vazir routing are deliberately unchanged.
    """
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    words = tokens(normalize_roman(text))
    formal_address = {'aap', 'आप', 'آپ'}
    casual_address = {'tum', 'tu', 'तुम', 'तू', 'تم', 'تو'}
    polite = {'kripya', 'kripaya', 'kijiye', 'kariye', 'bataye', 'bhejiye',
              'ji', 'sir', 'madam', 'regards', 'sincerely', 'kindly',
              'कृपया', 'कीजिए', 'बताइए', 'जी', 'براہ', 'فرمائیں', 'کیجیے', 'جناب'}
    chat = {'yaar', 'yar', 'bro', 'dude', 'lol', 'lmao', 'haha', 'hey',
            'arre', 'arey', 'mast', 'bindaas', 'bindass', 'jugaad', 'chill',
            'btw', 'idk', 'thx', 'cya',
            'यार', 'अरे', 'मस्त', 'یار', 'ارے'}
    # Keep raw chat abbreviations: normalize_roman maps plz to please.
    raw_words = tokens(text)
    formal = sum(2 if w in formal_address else int(w in polite) for w in words)
    casual = sum(2 if w in casual_address else int(w in chat) for w in words)
    casual += sum(w in {'plz', 'pls'} for w in raw_words)
    emoji = re.search(
        r'[#*0-9]\ufe0f?\u20e3|[\U0001f000-\U0001faff\u2600-\u27bf'
        r'\u2b50\u2b55\u3030\u303d\u3297\u3299]', text)
    casual += int(emoji is not None)
    return 'formal' if formal > casual else 'casual' if casual > formal else 'neutral'


def redact(text):
    """Replace likely sensitive spans with [REDACTED], without other cleanup.

    Opt-in, offline stdlib heuristic, not a guarantee of anonymization. Covers
    emails, scheme/www URLs, and numeric runs with 10+ Unicode decimal digits
    (phones, Aadhaar and cards), including spaces, hyphens and parentheses.
    No checksum validation: privacy takes priority over numeric false positives.
    Short/incomplete numbers, bare domains and obfuscated addresses may remain.
    Numbers embedded in word identifiers are left alone. Surrounding text and
    punctuation are preserved; empty strings stay empty; non-str raises TypeError.
    Example: redact('mail a@example.invalid') == 'mail [REDACTED]'.
    """
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    pattern = re.compile(
        r"(?P<url>(?:[a-z][a-z0-9+.-]*://|www\.)[^\s<>\"'،؛؟۔]+)"
        r"|(?P<email>[\w.!#$%&'*+/=?^\x60{|}~-]+@(?:[\w-]+\.)+[\w-]{2,})"
        r"|(?P<number>(?<!\w)\+?\(?\d(?:[\d \t\u00a0\u202f().-]*\d)?(?!\w))",
        re.IGNORECASE)

    def replace(match):
        value = match[0]
        if match.lastgroup == 'number':
            if sum(c.isdecimal() for c in value) < 10:
                return value
        if match.lastgroup == 'url':
            # Keep sentence punctuation and unmatched closing delimiters.
            tail = ''
            while value and (value[-1] in '.,!?;:' or
                             (value[-1] in ')]}' and
                              value.count(value[-1]) >
                              value.count({')': '(', ']': '[', '}': '{'}[value[-1]]))):
                tail = value[-1] + tail
                value = value[:-1]
            return '[REDACTED]' + tail
        return '[REDACTED]'

    return pattern.sub(replace, text)


def clean_text(text):
    """Clean chat noise without translation or changing legacy analysis APIs.

    Return NFC text with collapsed whitespace, emoji removed, runs of three
    or more identical letters shortened to one, and repeated punctuation
    shortened to one. Preserve case, digits, ordinary doubles (book/paani),
    Hindi vowel marks and Urdu diacritics. This is conservative cleanup, not
    spelling correction: expressive and genuine triple letters are ambiguous.
    Non-string input raises TypeError; empty/noise-only input returns ''.
    """
    if not isinstance(text, str):
        raise TypeError('text must be a string')
    text = ud.normalize('NFC', text)
    # Keycaps must be removed before their digit/variation-selector parts.
    text = re.sub(r'[#*0-9]\ufe0f?\u20e3', ' ', text)
    text = re.sub(r'[\U0001f000-\U0001faff\u2600-\u27bf\u2300-\u23ff\u2b50\u2b55\u3030\u303d\u3297\u3299]', ' ', text)
    # Drop emoji presentation/joining/tag remnants; keep Indic/Urdu marks.
    text = re.sub(r'[\ufe0e\ufe0f\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff\U000e0020-\U000e007f]', '', text)
    text = ''.join(' ' if ud.category(c) == 'Cc' else c for c in text)
    text = re.sub(r'(.)\1{2,}',
                  lambda m: m[1] if ud.category(m[1]).startswith('L') else m[0], text)
    text = re.sub(r'([!?.,،؛؟۔…])\1+', r'\1', text)
    return ' '.join(text.split())


def sentiment_score(text):
    """Return a deterministic sentiment strength in [-1.0, 1.0].

    V7 offline lexical heuristic, not confidence or sarcasm detection. Ordinary
    Hinglish/Urdu mood words have strength 0.5; zabardast/behtareen/nafrat have
    strength 0.9. An immediately preceding bahut/bohat/very (or Urdu equivalent)
    multiplies strength by 1.5; thoda/thori/slightly by 0.5, capped at 1.0.
    Average signed mood strengths, ignoring unknown words; no moods gives 0.0.
    Negation follows detect_sentiment's nearest-within-three-token rule, ties
    left, double negation cancels, punctuation/contrast ends scope. This new
    API does not change analyze or the legacy categorical sentiment API.
    Example: sentiment_score('bahut achha') == 0.75. Non-str raises TypeError.
    """
    positive = {'achha', 'acha', 'accha', 'achhi', 'achi', 'achhe', 'ache',
                'badhiya', 'badiya', 'khush', 'khushi', 'zabardast', 'behtareen',
                'اچھا', 'اچھی', 'اچھے', 'بڑھیا', 'خوش', 'خوشی', 'زبردست', 'بہترین'}
    negative = {'bura', 'buri', 'bure', 'gussa', 'ghussa', 'udaas', 'udas',
                'kharab', 'nafrat', 'برا', 'بری', 'برے', 'غصہ', 'غصّہ',
                'اداس', 'خراب', 'نفرت'}
    negators = {'nahi', 'mat', 'nah', 'نہیں', 'نہ', 'مت'}
    strong = {'zabardast', 'behtareen', 'nafrat', 'زبردست', 'بہترین', 'نفرت'}
    intensifiers = {'bahut', 'bohat', 'bahot', 'very', 'بہت'}
    diminishers = {'thoda', 'thori', 'thodi', 'slightly', 'تھوڑا', 'تھوڑی'}
    votes = []
    clauses = re.split(r'[.,!?;:\n\r،؛؟۔]+|\b(?:lekin|magar|but|لیکن|مگر)\b',
                       normalize_roman(text))
    for clause in clauses:
        words = tokens(clause)
        moods = {i: (word in positive) - (word in negative)
                 for i, word in enumerate(words)
                 if word in positive or word in negative}
        flips = Counter()
        for i, word in enumerate(words):
            if word in negators and moods:
                nearest = min(moods, key=lambda j: (abs(j - i), j))
                if abs(nearest - i) <= 3:
                    flips[nearest] += 1
        for i, vote in moods.items():
            strength = 0.9 if words[i] in strong else 0.5
            previous = words[i - 1] if i else ''
            if previous in intensifiers:
                strength *= 1.5
            elif previous in diminishers:
                strength *= 0.5
            votes.append((-vote if flips[i] % 2 else vote) * min(1.0, strength))
    return max(-1.0, min(1.0, round(sum(votes) / len(votes), 6))) if votes else 0.0


def detect_sentiment(text):
    """Return positive, negative or neutral using whole-word mood votes.

    Offline V4 heuristic for Roman Hinglish and Urdu (not a language model).
    Case, Urdu marks and punctuation are normalized; ties, unknown words and
    empty/fragments without mood words are neutral. Each mood token votes once
    per occurrence. Each negator flips only the nearest mood within three
    tokens (ties attach left), never across punctuation or contrast words.
    Double negation cancels. Sarcasm and broader context are not interpreted.
    Example: detect_sentiment('bahut achha!') == 'positive'.
    Non-string inputs raise TypeError; no files or network are used.
    """
    positive = {'achha', 'acha', 'accha', 'achhi', 'achi', 'achhe', 'ache',
                'badhiya', 'badiya', 'khush', 'khushi', 'zabardast', 'behtareen',
                'اچھا', 'اچھی', 'اچھے', 'بڑھیا', 'خوش', 'خوشی', 'زبردست', 'بہترین'}
    negative = {'bura', 'buri', 'bure', 'gussa', 'ghussa', 'udaas', 'udas',
                'kharab', 'nafrat', 'برا', 'بری', 'برے', 'غصہ', 'غصّہ',
                'اداس', 'خراب', 'نفرت'}
    negators = {'nahi', 'mat', 'nah', 'نہیں', 'نہ', 'مت'}
    score = 0
    # Split before tokenization so negation cannot leak into another clause.
    clauses = re.split(r'[.,!?;:\n\r،؛؟۔]+|\b(?:lekin|magar|but|لیکن|مگر)\b',
                       normalize_roman(text))
    for clause in clauses:
        words = tokens(clause)
        moods = {i: (word in positive) - (word in negative)
                 for i, word in enumerate(words)
                 if word in positive or word in negative}
        flips = Counter()
        for i, word in enumerate(words):
            if word in negators and moods:
                nearest = min(moods, key=lambda j: (abs(j - i), j))
                if abs(nearest - i) <= 3:
                    flips[nearest] += 1
        score += sum(-vote if flips[i] % 2 else vote
                     for i, vote in moods.items())
    return 'positive' if score > 0 else 'negative' if score < 0 else 'neutral'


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
                      'ة': 'ہ', 'ۀ': 'ہ', '\u2066': '', '\u2067': '', '\u2068': '', '\u2069': '',
                      '\u202a': '', '\u202b': '', '\u202c': '', '\ufeff': '',
                      '\u200c': '', '\u200d': '', '\u200e': '', '\u200f': ''})


def normalize(text):
    """Fold compatibility forms, case, common Urdu variants and vowel marks."""
    if not isinstance(text, str):
        raise TypeError('expected a string')
    text = ud.normalize('NFKC', text).casefold().translate(FOLD)
    return ''.join(c for c in text if not (ud.category(c).startswith('M')
                   and 'ARABIC' in ud.name(c, '')))


# Conservative word aliases: do not collapse arbitrary repeated Latin letters.
ROMAN_WORDS = {
    'ap': 'aap', 'aap': 'aap', 'mein': 'main', 'mai': 'main',
    'mujhey': 'mujhe', 'mujhay': 'mujhe', 'mje': 'mujhe',
    'nhi': 'nahi', 'nahin': 'nahi', 'han': 'haan',
    'kyun': 'kyon', 'kyu': 'kyon', 'q': 'kyon',
    'kesay': 'kaise', 'kaisey': 'kaise', 'kese': 'kaise',
    'btao': 'batao', 'bataiye': 'bataye', 'plz': 'please',
    'kr': 'kar', 'kro': 'karo', 'kren': 'karen',
}
ROMAN_URDU = {
    'aap': 'آپ', 'main': 'میں', 'mujhe': 'مجھے', 'nahi': 'نہیں',
    'haan': 'ہاں', 'kyon': 'کیوں', 'kaise': 'کیسے', 'batao': 'بتاؤ',
    'bataye': 'بتائیں', 'please': 'پلیز', 'kar': 'کر', 'karo': 'کرو',
    'karen': 'کریں', 'hai': 'ہے', 'hain': 'ہیں', 'ho': 'ہو',
    'hun': 'ہوں', 'hoon': 'ہوں', 'tum': 'تم', 'ye': 'یہ', 'yeh': 'یہ',
    'woh': 'وہ', 'wo': 'وہ', 'aur': 'اور', 'ka': 'کا', 'ki': 'کی',
    'ke': 'کے', 'ko': 'کو', 'se': 'سے', 'par': 'پر', 'kahan': 'کہاں',
    'kab': 'کب', 'kaun': 'کون', 'kitna': 'کتنا', 'likho': 'لکھو',
    'khol': 'کھول', 'kholo': 'کھولو', 'padho': 'پڑھو', 'bhejo': 'بھیجو',
    'chalao': 'چلاؤ', 'band': 'بند', 'kijiye': 'کیجیے', 'do': 'دو',
    'mujh': 'مجھ', 'acha': 'اچھا', 'achha': 'اچھا', 'theek': 'ٹھیک',
}
for _group in ALIASES:
    _urdu = next((w for w in _group if any('ARABIC' in ud.name(c, '')
                                         for c in w)), None)
    if _urdu:
        for _word in _group:
            if _word.isascii():
                ROMAN_URDU[_word] = _urdu


def normalize_roman(text):
    """Canonicalize known Roman spellings, retaining punctuation and unknown words."""
    return re.sub(r'[a-z]+', lambda m: ROMAN_WORDS.get(m[0], m[0]), normalize(text))


def detect_script(text):
    """Script hint, not language ID; Arabic letters need not actually be Urdu."""
    scripts = set()
    for c in normalize(text):
        if ud.category(c).startswith('L'):
            name = ud.name(c, '')
            scripts.add(next((label for prefix, label in
                             (('LATIN', 'roman'), ('ARABIC', 'urdu'),
                              ('DEVANAGARI', 'devanagari'))
                             if name.startswith(prefix)), 'other'))
    return next(iter(scripts)) if len(scripts) == 1 else 'mixed' if scripts else 'unknown'


def _language_confidence(text):
    """Return uncalibrated lexical/script evidence, never a probability."""
    normalized = normalize_roman(text)
    letters = [c for c in normalized if ud.category(c).startswith('L')]
    if not letters:
        return {'language': 'unknown', 'confidence': 0.0}
    arabic = sum(ud.name(c, '').startswith('ARABIC') for c in letters)
    if arabic / len(letters) >= 0.6:
        # Arabic script is shared by several languages: label the script only.
        return {'language': 'urdu-script',
                'confidence': round(0.8 * arabic / len(letters), 3)}
    english = set(('the is are am you your this that these those hello world '
                   'hello thanks thank good morning evening how what where '
                   'when why with for from have has was were will would '
                   'could should can not yes no it its an and of to in '
                   'please open close read write file book water today '
                   'tomorrow weather my we they she he').split())
    # Shared English words must not become Roman Urdu evidence merely because
    # they also occur in the transliteration dictionary (main, do, band, ...).
    roman = (set(ROMAN_URDU) | set(('kya kia mera meri mere tumhara tumhari '
                                  'hum ham aaj kal bahut bohat shukriya '
                                  'salam salaam namaste dost chahiye').split()))
    roman -= english | {'main', 'do', 'band', 'me', 'us', 'hi', 'or', 'so', 'par', 'se'}
    words = tokens(normalized)
    r = sum(w in roman for w in words)
    e = sum(w in english for w in words)
    recognized = r + e
    latin = sum(ud.name(c, '').startswith('LATIN') for c in letters)
    if not recognized or latin / len(letters) < 0.6 or r == e:
        return {'language': 'unknown', 'confidence': 0.0}
    winner = max(r, e)
    coverage = winner / max(len(words), 1)
    margin = abs(r - e) / recognized
    # One-word fragments stay weak; repetitions cannot create high confidence.
    distinct = len({w for w in words if w in (roman if r > e else english)})
    confidence = min(0.95, 0.35 + 0.4 * coverage * margin
                     + 0.05 * min(distinct, 4)) * latin / len(letters)
    return {'language': 'roman-hinglish-urdu' if r > e else 'english',
            'confidence': round(confidence, 3)}


def detect_language(text, with_confidence=False):
    """Language hint; opt into V6 evidence with with_confidence=True.

    Default string results preserve the V2 API and analyze/integration output.
    Opt-in returns {language, confidence}; confidence is an uncalibrated score
    in [0, 1], not statistical certainty. Unsupported/ambiguous text abstains.
    Roman Hindi/Urdu are grouped, not distinguished. Non-strings raise TypeError.
    """
    if not isinstance(with_confidence, bool):
        raise TypeError('with_confidence must be a bool')
    if with_confidence:
        return _language_confidence(text)
    script = detect_script(text)
    if script == 'urdu':
        return 'urdu-script'
    if script == 'devanagari':
        return 'devanagari'
    words = tokens(normalize_roman(text))
    if any(w in ROMAN_URDU and w != 'please' for w in words):
        return 'roman-hinglish-urdu' if script == 'roman' else 'mixed'
    return 'mixed' if script == 'mixed' else 'unknown'


# Longest digraph first; a deterministic lossy fallback, not a dictionary/model.
ROMAN_LETTERS = dict(zip('abcdefghijklmnopqrstuvwxyz',
                         'ا ب ک د ے ف گ ہ ی ج ک ل م ن و پ ق ر س ت و و و کس ی ز'.split()))
ROMAN_DIGRAPHS = {'kh': 'خ', 'gh': 'غ', 'sh': 'ش', 'ch': 'چ',
                  'th': 'تھ', 'dh': 'دھ', 'ph': 'پھ', 'bh': 'بھ',
                  'aa': 'ا', 'ee': 'ی', 'ii': 'ی', 'oo': 'و', 'ai': 'ے',
                  'au': 'و', 'zh': 'ژ'}


def transliterate(text, *, mapped_only=False, diacritics=False):
    """Roman se Urdu badlo; default purana lossy fallback rakhta hai.

    diacritics=True sirf teashuda aeraab ke saath mapped mode chunta hai.
    mapped_only=True sirf bari lughat aur ASCII hindse badalta hai. Anjaan
    alfaz, unka case aur faasle mehfooz hain; yeh tarjuma nahin hai.
    Misal: transliterate('kitab 123', mapped_only=True) -> 'کتاب ۱۲۳'.
    """
    if mapped_only or diacritics:
        return _mapped_conversion(text, True, diacritics=diacritics)
    def word(match):
        value = match[0]
        if value in ROMAN_URDU:
            return ROMAN_URDU[value]
        out, i = [], 0
        while i < len(value):
            pair = value[i:i + 2]
            if pair in ROMAN_DIGRAPHS:
                out.append(ROMAN_DIGRAPHS[pair])
                i += 2
            else:
                out.append(ROMAN_LETTERS[value[i]])
                i += 1
        return ''.join(out)
    return re.sub(r'[a-z]+', word, normalize_roman(text))


def detect_intent(text):
    """Return sawal, command or statement. Questions take precedence.

    Punctuation/questions are heuristic; fragments default to statement.
    Quoted speech, negation and indirect requests need contextual understanding.
    """
    normalized = normalize_roman(text)
    words = tokens(normalized)
    questions = {'kya', 'kia', 'kyon', 'kaise', 'kaisa', 'kahan', 'kab',
                 'kaun', 'kitna', 'what', 'why', 'how', 'where', 'when',
                 'کیا', 'کیوں', 'کیسے', 'کیسا', 'کہاں', 'کب', 'کون', 'کتنا',
                 'क्या', 'कैसे', 'कहाँ', 'कब', 'कौन'}
    commands = {'karo', 'karen', 'batao', 'bataye', 'likho', 'kholo',
                'padho', 'bhejo', 'chalao', 'kijiye', 'please',
                'بتاؤ', 'بتائیں', 'کرو', 'کریں', 'لکھو', 'کھولو', 'بھیجو',
                'करो', 'बताओ', 'लिखो', 'खोलो'}
    if '?' in normalized or '؟' in normalized or (words and words[0] in questions):
        return 'sawal'
    if any(w in commands for w in words):
        return 'command'
    return 'statement'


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


def _legacy_romanize(text):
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


# Explicit whole-word readings recover vowels which Urdu normally omits.
# First spelling wins where the forward table contains Roman synonyms.
URDU_ROMAN = {}
for _roman, _script in ROMAN_URDU.items():
    URDU_ROMAN.setdefault(normalize(_script), _roman)
URDU_ROMAN.update({'اچھا': 'achha', 'ہوں': 'hoon', 'یہ': 'yeh', 'وہ': 'woh',
                   'نہیں': 'nahi', 'کھانا': 'khana', 'سلام': 'salam',
                   'خوش': 'khush', 'خراب': 'kharab', 'برا': 'bura'})
URDU_ASPIRATES = {'بھ': 'bh', 'پھ': 'ph', 'تھ': 'th', 'ٹھ': 'th',
                  'جھ': 'jh', 'چھ': 'chh', 'دھ': 'dh', 'ڈھ': 'dh',
                  'ڑھ': 'rh', 'کھ': 'kh', 'گھ': 'gh'}


def romanize(text, *, mapped_only=False, diacritics=False):
    """Urdu se Roman badlo; default purana lossy fallback rakhta hai.

    mapped_only=True sirf bari lughat aur Urdu hindse badalta hai. Anjaan
    alfaz aur faasle mehfooz hain. Khali input khali; ghair-string TypeError.
    Misal: romanize('کتاب ۱۲۳', mapped_only=True) -> 'kitab 123'.
    """
    if mapped_only or diacritics:
        return _mapped_conversion(text, False, diacritics=diacritics)
    if not isinstance(text, str):
        raise TypeError('expected a string')

    def word(match):
        value = normalize(match[0])
        if value in URDU_ROMAN:
            return URDU_ROMAN[value]
        out, i = [], 0
        while i < len(value):
            pair = value[i:i + 2]
            if pair in URDU_ASPIRATES:
                out.append(URDU_ASPIRATES[pair])
                i += 2
            else:
                out.append(URDU.get(value[i], value[i]))
                i += 1
        return ''.join(out)

    text = ud.normalize('NFKC', text)
    text = re.sub(r'[\u0620-\u065f\u066e-\u06d3\u06d5-\u06ed\u06fa-\u06ff\u0750-\u077f\u08a0-\u08ff\u200c-\u200f\u202a-\u202c\u2066-\u2069\ufeff]+', word, text)
    return re.sub(r'[\u0900-\u097f]+', lambda m: _legacy_romanize(m[0]), text)



# Sirf opt-in mode ki lughat; purani tables ko tabdeel nahin karte.
MAPPED_ROMAN_URDU = dict(ROMAN_URDU)
MAPPED_ROMAN_URDU.update({
    'kitab': 'کتاب', 'qalam': 'قلم', 'kaghaz': 'کاغذ',
    'darwaza': 'دروازہ', 'khirki': 'کھڑکی', 'kursi': 'کرسی',
    'mez': 'میز', 'kamra': 'کمرہ', 'makan': 'مکان',
    'shehar': 'شہر', 'gaon': 'گاؤں', 'rasta': 'راستہ',
    'safar': 'سفر', 'musafir': 'مسافر', 'manzil': 'منزل',
    'subah': 'صبح', 'shaam': 'شام', 'raat': 'رات',
    'dopahar': 'دوپہر', 'waqt': 'وقت', 'lamha': 'لمحہ',
    'hafta': 'ہفتہ', 'mahina': 'مہینہ', 'saal': 'سال',
    'suraj': 'سورج', 'chand': 'چاند', 'sitara': 'ستارہ',
    'aasman': 'آسمان', 'zameen': 'زمین', 'badal': 'بادل',
    'barish': 'بارش', 'hawa': 'ہوا', 'dhoop': 'دھوپ',
    'darakht': 'درخت', 'phool': 'پھول', 'patta': 'پتہ',
    'darya': 'دریا', 'samandar': 'سمندر', 'pahar': 'پہاڑ',
    'roti': 'روٹی', 'chawal': 'چاول', 'doodh': 'دودھ',
    'chai': 'چائے', 'namak': 'نمک', 'cheeni': 'چینی',
    'dost': 'دوست', 'dosti': 'دوستی', 'mehmaan': 'مہمان',
    'ustad': 'استاد', 'talib': 'طالب', 'sabaq': 'سبق',
    'sawal': 'سوال', 'jawab': 'جواب', 'ilm': 'علم',
    'zuban': 'زبان', 'lafz': 'لفظ', 'jumla': 'جملہ',
    'kahani': 'کہانی', 'khabar': 'خبر', 'akhbar': 'اخبار',
    'madad': 'مدد', 'mehnat': 'محنت', 'umeed': 'امید',
    'khushi': 'خوشی', 'gham': 'غم', 'sukoon': 'سکون',
    'sehat': 'صحت', 'dawa': 'دوا', 'bimar': 'بیمار',
    'bazaar': 'بازار', 'dukan': 'دکان', 'qeemat': 'قیمت',
    'sasta': 'سستا', 'mehnga': 'مہنگا', 'paisa': 'پیسہ',
    'naya': 'نیا', 'purana': 'پرانا', 'chhota': 'چھوٹا',
    'bara': 'بڑا', 'saaf': 'صاف', 'ganda': 'گندا',
    'tez': 'تیز', 'ahista': 'آہستہ', 'qareeb': 'قریب',
    'door': 'دور', 'andar': 'اندر', 'bahar': 'باہر',
    'upar': 'اوپر', 'neeche': 'نیچے', 'pehle': 'پہلے',
    'baad': 'بعد', 'hamesha': 'ہمیشہ', 'kabhi': 'کبھی',
    'zaroor': 'ضرور', 'shayad': 'شاید', 'shukriya': 'شکریہ',
})
# V3 ki izafi lughat sirf opt-in conversion mein istemal hoti hai.
MAPPED_ROMAN_URDU.update({
    'mohabbat': 'محبت', 'zindagi': 'زندگی', 'khwab': 'خواب',
    'khayal': 'خیال', 'yaad': 'یاد', 'dil': 'دل', 'aankh': 'آنکھ',
    'haath': 'ہاتھ', 'paon': 'پاؤں', 'sar': 'سر', 'chehra': 'چہرہ',
    'bachcha': 'بچہ', 'bachche': 'بچے', 'walid': 'والد', 'walida': 'والدہ',
    'bhai': 'بھائی', 'behen': 'بہن', 'beti': 'بیٹی', 'beta': 'بیٹا',
    'khandan': 'خاندان', 'rishta': 'رشتہ', 'insaan': 'انسان',
    'kitabein': 'کتابیں', 'maktab': 'مکتب', 'dars': 'درس',
    'talim': 'تعلیم', 'taleem': 'تعلیم', 'imtihaan': 'امتحان',
    'safha': 'صفحہ', 'harf': 'حرف', 'maani': 'معنی', 'tarjuma': 'ترجمہ',
    'khana': 'کھانا', 'nashta': 'ناشتہ', 'sabzi': 'سبزی', 'phal': 'پھل',
    'seb': 'سیب', 'aam': 'آم', 'gosht': 'گوشت', 'anda': 'انڈا',
    'machhli': 'مچھلی', 'mirch': 'مرچ', 'tel': 'تیل', 'aata': 'آٹا',
    'daal': 'دال', 'plate': 'پلیٹ', 'chamach': 'چمچ',
    'hospital': 'ہسپتال', 'doctor': 'ڈاکٹر', 'mareez': 'مریض',
    'ilaaj': 'علاج', 'bukhar': 'بخار', 'dard': 'درد', 'aaram': 'آرام',
    'zaroorat': 'ضرورت', 'ijazat': 'اجازت', 'maafi': 'معافی',
    'mubarak': 'مبارک', 'khair': 'خیر', 'khuda': 'خدا', 'hafiz': 'حافظ',
    'alaikum': 'علیکم', 'wazahat': 'وضاحت', 'misaal': 'مثال',
    'mashwara': 'مشورہ', 'faisla': 'فیصلہ', 'zimmedari': 'ذمہ داری',
    'kaam': 'کام', 'aaj': 'آج', 'kal': 'کل', 'phir': 'پھر',
})
# Lambi ibarat pehle milti hai; sirf darmiyani space/tab qabool hain.
MAPPED_PHRASES = {
    'aap kaise hain': 'آپ کیسے ہیں',
    'kaise ho': 'کیسے ہو', 'kya haal hai': 'کیا حال ہے',
    'khuda hafiz': 'خدا حافظ', 'assalam alaikum': 'السلام علیکم',
    'bohat shukriya': 'بہت شکریہ', 'phir milenge': 'پھر ملیں گے',
}
# Teashuda aeraab hi lagao; anjaan lafz par koi andaza nahin.
MAPPED_DIACRITICS = {
    'کتاب': 'کِتاب', 'قلم': 'قَلَم', 'علم': 'عِلْم',
    'محبت': 'مُحَبَّت', 'خدا': 'خُدا', 'شکریہ': 'شُکْرِیہ',
    'صبح': 'صُبْح', 'دل': 'دِل', 'تم': 'تُم', 'خوشی': 'خُوشی',
}

MAPPED_URDU_ROMAN = dict(URDU_ROMAN)
for _roman, _script in MAPPED_ROMAN_URDU.items():
    MAPPED_URDU_ROMAN.setdefault(normalize(_script), _roman)


def _mapped_conversion(text, to_urdu, *, diacritics=False):
    """Lughat, lambi ibarat aur hindse badlo; anjaan matn mehfooz rakho.

    Roman ka case nazarandaz aur Urdu ke aeraab normalize hote hain.
    Ibarat sirf space/tab par milti hai, punctuation ya newline par nahin.
    Pehle sab se lambi ibarat milti hai. Barabar lafzon wali ibarat ke
    faasle asal rehte hain; warna lughat ka teashuda faasla aata hai.
    diacritics=True mapped mode chunta hai aur sirf maloom Urdu alfaz par
    teashuda zer, zabar, pesh, sukoon aur shadda lagata hai. Yeh aam
    vocalizer ya tarjuma nahin. Default aeraab nahin lagata; purane
    be-flag APIs waise hi rehte hain. Ghair-string par TypeError hai.
    """
    if not isinstance(text, str):
        raise TypeError('expected a string')
    table = MAPPED_ROMAN_URDU if to_urdu else MAPPED_URDU_ROMAN
    key = str.casefold if to_urdu else normalize
    phrases = (MAPPED_PHRASES if to_urdu else
               {normalize(v): k for k, v in MAPPED_PHRASES.items()})
    # Har lafz aur har separator alag rakho taake formatting na kho jaye.
    parts, word = [], []
    for char in text:
        if ud.category(char)[0] in 'LMN' or char == '_':
            word.append(char)
        else:
            if word:
                parts.append(''.join(word))
                word = []
            parts.append(char)
    if word:
        parts.append(''.join(word))
    patterns = sorted(((k.split(), v) for k, v in phrases.items()),
                      key=lambda pair: len(pair[0]), reverse=True)
    out, i = [], 0
    while i < len(parts):
        found = False
        for words, replacement in patterns:
            j, gaps = i, []
            for n, expected in enumerate(words):
                if j >= len(parts) or key(parts[j]) != expected:
                    break
                j += 1
                if n < len(words) - 1:
                    gap = ''
                    while j < len(parts) and parts[j] in (' ', '\t'):
                        gap += parts[j]
                        j += 1
                    if not gap:
                        break
                    gaps.append(gap)
            else:
                targets = replacement.split()
                if len(targets) == len(words):
                    replacement = targets[0] + ''.join(
                        gap + target for gap, target in zip(gaps, targets[1:]))
                out.append(replacement)
                i, found = j, True
                break
        if not found:
            out.append(table.get(key(parts[i]), parts[i]))
            i += 1
    result = ''.join(out)
    if to_urdu and diacritics:
        result = re.sub(r'[\u0620-\u065f\u066e-\u06d3]+',
                        lambda m: MAPPED_DIACRITICS.get(normalize(m[0]), m[0]), result)
    source, target = ('0123456789', '۰۱۲۳۴۵۶۷۸۹')
    if not to_urdu:
        source, target = target, source
    return result.translate(str.maketrans(source, target))


def _key(word):
    for group in ALIASES:
        if word in group:
            return group[0]
    return _legacy_romanize(word)


def fill_template(template, values):
    """Fill simple {name} fields once; return text, ignoring unused values.

    template must be str and values a dict. Used values are converted with str.
    Names must be identifiers (case-sensitive); {{ and }} mean literal braces.
    Missing names raise KeyError. Broken braces, positional fields, attribute/
    index access, conversions and format specs raise ValueError. No evaluation,
    recursive substitution or implicit cleaning; values are never modified.
    """
    from string import Formatter
    if not isinstance(template, str):
        raise TypeError('template must be a string')
    if not isinstance(values, dict):
        raise TypeError('values must be a dict')
    parts = list(Formatter().parse(template))
    for _, name, spec, conversion in parts:
        if name is not None:
            if not name.isidentifier() or spec or conversion is not None:
                raise ValueError('only simple named placeholders are supported')
            if name not in values:
                raise KeyError(name)
    return ''.join(literal + (str(values[name]) if name is not None else '')
                   for literal, name, _, _ in parts)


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
            'scripts': dict(counts), 'romanized': _legacy_romanize(text),
            'normalized': normalize_roman(text), 'script': detect_script(text),
            'language_hint': detect_language(text), 'urdu': transliterate(text),
            'intent': detect_intent(text), 'sentiment': detect_sentiment(text)}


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
    # V3: ibarat, naye alfaz, aeraab aur purane defaults ke alag cases.
    assert transliterate('KAISE  ho?', mapped_only=True) == 'کیسے  ہو?'
    assert romanize('کیسے\tہو؟', mapped_only=True) == 'kaise\tho؟'
    assert transliterate('aap kaise hain', mapped_only=True) == 'آپ کیسے ہیں'
    assert romanize('پھر ملیں گے', mapped_only=True) == 'phir milenge'
    assert transliterate('phir milenge', mapped_only=True) == 'پھر ملیں گے'
    assert transliterate('phir, milenge', mapped_only=True) == 'پھر, milenge'
    assert transliterate('phir\nmilenge', mapped_only=True) == 'پھر\nmilenge'
    assert transliterate('xphir milenge_foo', mapped_only=True) == 'xphir milenge_foo'
    assert transliterate('mohabbat zindagi imtihaan', mapped_only=True) == 'محبت زندگی امتحان'
    assert romanize('محبت زندگی امتحان', mapped_only=True) == 'mohabbat zindagi imtihaan'
    assert transliterate('qalam ilm dil', diacritics=True) == 'قَلَم عِلْم دِل'
    assert transliterate('kitab mohabbat', mapped_only=True, diacritics=True) == 'کِتاب مُحَبَّت'
    assert romanize('کِتاب مُحَبَّت', diacritics=True) == 'kitab mohabbat'
    assert transliterate('qalam ilm dil', mapped_only=True) == 'قلم علم دل'
    assert transliterate('Unknown_foo 123!', diacritics=True) == 'Unknown_foo ۱۲۳!'
    for fn in (transliterate, romanize):
        for sample in ('Kya haal hai?', 'کھانا', 'Xyz 123', ''):
            assert fn(sample) == fn(sample, diacritics=False)
        assert fn('', diacritics=True) == ''
        for bad in (None, 7, [], {}):
            try:
                fn(bad, diacritics=True)
            except TypeError:
                pass
            else:
                raise AssertionError('aeraab mode ghair-string qabool hua')
    # Naye mode ki lughat, hindse, anjaan alfaz aur purane defaults jaancho.
    assert transliterate('Kitab qalam darwaza', mapped_only=True) == 'کتاب قلم دروازہ'
    assert romanize('کتاب قلم دروازہ', mapped_only=True) == 'kitab qalam darwaza'
    assert transliterate('0123456789', mapped_only=True) == '۰۱۲۳۴۵۶۷۸۹'
    assert romanize('۰۱۲۳۴۵۶۷۸۹', mapped_only=True) == '0123456789'
    assert transliterate('kitab 123 + ۴۵', mapped_only=True) == 'کتاب ۱۲۳ + ۴۵'
    assert romanize('کتاب ۱۲۳ + 45', mapped_only=True) == 'kitab 123 + 45'
    for fn in (romanize, transliterate):
        assert fn('', mapped_only=True) == ''
        assert fn('XyZ_foo CAFÉ अज्ञात ژژژِّ!  \n', mapped_only=True) == 'XyZ_foo CAFÉ अज्ञात ژژژِّ!  \n'
        for bad in (None, 1, [], {}, b'text'):
            try:
                fn(bad, mapped_only=True)
            except TypeError:
                pass
            else:
                raise AssertionError('mapped-only ghair-string qabool hua')
        for sample in ('Kya haal hai?', 'کھانا', 'Xyz 123', 'کتاب ۱۲۳', ''):
            assert fn(sample) == fn(sample, mapped_only=False)
    assert romanize('کھانا') == 'khana'
    assert transliterate('Kya haal hai?') == transliterate('Kya haal hai?', mapped_only=False)
    import contextlib
    import io
    for command, sample, expected in (
            ('romanize', 'کتاب ۱۲۳', 'kitab 123'),
            ('transliterate', 'kitab 123', 'کتاب ۱۲۳')):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            main([command, '--mapped-only', sample])
        assert json.loads(output.getvalue()) == expected
    for command, sample, expected in (
            ('transliterate', 'qalam ilm', 'قَلَم عِلْم'),
            ('romanize', 'قَلَم عِلْم', 'qalam ilm')):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            main([command, '--diacritics', sample])
        assert json.loads(output.getvalue()) == expected
    print('Vazir language mapped v3 selftests PASS')
    assert detect_mixed_language('aaj meeting hai') == {
        'mixed': True, 'roman_urdu_words': 2, 'english_words': 1, 'unknown_words': 0}
    assert detect_mixed_language('  AAJ\t MEETING\n hai!')['mixed'] is True
    assert detect_mixed_language('hello duniya')['mixed'] is True
    assert detect_mixed_language('aaj aaj meeting')['roman_urdu_words'] == 2
    assert detect_mixed_language('hello world')['mixed'] is False
    assert detect_mixed_language('aaj kal')['mixed'] is False
    assert detect_mixed_language('سلام meeting')['mixed'] is False
    assert detect_mixed_language('سلام meeting')['unknown_words'] == 1
    assert detect_mixed_language('aaj mee...')['mixed'] is False
    assert detect_mixed_language('main to is')['unknown_words'] == 3
    assert detect_mixed_language('') == detect_mixed_language('۱۲۳ !!!')
    assert detect_mixed_language('')['mixed'] is False
    for sample in ('aaj meeting hai', 'سلام دنیا', 'hello world', ''):
        old_functions = (analyze, transliterate, romanize, detect_intent,
                         detect_sentiment, sentiment_score, detect_language,
                         clean_text, redact, tone_check, fix_typos, simplify,
                         shorten, expand, title)
        before = [fn(sample) for fn in old_functions]
        for fn in (sentences, word_frequency, stem, ngrams, readability,
                   tokenize, normalize_spelling, formality, is_question,
                   dedupe_sentences, detect_mixed_language):
            fn(sample)
        assert [fn(sample) for fn in old_functions] == before
        assert fill_template('{text}', {'text': sample}) == sample
    for bad in (None, 1, True, b'text', [], {}):
        try:
            detect_mixed_language(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('v27 invalid input accepted')
    import contextlib
    import io
    for sample in ('', 'Aaj ka din acha hai?'):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            main(['detect-mixed-language', sample])
        assert json.loads(output.getvalue()) == detect_mixed_language(sample)
    with contextlib.redirect_stderr(io.StringIO()):
        try:
            main(['detect-mixed-language'])
        except SystemExit as exc:
            assert exc.code != 0
        else:
            raise AssertionError('missing CLI input accepted')

    assert dedupe_sentences('Salam! salam. Kal milo.') == ['Salam!', 'Kal milo.']
    assert dedupe_sentences('  Aaj\t milo!\n AAJ milo.') == ['Aaj milo!']
    assert dedupe_sentences('سلام دنیا۔ سلام دنیا!') == ['سلام دنیا۔']
    assert dedupe_sentences('Ready? ready. READY؟') == ['Ready?', 'ready.']
    assert dedupe_sentences('jao. mat jao.') == ['jao.', 'mat jao.']
    assert dedupe_sentences('adhura\nadhura') == ['adhura']
    assert dedupe_sentences('۱۲۳ !!!') == []
    assert dedupe_sentences('') == []
    sample = 'Salam. salam! Kal.'
    once = dedupe_sentences(sample)
    assert dedupe_sentences(' '.join(once)) == once
    for bad in (None, 1, True, b'text', [], {}):
        try:
            dedupe_sentences(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('v26 invalid input accepted')
    import contextlib
    import io
    for sample in ('', 'Aaj ka din acha hai?'):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            main(['dedupe-sentences', sample])
        assert json.loads(output.getvalue()) == dedupe_sentences(sample)
    with contextlib.redirect_stderr(io.StringIO()):
        try:
            main(['dedupe-sentences'])
        except SystemExit as exc:
            assert exc.code != 0
        else:
            raise AssertionError('missing CLI input accepted')

    assert is_question('Aap kahan hain') is True
    assert is_question('KYA\t haal\n hai') is True
    assert is_question('آپ کیسے ہیں؟') is True
    assert is_question('आप कहाँ हैं') is True
    assert is_question('Where is the book') is True
    assert is_question('chai?') is True
    assert is_question('؟') is True
    assert is_question('kya...') is True
    assert is_question('Aaj acha din hai.') is False
    assert is_question('somewhere showroom') is False
    assert is_question('') is False
    assert is_question('!!!') is False
    for bad in (None, 1, True, b'text', [], {}):
        try:
            is_question(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('v25 invalid input accepted')
    import contextlib
    import io
    for sample in ('', 'Aaj ka din acha hai?'):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            main(['is-question', sample])
        assert json.loads(output.getvalue()) == is_question(sample)
    with contextlib.redirect_stderr(io.StringIO()):
        try:
            main(['is-question'])
        except SystemExit as exc:
            assert exc.code != 0
        else:
            raise AssertionError('missing CLI input accepted')

    assert formality('aap kaise hain') == 'formal'
    assert formality('Tu idhar aa') == 'intimate'
    assert formality('  TUM!\n tumhara') == 'familiar'
    assert formality('آپ کیسے ہیں؟') == 'formal'
    assert formality('तू कैसा है') == 'intimate'
    assert formality('تُو') == 'intimate'
    assert formality('تو') == 'neutral'
    assert formality('aap aur tum') == 'mixed'
    assert formality('aap...') == 'formal'
    assert formality('tumult aapartment') == 'neutral'
    assert formality('') == 'neutral'
    assert formality('!!!') == 'neutral'
    for bad in (None, 1, True, b'text', [], {}):
        try:
            formality(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('v24 invalid input accepted')
    import contextlib
    import io
    for sample in ('', 'Aaj ka din acha hai?'):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            main(['formality', sample])
        assert json.loads(output.getvalue()) == formality(sample)
    with contextlib.redirect_stderr(io.StringIO()):
        try:
            main(['formality'])
        except SystemExit as exc:
            assert exc.code != 0
        else:
            raise AssertionError('missing CLI input accepted')

    assert normalize_spelling('aa h nhi acha') == 'a he nahi achha'
    assert normalize_spelling('  AA\t Hy!\n accha') == '  A\t Hai!\n achha'
    assert normalize_spelling('a he hai nahi achha') == 'a he hai nahi achha'
    assert normalize_spelling('aap khabar hmmm') == 'aap khabar hmmm'
    assert normalize_spelling('سلام है') == 'سلام है'
    assert normalize_spelling('h\u0301') == 'h\u0301'
    assert normalize_spelling("h's") == "h's"
    assert normalize_spelling('adhura h...') == 'adhura he...'
    assert normalize_spelling('') == ''
    sample = 'aa H hy NHI accha'
    assert normalize_spelling(normalize_spelling(sample)) == normalize_spelling(sample)
    for bad in (None, 1, True, b'text', [], {}):
        try:
            normalize_spelling(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('v23 invalid input accepted')
    import contextlib
    import io
    for sample in ('', 'Aaj ka din acha hai?'):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            main(['normalize-spelling', sample])
        assert json.loads(output.getvalue()) == normalize_spelling(sample)
    with contextlib.redirect_stderr(io.StringIO()):
        try:
            main(['normalize-spelling'])
        except SystemExit as exc:
            assert exc.code != 0
        else:
            raise AssertionError('missing CLI input accepted')

    assert tokenize('Aap kaise hain?') == ['Aap', 'kaise', 'hain']
    assert tokenize("  'Salam'\t aap-ka\n don't 🙂 ۱۲۳") == ['Salam', 'aap', 'ka', "don't", '۱۲۳']
    assert tokenize('آپ کیسے ہیں؟') == ['آپ', 'کیسے', 'ہیں']
    assert tokenize('کتابوں پر اِعراب') == ['کتابوں', 'پر', 'اِعراب']
    assert tokenize('kaise...') == ['kaise']
    assert tokenize('e\u0301') == ['é']
    assert tokenize('') == []
    assert tokenize('?! 🙂') == []
    for bad in (None, 1, True, b'text', [], {}):
        try:
            tokenize(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('v22 invalid input accepted')
    import contextlib
    import io
    for sample in ('', 'Aaj ka din acha hai?'):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            main(['tokenize', sample])
        assert json.loads(output.getvalue()) == tokenize(sample)
    with contextlib.redirect_stderr(io.StringIO()):
        try:
            main(['tokenize'])
        except SystemExit as exc:
            assert exc.code != 0
        else:
            raise AssertionError('missing CLI input accepted')

    assert readability('Aaj din acha hai.')['label'] == 'easy'
    assert readability('  Aaj\t din!\n Kal din?')['sentences'] == 2
    assert readability('سلام دنیا۔')['words'] == 2
    assert readability('adhura')['sentences'] == 1
    assert readability('') == readability('۱۲۳ !!!')
    assert readability('')['label'] == 'unknown'
    assert readability('cat. dog.')['score'] > readability('cat dog')['score']
    assert readability(' '.join(['internationalization'] * 100))['score'] == 0.0
    assert 0 <= readability('چھوٹی بات')['score'] <= 100
    for bad in (None, 1, True, b'text', [], {}):
        try:
            readability(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('v21 invalid input accepted')
    import contextlib
    import io
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        main(['readability', ''])
    assert json.loads(output.getvalue()) == readability('')
    with contextlib.redirect_stderr(io.StringIO()):
        try:
            main(['readability'])
        except SystemExit as exc:
            assert exc.code != 0
        else:
            raise AssertionError('missing CLI input accepted')

    assert ngrams('aaj kal aaj kal') == {'aaj kal': 2, 'kal aaj': 1}
    assert ngrams('  Aaj\t kal!\n Aaj kal') == {'aaj kal': 2}
    assert ngrams('سلام دنیا۔ سلام دنیا') == {'سلام دنیا': 2}
    assert ngrams('aaj. kal') == {}
    assert ngrams('adhura') == {}
    assert ngrams('a b c', 3) == {'a b c': 1}
    assert ngrams('') == {}
    for invalid in (0, 6, -1):
        try:
            ngrams('a b', invalid)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid n accepted')
    for invalid in (True, 2.0, '2', None):
        try:
            ngrams('a b', invalid)
        except TypeError:
            pass
        else:
            raise AssertionError('non-integer n accepted')
    for bad in (None, 1, True, b'text', [], {}):
        try:
            ngrams(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('v20 invalid input accepted')
    import contextlib
    import io
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        main(['ngrams', ''])
    assert json.loads(output.getvalue()) == ngrams('')
    with contextlib.redirect_stderr(io.StringIO()):
        try:
            main(['ngrams'])
        except SystemExit as exc:
            assert exc.code != 0
        else:
            raise AssertionError('missing CLI input accepted')

    assert stem('کتابوں') == 'کتاب'
    assert stem('किताबों') == 'किताब'
    assert stem('  KITABAIN  ') == 'kitab'
    assert stem('کتاب') == 'کتاب'
    assert stem('adhur') == 'adhur'
    assert stem('do lafz') == 'do lafz'
    assert stem('on') == 'on'
    assert stem('!!!') == '!!!'
    assert stem('') == ''
    for bad in (None, 1, True, b'text', [], {}):
        try:
            stem(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('v19 invalid input accepted')
    import contextlib
    import io
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        main(['stem', ''])
    assert json.loads(output.getvalue()) == stem('')
    with contextlib.redirect_stderr(io.StringIO()):
        try:
            main(['stem'])
        except SystemExit as exc:
            assert exc.code != 0
        else:
            raise AssertionError('missing CLI input accepted')

    assert word_frequency('Kitab kitab! kal') == {'kitab': 2, 'kal': 1}
    assert word_frequency('  سلام، سلام!\n') == {'سلام': 2}
    assert word_frequency('kitab adhuri') == {'kitab': 1, 'adhuri': 1}
    assert word_frequency('۱۲۳ !!!') == {}
    assert word_frequency('') == {}
    for bad in (None, 1, True, b'text', [], {}):
        try:
            word_frequency(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('v18 invalid input accepted')
    import contextlib
    import io
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        main(['word-frequency', ''])
    assert json.loads(output.getvalue()) == word_frequency('')
    with contextlib.redirect_stderr(io.StringIO()):
        try:
            main(['word-frequency'])
        except SystemExit as exc:
            assert exc.code != 0
        else:
            raise AssertionError('missing CLI input accepted')

    assert sentences('Salam! Kya haal hai?') == ['Salam!', 'Kya haal hai?']
    assert sentences('سلام۔ آپ کیسے ہیں؟') == ['سلام۔', 'آپ کیسے ہیں؟']
    assert sentences('  Aaj\t mausam\n acha...  kal') == ['Aaj mausam', 'acha...', 'kal']
    assert sentences('Price 3.14 hai.') == ['Price 3.14 hai.']
    assert sentences('adhura') == ['adhura']
    assert sentences(' !!! ۱۲۳ ') == []
    assert sentences('') == []
    for bad in (None, 1, True, b'text', [], {}):
        try:
            sentences(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('v17 invalid input accepted')

    # V16: normal, messy, incomplete, multilingual and failure paths.
    title_cases = (
        ('The school library needs new books for children',
         'school library needs new books children'),
        ('Aaj hum school ki taleem par baat karenge.',
         'Aaj school taleem baat karenge'),
        ('ہم بچوں کی تعلیم کے لیے نئی کتابیں لائیں گے',
         'بچوں تعلیم لیے نئی کتابیں لائیں'),
        ('  School,\t library   books! 🙂 ', 'School library books'),
        ('کتابوں پر اِعراب', 'کتابوں اِعراب'),
        ('School library', 'School library'),
        ('', ''), (' \t\n', ''), ('!!! 🙂 ۔ ؟', ''),
        ('school books...', 'school books'),
        ('School library needs new books students nahi',
         'School library needs new books nahi'),
        ('کتابیں خریدنا نہیں', 'کتابیں خریدنا نہیں'),
        ('Do not close school library', 'Do not close school library'),
        ('the and', 'the and'),
        ('Weather forecast. Library books library books.',
         'Library books library books'),
    )
    legacy = (analyze, transliterate, romanize, detect_intent,
              detect_sentiment, sentiment_score, detect_language, clean_text,
              redact, tone_check, fix_typos, simplify, shorten, expand)
    for text, expected in title_cases:
        before = [fn(text) for fn in legacy]
        assert title(text) == expected, (text, title(text))
        assert len(title(text).split()) <= 6
        assert title(text) == title(text)
        assert [fn(text) for fn in legacy] == before
        assert fill_template('{text}', {'text': text}) == text
        assert 'title' not in analyze(text)
    for bad in (None, 1, True, 1.5, b'text', [], {}):
        try:
            title(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('title must reject non-strings')

    # V15: normal, messy, incomplete, abstention and failure paths.
    expand_cases = (
        ('u plz thx', 'you please thanks'),
        ('pls help u', 'please help you'),
        ('Plz reply, thx.', 'Please reply, thanks.'),
        ('mai u plz', 'mai u plz'),
        ('u par plz', 'u par plz'),
        ('u do thx', 'u do thx'),
        ('  U,\tPLZ reply; Thx!\n', '  YOU,\tPLEASE reply; Thanks!\n'),
        ('plz help u! 🙂', 'please help you! 🙂'),
        ('', ''), ('  \t\n', '  \t\n'), ('pl th...', 'pl th...'),
        ('r ur b4 idk', 'r ur b4 idk'), ('pLz tHx', 'pLz tHx'),
        ('supply thxful u2 plz123', 'supply thxful u2 plz123'),
        ('u-turn thx.invalid plz.txt', 'u-turn thx.invalid plz.txt'),
        ('user_u u', 'user_u u'), ('u = 1', 'u = 1'),
        ('https://example.invalid/u plz', 'https://example.invalid/u plz'),
        ('u@example.invalid thx', 'u@example.invalid thx'),
        ('/tmp/u plz', '/tmp/u plz'), ('"u" plz', '"u" plz'),
        ('kya u kal aao plz', 'kya u kal aao plz'),
        ('plz mujhy batao thx', 'plz mujhy batao thx'),
        ('plz آپ کیسے ہیں thx', 'plz آپ کیسے ہیں thx'),
        ('नमस्ते u', 'नमस्ते u'), ('é u', 'é u'),
    )
    preserved = (analyze, transliterate, romanize, detect_intent,
                 detect_sentiment, sentiment_score, detect_language,
                 clean_text, redact, tone_check, fix_typos, simplify, shorten)
    for text, expected in expand_cases:
        before = [fn(text) for fn in preserved]
        template_before = fill_template('Hi {name}', {'name': text})
        assert expand(text) == expected, (text, expand(text))
        assert expand(expected) == expected
        assert [fn(text) for fn in preserved] == before
        assert fill_template('Hi {name}', {'name': text}) == template_before
        assert 'expand' not in analyze(text)
    for bad in (None, 1, True, 1.5, b'u', [], {}):
        try:
            expand(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('expand must reject non-strings')

    # V14: opt-in shortening, normal/messy/incomplete and failure paths.
    shorten_cases = (
        ('Basically, we need this in order to save time.', 'we need this to save time.'),
        ('Actually, we need this file.', 'we need this file.'),
        ('  Basically,\twe need this in  order\tto save time!\n',
         '  we need this to save time!\n'),
        ('We need this IN ORDER TO SAVE time.', 'We need this TO SAVE time.'),
        ('In order to save time, we need this.', 'To save time, we need this.'),
        ('', ''), ('  \n', '  \n'), ('Basically,', 'Basically,'),
        ('We need this in order to', 'We need this in order to'),
        ('We actually need this file.', 'We actually need this file.'),
        ('This is basically correct.', 'This is basically correct.'),
        ('Actually this is not the file.', 'Actually this is not the file.'),
        ('Basically, aap ko yeh file chahiye', 'Basically, aap ko yeh file chahiye'),
        ('Actually, we need this file kal', 'Actually, we need this file kal'),
        ('یہ فائل اصل میں ضروری ہے۔', 'یہ فائل اصل میں ضروری ہے۔'),
        ('Actually, we need this فائل', 'Actually, we need this فائل'),
        ('Basically, xyz...', 'Basically, xyz...'),
        ('https://example.invalid/in/order/to', 'https://example.invalid/in/order/to'),
        ('We need this in-order-to save time.', 'We need this in-order-to save time.'),
        ('We need this in order to unknown.', 'We need this in order to unknown.'),
        ('We need "in order to save" in this file.', 'We need "in order to save" in this file.'),
    )
    for text, expected in shorten_cases:
        assert shorten(text) == expected, (text, shorten(text))
        assert shorten(expected) == expected
    for bad in (None, 1, True, 1.5, b'Basically,', [], {}):
        try:
            shorten(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('shorten must reject non-strings')

    # V13: normal, messy, incomplete, unchanged-language and failure paths.
    simplify_cases = (
        ('utilize purchase approximately sufficient', 'use buy about enough'),
        ('Utilize PURCHASE! Approximately Sufficient.', 'Use BUY! About Enough.'),
        ('  utilize,\t purchase?!\n', '  use,\t buy?!\n'),
        ('aap mujhe paani dein, kya haal hai?', 'aap mujhe paani dein, kya haal hai?'),
        ('یہ کافی ہے، پانی خریدیں۔', 'یہ کافی ہے، پانی خریدیں۔'),
        ('aap utilize karo؛ یہ purchase ہے', 'aap use karo؛ یہ buy ہے'),
        ('', ''), ('utili purch...', 'utili purch...'),
        ('xyz sesquipedalian purchases utilized', 'xyz sesquipedalian purchases utilized'),
        ('uTiLiZe pUrChAsE', 'uTiLiZe pUrChAsE'),
        ('purchase_id utilize2 repurchase pre-utilize purchase\'s',
         'purchase_id utilize2 repurchase pre-utilize purchase\'s'),
        ('utilizeپانی پانیpurchase utilize\u0301', 'utilizeپانی پانیpurchase utilize\u0301'),
        ('https://example.invalid/purchase purchase@example.invalid /tmp/utilize',
         'https://example.invalid/purchase purchase@example.invalid /tmp/utilize'),
        ('www.purchase.invalid utilize.invalid C:\\purchase',
         'www.purchase.invalid utilize.invalid C:\\purchase'),
        ('🙂 purchase ۱۲۳، sufficient!', '🙂 buy ۱۲۳، enough!'),
    )
    preserved = (analyze, transliterate, romanize, detect_intent,
                 detect_sentiment, sentiment_score, detect_language,
                 clean_text, redact, tone_check, fix_typos)
    for text, expected in simplify_cases:
        before = [fn(text) for fn in preserved]
        template_before = fill_template('Hi {name}', {'name': text})
        assert simplify(text) == expected, (text, simplify(text))
        assert simplify(simplify(text)) == expected
        assert [fn(text) for fn in preserved] == before
        assert fill_template('Hi {name}', {'name': text}) == template_before
    for bad in (None, 1, True, 1.5, b'purchase', [], {}):
        try:
            simplify(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('simplify must reject non-strings')
    # V12: opt-in typo fixes; normal, messy, incomplete and failure paths.
    typo_cases = (
        ('teh tehk recieve', 'the theek receive'),
        ('Teh TEHK RECIEVE', 'The THEEK RECEIVE'),
        ('  plese,\trecieve!!\n😂', '  please,\treceive!!\n😂'),
        ('kal tehk hai, mujhe recieve hua', 'kal theek hai, mujhe receive hua'),
        ('aap tum hum main mein hai hain nahi nahin acha achha theek paani',
         'aap tum hum main mein hai hain nahi nahin acha achha theek paani'),
        ('te recie...', 'te recie...'), ('', ''), ('  \n', '  \n'),
        ('یہ ठीक ہے 中文', 'یہ ठीक ہے 中文'),
        ('tehreer tehzeeb tehkhana', 'tehreer tehzeeb tehkhana'),
        ('TeH reCieve teh_id teh2 pre-teh teh\u0301',
         'TeH reCieve teh_id teh2 pre-teh teh\u0301'),
        ('https://teh.invalid/recieve teh@example.invalid /tmp/teh',
         'https://teh.invalid/recieve teh@example.invalid /tmp/teh'),
        ('recieved recieving definately seperate becuase adress tommorow thier wierd',
         'received receiving definitely separate because address tomorrow their weird'),
    )
    old_functions = (analyze, transliterate, romanize, detect_intent,
                     detect_sentiment, sentiment_score, detect_language,
                     clean_text, redact, tone_check)
    for text, expected in typo_cases:
        before = [fn(text) for fn in old_functions]
        template_before = fill_template('Hi {name}', {'name': text})
        assert fix_typos(text) == expected, (text, fix_typos(text))
        assert fix_typos(expected) == expected
        assert [fn(text) for fn in old_functions] == before
        assert fill_template('Hi {name}', {'name': text}) == template_before
    for bad in (None, 1, True, 1.5, b'teh', [], {}):
        try:
            fix_typos(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('fix_typos must reject non-strings')

    # V11: normal, messy, incomplete and failure cases; keep legacy tests.
    data = {'name': 'Sana', 'city': 'دہلی', 'date': '2026-12-29', 'extra': 99}
    snapshot = data.copy()
    assert fill_template('{name} / {city} / {date}', data) == 'Sana / دہلی / 2026-12-29'
    assert fill_template('  Hi {name}!\n{name} 😂 ', data) == '  Hi Sana!\nSana 😂 '
    assert fill_template('{{name}} {name}', data) == '{name} Sana'
    assert fill_template('{name}', {'name': '{city}', 'city': 'Delhi'}) == '{city}'
    assert fill_template('{n}', {'n': 0}) == '0'
    assert fill_template('{नाम}', {'नाम': 'دنیا'}) == 'دنیا'
    assert fill_template('', data) == ''
    assert fill_template('unchanged', {}) == 'unchanged'
    assert fill_template('{name}', {'name': ''}) == ''
    assert data == snapshot
    for template, values, error in (
        ('{missing}', data, KeyError), ('{Name}', data, KeyError),
        ('{name} {city}', {'name': 'x'}, KeyError),
        ('{name', data, ValueError), ('name}', data, ValueError),
        ('{}', data, ValueError), ('{0}', data, ValueError),
        ('{name.upper}', data, ValueError), ('{name[0]}', data, ValueError),
        ('{name!r}', data, ValueError), ('{name:>10}', data, ValueError),
        ('{name:{city}}', data, ValueError),
        (None, data, TypeError), (b'x', data, TypeError),
        ('x', None, TypeError), ('x', [], TypeError),
    ):
        try:
            fill_template(template, values)
        except error:
            pass
        else:
            raise AssertionError('invalid template request did not fail')


    # V10: normal, messy, incomplete, mixed, Unicode and failure cases.
    tone_cases = (
        ('Aap kripya bhejiye', 'formal'), ('tum kal aana', 'casual'),
        ('AAP, kindly reply.', 'formal'), ('  TuM!! yaar 😂 ', 'casual'),
        ('आप कृपया बताइए', 'formal'), ('آپ کیجیے', 'formal'),
        ('तुम यार', 'casual'), ('تم یار', 'casual'),
        ('aap tum', 'neutral'), ('aap bro 😂', 'neutral'),
        ('aap 🙂', 'formal'), ('aap 🙂🙂🙂', 'formal'),
        ('hello 👩🏽‍💻', 'casual'), ('❤️', 'casual'), ('🇮🇳', 'casual'),
        ('1️⃣', 'casual'), ('  PLZ\tfile bhejo...', 'casual'),
        ('pls', 'casual'), ('mast jugaad bro', 'casual'),
        ('', 'neutral'), ('  \t\n', 'neutral'), ('...', 'neutral'),
        ('123', 'neutral'), ('mujhe...', 'neutral'), ('aa...', 'neutral'),
        ('kya hai', 'neutral'), ('中文', 'neutral'),
        ('aapka tumhara broccoli lolly', 'neutral'),
        ('ＡＡＰ kindly', 'formal'),
    )
    legacy_functions = (analyze, transliterate, romanize, detect_intent,
                        detect_sentiment, sentiment_score, detect_language,
                        clean_text, redact)
    for text, expected in tone_cases:
        before = [fn(text) for fn in legacy_functions]
        assert tone_check(text) == expected, (text, tone_check(text))
        assert [fn(text) for fn in legacy_functions] == before
        assert 'tone' not in analyze(text)
    for bad in (None, 1, 1.5, True, b'aap', [], {}):
        try:
            tone_check(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('tone_check must reject non-strings')

    # V9: synthetic data only; normal, messy, incomplete and failure paths.
    cases = (
        ('Call +91 98765-43210!', 'Call [REDACTED]!'),
        ('फोन: ९८७६५४३२१०', 'फोन: [REDACTED]'),
        ('رابطہ: ۰۱۲۳۴۵۶۷۸۹', 'رابطہ: [REDACTED]'),
        ('Aadhaar 2345 6789 0123', 'Aadhaar [REDACTED]'),
        ('card 4111-1111-1111-1111', 'card [REDACTED]'),
        ('tel (202) 555-0123', 'tel [REDACTED]'),
        ('mail a+b@example.invalid، ठीक', 'mail [REDACTED]، ठीक'),
        ('دیکھو https://example.invalid/a?x=1۔', 'دیکھو [REDACTED]۔'),
        ('(https://example.invalid/a).', '([REDACTED]).'),
        ('www.example.invalid, ftp://example.invalid/a', '[REDACTED], [REDACTED]'),
        ('a@example.invalid https://example.invalid/9876543210', '[REDACTED] [REDACTED]'),
        ('', ''), ('  नमस्ते دنیا!  ', '  नमस्ते دنیا!  '),
        ('12345 a@ https://', '12345 a@ https://'),
        ('2026-12-29 idABC1234567890', '2026-12-29 idABC1234567890'),
        ('[REDACTED]', '[REDACTED]'),
    )
    for original, expected in cases:
        assert redact(original) == expected, (original, redact(original))
        assert redact(redact(original)) == expected
    for bad in (None, 1, True, b'abc', [], {}):
        try:
            redact(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('redact must reject non-strings')

    # V8: cleanup is explicit/opt-in; the existing pipeline remains untouched.
    clean_cases = (
        ('Hello world', 'Hello world'),
        ('  kya\t haal\n haiii!!! 😂 ', 'kya haal hai!'),
        ('नमस्ते   दुनिया 😊', 'नमस्ते दुनिया'),
        ('  کیا   حال ہےےے؟؟ 😍 ', 'کیا حال ہے؟'),
        ('book coffee paani अच्छा اللّٰہ', 'book coffee paani अच्छा اللّٰہ'),
        ('mujhe...', 'mujhe.'), ('haiii', 'hai'), ('', ''),
        ('   \t\n', ''), ('👩🏽‍💻 🇮🇳 1️⃣ ❤️', ''),
        ('hello😂world', 'hello world'), ('111 1000', '111 1000'),
        ('hi\x00there\u200b', 'hi there'),
    )
    for messy, expected in clean_cases:
        assert clean_text(messy) == expected, repr(messy)
        assert clean_text(clean_text(messy)) == expected
    for bad in (None, 7, 1.5, b'hai', [], {}, True):
        try:
            clean_text(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('invalid clean_text input did not fail')

    # V7: normal, messy, incomplete, scoped negation and failure cases.
    score_cases = (
        ('achha', 0.5), ('bura', -0.5), ('zabardast', 0.9),
        ('nafrat', -0.9), ('bahut achha', 0.75), ('thoda bura', -0.25),
        ('bahut zabardast', 1.0), ('bohat nafrat', -1.0),
        ('  BOHAT   ACHHA!!! 🙂 ', 0.75), ('achha nhi', -0.5),
        ('achha nahin nahi', 0.5), ('bura nahi', 0.5),
        ('achha nahi bura', -0.5), ('nahi x y z achha', 0.5),
        ('achha! nahi', 0.5), ('nahi lekin achha', 0.5),
        ('اچھا نہیں', -0.5), ('بہت خُوش', 0.75), ('نفرت نہیں', 0.9),
        ('نہیں، اچھا', 0.5), ('برا', -0.5), ('تھوڑی خوشی', 0.25),
        ('achha bura', 0.0), ('achha ' * 100, 0.5),
        ('', 0.0), ('... 123 🙂', 0.0), ('mujhe...', 0.0),
        ('nahi', 0.0), ('ach', 0.0), ('achhapan', 0.0), ('中文', 0.0))
    legacy_keys = {'tokens', 'keys', 'scripts', 'romanized', 'normalized',
                   'script', 'language_hint', 'urdu', 'intent', 'sentiment'}
    for text, expected in score_cases:
        before = analyze(text)
        actual = sentiment_score(text)
        assert isinstance(actual, float) and -1.0 <= actual <= 1.0
        assert actual == expected, (text, actual, expected)
        assert sentiment_score(text) == actual
        assert analyze(text) == before and set(before) == legacy_keys
    for bad in (None, 1, True, 1.5, b'achha', [], {}):
        try:
            sentiment_score(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('invalid V7 input did not fail')
    # V6: opt-in detection leaves every legacy call/result unchanged.
    cases = (
        ('آپ کیسے ہیں؟', 'urdu-script'), ('  کِـتاب پانی! ', 'urdu-script'),
        ('KYA haal hai?', 'roman-hinglish-urdu'),
        ('  MJE   PAANI  CHAHIYE!!! ', 'roman-hinglish-urdu'),
        ('namaste dost', 'roman-hinglish-urdu'),
        ('Hello world!', 'english'), ('Please open the file', 'english'),
        ('HOW are YOU today?', 'english'), ('hello', 'english'),
        ('mujhe...', 'roman-hinglish-urdu'),
        ('', 'unknown'), ('... 123 🙂', 'unknown'), ('中文', 'unknown'),
        ('नमस्ते', 'unknown'), ('xyz qwerty', 'unknown'),
        ('main do band', 'unknown'), ('hello kya', 'unknown'),
        ('hello 中文 中文', 'unknown'))
    for text, label in cases:
        result = detect_language(text, with_confidence=True)
        assert set(result) == {'language', 'confidence'}
        assert result['language'] == label, (text, result)
        assert isinstance(result['confidence'], float)
        assert 0.0 <= result['confidence'] <= 1.0
        assert (result['confidence'] == 0.0) == (label == 'unknown')
        assert result == detect_language(text, with_confidence=True)
        assert isinstance(detect_language(text), str)
        assert analyze(text)['language_hint'] == detect_language(text)
    assert detect_language('hello', True)['confidence'] < 0.9
    assert detect_language('hello ' * 100, True)['confidence'] < 0.9
    for bad in (None, 1, b'abc', [], {}):
        try:
            detect_language(bad, with_confidence=True)
        except TypeError:
            pass
        else:
            raise AssertionError('invalid V6 text did not fail')
    for bad in (None, 1, 'yes', []):
        try:
            detect_language('hello', with_confidence=bad)
        except TypeError:
            pass
        else:
            raise AssertionError('invalid V6 option did not fail')
    import contextlib
    import io
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        main(['detect-language', 'Hello world'])
    assert json.loads(output.getvalue()) == detect_language('Hello world', True)
    # V5 normal, messy, incomplete, unknown and failure paths.
    for text, expected in (
        ('کھانا', 'khana'), ('پانی کتاب', 'pani kitab'),
        ('آپ کیسے ہیں؟', 'aap kaise hain؟'),
        ('  کِـتاب  کھانا!  ', '  kitab  khana!  '),
        ('كِتاب', 'kitab'), ('ﮐﮭﺎﻧﺎ', 'khana'),
        ('API کھانا 123، ۱۲۳!', 'API khana 123، ۱۲۳!'),
        ('کھ', 'kh'), ('بھگھ', 'bhgh'), ('ژژ', 'zhzh'),
        ('کت', 'kt'), ('', ''), ('... 123', '... 123'),
        ('Hello WORLD', 'Hello WORLD'), ('中文 🙂', '中文 🙂'),
        ('खाना', 'khaanaa')):
        assert romanize(text) == expected, (text, romanize(text), expected)
    assert analyze('سلام کھانا')['romanized'] == _legacy_romanize('سلام کھانا')
    assert analyze('ژژ')['keys'] == [_legacy_romanize('ژژ')]
    for bad in (None, 1, b'abc', [], {}):
        try:
            romanize(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('invalid romanize input did not fail')
    # V4 normal, messy, incomplete and bounded-scope cases.
    for text, expected in (
        ('achha nahi', 'negative'), ('nahi achha', 'negative'),
        ('bura nahi', 'positive'), ('mat khush ho', 'negative'),
        ('khush mat ho', 'negative'), ('nah bura', 'positive'),
        ('  ACHHA   NHI  ', 'negative'), ('achha nahin hai', 'negative'),
        ('اچھا نہیں', 'negative'), ('بُرا نَہیں', 'positive'),
        ('مت خوش', 'negative'), ('نہ خراب', 'positive'),
        ('achha nahi nahi', 'positive'), ('nahi nahi bura', 'negative'),
        ('achha hai bilkul nahi', 'negative'),
        ('achha hai aaj bhi nahi', 'positive'),
        ('achha nahi bura', 'negative'), ('achha bura nahi', 'positive'),
        ('achha. nahi', 'positive'), ('nahi! bura', 'negative'),
        ('achha\nnahi', 'positive'), ('اچھا، نہیں', 'positive'),
        ('achha lekin nahi', 'positive'), ('nahi but khush', 'positive'),
        ('nahi mat nah', 'neutral'), ('achh nahi', 'neutral'),
        ('nahinwala achha', 'positive'), ('matlab bura', 'negative'),
        ('', 'neutral'), ('nahi...', 'neutral')):
        assert detect_sentiment(text) == expected, (text, expected)
        assert analyze(text)['sentiment'] == expected
    # Existing V3 and V1/V2 regression checks remain unchanged.
    for text, expected in (
        ('achha badhiya', 'positive'), ('bura gussa', 'negative'),
        ('  ACHHA!!، 123', 'positive'), ('خُوش! اچھا', 'positive'),
        ('غُصّہ، بُرا', 'negative'), ('achha bura', 'neutral'),
        ('achha achha bura', 'positive'), ('badhiya خراب', 'neutral'),
        ('', 'neutral'), ('!!! 123', 'neutral'), ('mujhe...', 'neutral'),
        ('achh', 'neutral'), ('burai gussawala', 'neutral')):
        assert detect_sentiment(text) == expected, (text, expected)
    for bad in (None, 1, b'achha', [], {}):
        try:
            detect_sentiment(bad)
        except TypeError:
            pass
        else:
            raise AssertionError('invalid sentiment input did not fail')
    assert tokens('  KYA?! آج، नमस्ते  ') == ['kya', 'آج', 'नमस्ते']
    assert tokens('كِتاب، کـتاب') == ['کتاب', 'کتاب']
    assert analyze('Kal موسم कैसा?')['scripts'] == {'latin': 3, 'arabic': 4, 'devanagari': 2}
    assert romanize('नमस्ते') == 'namaste'
    assert _legacy_romanize('سلام') == 'slam'
    assert romanize('سلام') == 'salam'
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
    # V2 normal, messy, incomplete and failure paths; legacy checks above stay.
    assert normalize_roman('  AAP mujhey PAANI plz!  ') == '  aap mujhe paani please!  '
    assert normalize(normalize('كِتاب‏')) == 'کتاب'
    assert normalize_roman(normalize_roman('MJE NHI')) == 'mujhe nahi'
    assert detect_script('ABC') == 'roman'
    assert detect_script('آج کا موسم') == 'urdu'
    assert detect_script('Kal موسم') == 'mixed'
    assert detect_script('123 !!!') == 'unknown'
    assert detect_script('नमस्ते') == 'devanagari'
    assert detect_script('中文') == 'other'
    assert detect_language('Hello world') == 'unknown'
    assert detect_language('AAP kaise hain') == 'roman-hinglish-urdu'
    assert detect_language('یہ كتاب') == 'urdu-script'
    assert transliterate('KYA paani hai?') == 'کیا پانی ہے?'
    assert transliterate('  SALAAM، دنیا 123!') == '  سلام، دنیا 123!'
    assert transliterate('khghshch') == 'خغشچ'
    assert transliterate('xyz') == 'کسیز'
    assert transliterate('') == ''
    assert transliterate('??? ۱۲۳') == '??? ۱۲۳'
    assert transliterate('नमस्ते') == 'नमस्ते'
    assert detect_intent('KYA haal hai') == 'sawal'
    assert detect_intent('آپ کیسے ہیں؟') == 'sawal'
    assert detect_intent('btao?') == 'sawal'
    assert detect_intent('plz kitab kholo') == 'command'
    assert detect_intent('لکھو') == 'command'
    for text in ('', '!!!', 'mujhe...', 'kal', 'aaj mausam acha hai'):
        assert detect_intent(text) == 'statement'
    result = analyze('Kal موسم कैसा?')
    assert set(('tokens', 'keys', 'scripts', 'romanized')).issubset(result)
    assert result['intent'] == 'sawal' and result['script'] == 'mixed'
    assert analyze('')['tokens'] == []
    assert analyze('')['urdu'] == ''
    for fn in (normalize_roman, detect_script, detect_language, transliterate, detect_intent):
        for bad in (None, 1, b'abc', [], {}):
            try:
                fn(bad)
            except TypeError:
                pass
            else:
                raise AssertionError('invalid V2 input did not fail')
    import contextlib
    import io
    for args in (['expand'], ['expand', 'a', 'b'], ['simplify'], ['simplify', 'a', 'b'], ['fix-typos'], ['fix-typos', 'a', 'b'], ['fill-template'], ['fill-template', '{name}', '{}'], ['fill-template', '{name', '{}'], ['fill-template', 'x', '[]'], ['fill-template', 'x', 'bad json'], [], ['romanize'], ['romanize', 'a', 'b'], ['intent'], ['transliterate'], ['sentiment'], ['sentiment', 'a', 'b'], ['unknown'], ['redact'], ['redact', 'a', 'b'], ['tone-check'], ['tone-check', 'a', 'b']):
        with contextlib.redirect_stderr(io.StringIO()):
            try:
                main(args)
            except SystemExit as exc:
                assert exc.code != 0
            else:
                raise AssertionError('invalid CLI did not fail')
    for args, expected in ((['expand', 'u plz thx'], 'you please thanks'),
                           (['expand', ''], ''),
                           (['title', 'The school library needs books'], 'school library needs books'),
                           (['title', ''], ''),
                           (['shorten', 'Basically, we need this file.'], 'we need this file.'),
                           (['shorten', ''], ''),
                           (['simplify', 'Utilize this purchase'], 'Use this buy'),
                           (['simplify', ''], ''),
                           (['fix-typos', 'teh tehk recieve'], 'the theek receive'),
                           (['fix-typos', ''], ''),
                           (['fill-template', 'Hi {name}', '{"name":"Sana","extra":1}'], 'Hi Sana'),
                           (['tone-check', 'aap'], 'formal'),
                           (['tone-check', 'bro 😂'], 'casual'),
                           (['tone-check', ''], 'neutral'),
                           (['redact', 'a@example.invalid'], '[REDACTED]'),
                           (['romanize', 'کھانا'], 'khana'),
                           (['transliterate', 'salam'], 'سلام'),
                           (['intent', 'Kya?'], 'sawal'),
                           (['sentiment', 'BADHIYA!'], 'positive'),
                           (['sentiment', 'achha nahi'], 'negative'),
                           (['sentiment', 'bura nahi'], 'positive'),
                           (['analyze', 'achha'], analyze('achha'))):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            main(args)
        assert json.loads(output.getvalue()) == expected
    assert analyze('achha')['sentiment'] == 'positive'
    print('Vazir language v27 selftests PASS')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--test', action='store_true')
    sub = parser.add_subparsers(dest='command')
    for name in ('analyze', 'romanize', 'transliterate', 'intent', 'sentiment', 'detect-language', 'redact', 'tone-check', 'fix-typos', 'simplify', 'shorten', 'expand', 'word-frequency', 'stem', 'ngrams', 'title', 'sentences', 'readability', 'tokenize', 'normalize-spelling', 'formality', 'is-question', 'dedupe-sentences', 'detect-mixed-language'):
        command = sub.add_parser(name)
        command.add_argument('text')
        if name in ('romanize', 'transliterate'):
            command.add_argument('--mapped-only', action='store_true',
                                 help='sirf lughat aur hindse badlo')
            command.add_argument('--diacritics', action='store_true',
                                 help='mapped mode mein teashuda aeraab istemal karo')
    fill = sub.add_parser('fill-template')
    fill.add_argument('template')
    fill.add_argument('values', help='JSON object of replacement values')
    find = sub.add_parser('search')
    find.add_argument('query')
    find.add_argument('documents', nargs='+')
    args = parser.parse_args(argv)
    if args.test:
        selftest()
        return
    if args.command == 'fill-template':
        try:
            result = fill_template(args.template, json.loads(args.values))
        except (ValueError, TypeError, KeyError) as exc:
            parser.error(str(exc))
    elif args.command == 'search':
        result = search(args.query, args.documents)
    elif args.command == 'analyze':
        result = analyze(args.text)
    elif args.command == 'romanize':
        result = romanize(args.text, mapped_only=args.mapped_only, diacritics=args.diacritics)
    elif args.command == 'transliterate':
        result = transliterate(args.text, mapped_only=args.mapped_only, diacritics=args.diacritics)
    elif args.command == 'sentiment':
        result = detect_sentiment(args.text)
    elif args.command == 'detect-language':
        result = detect_language(args.text, with_confidence=True)
    elif args.command == 'sentences':
        result = sentences(args.text)
    elif args.command == 'word-frequency':
        result = word_frequency(args.text)
    elif args.command == 'stem':
        result = stem(args.text)
    elif args.command == 'ngrams':
        result = ngrams(args.text)
    elif args.command == 'readability':
        result = readability(args.text)
    elif args.command == 'tokenize':
        result = tokenize(args.text)
    elif args.command == 'normalize-spelling':
        result = normalize_spelling(args.text)
    elif args.command == 'formality':
        result = formality(args.text)
    elif args.command == 'is-question':
        result = is_question(args.text)
    elif args.command == 'dedupe-sentences':
        result = dedupe_sentences(args.text)
    elif args.command == 'detect-mixed-language':
        result = detect_mixed_language(args.text)
    elif args.command == 'title':
        result = title(args.text)
    elif args.command == 'expand':
        result = expand(args.text)
    elif args.command == 'shorten':
        result = shorten(args.text)
    elif args.command == 'simplify':
        result = simplify(args.text)
    elif args.command == 'fix-typos':
        result = fix_typos(args.text)
    elif args.command == 'tone-check':
        result = tone_check(args.text)
    elif args.command == 'redact':
        result = redact(args.text)
    elif args.command == 'intent':
        result = detect_intent(args.text)
    else:
        parser.error('specify a command or --test')
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
