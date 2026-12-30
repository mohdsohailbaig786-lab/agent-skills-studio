"""Offline JSON memory for user preferences, conversations and task history.

V24: Yaad ID (category, key) ki jori hai. link(yaad_id, doosri_yaad_id,
rishta) aur related(yaad_id) seedhe, dono-rukhi, naam-walay rishtay dete hain.
Misal: m.link(('tasks', 'a'), ('preferences', 'b'), 'madad').
Graph <store>.graph.json mein atomic, private JSON hai; purana chaar-argument
link aur do-argument related bilkul alag aur waisay hi hain. related(ID) list
mein yaad_id, rishta, value deta hai; missing yaad KeyError hai. Rishta nonblank
text (128 tak) hai. Sirf zinda endpoints nazar aate hain; ID dobara banane se
purana rishta phir nazar aa sakta hai. Graph backup/export/import ka hissa nahin;
dono files ko saath rakhein. Ek writer aur trusted directory istemal karein.

Run: python3 skills/vazir/memory/vazir_memory.py --test
Example: m = Memory('private-memory.json'); m.save('preferences', 'language', 'Hindi')
         m.recall('preferences', 'language'); m.forget('preferences', 'language')
V14: between(start, end, category=None) returns detached recent-shaped live records
whose saved UTC calendar date is within inclusive ISO YYYY-MM-DD bounds.
Legacy unknown timestamps are excluded; reversed/invalid bounds raise ValueError.
Example: m.between("2026-01-01", "2026-12-31", "tasks").
V15: edit(category, key, value) updates an existing live value atomically, preserving
its tags, importance, pins, links and expiry. saved_at is retained; history records
the edit. Missing keys raise KeyError; invalid/oversized JSON raises ValueError.
Unlike save, edit never deduplicates or creates a key. Example: m.edit("tasks", "a", 2).
V16: tag_count(category=None) returns sorted normalized tag -> live record counts.
Archives are excluded, pins/expiry match recall; bad categories raise ValueError.
Example: m.tag_count("tasks") -> {"work": 2}. No history writes.
V17: oldest(category=None) / newest(category=None) return one detached recent-shaped
live record, or None when no dated record exists. Unknown legacy dates are excluded.
Ties use category/key ascending; archives excluded. Example: m.oldest("tasks").
V18: importance_range(minimum=1, maximum=5, category=None) returns detached
{category, key, value, importance} live hits within inclusive scores 1..5.
Pins rank first, then importance descending, category/key ascending. Legacy score
is 1; archives excluded. Invalid/reversed bounds raise ValueError.
Example: m.importance_range(4, 5, "tasks").
V19: backup(destination) creates a new complete JSON snapshot including archives,
links, metadata and history; returns the path string. Restore with import_json.
Example: m.backup("private-backup.json"). Plaintext, NOT encrypted: keep private.
Creates mode 0600 file via fsynced temp + exclusive hard link (never overwrites).
Existing destinations/symlinks raise FileExistsError; source path raises ValueError;
corruption and filesystem errors propagate, with no partial backup published.
Needs a filesystem supporting hard links; one writer, trusted destination directory.
V20: merge(category, key, other_key) explicitly merges two JSON-equal live records
into key, returning None. Unlike automatic dedupe, the caller chooses the survivor.
Object key order is ignored, but types/case/whitespace/list order are not; unequal
values and self-merge raise ValueError, missing endpoints raise KeyError.
Union tags, max importance/pin/latest saved time, latest expiry (indefinite wins),
and redirected links follow dedupe rules; survivor history retained, loser dropped.
Archives untouched; all changes atomic. Example: m.merge("tasks", "keep", "copy").
V21: memory_of_the_day(category=None) picks one random detached recent-shaped live
record, or None for an empty pool. A fresh uniform choice is made on each call
(not a persisted daily selection); legacy undated records are eligible.
Example: m.memory_of_the_day("tasks"). Archives excluded; expiry/pin rules apply,
no history is added. Not a cryptographic random selection; stdlib random only.
V22: export_diary(destination, category=None) writes a private UTF-8 human-readable
text file of live memories (UTC saved day, category, JSON-quoted key, indented JSON
value), oldest first, undated legacy records last. Archives/history/metadata are
not diary entries; use backup for a complete restorable snapshot.
Example: m.export_diary("diary.txt", "tasks"). Returns path string. Plaintext;
exclusive mode-0600 publication and failures match backup; never overwrites a file.
V23: on_this_day(day=None, category=None) recalls detached recent-shaped live
memories saved on the same UTC month/day in strictly earlier years. day is an ISO
YYYY-MM-DD date, defaulting to today in UTC. Example: m.on_this_day("2028-02-29").
February 29 matches only February 29; unknown legacy dates, same-year/future
records and archives are excluded. Newest-first ordering and expiry/pin rules
match recent; invalid dates/categories raise ValueError, read errors propagate.
No history is added and no timezone or calendar-day substitutions are guessed.
V13: categories() lists all {category, count} live buckets, including empty ones,
sorted by count descending then category name. Archives are excluded; normal
expiry/pin rules and atomic cleanup apply. Returns detached data, adds no history.
Example: m.categories() -> [{'category': 'tasks', 'count': 2}, ...].
V12: recent(limit=5, category=None) returns detached newest-save-first live
{category, key, value, saved_at} records. saved_at is Unix seconds, or None for
legacy records with no save timestamp (sorted last). Ties use category/key order.
Only save/log refresh timestamps; pins, edits to metadata and archive moves do
not. Archives are excluded; expiry/pin rules match recall. Invalid limits or
categories raise ValueError before reading. Offline, stdlib-only.
V11: recall(..., fuzzy=True, min_score=0.5) opts into scored fuzzy recall.
Use exactly one key or keyword (3..128 normalized characters). Returns a list of
{category, key, value, similarity} hits: exact key/substring matches first, then
normalized Levenshtein similarity (0..1) descending; pin/importance break ties.
Key queries match key text/words; keyword queries also match JSON value text.
Example: recall('tasks', key='homedai', fuzzy=True) can find 'homework due'
with score 0.5 via 'homework'. This is approximate spelling, not semantic search;
raise min_score to reduce false positives. Unicode casefold and whitespace are
normalized only; Roman Urdu is never translated or rewritten. Tags remain exact,
archives stay excluded, expiry is pruned normally, and recall adds no history.
Without fuzzy=True every legacy return type, ordering and failure is unchanged.
No persisted schema changes; the existing Vazir router forwards these options.
V10: log(category, key, value, **save_options) is a save-compatible revision write.
All successful value/metadata/link changes automatically record timestamps, action
and state; history(category, key, archived=False) returns detached oldest-first
events. No-op writes add nothing. Legacy records have no invented creation time.
Archive moves retain history; forget/expiry and dedupe losers discard their own
history. Snapshots preserve history; importing is replacement, not a new revision.
History is plaintext, shares the store byte limit and is not tamper-proof. If full,
writes fail atomically (export/forget to reclaim space); no silent truncation.
V2: save(category, key, value, tags=['work']); recall(category, keyword='plan',
    tags=['work']); export_json() returns JSON text; import_json(text) replaces
    the store atomically and returns its record count. Exports are plaintext.
Search matches keys and JSON values case-insensitively, with all tags required.
Omit category to return matching mappings grouped by category. V1 data is readable.
V3: forget(category=None, key=None, *, topic=None, keyword=None). Topic is an
exact key alias; keyword searches keys/JSON values case-insensitively. Category
alone clears that category. Exact-key deletion returns bool (V1 compatible);
bulk deletion returns a count. An unfiltered global deletion is rejected.
Optional save(..., expires_in=seconds) sets a positive finite lifetime. Omit
or pass None to keep indefinitely (also clears a replaced key's old expiry).
Expired records, tags and expiry metadata are atomically removed on the next
store operation, not by a background scheduler. Legacy records never expire.
Snapshots preserve absolute Unix expiry times; importing drops expired records.
V4: save(..., importance=1) accepts an integer from 1 (default) to 5.
Recall/filter searches return key/value mappings ordered by descending importance
within each category; equal scores retain insertion order. Exact-key recall and
the grouped category order are unchanged. Legacy records have importance 1.
V8 merges retain the maximum existing importance. Snapshots retain importance metadata;
forget and expiry remove it. Invalid scores are rejected without modifying data.
V5: stats() returns total live records, per-category counts, normalized tag
record counts, importance counts for scores 1..5, and expired records pruned by
this call (not a cumulative history). Empty categories/scores have zero counts.
Example: m.stats()['total']. Normal validation and atomic expiry cleanup apply.
V6: pin(category, key, pinned=True) marks an existing live record (False unpins).
Pinned records rank before unpinned records within each category, then by
importance with stable ties; filters and exact-key results remain unchanged.
Pins survive restart, replacement and snapshots, and prevent expiry pruning.
Unpinning restores the original expiry (pruned on the next operation). Explicit
forget still deletes pins. Missing/expired keys raise KeyError; pinned must be
a bool. Example: m.pin('tasks', 'release'). No background work or network.
V8: save merges same-category keys or exact JSON values, retaining the requested
key/latest value and save expiry; normalized tags are unioned, importance is the
maximum and pins survive. Other categories and archives remain independent.
dedupe(category=None) cleans imported/legacy live duplicates, retaining the first
key, merged metadata and the latest expiry (indefinite wins); returns removed count.
JSON object key order is ignored, but types/case/whitespace/list order are not.
Tag unions above 32 fail without truncation. No fuzzy matching or aliases.
V7: archive(category, key) moves one live record into the separate _archive
store inside the same JSON file; unarchive(category, key) restores it. Both
return None, raise KeyError when missing, and commit value and all metadata in
one atomic replacement (no two-file partial moves). Archives survive restarts
and snapshots but are excluded from recall/search, stats, pin and forget.
Archived expiry deadlines are retained, not pruned while archived; after
restoration normal expiry/pin rules apply on the next operation. Restore appends
to the category and refuses an existing live key with ValueError (never clobbers).
Save may reuse an archived key; archive refuses an existing archived key too.
Limits cover both stores together. import_json still returns the live count.
Example: m.archive('tasks', 'release'); m.unarchive('tasks', 'release').
V9: link(category, key, other_category, other_key) adds an undirected,
idempotent relationship between two distinct live memories (returns None).
related(category, key) returns direct neighbors as category/key/value mappings,
including empty categories, ranked like recall (pins, importance, stable ties).
Missing/expired/archived endpoints raise KeyError; invalid inputs/self-links
raise ValueError. No transitive traversal. Relationships survive restart and
snapshots. Save/dedupe redirect merged endpoints, removing self/duplicate edges.
Forget, expiry and archive remove incident links; unarchive does not recreate
them. Values, tags, pins and the existing archive behavior are unchanged.
Example: m.link('tasks', 'release', 'preferences', 'language');
         m.related('tasks', 'release'). Legacy snapshots have no relationships.
Inputs: a caller-owned path, a category, a nonblank string key and a strict
JSON value. Category-only recall returns a key/value mapping. Save replaces
an existing key; forget returns whether a key was removed. Missing keys
raise KeyError. Bad inputs, corrupt stores and limits raise ValueError;
filesystem errors propagate. No network or third-party dependencies.
Use one writer (serialize mutations across processes); no encryption or
secure erasure. Keep the file out of Git and in a private local directory.
"""

import json
import math
import time
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

CATEGORIES = ('preferences', 'conversations', 'tasks')
MAX_RECORDS = 256
MAX_RECORD_BYTES = 16_384
MAX_STORE_BYTES = 262_144
MAX_KEY_LENGTH = 128


def _edit_similarity(left, right):
    """Normalized Levenshtein score, using O(min(n, m)) working space."""
    if left == right:
        return 1.0
    if len(left) < len(right):
        left, right = right, left
    previous = list(range(len(right) + 1))
    for row, char in enumerate(left, 1):
        current = [row]
        for col, other in enumerate(right, 1):
            current.append(min(current[-1] + 1, previous[col] + 1,
                               previous[col - 1] + (char != other)))
        previous = current
    return 1.0 - previous[-1] / max(len(left), len(right), 1)


def _fuzzy_similarity(query, text):
    # Unicode casefold/whitespace only: no transliteration or Roman Urdu rewriting.
    text = ' '.join(text.casefold().split())
    if query in text:
        return 1.0
    words = text.split()
    width = len(query.split())
    # Compare a phrase and its words, not a short query against an entire JSON blob.
    candidates = (words if width == 1 else
                  (' '.join(words[i:i + width]) for i in range(len(words))))
    best = 0.0
    for candidate in candidates:
        if len(candidate) <= MAX_KEY_LENGTH:
            # Length bound skips candidates which cannot reach the default cutoff.
            if min(len(query), len(candidate)) * 2 >= max(len(query), len(candidate)):
                best = max(best, _edit_similarity(query, candidate))
    if len(text) <= MAX_KEY_LENGTH:
        best = max(best, _edit_similarity(query, text))
    return best


def _reject_constant(text):
    raise ValueError('Invalid JSON constant: ' + text)


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate JSON key')
        result[key] = value
    return result


def _encode(value):
    try:
        return json.dumps(value, ensure_ascii=False, allow_nan=False,
                          separators=(',', ':')).encode('utf-8')
    except (TypeError, ValueError, RecursionError) as exc:
        raise ValueError('Expected a JSON value') from exc


def _decode(raw):
    return json.loads(raw.decode('utf-8'), parse_constant=_reject_constant,
                      object_pairs_hook=_unique_object)


def _validate_key(key):
    if not isinstance(key, str) or not key.strip() or len(key) > MAX_KEY_LENGTH:
        raise ValueError('Key must be nonblank text of at most 128 characters')


def _tags(tags):
    if type(tags) not in (list, tuple) or len(tags) > 32:
        raise ValueError('Expected a list or tuple of at most 32 tags')
    result = []
    for tag in tags:
        if type(tag) is not str or not tag.strip() or len(tag) > 64:
            raise ValueError('Expected nonblank tags of at most 64 characters')
        tag = tag.strip().casefold()
        if len(tag) > 64:
            raise ValueError('Normalized tag exceeds 64 characters')
        _encode(tag)
        if tag not in result:
            result.append(tag)
    return result


def _importance(score):
    if type(score) is not int or not 1 <= score <= 5:
        raise ValueError('Importance must be an integer from 1 to 5')


class Memory:
    """Read and update one size-limited local store, with atomic replacement."""

    def __init__(self, path):
        self.path = Path(path)

    def _read(self, *, with_expired=False):
        try:
            handle = self.path.open('rb')
        except FileNotFoundError:
            data = {category: {} for category in CATEGORIES}
            return (data, 0) if with_expired else data
        with handle:
            raw = handle.read(MAX_STORE_BYTES + 1)
        if len(raw) > MAX_STORE_BYTES:
            raise ValueError('Store exceeds byte limit')
        try:
            data = _decode(raw)
            self._validate(data)
        except (ValueError, RecursionError) as exc:
            raise ValueError('Invalid memory store; not overwritten') from exc
        expired = self._prune(data)
        if expired:
            self._write(data)
        return (data, expired) if with_expired else data

    @staticmethod
    def _validate(data):
        if type(data) is not dict or set(data) - {'_tags', '_expires', '_importance', '_pinned', '_archive', '_links', '_history', '_saved'} != set(CATEGORIES):
            raise ValueError('Invalid memory store categories')
        if any(type(bucket) is not dict for bucket in (data[c] for c in CATEGORIES)):
            raise ValueError('Invalid memory category')
        if sum(map(len, (data[c] for c in CATEGORIES))) > MAX_RECORDS:
            raise ValueError('Too many records')
        for bucket in (data[c] for c in CATEGORIES):
            for key, value in bucket.items():
                _validate_key(key)
                _encode(key)
                if len(_encode(value)) > MAX_RECORD_BYTES:
                    raise ValueError('Record exceeds byte limit')

        saved = data.get('_saved', {})
        if type(saved) is not dict or set(saved) - set(CATEGORIES):
            raise ValueError('Invalid saved timestamp categories')
        for cat, entries in saved.items():
            if type(entries) is not dict or set(entries) - set(data[cat]):
                raise ValueError('Invalid saved timestamp references')
            for at in entries.values():
                if (type(at) not in (int, float) or at < 0
                        or at > sys.float_info.max or not math.isfinite(at)):
                    raise ValueError('Invalid saved timestamp')
        histories = data.get('_history', {})
        if type(histories) is not dict or set(histories) - set(CATEGORIES):
            raise ValueError('Invalid history categories')
        for cat, entries in histories.items():
            if type(entries) is not dict or set(entries) - set(data[cat]):
                raise ValueError('Invalid history references')
            for history_key, events in entries.items():
                if type(events) is not list or not events:
                    raise ValueError('Invalid history events')
                last = 0
                for event in events:
                    if type(event) is not dict or set(event) != {'at', 'action', 'state'}:
                        raise ValueError('Invalid history event')
                    at = event['at']
                    if (type(at) not in (int, float) or not math.isfinite(at)
                            or at < last):
                        raise ValueError('Invalid history timestamp')
                    last = at
                    if event['action'] not in ('created', 'updated', 'archived', 'unarchived'):
                        raise ValueError('Invalid history action')
                    state = event['state']
                    if type(state) is not dict or set(state) != {
                            'value', 'tags', 'expires', 'importance', 'pinned', 'links'}:
                        raise ValueError('Invalid history state')
                    if len(_encode(state['value'])) > MAX_RECORD_BYTES:
                        raise ValueError('Historical record exceeds byte limit')
                    if type(state['tags']) is not list or state['tags'] != _tags(state['tags']):
                        raise ValueError('Invalid historical tags')
                    _importance(state['importance'])
                    if type(state['pinned']) is not bool:
                        raise ValueError('Invalid historical pin')
                    deadline = state['expires']
                    if deadline is not None and (type(deadline) not in (int, float)
                            or not math.isfinite(deadline) or deadline <= 0):
                        raise ValueError('Invalid historical expiry')
                    # Historical endpoints may have been deleted, unlike live links.
                    if type(state['links']) is not list:
                        raise ValueError('Invalid historical links')
                    seen_edges = set()
                    for edge in state['links']:
                        if type(edge) is not list or len(edge) != 2:
                            raise ValueError('Invalid historical edge')
                        for endpoint in edge:
                            if type(endpoint) is not list or len(endpoint) != 2:
                                raise ValueError('Invalid historical endpoint')
                            c, k = endpoint
                            if type(c) is not str or c not in CATEGORIES:
                                raise ValueError('Invalid historical category')
                            _validate_key(k)
                        token = _encode(edge)
                        if edge[0] >= edge[1] or [cat, history_key] not in edge or token in seen_edges:
                            raise ValueError('Invalid historical relationship')
                        seen_edges.add(token)

        links = data.get('_links', [])
        if type(links) is not list:
            raise ValueError('Invalid relationships')
        seen = set()
        for edge in links:
            if type(edge) is not list or len(edge) != 2:
                raise ValueError('Invalid relationship edge')
            for endpoint in edge:
                if type(endpoint) is not list or len(endpoint) != 2:
                    raise ValueError('Invalid relationship endpoint')
                cat, key = endpoint
                if type(cat) is not str or cat not in CATEGORIES:
                    raise ValueError('Invalid relationship category')
                _validate_key(key)
                if key not in data[cat]:
                    raise ValueError('Dangling relationship endpoint')
            if edge[0] >= edge[1]:
                raise ValueError('Relationships must be distinct and canonical')
            token = tuple(tuple(endpoint) for endpoint in edge)
            if token in seen:
                raise ValueError('Duplicate relationship')
            seen.add(token)

        if '_archive' in data:
            archived = data['_archive']
            if type(archived) is not dict or '_archive' in archived:
                raise ValueError('Invalid archive store')
            Memory._validate(archived)
            if sum(len(store[cat]) for store in (data, archived)
                   for cat in CATEGORIES) > MAX_RECORDS:
                raise ValueError('Too many records including archive')

        metadata = data.get('_tags', {})
        if type(metadata) is not dict or set(metadata) - set(CATEGORIES):
            raise ValueError('Invalid tag categories')
        for category, entries in metadata.items():
            if type(entries) is not dict or set(entries) - set(data[category]):
                raise ValueError('Invalid tag references')
            for tags in entries.values():
                if type(tags) is not list or not tags or tags != _tags(tags):
                    raise ValueError('Invalid stored tags')

        importance = data.get('_importance', {})
        if type(importance) is not dict or set(importance) - set(CATEGORIES):
            raise ValueError('Invalid importance categories')
        for category, entries in importance.items():
            if type(entries) is not dict or set(entries) - set(data[category]):
                raise ValueError('Invalid importance references')
            for score in entries.values():
                _importance(score)

        pins = data.get('_pinned', {})
        if type(pins) is not dict or set(pins) - set(CATEGORIES):
            raise ValueError('Invalid pin categories')
        for category, entries in pins.items():
            if type(entries) is not dict or set(entries) - set(data[category]):
                raise ValueError('Invalid pin references')
            if any(value is not True for value in entries.values()):
                raise ValueError('Stored pins must be true')

        expiry = data.get('_expires', {})
        if type(expiry) is not dict or set(expiry) - set(CATEGORIES):
            raise ValueError('Invalid expiry categories')
        for category, entries in expiry.items():
            if type(entries) is not dict or set(entries) - set(data[category]):
                raise ValueError('Invalid expiry references')
            for deadline in entries.values():
                if (type(deadline) not in (int, float) or deadline <= 0
                        or deadline > sys.float_info.max or not math.isfinite(deadline)):
                    raise ValueError('Invalid expiry timestamp')

    @staticmethod
    def _drop(data, category, key):
        del data[category][key]
        Memory._store_links(data, [edge for edge in data.get('_links', [])
                                  if [category, key] not in edge])
        for name in ('_tags', '_expires', '_importance', '_pinned', '_history', '_saved'):
            Memory._set_metadata(data, name, category, key, None)

    @staticmethod
    def _prune(data):
        now = time.time()
        expired = [(cat, key) for cat, entries in data.get('_expires', {}).items()
                   for key, deadline in entries.items() if deadline <= now
                   and not data.get('_pinned', {}).get(cat, {}).get(key, False)]
        for cat, key in expired:
            Memory._drop(data, cat, key)
        return len(expired)

    def _write(self, data, *, record_history=True):
        self._validate(data)
        if record_history:
            try:
                with self.path.open('rb') as handle:
                    previous = _decode(handle.read(MAX_STORE_BYTES + 1))
                self._validate(previous)
            except FileNotFoundError:
                previous = {cat: {} for cat in CATEGORIES}
            self._record_changes(data, previous)
            self._validate(data)
        raw = _encode(data)
        if len(raw) > MAX_STORE_BYTES:
            raise ValueError('Store exceeds byte limit')
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(dir=self.path.parent, delete=False) as f:
                temporary = f.name
                f.write(raw)
                f.flush()
                os.fsync(f.fileno())
            os.replace(temporary, self.path)
        finally:
            if temporary is not None:
                Path(temporary).unlink(missing_ok=True)

    @staticmethod
    def _category(category):
        if category not in CATEGORIES:
            raise ValueError('Expected preferences, conversations or tasks')

    @staticmethod
    def _value_token(value):
        # JSON types remain distinct (not Python's True == 1); object order does not.
        return json.dumps(value, ensure_ascii=False, sort_keys=True,
                          separators=(',', ':'), allow_nan=False)

    @staticmethod
    def _merge_metadata(data, category, target, sources, *, labels=(), score=1):
        labels = list(labels)
        pinned = False
        for key in sources:
            for tag in data.get('_tags', {}).get(category, {}).get(key, []):
                if tag not in labels:
                    labels.append(tag)
            score = max(score, data.get('_importance', {}).get(category, {}).get(key, 1))
            pinned = pinned or data.get('_pinned', {}).get(category, {}).get(key, False)
        times = [data.get('_saved', {}).get(category, {}).get(k) for k in sources]
        known = [at for at in times if at is not None]
        Memory._set_metadata(data, '_saved', category, target,
                             max(known) if known else None)
        # Fail closed instead of truncating tags when their union exceeds the limit.
        Memory._set_tags(data, category, target, _tags(labels))
        Memory._set_metadata(data, '_importance', category, target,
                             score if score != 1 else None)
        Memory._set_metadata(data, '_pinned', category, target, True if pinned else None)

    @staticmethod
    def _store_links(data, links):
        if links:
            data['_links'] = links
        else:
            data.pop('_links', None)

    @staticmethod
    def _merge_links(data, category, target, sources):
        links, seen = [], set()
        for edge in data.get('_links', []):
            endpoints = [[category, target] if cat == category and key in sources
                         else [cat, key] for cat, key in edge]
            endpoints.sort()
            token = tuple(tuple(endpoint) for endpoint in endpoints)
            if endpoints[0] != endpoints[1] and token not in seen:
                links.append(endpoints)
                seen.add(token)
        Memory._store_links(data, links)

    @staticmethod
    def _yaad_id(value):
        """Yaad ki pehchan (category, key) jori se nikalo."""
        if type(value) not in (tuple, list) or len(value) != 2:
            raise ValueError('Yaad ID must be a (category, key) pair')
        category, key = value
        if type(category) is not str or category not in CATEGORIES:
            raise ValueError('Invalid yaad category')
        _validate_key(key)
        _encode(key)
        return [category, key]

    @property
    def graph_path(self):
        """Har memory store ki alag chhoti graph JSON file ka rasta do."""
        return self.path.with_name(self.path.name + '.graph.json')

    def _read_graph(self):
        """Graph parho; kharab ya bari file ko badle baghair rad karo."""
        try:
            with self.graph_path.open('rb') as handle:
                raw = handle.read(MAX_STORE_BYTES + 1)
        except FileNotFoundError:
            return []
        if len(raw) > MAX_STORE_BYTES:
            raise ValueError('Graph exceeds byte limit')
        graph = _decode(raw)
        if type(graph) is not list:
            raise ValueError('Invalid graph')
        seen = set()
        for edge in graph:
            if type(edge) is not dict or set(edge) != {'ids', 'rishta'}:
                raise ValueError('Invalid graph edge')
            ids = edge['ids']
            if type(ids) is not list or len(ids) != 2:
                raise ValueError('Invalid graph endpoints')
            endpoints = [self._yaad_id(value) for value in ids]
            if endpoints != sorted(endpoints) or endpoints[0] == endpoints[1]:
                raise ValueError('Invalid graph endpoint order')
            _validate_key(edge['rishta'])
            token = _encode(edge)
            if token in seen:
                raise ValueError('Duplicate graph edge')
            seen.add(token)
        return graph

    def _link_graph(self, yaad_id, doosri_yaad_id, rishta):
        """Do zinda yaadon ko rishtay se joro; dohrana be-asar hai."""
        ids = sorted([self._yaad_id(yaad_id), self._yaad_id(doosri_yaad_id)])
        _validate_key(rishta)
        if ids[0] == ids[1]:
            raise ValueError('Cannot link a memory to itself')
        data = self._read()
        for category, key in ids:
            if key not in data[category]:
                raise KeyError(key)
        graph = self._read_graph()
        edge = {'ids': ids, 'rishta': rishta}
        if edge in graph:
            return None
        raw = _encode(graph + [edge])
        if len(raw) > MAX_STORE_BYTES:
            raise ValueError('Graph exceeds byte limit')
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(dir=self.path.parent, delete=False) as handle:
                temporary = handle.name
                handle.write(raw)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary, self.graph_path)
        finally:
            if temporary is not None:
                Path(temporary).unlink(missing_ok=True)

    def _related_graph(self, yaad_id):
        """Seedhi judi zinda yaadein rishtay samait nayi list mein lao."""
        endpoint = self._yaad_id(yaad_id)
        data = self._read()
        category, key = endpoint
        if key not in data[category]:
            raise KeyError(key)
        result = []
        for edge in self._read_graph():
            if endpoint not in edge['ids']:
                continue
            other = next(value for value in edge['ids'] if value != endpoint)
            cat, name = other
            if name in data[cat]:
                result.append({'yaad_id': other[:], 'rishta': edge['rishta'],
                               'value': data[cat][name]})
        return sorted(result, key=lambda hit: (hit['yaad_id'], hit['rishta']))

    def link(self, category, key, other_category=None, other_key=None):
        """Purana link rakho; ID joriyon aur rishtay se v24 graph banao."""
        if other_key is None:
            return self._link_graph(category, key, other_category)
        for cat, name in ((category, key), (other_category, other_key)):
            self._category(cat)
            _validate_key(name)
            _encode(name)
        edge = sorted([[category, key], [other_category, other_key]])
        if edge[0] == edge[1]:
            raise ValueError('Cannot link a memory to itself')
        data = self._read()
        for cat, name in edge:
            if name not in data[cat]:
                raise KeyError(name)
        links = data.get('_links', [])
        if edge not in links:
            self._store_links(data, links + [edge])
            self._write(data)

    def related(self, category, key=None):
        """Purane neighbors ya ek yaad ID ke rishtay wapas lao."""
        if key is None:
            return self._related_graph(category)
        self._category(category)
        _validate_key(key)
        data = self._read()
        if key not in data[category]:
            raise KeyError(key)
        endpoint = [category, key]
        neighbors = {tuple(other) for edge in data.get('_links', [])
                     if endpoint in edge for other in edge if other != endpoint}
        result = {}
        for cat in CATEGORIES:
            scores = data.get('_importance', {}).get(cat, {})
            pins = data.get('_pinned', {}).get(cat, {})
            names = sorted(data[cat], key=lambda name: (
                not pins.get(name, False), -scores.get(name, 1)))
            result[cat] = {name: data[cat][name] for name in names
                           if (cat, name) in neighbors}
        return result

    def dedupe(self, category=None):
        """Merge equal live values per category; return the number removed.

        The first inserted key survives. Archives are deliberately untouched.
        Expiry is the latest deadline, or indefinite if any member is indefinite.
        """
        if category is not None:
            self._category(category)
        data = self._read()
        removed = 0
        for cat in (CATEGORIES if category is None else (category,)):
            groups = {}
            for key, value in data[cat].items():
                groups.setdefault(self._value_token(value), []).append(key)
            for keys in groups.values():
                if len(keys) < 2:
                    continue
                target = keys[0]
                deadlines = [data.get('_expires', {}).get(cat, {}).get(k) for k in keys]
                deadline = None if None in deadlines else max(deadlines)
                self._merge_metadata(data, cat, target, keys)
                self._merge_links(data, cat, target, keys)
                self._set_metadata(data, '_expires', cat, target, deadline)
                for key in keys[1:]:
                    self._drop(data, cat, key)
                    removed += 1
        if removed:
            self._write(data)
        return removed

    def log(self, category, key, value, *, tags=(), expires_in=None, importance=1):
        """Save a revision, using exactly the save API and atomic guarantees."""
        return self.save(category, key, value, tags=tags,
                         expires_in=expires_in, importance=importance)

    def history(self, category, key, *, archived=False):
        """Return detached oldest-first events; legacy records start with []."""
        self._category(category)
        _validate_key(key)
        if type(archived) is not bool:
            raise ValueError('Archived must be a bool')
        data = self._read()
        if archived:
            data = data.get('_archive', {cat: {} for cat in CATEGORIES})
        if key not in data[category]:
            raise KeyError(key)
        return _decode(_encode(data.get('_history', {}).get(category, {}).get(key, [])))

    @staticmethod
    def _state(data, category, key):
        return dict(value=data[category][key],
                    tags=data.get('_tags', {}).get(category, {}).get(key, []),
                    expires=data.get('_expires', {}).get(category, {}).get(key),
                    importance=data.get('_importance', {}).get(category, {}).get(key, 1),
                    pinned=data.get('_pinned', {}).get(category, {}).get(key, False),
                    links=[edge for edge in data.get('_links', [])
                           if [category, key] in edge])

    @staticmethod
    def _record_changes(data, previous):
        # Compare before/after inside the same atomic transaction as the mutation.
        for archived in (False, True):
            target = data.get('_archive', {}) if archived else data
            old = previous.get('_archive', {}) if archived else previous
            other = previous if archived else previous.get('_archive', {})
            for cat in CATEGORIES:
                for key in target.get(cat, {}):
                    state = Memory._state(target, cat, key)
                    moved = key not in old.get(cat, {}) and key in other.get(cat, {})
                    origin = other if moved else old
                    exists = key in origin.get(cat, {})
                    before = Memory._state(origin, cat, key) if exists else None
                    if not moved and exists and Memory._value_token(before) == Memory._value_token(state):
                        continue
                    events = target.get('_history', {}).get(cat, {}).get(key, [])
                    now = time.time()
                    if type(now) not in (int, float) or not math.isfinite(now) or now < 0:
                        raise ValueError('Invalid history timestamp')
                    # Wall-clock rollback must not reverse the revision timeline.
                    now = max(now, events[-1]['at'] if events else 0)
                    action = ('archived' if archived else 'unarchived') if moved else (
                        'updated' if exists else 'created')
                    event = dict(at=now, action=action, state=state)
                    Memory._set_metadata(target, '_history', cat, key, events + [event])

    def save(self, category, key, value, *, tags=(), expires_in=None, importance=1):
        self._category(category)
        _validate_key(key)
        raw = _encode(value)
        if len(raw) > MAX_RECORD_BYTES:
            raise ValueError('Record exceeds byte limit')
        try:
            normalized = _decode(raw)
        except RecursionError as exc:
            raise ValueError('Value is nested too deeply') from exc
        if type(value) is not type(normalized) or value != normalized:
            raise ValueError('Value must round-trip as JSON without conversion')
        labels = _tags(tags)
        _importance(importance)
        deadline = None
        if expires_in is not None:
            if (type(expires_in) not in (int, float) or expires_in <= 0
                    or expires_in > sys.float_info.max or not math.isfinite(expires_in)):
                raise ValueError('Expiry must be positive finite seconds')
            deadline = time.time() + expires_in
            if not math.isfinite(deadline) or deadline <= 0:
                raise ValueError('Expiry timestamp out of range')
        data = self._read()
        token = self._value_token(normalized)
        sources = [name for name, saved in data[category].items()
                   if name == key or self._value_token(saved) == token]
        # Preserve save's requested key and latest value/expiry contract.
        data[category][key] = normalized
        self._merge_metadata(data, category, key, sources, labels=labels, score=importance)
        self._merge_links(data, category, key, sources)
        self._set_metadata(data, '_expires', category, key, deadline)
        for name in sources:
            if name != key:
                self._drop(data, category, name)
        now = time.time()
        if (type(now) not in (int, float) or now < 0
                or now > sys.float_info.max or not math.isfinite(now)):
            raise ValueError('Invalid save timestamp')
        self._set_metadata(data, '_saved', category, key, now)
        self._write(data)

    @staticmethod
    def _day(value):
        from datetime import date
        if type(value) is not str:
            raise ValueError('Expected ISO YYYY-MM-DD date')
        try:
            result = date.fromisoformat(value)
        except ValueError as exc:
            raise ValueError('Expected ISO YYYY-MM-DD date') from exc
        if result.isoformat() != value:
            raise ValueError('Expected ISO YYYY-MM-DD date')
        return result

    @staticmethod
    def _utc_day(stamp):
        from datetime import datetime, timezone
        try:
            return datetime.fromtimestamp(stamp, timezone.utc).date()
        except (ValueError, OverflowError, OSError):
            return None

    def between(self, start, end, category=None):
        """Inclusive UTC saved-date search, newest first; no history writes."""
        start, end = self._day(start), self._day(end)
        if start > end:
            raise ValueError('Start must not follow end')
        return [hit for hit in self.recent(MAX_RECORDS, category)
                if hit['saved_at'] is not None
                and (day := self._utc_day(hit['saved_at'])) is not None
                and start <= day <= end]

    def edit(self, category, key, value):
        """Replace an existing value only, retaining all metadata and links."""
        self._category(category)
        _validate_key(key)
        raw = _encode(value)
        if len(raw) > MAX_RECORD_BYTES:
            raise ValueError('Record exceeds byte limit')
        value = _decode(raw)
        data = self._read()
        if key not in data[category]:
            raise KeyError(key)
        data[category][key] = value
        self._write(data)

    def tag_count(self, category=None):
        """Count each normalized tag once per live record, optionally by category."""
        if category is not None:
            self._category(category)
        data = self._read()
        result = {}
        for cat in CATEGORIES if category is None else (category,):
            for key in data[cat]:
                for tag in data.get('_tags', {}).get(cat, {}).get(key, ()):
                    result[tag] = result.get(tag, 0) + 1
        return dict(sorted(result.items()))

    def oldest(self, category=None):
        """Return the oldest dated live record or None; stable lexical ties."""
        hits = [hit for hit in self.recent(MAX_RECORDS, category)
                if hit['saved_at'] is not None]
        return min(hits, key=lambda hit: (hit['saved_at'], hit['category'],
                                         hit['key']), default=None)

    def newest(self, category=None):
        """Return the newest dated live record or None; stable lexical ties."""
        hits = [hit for hit in self.recent(MAX_RECORDS, category)
                if hit['saved_at'] is not None]
        return hits[0] if hits else None

    def importance_range(self, minimum=1, maximum=5, category=None):
        """Find live memories within inclusive importance bounds."""
        _importance(minimum)
        _importance(maximum)
        if minimum > maximum:
            raise ValueError('Minimum must not exceed maximum')
        if category is not None:
            self._category(category)
        data = self._read()
        hits = []
        for cat in CATEGORIES if category is None else (category,):
            for key, value in data[cat].items():
                score = data.get('_importance', {}).get(cat, {}).get(key, 1)
                if minimum <= score <= maximum:
                    hits.append(dict(category=cat, key=key, value=value,
                                     importance=score))
        hits.sort(key=lambda hit: (
            not data.get('_pinned', {}).get(hit['category'], {}).get(hit['key'], False),
            -hit['importance'], hit['category'], hit['key']))
        return _decode(_encode(hits))

    def _snapshot_file(self, destination, raw):
        """Publish a private complete file exclusively; never clobber any path."""
        destination = Path(destination)
        if destination.resolve() == self.path.resolve():
            raise ValueError('Destination must differ from memory store')
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(dir=destination.parent,
                                             prefix='.memory-', delete=False) as handle:
                temporary = Path(handle.name)
                handle.write(raw)
                handle.flush()
                os.fsync(handle.fileno())
            os.link(temporary, destination)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
        return str(destination)

    def backup(self, destination):
        """Create a complete plaintext JSON snapshot at a new private path."""
        if Path(destination).resolve() == self.path.resolve():
            raise ValueError('Destination must differ from memory store')
        raw = self.export_json().encode('utf-8')
        return self._snapshot_file(destination, raw)

    def merge(self, category, key, other_key):
        """Merge one exact-value duplicate into a caller-selected survivor."""
        self._category(category)
        _validate_key(key)
        _validate_key(other_key)
        if key == other_key:
            raise ValueError('Merge needs two distinct keys')
        data = self._read()
        for name in (key, other_key):
            if name not in data[category]:
                raise KeyError(name)
        if self._value_token(data[category][key]) != self._value_token(data[category][other_key]):
            raise ValueError('Merge requires equal JSON values')
        keys = [key, other_key]
        deadlines = [data.get('_expires', {}).get(category, {}).get(k) for k in keys]
        deadline = None if None in deadlines else max(deadlines)
        self._merge_metadata(data, category, key, keys)
        self._merge_links(data, category, key, keys)
        self._set_metadata(data, '_expires', category, key, deadline)
        self._drop(data, category, other_key)
        self._write(data)

    def memory_of_the_day(self, category=None):
        """Pick one random live memory, returning None if none are available."""
        import random
        hits = self.recent(MAX_RECORDS, category)
        return random.choice(hits) if hits else None

    def export_diary(self, destination, category=None):
        """Write a human-readable chronological live-memory diary to a new file."""
        if Path(destination).resolve() == self.path.resolve():
            raise ValueError('Destination must differ from memory store')
        hits = self.recent(MAX_RECORDS, category)
        hits.sort(key=lambda hit: (hit['saved_at'] is None,
                                  hit['saved_at'] or 0,
                                  hit['category'], hit['key']))
        lines = ['Vazir memory diary (UTC)', '']
        for hit in hits:
            day = (self._utc_day(hit['saved_at'])
                   if hit['saved_at'] is not None else None)
            label = str(day) if day is not None else 'unknown date'
            key = json.dumps(hit['key'], ensure_ascii=False)
            lines.append(f"{label} | {hit['category']} | {key}")
            lines.append(json.dumps(hit['value'], ensure_ascii=False,
                                    allow_nan=False, indent=2))
            lines.append('')
        raw = ('\n'.join(lines) + '\n').encode('utf-8')
        return self._snapshot_file(destination, raw)

    def on_this_day(self, day=None, category=None):
        """Return live memories with the same month/day from earlier UTC years."""
        target = self._utc_day(time.time()) if day is None else self._day(day)
        if target is None:
            raise ValueError('Current UTC date is out of range')
        hits = self.recent(MAX_RECORDS, category)
        result = []
        for hit in hits:
            saved = (self._utc_day(hit['saved_at'])
                     if hit['saved_at'] is not None else None)
            if (saved is not None and saved.year < target.year
                    and (saved.month, saved.day) == (target.month, target.day)):
                result.append(hit)
        return result

    def recent(self, limit=5, category=None):
        """Return at most limit live records, newest save first; legacy time None."""
        if type(limit) is not int or limit < 0:
            raise ValueError('Limit must be a nonnegative integer')
        if category is not None:
            self._category(category)
        data = self._read()
        result = [dict(category=cat, key=key, value=value,
                       saved_at=data.get('_saved', {}).get(cat, {}).get(key))
                  for cat in (CATEGORIES if category is None else (category,))
                  for key, value in data[cat].items()]
        result.sort(key=lambda hit: (hit['saved_at'] is None,
                                    -(hit['saved_at'] or 0),
                                    hit['category'], hit['key']))
        return _decode(_encode(result[:limit]))

    @staticmethod
    def _set_metadata(data, name, category, key, value):
        if value is not None:
            data.setdefault(name, {}).setdefault(category, {})[key] = value
        elif category in data.get(name, {}):
            data[name][category].pop(key, None)
            if not data[name][category]:
                del data[name][category]
            if not data[name]:
                del data[name]

    @staticmethod
    def _set_tags(data, category, key, tags):
        Memory._set_metadata(data, '_tags', category, key, tags or None)

    def pin(self, category, key, pinned=True):
        """Pin/unpin an existing live record atomically; return None like save."""
        self._category(category)
        _validate_key(key)
        if type(pinned) is not bool:
            raise ValueError('Pinned must be a bool')
        data = self._read()
        if key not in data[category]:
            raise KeyError(key)
        self._set_metadata(data, '_pinned', category, key, True if pinned else None)
        self._write(data)

    def archive(self, category, key):
        """Move a live record and its metadata to the durable archive store."""
        self._move_archive(category, key, restore=False)

    def unarchive(self, category, key):
        """Restore an archived record without overwriting a live record."""
        self._move_archive(category, key, restore=True)

    def _move_archive(self, category, key, *, restore):
        self._category(category)
        _validate_key(key)
        data = self._read()
        archived = data.get('_archive', {cat: {} for cat in CATEGORIES})
        origin, target = (archived, data) if restore else (data, archived)
        if key not in origin[category]:
            raise KeyError(key)
        if key in target[category]:
            raise ValueError('Destination already contains key')
        target[category][key] = origin[category][key]
        for name in ('_tags', '_expires', '_importance', '_pinned', '_history', '_saved'):
            value = origin.get(name, {}).get(category, {}).get(key)
            self._set_metadata(target, name, category, key, value)
        self._drop(origin, category, key)
        if any(archived[cat] for cat in CATEGORIES):
            data['_archive'] = archived
        else:
            data.pop('_archive', None)
        self._write(data)

    def categories(self):
        """List all live categories as {category, count}, highest count first.

        Empty categories are included; equal counts use category-name order.
        Archived records are excluded. Normal validation and atomic expiry
        cleanup apply (pinned expired records still count); errors propagate.
        The returned list/dicts are detached and no history is added.
        """
        data = self._read()
        return sorted(({'category': cat, 'count': len(data[cat])}
                       for cat in CATEGORIES),
                      key=lambda row: (-row['count'], row['category']))

    def stats(self):
        """Return live totals and the expired count pruned by this call.

        Categories include empty buckets; tags count live records per normalized
        label, and importance includes every score 1..5 (legacy defaults to 1).
        Expired is not historical: earlier operations may already have pruned it.
        Uses normal validation and atomic expiry cleanup; errors propagate.
        """
        data, expired = self._read(with_expired=True)
        categories = {cat: len(data[cat]) for cat in CATEGORIES}
        tags = {}
        importance = {score: 0 for score in range(1, 6)}
        for cat in CATEGORIES:
            for key in data[cat]:
                score = data.get('_importance', {}).get(cat, {}).get(key, 1)
                importance[score] += 1
                for tag in data.get('_tags', {}).get(cat, {}).get(key, ()):
                    tags[tag] = tags.get(tag, 0) + 1
        return {'total': sum(categories.values()), 'categories': categories,
                'tags': dict(sorted(tags.items())), 'importance': importance,
                'expired': expired}

    def _recall_fuzzy(self, data, category, key, keyword, wanted, min_score):
        if (key is None) == (keyword is None):
            raise ValueError('Fuzzy recall needs exactly one key or keyword')
        if key is not None:
            _validate_key(key)
        query = ' '.join((key if key is not None else keyword).casefold().split())
        if len(query) < 3 or len(query) > MAX_KEY_LENGTH:
            raise ValueError('Fuzzy query must contain 3 to 128 characters')
        ranked = []
        for cat in CATEGORIES if category is None else (category,):
            for name, value in data[cat].items():
                labels = data.get('_tags', {}).get(cat, {}).get(name, ())
                if not wanted.issubset(labels):
                    continue
                score = _fuzzy_similarity(query, name)
                if keyword is not None:
                    score = max(score, _fuzzy_similarity(
                        query, _encode(value).decode('utf-8')))
                if score < min_score:
                    continue
                exact = name == key if key is not None else score == 1.0
                pinned = data.get('_pinned', {}).get(cat, {}).get(name, False)
                importance = data.get('_importance', {}).get(cat, {}).get(name, 1)
                ranked.append(((not exact, -score, not pinned, -importance),
                               {'category': cat, 'key': name, 'value': value,
                                'similarity': score}))
        ranked.sort(key=lambda item: item[0])
        return [item[1] for item in ranked]

    def recall(self, category=None, key=None, *, keyword=None, tags=(),
               fuzzy=False, min_score=0.5):
        if type(fuzzy) is not bool:
            raise ValueError('fuzzy must be a boolean')
        if (type(min_score) not in (int, float) or not 0.5 <= min_score <= 1
                or not math.isfinite(min_score)):
            raise ValueError('min_score must be a finite number from 0.5 to 1')
        if category is not None or key is not None:
            self._category(category)
        wanted = set(_tags(tags))
        if keyword is not None:
            if type(keyword) is not str or not keyword.strip():
                raise ValueError('Keyword must be nonblank text')
            keyword = keyword.strip().casefold()
        data = self._read()
        if fuzzy:
            return self._recall_fuzzy(data, category, key, keyword, wanted, min_score)

        def matches(cat, name, value):
            labels = data.get('_tags', {}).get(cat, {}).get(name, ())
            return wanted.issubset(labels) and (
                keyword is None or keyword in name.casefold()
                or keyword in _encode(value).decode('utf-8').casefold())

        def bucket(cat):
            scores = data.get('_importance', {}).get(cat, {})
            pins = data.get('_pinned', {}).get(cat, {})
            names = sorted(data[cat], key=lambda name: (
                not pins.get(name, False), -scores.get(name, 1)))
            return {name: data[cat][name] for name in names
                    if matches(cat, name, data[cat][name])}

        if key is not None:
            _validate_key(key)
            value = data[category][key]
            if not matches(category, key, value):
                raise KeyError(key)
            return value
        if category is not None:
            return bucket(category)
        return {cat: bucket(cat) for cat in CATEGORIES}

    def forget(self, category=None, key=None, *, topic=None, keyword=None):
        if category is not None:
            self._category(category)
        if topic is not None:
            if key is not None:
                raise ValueError('Use key or topic, not both')
            key = topic
        if key is not None:
            _validate_key(key)
        if keyword is not None:
            if type(keyword) is not str or not keyword.strip():
                raise ValueError('Keyword must be nonblank text')
            keyword = keyword.strip().casefold()
        if category is None and key is None and keyword is None:
            raise ValueError('A category, topic/key or keyword is required')
        data = self._read()
        selected = [(cat, name) for cat in (CATEGORIES if category is None else (category,))
                    for name, value in data[cat].items()
                    if (key is None or name == key) and (
                        keyword is None or keyword in name.casefold()
                        or keyword in _encode(value).decode('utf-8').casefold())]
        for cat, name in selected:
            self._drop(data, cat, name)
        if selected:
            self._write(data)
        if category is not None and key is not None:
            return bool(selected)
        return len(selected)

    def export_json(self):
        return _encode(self._read()).decode('utf-8')

    def import_json(self, snapshot):
        if type(snapshot) is not str or len(snapshot) > MAX_STORE_BYTES:
            raise ValueError('Expected size-limited JSON text')
        try:
            raw = snapshot.encode('utf-8')
            if len(raw) > MAX_STORE_BYTES:
                raise ValueError('Store exceeds byte limit')
            data = _decode(raw)
            self._validate(data)
        except (ValueError, RecursionError) as exc:
            raise ValueError('Invalid memory snapshot') from exc
        self._read()  # Do not overwrite a corrupt existing store.
        self._prune(data)
        self._write(data, record_history=False)
        return sum(len(data[cat]) for cat in CATEGORIES)


def selftest():
    class MemoryTests(unittest.TestCase):
        def setUp(self):
            directory = self.enterContext(tempfile.TemporaryDirectory())
            self.path = Path(directory) / 'memory.json'
            self.memory = Memory(self.path)

        def test_v24_link_related_restart(self):
            """Naya rishta, ulta rukh aur restart ke baad graph jaancho."""
            m = self.memory
            m.save('tasks', 'a', {'note': [1]})
            m.save('preferences', 'b', 2)
            before = self.path.read_bytes()
            a, b = ('tasks', 'a'), ('preferences', 'b')
            m.link(a, b, 'madad')
            raw = m.graph_path.read_bytes()
            m.link(b, a, 'madad')
            self.assertEqual(m.graph_path.read_bytes(), raw)
            self.assertEqual(self.path.read_bytes(), before)
            self.assertEqual(len(json.loads(raw)), 1)
            self.assertEqual(Memory(self.path).related(a), [
                {'yaad_id': list(b), 'rishta': 'madad', 'value': 2}])
            hits = m.related(b)
            hits[0]['value']['note'].append(9)
            self.assertEqual(m.recall('tasks', 'a'), {'note': [1]})
            m.link(a, b, 'agla')
            self.assertEqual([hit['rishta'] for hit in m.related(a)], ['agla', 'madad'])
            m.forget('preferences', 'b')
            self.assertEqual(m.related(a), [])

        def test_v24_legacy_unchanged(self):
            """Purana save, recall aur chaar daleelon wala link waisa rahe."""
            m = self.memory
            m.save('tasks', 'a', 1)
            m.save('tasks', 'b', 2)
            m.link('tasks', 'a', 'tasks', 'b')
            self.assertEqual(m.related('tasks', 'a'),
                             {'preferences': {}, 'conversations': {}, 'tasks': {'b': 2}})
            self.assertEqual(m.recall('tasks', 'a'), 1)
            self.assertFalse(m.graph_path.exists())
            self.assertEqual(m.related(('tasks', 'a')), [])

        def test_v24_invalid_and_atomic_graph(self):
            """Ghalat input aur disk ki nakaami se graph mehfooz rahe."""
            m = self.memory
            m.save('tasks', 'a', 1)
            m.save('tasks', 'b', 2)
            a, b = ('tasks', 'a'), ('tasks', 'b')
            m.link(a, b, 'saath')
            before = m.graph_path.read_bytes()
            for args in [(a, a, 'x'), (a, b, ''), ('a', b, 'x'),
                         (('bad', 'a'), b, 'x')]:
                with self.assertRaises(ValueError):
                    m.link(*args)
                self.assertEqual(m.graph_path.read_bytes(), before)
            with self.assertRaises(KeyError):
                m.link(a, ('tasks', 'missing'), 'x')
            with patch.object(os, 'replace', side_effect=OSError('disk')):
                with self.assertRaises(OSError):
                    m.link(a, b, 'naya')
            self.assertEqual(m.graph_path.read_bytes(), before)
            m.graph_path.write_text('{', encoding='utf-8')
            with self.assertRaises(ValueError):
                m.related(a)
            self.assertEqual(m.graph_path.read_text(), '{')

        def test_v14_between(self):
            m = self.memory
            with patch.object(time, 'time', return_value=86400):
                m.save('tasks', 'a', [1])
            with patch.object(time, 'time', return_value=172799):
                m.save('preferences', 'b', 2)
            self.assertEqual(len(m.between('1970-01-02', '1970-01-02')), 2)
            hits = m.between('1970-01-02', '1970-01-02', 'tasks')
            hits[0]['value'].append(9)
            self.assertEqual(m.recall('tasks', 'a'), [1])
            self.assertEqual(m.between('2000-01-01', '2000-01-02'), [])
            for bounds in [('x', '1970-01-02'), ('1970-01-03', '1970-01-02'),
                           (None, '1970-01-02'), ('19700102', '1970-01-02')]:
                with self.assertRaises(ValueError):
                    m.between(*bounds)
            with self.assertRaises(ValueError):
                m.between('1970-01-01', '1970-01-02', 'bad')
            before = self.path.read_bytes()
            self.path.write_text('{', encoding='utf-8')
            with self.assertRaises(ValueError):
                m.between('1970-01-01', '1970-01-02')
            self.assertEqual(self.path.read_text(), '{')
            self.path.write_bytes(before)

        def test_v15_edit(self):
            m = self.memory
            m.save('tasks', 'a', [1], tags=['Work'], importance=4)
            m.pin('tasks', 'a')
            m.save('tasks', 'b', 2)
            m.link('tasks', 'a', 'tasks', 'b')
            stamp = m.recent()[0]['saved_at']
            m.edit('tasks', 'a', {'new': [2]})
            self.assertEqual(m.recall('tasks', 'a'), {'new': [2]})
            self.assertEqual(m.stats()['tags'], {'work': 1})
            self.assertEqual(m.related('tasks', 'a'), {'preferences': {}, 'conversations': {}, 'tasks': {'b': 2}})
            self.assertEqual(m.history('tasks', 'a')[-1]['action'], 'updated')
            before = self.path.read_bytes()
            for value in (set(), float('nan'), 'x' * MAX_RECORD_BYTES):
                with self.assertRaises(ValueError):
                    m.edit('tasks', 'a', value)
                self.assertEqual(self.path.read_bytes(), before)
            with self.assertRaises(KeyError):
                m.edit('tasks', 'missing', 1)
            with patch.object(os, 'replace', side_effect=OSError('disk')):
                with self.assertRaises(OSError):
                    m.edit('tasks', 'a', 9)
            self.assertEqual(self.path.read_bytes(), before)

        def test_v16_tag_count(self):
            m = self.memory
            self.assertEqual(m.tag_count(), {})
            m.save('tasks', 'a', 1, tags=[' WORK ', 'work', 'Home'])
            m.save('preferences', 'b', 2, tags=['work'])
            m.save('tasks', 'c', 3, tags=['archive'])
            m.archive('tasks', 'c')
            self.assertEqual(m.tag_count(), {'home': 1, 'work': 2})
            self.assertEqual(m.tag_count('tasks'), {'home': 1, 'work': 1})
            result = m.tag_count()
            result['work'] = 99
            self.assertEqual(m.tag_count(), m.stats()['tags'])
            with self.assertRaises(ValueError):
                m.tag_count('bad')
            with patch.object(time, 'time', return_value=1000):
                m.save('tasks', 'expiry', 4, tags=['old'], expires_in=1)
            self.assertNotIn('old', m.tag_count())
            self.path.write_text('{', encoding='utf-8')
            with self.assertRaises(ValueError):
                m.tag_count()
            self.assertEqual(self.path.read_text(), '{')

        def test_v17_extremes(self):
            m = self.memory
            self.assertIsNone(m.oldest())
            self.assertIsNone(m.newest())
            with patch.object(time, 'time', return_value=100):
                m.save('tasks', 'z', [1])
                m.save('tasks', 'a', 2)
            with patch.object(time, 'time', return_value=200):
                m.save('preferences', 'b', 3)
            self.assertEqual(m.oldest()['key'], 'a')
            self.assertEqual(m.newest()['key'], 'b')
            self.assertEqual(m.newest('tasks')['key'], 'a')
            m.archive('preferences', 'b')
            self.assertEqual(m.newest()['key'], 'a')
            m.edit('tasks', 'a', [9])
            result = m.oldest()
            result['value'].append(10)
            self.assertEqual(m.recall('tasks', 'a'), [9])
            data = json.loads(m.export_json())
            data.pop('_saved', None)
            m.import_json(json.dumps(data))
            self.assertIsNone(m.oldest())
            self.assertIsNone(m.newest())
            for method in (m.oldest, m.newest):
                with self.assertRaises(ValueError):
                    method('bad')
            self.path.write_text('{', encoding='utf-8')
            with self.assertRaises(ValueError):
                m.oldest()

        def test_v18_importance_range(self):
            m = self.memory
            self.assertEqual(m.importance_range(), [])
            m.save('tasks', 'low', [1])
            m.save('tasks', 'high', 2, importance=5)
            m.save('preferences', 'mid', 3, importance=3)
            m.pin('tasks', 'low')
            self.assertEqual([h['key'] for h in m.importance_range()], ['low', 'high', 'mid'])
            self.assertEqual([h['key'] for h in m.importance_range(3, 5)], ['high', 'mid'])
            self.assertEqual(m.importance_range(5, 5, 'preferences'), [])
            hit = m.importance_range(1, 1)[0]
            hit['value'].append(9)
            self.assertEqual(m.recall('tasks', 'low'), [1])
            m.archive('tasks', 'high')
            self.assertEqual(m.importance_range(4, 5), [])
            before = self.path.read_bytes()
            for bounds in [(0, 5), (1, 6), (True, 5), (3, 2), ('1', 5), (1.0, 5)]:
                with self.assertRaises(ValueError):
                    m.importance_range(*bounds)
                self.assertEqual(self.path.read_bytes(), before)
            with self.assertRaises(ValueError):
                m.importance_range(category='bad')
            self.path.write_text('{', encoding='utf-8')
            with self.assertRaises(ValueError):
                m.importance_range()

        def test_v19_backup(self):
            m = self.memory
            m.save('tasks', 'a', {'Urdu': 'yaad'}, tags=['work'], importance=4)
            m.save('preferences', 'b', 2)
            m.link('tasks', 'a', 'preferences', 'b')
            m.pin('tasks', 'a')
            m.save('conversations', 'old', 3)
            m.archive('conversations', 'old')
            destination = self.path.with_name('backup.json')
            before = self.path.read_bytes()
            self.assertEqual(m.backup(destination), str(destination))
            self.assertEqual(destination.read_bytes(), before)
            if os.name == 'posix':
                self.assertEqual(destination.stat().st_mode & 0o777, 0o600)
            restored = Memory(self.path.with_name('restored.json'))
            restored.import_json(destination.read_text(encoding='utf-8'))
            self.assertEqual(restored.export_json(), m.export_json())
            with self.assertRaises(FileExistsError):
                m.backup(destination)
            with self.assertRaises(ValueError):
                m.backup(self.path)
            failed = self.path.with_name('failed.json')
            with patch.object(os, 'link', side_effect=OSError('disk')):
                with self.assertRaises(OSError):
                    m.backup(failed)
            self.assertFalse(failed.exists())
            self.assertEqual(list(self.path.parent.glob('.memory-*')), [])
            self.assertEqual(self.path.read_bytes(), before)
            self.path.write_text('{', encoding='utf-8')
            with self.assertRaises(ValueError):
                m.backup(failed)
            self.assertFalse(failed.exists())

        def test_v20_merge(self):
            m = self.memory
            m.save('tasks', 'keep', {'x': [1]}, tags=['home'])
            m.save('tasks', 'copy', 2, tags=['work'], importance=5)
            m.pin('tasks', 'copy')
            m.save('preferences', 'neighbor', 3)
            m.link('tasks', 'copy', 'preferences', 'neighbor')
            m.edit('tasks', 'copy', {'x': [1]})
            before = self.path.read_bytes()
            with patch.object(os, 'replace', side_effect=OSError('disk')):
                with self.assertRaises(OSError):
                    m.merge('tasks', 'keep', 'copy')
            self.assertEqual(self.path.read_bytes(), before)
            self.assertIsNone(m.merge('tasks', 'keep', 'copy'))
            self.assertEqual(m.recall('tasks'), {'keep': {'x': [1]}})
            self.assertEqual(m.stats()['tags'], {'home': 1, 'work': 1})
            self.assertEqual(m.importance_range(5, 5)[0]['key'], 'keep')
            self.assertEqual(m.related('tasks', 'keep')['preferences'], {'neighbor': 3})
            m.save('tasks', 'different', False)
            before = self.path.read_bytes()
            for args, error in [(('tasks', 'keep', 'keep'), ValueError),
                                (('tasks', 'keep', 'missing'), KeyError),
                                (('tasks', 'keep', 'different'), ValueError),
                                (('bad', 'keep', 'different'), ValueError)]:
                with self.assertRaises(error):
                    m.merge(*args)
                self.assertEqual(self.path.read_bytes(), before)
            self.assertEqual(Memory(self.path).recall('tasks', 'keep'), {'x': [1]})

        def test_v21_memory_of_the_day(self):
            m = self.memory
            self.assertIsNone(m.memory_of_the_day())
            m.save('tasks', 'a', [1])
            m.save('preferences', 'b', 2)
            m.save('tasks', 'hidden', 3)
            m.archive('tasks', 'hidden')
            before = self.path.read_bytes()
            with patch('random.choice', side_effect=lambda hits: hits[0]) as chooser:
                hit = m.memory_of_the_day('tasks')
                self.assertEqual(hit['key'], 'a')
                self.assertEqual(len(chooser.call_args.args[0]), 1)
                hit['value'].append(9)
                self.assertEqual(m.recall('tasks', 'a'), [1])
            self.assertEqual(self.path.read_bytes(), before)
            with self.assertRaises(ValueError):
                m.memory_of_the_day('bad')
            with patch.object(time, 'time', return_value=1000):
                m.save('conversations', 'expired', 4, expires_in=1)
            self.assertIsNone(m.memory_of_the_day('conversations'))
            self.path.write_text('{', encoding='utf-8')
            with self.assertRaises(ValueError):
                m.memory_of_the_day()
            self.assertEqual(self.path.read_text(), '{')

        def test_v22_diary_export(self):
            m = self.memory
            destination = self.path.with_name('diary.txt')
            with patch.object(time, 'time', return_value=86400):
                m.save('tasks', 'a\nheading', {'Urdu': 'یاد', 'items': [1, None]})
            with patch.object(time, 'time', return_value=172800):
                m.save('preferences', 'b', False)
            m.save('tasks', 'hidden', 'secret archive')
            m.archive('tasks', 'hidden')
            before = self.path.read_bytes()
            self.assertEqual(m.export_diary(destination), str(destination))
            text = destination.read_text(encoding='utf-8')
            self.assertIn('یاد', text)
            self.assertIn('1970-01-02 | tasks | "a\\nheading"', text)
            self.assertLess(text.index('1970-01-02'), text.index('1970-01-03'))
            self.assertNotIn('secret archive', text)
            self.assertEqual(self.path.read_bytes(), before)
            with self.assertRaises(FileExistsError):
                m.export_diary(destination)
            with self.assertRaises(ValueError):
                m.export_diary(self.path)
            other = self.path.with_name('other.txt')
            with self.assertRaises(ValueError):
                m.export_diary(other, 'bad')
            with patch.object(os, 'link', side_effect=OSError('disk')):
                with self.assertRaises(OSError):
                    m.export_diary(other)
            self.assertFalse(other.exists())
            self.assertEqual(list(self.path.parent.glob('.memory-*')), [])
            m.export_diary(other, 'conversations')
            self.assertEqual(other.read_text(), 'Vazir memory diary (UTC)\n\n')
            self.path.write_text('{', encoding='utf-8')
            with self.assertRaises(ValueError):
                m.export_diary(self.path.with_name('broken.txt'))

        def test_v23_on_this_day(self):
            from datetime import datetime, timezone
            def stamp(value):
                return datetime.fromisoformat(value).replace(tzinfo=timezone.utc).timestamp()
            m = self.memory
            self.assertEqual(m.on_this_day('2028-02-29'), [])
            for day, cat, key in [('2020-02-29', 'tasks', 'old'),
                                  ('2024-02-29', 'tasks', 'new'),
                                  ('2024-03-01', 'tasks', 'other-day'),
                                  ('2020-02-29', 'preferences', 'preference')]:
                with patch.object(time, 'time', return_value=stamp(day)):
                    m.save(cat, key, [key])
            before = self.path.read_bytes()
            self.assertEqual([h['key'] for h in m.on_this_day('2024-02-29', 'tasks')], ['old'])
            self.assertEqual([h['key'] for h in m.on_this_day('2028-02-29', 'tasks')], ['new', 'old'])
            self.assertEqual(m.on_this_day('2025-02-28'), [])
            with patch.object(time, 'time', return_value=stamp('2028-02-29')):
                self.assertEqual(m.on_this_day(), m.on_this_day('2028-02-29'))
            hits = m.on_this_day('2028-02-29', 'tasks')
            hits[0]['value'].append('changed')
            self.assertEqual(m.recall('tasks', 'new'), ['new'])
            self.assertEqual(self.path.read_bytes(), before)
            for day in ('2025-02-29', 'tomorrow', '20280229', True, 123):
                with self.assertRaises(ValueError):
                    m.on_this_day(day)
                self.assertEqual(self.path.read_bytes(), before)
            with self.assertRaises(ValueError):
                m.on_this_day('2028-02-29', 'bad')
            m.archive('tasks', 'new')
            self.assertEqual([h['key'] for h in m.on_this_day('2028-02-29', 'tasks')], ['old'])
            data = json.loads(m.export_json())
            data['_saved']['tasks'].pop('old')
            m.import_json(json.dumps(data))
            self.assertEqual(m.on_this_day('2028-02-29', 'tasks'), [])
            self.path.write_text('{', encoding='utf-8')
            with self.assertRaises(ValueError):
                m.on_this_day('2028-02-29')
            self.assertEqual(self.path.read_text(), '{')

        def test_v13_categories_empty_order_counts_and_detachment(self):
            m = self.memory
            empty = [{'category': c, 'count': 0} for c in sorted(CATEGORIES)]
            self.assertEqual(m.categories(), empty)
            self.assertFalse(self.path.exists())
            m.save('tasks', 'a', {'nested': [1]}, tags=[' Work '], importance=5)
            m.save('tasks', 'b', False)
            m.save('preferences', 'a', None)
            m.save('conversations', 'a', '')
            before = self.path.read_bytes()
            expected = [{'category': 'tasks', 'count': 2},
                        {'category': 'conversations', 'count': 1},
                        {'category': 'preferences', 'count': 1}]
            result = m.categories()
            self.assertEqual(result, expected)
            self.assertEqual({r['category']: r['count'] for r in result},
                             m.stats()['categories'])
            result[0]['count'] = 999
            result.append({'category': 'invented', 'count': 1})
            self.assertEqual(Memory(self.path).categories(), expected)
            self.assertEqual(self.path.read_bytes(), before)
            m.forget('tasks', 'b')
            self.assertEqual([r['category'] for r in m.categories()], sorted(CATEGORIES))

        def test_v13_categories_expiry_pin_archive_and_snapshot(self):
            m = self.memory
            with patch.object(time, 'time', return_value=1000):
                m.save('tasks', 'expired', 1, expires_in=10)
                m.save('tasks', 'pinned', 2, expires_in=10)
                m.pin('tasks', 'pinned')
                m.save('tasks', 'archived', 3)
                m.archive('tasks', 'archived')
                snapshot = m.export_json()
            with patch.object(time, 'time', return_value=1010):
                counts = {r['category']: r['count'] for r in m.categories()}
                self.assertEqual(counts, dict(conversations=0, preferences=0, tasks=1))
                self.assertNotIn('expired', m.recall('tasks'))
                other = Memory(self.path.parent / 'copy.json')
                other.import_json(snapshot)
                self.assertEqual(other.categories(), m.categories())
                m.unarchive('tasks', 'archived')
                self.assertEqual(m.categories()[0], {'category': 'tasks', 'count': 2})
                m.pin('tasks', 'pinned', False)
                self.assertEqual(m.categories()[0]['count'], 1)

        def test_v13_categories_legacy_partial_messy_and_dedupe(self):
            m = self.memory
            legacy = {cat: {} for cat in CATEGORIES}
            legacy['tasks'] = {'  Roman Urdu  ': {'note': [None, False, 'یاد']},
                               'same': {'note': [None, False, 'یاد']}}
            legacy['preferences'] = {'empty': []}
            m.import_json(json.dumps(legacy))
            before = self.path.read_bytes()
            self.assertEqual(m.categories()[0], {'category': 'tasks', 'count': 2})
            self.assertEqual(self.path.read_bytes(), before)
            self.assertEqual(m.dedupe('tasks'), 1)
            self.assertEqual(sum(r['count'] for r in m.categories()), 2)
            self.assertEqual(m.history('preferences', 'empty'), [])
            m.forget('tasks')
            m.forget('preferences')
            self.assertEqual(sum(r['count'] for r in m.categories()), 0)

        def test_v13_categories_corruption_and_io_failures(self):
            m = self.memory
            for raw in (b'', b'{', b'{"tasks":', b'{}',
                        b'{"tasks":{},"preferences":{},"conversations":[],"_saved":{}}'):
                self.path.write_bytes(raw)
                with self.subTest(raw=raw), self.assertRaises(ValueError):
                    m.categories()
                self.assertEqual(self.path.read_bytes(), raw)
            self.path.unlink()
            with patch.object(Path, 'open', side_effect=PermissionError('denied')):
                with self.assertRaises(PermissionError):
                    m.categories()
            with patch.object(time, 'time', return_value=1000):
                m.save('tasks', 'expired', 1, expires_in=10)
            before = self.path.read_bytes()
            with patch.object(time, 'time', return_value=1010), \
                    patch.object(os, 'replace', side_effect=OSError('disk full')):
                with self.assertRaises(OSError):
                    m.categories()
            self.assertEqual(self.path.read_bytes(), before)

        def test_v12_recent_order_limit_filter_and_detachment(self):
            m = self.memory
            self.assertEqual(m.recent(), [])
            for i in range(7):
                with patch.object(time, 'time', return_value=1000 + i):
                    m.save('tasks' if i % 2 else 'preferences', str(i), {'i': i})
            before = self.path.read_bytes()
            hits = m.recent()
            self.assertEqual([h['key'] for h in hits], ['6', '5', '4', '3', '2'])
            self.assertEqual([h['saved_at'] for h in hits], [1006, 1005, 1004, 1003, 1002])
            self.assertEqual([h['key'] for h in m.recent(10, 'tasks')], ['5', '3', '1'])
            self.assertEqual(m.recent(0), [])
            hits[0]['value']['i'] = -1
            self.assertEqual(Memory(self.path).recall('preferences', '6'), {'i': 6})
            self.assertEqual(self.path.read_bytes(), before)

        def test_v12_recent_save_metadata_archive_and_snapshot(self):
            m = self.memory
            with patch.object(time, 'time', return_value=1000):
                m.save('tasks', 'a', 1, expires_in=10)
                m.save('tasks', 'b', 2)
            with patch.object(time, 'time', return_value=1005):
                m.pin('tasks', 'a')
                m.link('tasks', 'a', 'tasks', 'b')
                m.archive('tasks', 'b')
            self.assertEqual(m.recent()[0]['saved_at'], 1000)
            self.assertEqual(len(m.recent()), 1)
            m.unarchive('tasks', 'b')
            self.assertEqual(m.recent()[1]['saved_at'], 1000)
            with patch.object(time, 'time', return_value=1006):
                m.save('tasks', 'b', 2)
            self.assertEqual(m.recent()[0]['key'], 'b')
            self.assertEqual(m.recent()[0]['saved_at'], 1006)
            snapshot = m.export_json()
            m.import_json(snapshot)
            self.assertEqual(m.recent()[0]['saved_at'], 1006)
            with patch.object(time, 'time', return_value=1010):
                self.assertEqual(len(m.recent()), 2)
                m.pin('tasks', 'a', False)
                self.assertEqual([h['key'] for h in m.recent()], ['b'])

        def test_v12_recent_legacy_messy_and_failures(self):
            m = self.memory
            legacy = {cat: {} for cat in CATEGORIES}
            legacy['tasks'] = {'old': {'nested': [1]}}
            m.import_json(json.dumps(legacy))
            self.assertIsNone(m.recent()[0]['saved_at'])
            before = self.path.read_bytes()
            for limit in (None, True, -1, 1.5, '5', [], {}):
                with self.subTest(limit=limit), self.assertRaises(ValueError):
                    m.recent(limit)
                self.assertEqual(self.path.read_bytes(), before)
            for cat in ('bad', '', [], {}):
                with self.assertRaises(ValueError):
                    m.recent(category=cat)
            for saved in (None, [], {'bad': {}}, {'tasks': []},
                          {'tasks': {'missing': 1}}, {'tasks': {'old': True}},
                          {'tasks': {'old': -1}}, {'tasks': {'old': 'today'}}):
                broken = dict(legacy, _saved=saved)
                with self.assertRaises(ValueError):
                    m.import_json(json.dumps(broken))
                self.assertEqual(self.path.read_bytes(), before)
            for raw in (b'', b'{', b'{"_saved":'):
                self.path.write_bytes(raw)
                with self.assertRaises(ValueError):
                    m.recent()
                self.assertEqual(self.path.read_bytes(), raw)
            self.path.write_bytes(before)
            with patch.object(Path, 'open', side_effect=PermissionError('denied')):
                with self.assertRaises(PermissionError):
                    m.recent()
            with patch.object(os, 'replace', side_effect=OSError('disk full')):
                with self.assertRaises(OSError):
                    m.save('tasks', 'new', 2)
            self.assertEqual(self.path.read_bytes(), before)

        def test_v11_exact_then_closest_and_default_contract(self):
            m = self.memory
            m.save('tasks', 'homework due', 'kal', importance=5)
            m.pin('tasks', 'homework due')
            m.save('tasks', 'homedai', 'exact')
            before = self.path.read_bytes()
            hits = m.recall('tasks', key='homedai', fuzzy=True)
            self.assertEqual([h['key'] for h in hits], ['homedai', 'homework due'])
            self.assertEqual([h['similarity'] for h in hits], [1.0, 0.5])
            self.assertEqual(m.recall('tasks', 'homedai'), 'exact')
            self.assertEqual(m.recall('tasks'), {'homework due': 'kal', 'homedai': 'exact'})
            with self.assertRaises(KeyError):
                m.recall('tasks', 'homewor')
            self.assertEqual(self.path.read_bytes(), before)

        def test_v11_roman_urdu_messy_keyword_and_tags(self):
            m = self.memory
            m.save('tasks', 'Kal dawa lena', {'note': 'Ammi ko dawa deni hai'}, tags=[' Ghar '])
            m.save('tasks', 'kal dawat', 2, tags=['work'])
            hits = m.recall('tasks', keyword='  DAWA   DENI HAI  ', tags=['ghar'], fuzzy=True)
            self.assertEqual(len(hits), 1)
            self.assertEqual(hits[0]['key'], 'Kal dawa lena')
            self.assertEqual(hits[0]['similarity'], 1.0)
            hits = m.recall('tasks', key='kal dawa lenaa', fuzzy=True)
            self.assertEqual(hits[0]['key'], 'Kal dawa lena')
            self.assertGreater(hits[0]['similarity'], 0.9)
            self.assertEqual(m.recall('tasks', key='kal dawa lenaa', tags=['missing'], fuzzy=True), [])
            hits[0]['value']['note'] = 'changed'
            self.assertEqual(m.recall('tasks', 'Kal dawa lena')['note'], 'Ammi ko dawa deni hai')

        def test_v11_closest_before_pin_and_stable_ties(self):
            m = self.memory
            m.save('tasks', 'planer', 1)
            m.save('tasks', 'planner', 2)
            m.save('tasks', 'planet', 3, importance=5)
            m.pin('tasks', 'planet')
            hits = m.recall('tasks', key='planer', fuzzy=True)
            self.assertEqual(hits[0]['key'], 'planer')
            self.assertEqual(hits[1]['key'], 'planner')
            self.assertEqual(hits[2]['key'], 'planet')
            self.assertEqual(m.recall('tasks', key='planer', fuzzy=True, min_score=1), [hits[0]])
            m.save('preferences', 'planer', False)
            grouped = m.recall(keyword='planer', fuzzy=True)
            self.assertEqual([h['category'] for h in grouped[:2]], ['preferences', 'tasks'])
            self.assertIs(grouped[0]['value'], False)

        def test_v11_expiry_archive_history_and_snapshot(self):
            m = self.memory
            with patch.object(time, 'time', return_value=1000):
                m.save('tasks', 'homework due', 0, expires_in=10)
                m.save('tasks', 'homework done', None)
                m.archive('tasks', 'homework done')
                snapshot = m.export_json()
                history = m.history('tasks', 'homework due')
                self.assertEqual(len(m.recall('tasks', key='homedai', fuzzy=True)), 1)
                self.assertEqual(m.history('tasks', 'homework due'), history)
                other = Memory(self.path.with_name('copy.json'))
                other.import_json(snapshot)
                self.assertEqual(other.recall('tasks', key='homedai', fuzzy=True)[0]['value'], 0)
            with patch.object(time, 'time', return_value=1010):
                self.assertEqual(m.recall('tasks', key='homedai', fuzzy=True), [])
                self.assertEqual(other.recall('tasks', key='homedai', fuzzy=True), [])

        def test_v11_empty_partial_unrelated_and_unicode(self):
            m = self.memory
            self.assertEqual(m.recall('tasks', key='adhura', fuzzy=True), [])
            m.save('tasks', 'homework due', 1)
            self.assertEqual(m.recall('tasks', key='zzzzzzz', fuzzy=True), [])
            self.assertEqual(m.recall('tasks', keyword='home', fuzzy=True)[0]['similarity'], 1.0)
            self.assertEqual(m.recall('tasks', keyword='home'), {'homework due': 1})
            self.assertEqual(_edit_similarity('kitten', 'sitting'), 1 - 3 / 7)
            self.assertEqual(_edit_similarity('', ''), 1.0)
            self.assertEqual(_edit_similarity('abc', ''), 0.0)
            m.save('preferences', 'زبان اردو', 'اردو')
            self.assertEqual(m.recall('preferences', key='زبان ارد', fuzzy=True)[0]['key'], 'زبان اردو')

        def test_v11_invalid_requests_are_non_destructive(self):
            m = self.memory
            m.save('tasks', 'keep', 1)
            before = self.path.read_bytes()
            bad = [dict(), dict(key='keep', keyword='keep'), dict(key=''),
                   dict(key='ab'), dict(key='x' * 129), dict(keyword=7),
                   dict(key='keep', min_score=True), dict(key='keep', min_score=0.49),
                   dict(key='keep', min_score=1.01), dict(key='keep', min_score='0.5'),
                   dict(key='keep', min_score=float('nan')),
                   dict(key='keep', min_score=float('inf')),
                   dict(key='keep', min_score=10 ** 400)]
            for fields in bad:
                with self.subTest(fields=fields), self.assertRaises(ValueError):
                    m.recall('tasks', fuzzy=True, **fields)
                self.assertEqual(self.path.read_bytes(), before)
            with self.assertRaises(ValueError):
                m.recall('tasks', key='keep', fuzzy='yes')
            with self.assertRaises(ValueError):
                m.recall('unknown', key='keep', fuzzy=True)

        def test_v11_corrupt_and_io_failures(self):
            self.path.write_text('{"tasks":', encoding='utf-8')
            before = self.path.read_bytes()
            with self.assertRaises(ValueError):
                self.memory.recall('tasks', key='homework', fuzzy=True)
            self.assertEqual(self.path.read_bytes(), before)
            self.path.unlink()
            with patch.object(Path, 'open', side_effect=PermissionError('denied')):
                with self.assertRaises(PermissionError):
                    self.memory.recall('tasks', key='homework', fuzzy=True)

        def test_v10_history_normal_restart_and_snapshot(self):
            m = self.memory
            with patch.object(time, 'time', return_value=1000):
                self.assertIsNone(m.log('tasks', 'plan', {'step': 1}, tags=[' Work ']))
            with patch.object(time, 'time', return_value=1010):
                m.save('tasks', 'plan', {'step': 2}, importance=4)
                m.pin('tasks', 'plan')
            events = m.history('tasks', 'plan')
            self.assertEqual([e['at'] for e in events], [1000, 1010, 1010])
            self.assertEqual([e['action'] for e in events], ['created', 'updated', 'updated'])
            self.assertEqual(events[0]['state']['value'], {'step': 1})
            self.assertTrue(events[-1]['state']['pinned'])
            events[0]['state']['value']['step'] = 99
            self.assertEqual(Memory(self.path).history('tasks', 'plan')[0]['state']['value'],
                             {'step': 1})
            before = self.path.read_bytes()
            m.pin('tasks', 'plan')
            self.assertEqual(self.path.read_bytes(), before)
            other = Memory(self.path.parent / 'copy.json')
            other.import_json(m.export_json())
            self.assertEqual(other.history('tasks', 'plan'), m.history('tasks', 'plan'))
            with patch.object(time, 'time', return_value=900):
                m.log('tasks', 'plan', False)
                m.log('tasks', 'plan', 0)
            self.assertEqual(len(m.history('tasks', 'plan')), 5)
            self.assertEqual(m.history('tasks', 'plan')[-1]['at'], 1010)

        def test_v10_legacy_archive_links_forget_and_expiry(self):
            m = self.memory
            legacy = {cat: {} for cat in CATEGORIES}
            legacy['tasks']['legacy'] = 1
            m.import_json(json.dumps(legacy))
            self.assertEqual(m.history('tasks', 'legacy'), [])
            m.log('tasks', 'legacy', 2)
            self.assertEqual(m.history('tasks', 'legacy')[0]['action'], 'updated')
            m.save('preferences', 'peer', 3)
            m.link('tasks', 'legacy', 'preferences', 'peer')
            self.assertTrue(m.history('tasks', 'legacy')[-1]['state']['links'])
            m.archive('tasks', 'legacy')
            self.assertEqual(m.history('tasks', 'legacy', archived=True)[-1]['action'], 'archived')
            m.unarchive('tasks', 'legacy')
            self.assertEqual(m.history('tasks', 'legacy')[-1]['action'], 'unarchived')
            m.forget('tasks', 'legacy')
            with self.assertRaises(KeyError):
                m.history('tasks', 'legacy')
            with patch.object(time, 'time', return_value=1000):
                m.log('tasks', 'short', 'soon', expires_in=10)
            with patch.object(time, 'time', return_value=1010):
                with self.assertRaises(KeyError):
                    m.history('tasks', 'short')
            self.assertNotIn('short', json.loads(m.export_json()).get('_history', {}).get('tasks', {}))

        def test_v10_messy_incomplete_and_invalid_snapshots(self):
            m = self.memory
            m.log('tasks', 'keep', 1)
            before = self.path.read_bytes()
            for call in (lambda: m.log('bad', 'keep', 2),
                         lambda: m.log('tasks', '', 2),
                         lambda: m.log('tasks', 'keep', {1, 2}),
                         lambda: m.history('tasks', None),
                         lambda: m.history('tasks', 'keep', archived=1)):
                with self.assertRaises(ValueError):
                    call()
                self.assertEqual(self.path.read_bytes(), before)
            for malformed in (None, [], {'bad': {}}, {'tasks': []},
                              {'tasks': {'missing': []}}, {'tasks': {'keep': []}},
                              {'tasks': {'keep': [{}]}},
                              {'tasks': {'keep': [dict(at=True, action='created', state={})]}}):
                data = json.loads(before)
                data['_history'] = malformed
                with self.subTest(malformed=malformed), self.assertRaises(ValueError):
                    m.import_json(json.dumps(data))
                self.assertEqual(self.path.read_bytes(), before)
            for field, value in [('at', -1), ('action', 'unknown'), ('state', None)]:
                data = json.loads(before)
                data['_history']['tasks']['keep'][0][field] = value
                with self.assertRaises(ValueError):
                    m.import_json(json.dumps(data))
                self.assertEqual(self.path.read_bytes(), before)
            for raw in (b'', b'{', b'{"_history":'):
                self.path.write_bytes(raw)
                for call in (lambda: m.log('tasks', 'keep', 2),
                             lambda: m.history('tasks', 'keep')):
                    with self.assertRaises(ValueError):
                        call()
                    self.assertEqual(self.path.read_bytes(), raw)

        def test_v10_failed_writes_and_history_limit_are_atomic(self):
            m = self.memory
            m.log('tasks', 'keep', 'first')
            before = self.path.read_bytes()
            with patch.object(os, 'replace', side_effect=OSError('disk full')):
                with self.assertRaises(OSError):
                    m.log('tasks', 'keep', 'second')
            self.assertEqual(self.path.read_bytes(), before)
            with patch.dict(globals(), MAX_STORE_BYTES=len(before)):
                with self.assertRaises(ValueError):
                    m.log('tasks', 'keep', 'second')
            self.assertEqual(self.path.read_bytes(), before)
            self.assertEqual(list(self.path.parent.iterdir()), [self.path])
            self.assertEqual(len(m.history('tasks', 'keep')), 1)

        def test_v9_links_normal_restart_snapshot_and_ranking(self):
            m = self.memory
            m.save('tasks', 'root', 'release')
            for key, score in [('low', 1), ('high', 5), ('tie', 5), ('pin', 1)]:
                m.save('preferences', key, key, importance=score, tags=[' Work '])
                self.assertIsNone(m.link('tasks', 'root', 'preferences', key))
            m.pin('preferences', 'pin')
            expected = ['pin', 'high', 'tie', 'low']
            self.assertEqual(list(m.related('tasks', 'root')['preferences']), expected)
            self.assertEqual(m.related('preferences', 'low')['tasks'], {'root': 'release'})
            before = self.path.read_bytes()
            m.link('preferences', 'low', 'tasks', 'root')
            self.assertEqual(self.path.read_bytes(), before)
            self.assertEqual(Memory(self.path).related('tasks', 'root'), m.related('tasks', 'root'))
            exported = m.export_json()
            self.assertEqual(m.import_json(exported), 5)
            self.assertEqual(list(m.related('tasks', 'root')['preferences']), expected)
            result = m.related('tasks', 'root')
            result['preferences'].clear()
            self.assertEqual(len(m.related('tasks', 'root')['preferences']), 4)
            self.assertEqual(m.recall('preferences', tags=['work'])['low'], 'low')

        def test_v9_invalid_missing_and_self_links_preserve_bytes(self):
            m = self.memory
            m.save('tasks', 'keep', 1)
            before = self.path.read_bytes()
            for args in [('bad', 'keep', 'tasks', 'keep'),
                         ('tasks', '', 'tasks', 'keep'),
                         ('tasks', 'keep', [], 'keep'),
                         ('tasks', 'keep', 'tasks', None),
                         ('tasks', 'keep', 'tasks', 'keep')]:
                with self.subTest(args=args), self.assertRaises(ValueError):
                    m.link(*args)
                self.assertEqual(self.path.read_bytes(), before)
            for operation in (lambda: m.link('tasks', 'keep', 'tasks', 'missing'),
                              lambda: m.related('tasks', 'missing')):
                with self.assertRaises(KeyError):
                    operation()
                self.assertEqual(self.path.read_bytes(), before)
            for cat, key in [('bad', 'keep'), ('tasks', ''), ('tasks', None)]:
                with self.assertRaises(ValueError):
                    m.related(cat, key)
            self.assertEqual(m.related('tasks', 'keep'), {c: {} for c in CATEGORIES})

        def test_v9_save_and_dedupe_redirect_relationships(self):
            m = self.memory
            for key, value in [('a', 'same'), ('b', 'different'), ('c', 'third')]:
                m.save('tasks', key, value)
            m.link('tasks', 'a', 'tasks', 'b')
            m.link('tasks', 'a', 'tasks', 'c')
            m.link('tasks', 'b', 'tasks', 'c')
            m.save('tasks', 'b', 'same')
            self.assertEqual(m.recall('tasks'), {'b': 'same', 'c': 'third'})
            self.assertEqual(m.related('tasks', 'b')['tasks'], {'c': 'third'})
            self.assertEqual(len(json.loads(m.export_json())['_links']), 1)
            data = json.loads(m.export_json())
            data['tasks']['d'] = 'same'
            data['_links'].append([['tasks', 'c'], ['tasks', 'd']])
            m.import_json(json.dumps(data))
            self.assertEqual(m.dedupe(), 1)
            self.assertEqual(m.related('tasks', 'c')['tasks'], {'b': 'same'})
            m.save('tasks', 'b', 'changed')
            self.assertEqual(m.related('tasks', 'c')['tasks'], {'b': 'changed'})

        def test_v9_cleanup_expiry_pin_archive_and_forget(self):
            m = self.memory
            with patch.object(time, 'time', return_value=1000):
                m.save('tasks', 'a', 'alpha')
                m.save('tasks', 'b', 'beta', expires_in=10)
                m.link('tasks', 'a', 'tasks', 'b')
                m.pin('tasks', 'b')
            with patch.object(time, 'time', return_value=1010):
                self.assertEqual(m.related('tasks', 'a')['tasks'], {'b': 'beta'})
                m.pin('tasks', 'b', False)
                self.assertEqual(m.related('tasks', 'a')['tasks'], {})
                with self.assertRaises(KeyError):
                    m.related('tasks', 'b')
            m.save('tasks', 'b', 'beta')
            m.link('tasks', 'a', 'tasks', 'b')
            m.archive('tasks', 'b')
            self.assertEqual(m.related('tasks', 'a')['tasks'], {})
            with self.assertRaises(KeyError):
                m.link('tasks', 'a', 'tasks', 'b')
            m.unarchive('tasks', 'b')
            self.assertEqual(m.related('tasks', 'b')['tasks'], {})
            m.link('tasks', 'a', 'tasks', 'b')
            self.assertEqual(m.forget(keyword='beta'), 1)
            self.assertEqual(m.related('tasks', 'a')['tasks'], {})
            self.assertNotIn('_links', json.loads(m.export_json()))

        def test_v9_messy_incomplete_snapshots_and_corruption(self):
            m = self.memory
            m.save('tasks', 'a', 1)
            m.save('tasks', 'b', 2)
            m.link('tasks', 'a', 'tasks', 'b')
            before = self.path.read_bytes()
            malformed = [None, {}, [None], [[]], [[['tasks', 'a']]],
                         [[['bad', 'a'], ['tasks', 'b']]],
                         [[['tasks', 'missing'], ['tasks', 'b']]],
                         [[['tasks', None], ['tasks', 'b']]],
                         [[['tasks', 'b'], ['tasks', 'a']]],
                         [[['tasks', 'a'], ['tasks', 'a']]],
                         [[['tasks', 'a'], ['tasks', 'b']]] * 2]
            for links in malformed:
                data = json.loads(before)
                data['_links'] = links
                with self.subTest(links=links), self.assertRaises(ValueError):
                    m.import_json(json.dumps(data))
                self.assertEqual(self.path.read_bytes(), before)
            legacy = json.loads(before)
            del legacy['_links']
            m.import_json(json.dumps(legacy))
            self.assertEqual(m.related('tasks', 'a')['tasks'], {})
            for raw in (b'{', b'{}', b'{"_links":', b''):
                self.path.write_bytes(raw)
                for operation in (lambda: m.link('tasks', 'a', 'tasks', 'b'),
                                  lambda: m.related('tasks', 'a')):
                    with self.assertRaises(ValueError):
                        operation()
                    self.assertEqual(self.path.read_bytes(), raw)

        def test_v9_failed_writes_and_limits_are_atomic(self):
            m = self.memory
            m.save('tasks', 'a', 1)
            m.save('tasks', 'b', 2)
            before = self.path.read_bytes()
            with patch.object(os, 'replace', side_effect=OSError('disk failure')):
                with self.assertRaises(OSError):
                    m.link('tasks', 'a', 'tasks', 'b')
            self.assertEqual(self.path.read_bytes(), before)
            with patch.dict(globals(), MAX_STORE_BYTES=len(before)):
                with self.assertRaises(ValueError):
                    m.link('tasks', 'a', 'tasks', 'b')
            self.assertEqual(self.path.read_bytes(), before)
            m.link('tasks', 'a', 'tasks', 'b')
            before = self.path.read_bytes()
            for operation in (lambda: m.save('tasks', 'b', 1),
                              lambda: m.archive('tasks', 'a'),
                              lambda: m.forget('tasks', 'a')):
                with patch.object(os, 'replace', side_effect=OSError('disk failure')):
                    with self.assertRaises(OSError):
                        operation()
                self.assertEqual(self.path.read_bytes(), before)
            self.assertEqual(list(self.path.parent.iterdir()), [self.path])

        def test_v8_save_merges_key_value_metadata_and_restart(self):
            self.memory.save('tasks', 'first', {'a': [1, False], 'b': 'हिंदी'},
                             tags=[' Work '], importance=5)
            self.memory.pin('tasks', 'first')
            self.memory.save('tasks', 'second', {'b': 'हिंदी', 'a': [1, False]},
                             tags=['HOME', 'work'], importance=2)
            self.assertEqual(self.memory.stats()['total'], 1)
            self.assertEqual(list(self.memory.recall('tasks')), ['second'])
            with self.assertRaises(KeyError):
                self.memory.recall('tasks', 'first')
            self.memory.save('tasks', 'second', 'latest', tags=['new'])
            other = Memory(self.path)
            self.assertEqual(other.recall('tasks', 'second', tags=['home', 'work', 'new']), 'latest')
            data = json.loads(other.export_json())
            self.assertEqual(data['_importance']['tasks']['second'], 5)
            self.assertTrue(data['_pinned']['tasks']['second'])
            self.assertEqual(other.dedupe(), 0)
            other.archive('tasks', 'second')
            other.save('tasks', 'live', 'latest')
            self.assertEqual(other.dedupe(), 0)
            other.unarchive('tasks', 'second')
            self.assertEqual(other.dedupe(), 1)
            self.assertEqual(other.stats()['total'], 1)
            self.assertIs(other.forget('tasks', 'live'), True)

        def test_v8_dedupe_import_metadata_expiry_and_scope(self):
            data = {cat: {} for cat in CATEGORIES}
            data['tasks'] = {'first': {'b': 2, 'a': 1}, 'second': {'a': 1, 'b': 2},
                             'third': {'a': 1, 'b': 2}, 'bool': True, 'int': 1,
                             'float': 1.0, 'text': '1', 'list': [1]}
            data['preferences'] = {'a': 7, 'b': 7}
            data['_tags'] = {'tasks': {'first': ['work'], 'second': ['home']}}
            data['_importance'] = {'tasks': {'second': 5}}
            data['_pinned'] = {'tasks': {'second': True}}
            data['_expires'] = {'tasks': {'first': 1010, 'second': 1020, 'third': 1030}}
            with patch.object(time, 'time', return_value=1000):
                self.assertEqual(self.memory.import_json(json.dumps(data)), 10)
                self.assertEqual(self.memory.dedupe('tasks'), 2)
                snapshot = json.loads(self.memory.export_json())
                self.assertEqual(snapshot['_expires']['tasks']['first'], 1030)
                self.assertEqual(snapshot['_tags']['tasks']['first'], ['work', 'home'])
                self.assertEqual(snapshot['_importance']['tasks']['first'], 5)
                self.assertTrue(snapshot['_pinned']['tasks']['first'])
                self.assertEqual(self.memory.dedupe(), 1)
                self.assertEqual(self.memory.dedupe(), 0)
                self.assertEqual(self.memory.stats()['total'], 7)
                other = Memory(self.path.with_name('copy.json'))
                other.import_json(self.memory.export_json())
                self.assertEqual(other.export_json(), self.memory.export_json())
            with patch.object(time, 'time', return_value=1030):
                self.assertEqual(self.memory.stats()['total'], 7)
                self.memory.pin('tasks', 'first', False)
                self.assertEqual(self.memory.stats()['expired'], 1)

        def test_v8_messy_partial_and_failed_merges(self):
            data = {cat: {} for cat in CATEGORIES}
            data['tasks'] = {'a': 'same', 'b': 'same'}
            self.memory.import_json(json.dumps(data))
            before = self.path.read_bytes()
            for operation in (lambda: self.memory.dedupe(),
                              lambda: self.memory.save('tasks', 'c', 'same')):
                with patch.object(os, 'replace', side_effect=OSError('disk failure')):
                    with self.assertRaises(OSError):
                        operation()
                self.assertEqual(self.path.read_bytes(), before)
                self.assertEqual(list(self.path.parent.iterdir()), [self.path])
            with self.assertRaises(ValueError):
                self.memory.dedupe('unknown')
            self.assertEqual(self.path.read_bytes(), before)
            data['_tags'] = {'tasks': {'a': ['a' + str(i) for i in range(32)], 'b': ['extra']}}
            self.memory.import_json(json.dumps(data))
            before = self.path.read_bytes()
            for operation in (lambda: self.memory.dedupe(),
                              lambda: self.memory.save('tasks', 'a', 'same', tags=['more'])):
                with self.assertRaises(ValueError):
                    operation()
                self.assertEqual(self.path.read_bytes(), before)
            for raw in (b'{', b'{}', b'{"tasks":', b''):
                self.path.write_bytes(raw)
                with self.assertRaises(ValueError):
                    self.memory.dedupe()
                self.assertEqual(self.path.read_bytes(), raw)

        def test_v8_indefinite_expired_and_empty(self):
            self.assertEqual(self.memory.dedupe(), 0)
            self.assertFalse(self.path.exists())
            data = {cat: {} for cat in CATEGORIES}
            data['tasks'] = {'a': 'same', 'b': 'same', 'gone': 'same'}
            data['_expires'] = {'tasks': {'a': 1010, 'gone': 999}}
            with patch.object(time, 'time', return_value=1000):
                self.assertEqual(self.memory.import_json(json.dumps(data)), 2)
                self.assertEqual(self.memory.dedupe(), 1)
                self.assertNotIn('_expires', json.loads(self.memory.export_json()))
            with patch.object(time, 'time', return_value=2000):
                self.assertEqual(self.memory.recall('tasks'), {'a': 'same'})

        def test_v7_archive_normal_messy_restart_and_snapshot(self):
            for cat in CATEGORIES:
                self.memory.save(cat, ' काम ', {'note': ['Plan', None, True]},
                                 tags=[' WORK ', 'work', 'हिंदी'], importance=5)
                self.memory.pin(cat, ' काम ')
                self.assertIsNone(self.memory.archive(cat, ' काम '))
                with self.assertRaises(KeyError):
                    self.memory.recall(cat, ' काम ')
            self.assertEqual(self.memory.recall(keyword='plan', tags=['work']),
                             dict.fromkeys(CATEGORIES, {}))
            self.assertEqual(self.memory.stats()['total'], 0)
            snapshot = self.memory.export_json()
            other = Memory(self.path.with_name('copy.json'))
            self.assertEqual(other.import_json(snapshot), 0)
            self.assertEqual(other.export_json(), snapshot)
            for cat in CATEGORIES:
                self.assertEqual(self.memory.forget(cat), 0)
                with self.assertRaises(KeyError):
                    self.memory.pin(cat, ' काम ')
                self.assertIsNone(other.unarchive(cat, ' काम '))
                self.assertEqual(other.recall(cat, tags=['हिंदी', 'work']),
                                 {' काम ': {'note': ['Plan', None, True]}})
                data = json.loads(other.export_json())
                self.assertIs(data['_pinned'][cat][' काम '], True)
                self.assertEqual(data['_importance'][cat][' काम '], 5)
            self.assertNotIn('_archive', json.loads(other.export_json()))
            self.assertEqual(other.stats()['total'], 3)
            self.assertEqual(Memory(other.path).recall(), other.recall())

        def test_v7_archive_expiry_and_pins(self):
            with patch.object(time, 'time', return_value=1000):
                for key in ('plain', 'pinned'):
                    self.memory.save('tasks', key, key, expires_in=10)
                self.memory.pin('tasks', 'pinned')
                self.memory.archive('tasks', 'plain')
                self.memory.archive('tasks', 'pinned')
            with patch.object(time, 'time', return_value=1010):
                self.assertEqual(self.memory.stats()['expired'], 0)
                archived = json.loads(self.memory.export_json())['_archive']
                self.assertEqual(archived['_expires']['tasks']['plain'], 1010)
                self.memory.unarchive('tasks', 'plain')
                self.assertEqual(self.memory.stats()['expired'], 1)
                self.memory.unarchive('tasks', 'pinned')
                self.assertEqual(self.memory.recall('tasks'), {'pinned': 'pinned'})
                self.memory.pin('tasks', 'pinned', False)
                self.assertEqual(self.memory.recall('tasks'), {})
                with self.assertRaises(KeyError):
                    self.memory.archive('tasks', 'plain')

        def test_v7_archive_collision_preserves_both_records(self):
            self.memory.save('tasks', 'k', 'old', tags=['old'], importance=4)
            self.memory.archive('tasks', 'k')
            self.memory.save('tasks', 'k', 'new')
            before = self.path.read_bytes()
            for method in (self.memory.archive, self.memory.unarchive):
                with self.assertRaises(ValueError):
                    method('tasks', 'k')
                self.assertEqual(self.path.read_bytes(), before)
            self.assertIs(self.memory.forget('tasks', 'k'), True)
            self.memory.unarchive('tasks', 'k')
            self.assertEqual(self.memory.recall('tasks', tags=['old']), {'k': 'old'})
            self.assertEqual(self.memory.stats()['importance'][4], 1)

        def test_v7_archive_bad_inputs_missing_and_legacy(self):
            for method in (self.memory.archive, self.memory.unarchive):
                with self.assertRaises(KeyError):
                    method('tasks', 'missing')
                self.assertFalse(self.path.exists())
                for cat, key in [('bad', 'k'), ('tasks', ''), ('tasks', None),
                                 ('tasks', 'x' * (MAX_KEY_LENGTH + 1))]:
                    with self.assertRaises(ValueError):
                        method(cat, key)
                self.assertFalse(self.path.exists())
            self.path.write_text(json.dumps({cat: {'k': 1} for cat in CATEGORIES}),
                                 encoding='utf-8')
            self.memory.archive('tasks', 'k')
            self.memory.unarchive('tasks', 'k')
            self.assertEqual(self.memory.recall('tasks', 'k'), 1)

        def test_v7_archive_incomplete_corrupt_snapshots(self):
            self.memory.save('tasks', 'keep', 1)
            before = self.path.read_bytes()
            empty = {cat: {} for cat in CATEGORIES}
            malformed = [None, [], {}, {'tasks': {}},
                         dict(empty, _archive=empty),
                         dict(empty, _pinned={'tasks': {'missing': True}}),
                         dict(empty, tasks={'k': 1}, _tags={'tasks': {'k': [' WORK ']}})]
            for archive in malformed:
                data = json.loads(before)
                data['_archive'] = archive
                with self.subTest(archive=archive), self.assertRaises(ValueError):
                    self.memory.import_json(json.dumps(data))
                self.assertEqual(self.path.read_bytes(), before)
            for raw in (b'{"_archive":', b'not json', b''):
                self.path.write_bytes(raw)
                for method in (self.memory.archive, self.memory.unarchive):
                    with self.assertRaises(ValueError):
                        method('tasks', 'keep')
                    self.assertEqual(self.path.read_bytes(), raw)

        def test_v7_archive_atomic_move_failures(self):
            self.memory.save('tasks', 'keep', {'v': 1}, tags=['work'], importance=3)
            self.memory.pin('tasks', 'keep')
            for method in (self.memory.archive, self.memory.unarchive):
                before = self.path.read_bytes()
                with patch.object(os, 'replace', side_effect=OSError('disk failure')):
                    with self.assertRaises(OSError):
                        method('tasks', 'keep')
                self.assertEqual(self.path.read_bytes(), before)
                self.assertEqual(list(self.path.parent.iterdir()), [self.path])
                method('tasks', 'keep')
            self.assertEqual(self.memory.recall('tasks', 'keep'), {'v': 1})

        def test_v7_archive_shared_limits_and_no_data_loss(self):
            data = {cat: {} for cat in CATEGORIES}
            data['tasks'] = {str(i): i for i in range(MAX_RECORDS)}
            self.memory.import_json(json.dumps(data))
            self.memory.archive('tasks', '0')
            before = self.path.read_bytes()
            with self.assertRaises(ValueError):
                self.memory.save('preferences', 'extra', 1)
            self.assertEqual(self.path.read_bytes(), before)
            self.memory.unarchive('tasks', '0')
            self.assertEqual(self.memory.stats()['total'], MAX_RECORDS)
            self.assertEqual(self.memory.recall('tasks', '0'), 0)

        def test_v6_pin_rank_filters_restart_and_replacement(self):
            for cat in CATEGORIES:
                for key, score in [('high', 5), ('first', 1), ('second', 1)]:
                    self.memory.save(cat, key, 'Plan हिंदी' if key == 'first' else 'Plan ' + key, tags=[' Work '],
                                     importance=score)
                self.assertIsNone(self.memory.pin(cat, 'first'))
                self.memory.pin(cat, 'second')
            other = Memory(self.path)
            for cat in CATEGORIES:
                self.assertEqual(list(other.recall(cat)), ['first', 'second', 'high'])
                self.assertEqual(list(other.recall(cat, keyword='PLAN', tags=['work'])),
                                 ['first', 'second', 'high'])
                self.assertEqual(other.recall(cat, 'first'), 'Plan हिंदी')
                with self.assertRaises(KeyError):
                    other.recall(cat, 'first', tags=['absent'])
                other.save(cat, 'first', 'replacement', importance=5)
                self.assertEqual(list(other.recall(cat)), ['first', 'second', 'high'])
                other.pin(cat, 'first', False)
                self.assertEqual(list(other.recall(cat)), ['second', 'high', 'first'])
            self.assertEqual(list(other.recall()), list(CATEGORIES))

        def test_v6_pin_expiry_import_stats_and_forget(self):
            with patch.object(time, 'time', return_value=1000):
                for key in ('keep', 'gone'):
                    self.memory.save('tasks', key, 'Plan' if key == 'keep' else 'Plan gone', tags=['work'],
                                     importance=4, expires_in=10)
                self.memory.pin('tasks', 'keep')
                snapshot = self.memory.export_json()
            with patch.object(time, 'time', return_value=1010):
                result = self.memory.stats()
                self.assertEqual((result['total'], result['expired']), (1, 1))
                self.assertEqual(result['tags'], {'work': 1})
                self.assertEqual(result['importance'][4], 1)
                other = Memory(self.path.with_name('copy.json'))
                self.assertEqual(other.import_json(snapshot), 1)
                self.assertEqual(other.recall('tasks'), {'keep': 'Plan'})
                self.assertEqual(json.loads(other.export_json())['_pinned'],
                                 {'tasks': {'keep': True}})
                other.pin('tasks', 'keep', False)
                self.assertEqual(other.stats()['expired'], 1)
                self.assertEqual(other.recall('tasks'), {})
                self.assertEqual(self.memory.forget(keyword='plan'), 1)
                self.assertNotIn('_pinned', json.loads(self.memory.export_json()))
                with self.assertRaises(KeyError):
                    self.memory.pin('tasks', 'gone')

        def test_v6_pin_invalid_and_incomplete_preserve_bytes(self):
            self.memory.save('tasks', 'keep', 1)
            before = self.path.read_bytes()
            for args in [('unknown', 'keep', True), ('tasks', ' ', True),
                         ('tasks', 'keep', 1), ('tasks', 'keep', None),
                         ('tasks', 'keep', 'true'), ('tasks', 'keep', [])]:
                with self.subTest(args=args), self.assertRaises(ValueError):
                    self.memory.pin(*args)
                self.assertEqual(self.path.read_bytes(), before)
            with self.assertRaises(KeyError):
                self.memory.pin('tasks', 'missing')
            self.assertEqual(self.path.read_bytes(), before)
            for pins in (None, [], {'other': {}}, {'tasks': []},
                         {'tasks': {'missing': True}}, {'tasks': {'keep': 1}},
                         {'tasks': {'keep': False}}, {'tasks': {'keep': 'yes'}}):
                data = json.loads(before)
                data['_pinned'] = pins
                with self.subTest(pins=pins), self.assertRaises(ValueError):
                    self.memory.import_json(json.dumps(data))
                self.assertEqual(self.path.read_bytes(), before)
            broken = b'{"tasks":{},"_pinned":'
            self.path.write_bytes(broken)
            with self.assertRaises(ValueError):
                self.memory.pin('tasks', 'keep')
            self.assertEqual(self.path.read_bytes(), broken)

        def test_v6_pin_atomic_failures_and_explicit_delete(self):
            self.memory.save('tasks', 'keep', 1)
            for pinned in (True, False):
                if not pinned:
                    self.memory.pin('tasks', 'keep')
                before = self.path.read_bytes()
                with patch.object(os, 'replace', side_effect=OSError('disk failure')):
                    with self.assertRaises(OSError):
                        self.memory.pin('tasks', 'keep', pinned)
                self.assertEqual(self.path.read_bytes(), before)
                self.assertEqual(list(self.path.parent.iterdir()), [self.path])
            self.assertIs(self.memory.forget('tasks', 'keep'), True)
            self.assertNotIn('_pinned', json.loads(self.memory.export_json()))

        def test_v5_stats_empty_legacy_and_detached(self):
            expected = {'total': 0, 'categories': dict.fromkeys(CATEGORIES, 0),
                        'tags': {}, 'importance': dict.fromkeys(range(1, 6), 0),
                        'expired': 0}
            self.assertEqual(self.memory.stats(), expected)
            self.assertFalse(self.path.exists())
            data = {cat: {} for cat in CATEGORIES}
            data['tasks']['old'] = {'nested': [None, True, 'हिंदी']}
            self.path.write_text(json.dumps(data), encoding='utf-8')
            before = self.path.read_bytes()
            result = self.memory.stats()
            self.assertEqual(result['total'], 1)
            self.assertEqual(result['categories'], dict(preferences=0, conversations=0, tasks=1))
            self.assertEqual(result['importance'], {1: 1, 2: 0, 3: 0, 4: 0, 5: 0})
            result['categories']['tasks'] = 100
            self.assertEqual(self.memory.stats()['categories']['tasks'], 1)
            self.assertEqual(self.path.read_bytes(), before)

        def test_v5_stats_messy_tags_and_roundtrip(self):
            for score in range(1, 6):
                self.memory.save(CATEGORIES[(score - 1) % 3], str(score),
                                 [score, {'text': 'Plan'}], importance=score,
                                 tags=[' Work ', 'WORK', 'हिंदी'])
            before = self.path.read_bytes()
            result = self.memory.stats()
            self.assertEqual(result, {'total': 5,
                'categories': dict(preferences=2, conversations=2, tasks=1),
                'tags': {'work': 5, 'हिंदी': 5},
                'importance': dict.fromkeys(range(1, 6), 1), 'expired': 0})
            self.assertEqual(self.path.read_bytes(), before)
            other = Memory(self.path.with_name('copy.json'))
            other.import_json(self.memory.export_json())
            self.assertEqual(other.stats(), result)
            self.memory.save('preferences', '1', 'replacement')
            self.assertEqual(self.memory.stats()['tags']['work'], 5)
            self.memory.forget('tasks')
            self.assertEqual(self.memory.stats()['importance'][3], 0)
            self.assertEqual(self.memory.recall('conversations', keyword='plan',
                                              tags=['work']),
                             {'5': [5, {'text': 'Plan'}], '2': [2, {'text': 'Plan'}]})

        def test_v5_stats_expiry_boundary_and_restart(self):
            with patch.object(time, 'time', return_value=1000):
                self.memory.save('tasks', 'short', 1, tags=['gone'],
                                 importance=5, expires_in=10)
                self.memory.save('preferences', 'keep', 2, importance=2)
            with patch.object(time, 'time', return_value=1009):
                self.assertEqual(self.memory.stats()['total'], 2)
                self.assertEqual(self.memory.stats()['expired'], 0)
            with patch.object(time, 'time', return_value=1010):
                result = Memory(self.path).stats()
                self.assertEqual(result, {'total': 1,
                    'categories': dict(preferences=1, conversations=0, tasks=0),
                    'tags': {}, 'importance': {1: 0, 2: 1, 3: 0, 4: 0, 5: 0},
                    'expired': 1})
                self.assertEqual(self.memory.stats()['expired'], 0)
                data = json.loads(self.path.read_text(encoding='utf-8'))
                self.assertNotIn('_tags', data)
                self.assertNotIn('_expires', data)
                self.assertEqual(data['_importance'], {'preferences': {'keep': 2}})

        def test_v5_stats_corrupt_incomplete_and_io_failures(self):
            for raw in (b'', b'{"tasks":', b'{"tasks":{}}', b'\xff',
                        b' ' * (MAX_STORE_BYTES + 1)):
                self.path.write_bytes(raw)
                with self.subTest(raw=raw[:30]), self.assertRaises(ValueError):
                    self.memory.stats()
                self.assertEqual(self.path.read_bytes(), raw)
            self.path.unlink()
            with patch.object(time, 'time', return_value=1000):
                self.memory.save('tasks', 'short', 1, expires_in=10, importance=5)
            before = self.path.read_bytes()
            with patch.object(time, 'time', return_value=1010):
                with patch.object(os, 'replace', side_effect=OSError('disk failure')):
                    with self.assertRaises(OSError):
                        self.memory.stats()
                self.assertEqual(self.path.read_bytes(), before)
                self.assertEqual(list(self.path.parent.iterdir()), [self.path])
                self.assertEqual(self.memory.stats()['expired'], 1)
            with patch.object(Path, 'open', side_effect=PermissionError('denied')):
                with self.assertRaises(PermissionError):
                    self.memory.stats()

        def test_v4_rank_filter_restart_and_ties(self):
            for category in CATEGORIES:
                self.memory.save(category, 'legacy', 'plan', tags=['work'])
                self.memory.save(category, 'high', {'plan': 'हिन्दी'},
                                 tags=[' Work ', 'work'], importance=5)
                self.memory.save(category, 'tie', 'PLAN', tags=['work'], importance=5)
                self.memory.save(category, 'middle', 'plan middle', tags=['home'], importance=3)
            other = Memory(self.path)
            for category in CATEGORIES:
                self.assertEqual(list(other.recall(category)),
                                 ['high', 'tie', 'middle', 'legacy'])
                self.assertEqual(list(other.recall(category, keyword=' PLAN ', tags=['WORK'])),
                                 ['high', 'tie', 'legacy'])
                self.assertEqual(other.recall(category, 'high'), {'plan': 'हिन्दी'})
                with self.assertRaises(KeyError):
                    other.recall(category, 'high', tags=['home'])
            grouped = other.recall(keyword='plan', tags=['work'])
            self.assertEqual(list(grouped), list(CATEGORIES))
            for bucket in grouped.values():
                self.assertEqual(list(bucket), ['high', 'tie', 'legacy'])

        def test_v4_legacy_replacement_and_roundtrip(self):
            legacy = {cat: {} for cat in CATEGORIES}
            legacy['tasks'] = {'first': 1, 'second': 2}
            self.path.write_text(json.dumps(legacy), encoding='utf-8')
            self.assertEqual(list(self.memory.recall('tasks')), ['first', 'second'])
            self.memory.save('tasks', 'second', 2, importance=4)
            snapshot = self.memory.export_json()
            other = Memory(self.path.with_name('other.json'))
            self.assertEqual(other.import_json(snapshot), 2)
            self.assertEqual(other.export_json(), snapshot)
            self.assertEqual(list(other.recall('tasks')), ['second', 'first'])
            other.save('tasks', 'second', 3)
            self.assertEqual(json.loads(other.export_json())['_importance']['tasks']['second'], 4)
            self.assertEqual(list(other.recall('tasks')), ['second', 'first'])
            other.save('tasks', 'first', 1, importance=2)
            other.save('tasks', 'second', 3, importance=1)
            self.assertEqual(other.recall('tasks', 'second'), 3)

        def test_v4_invalid_scores_preserve_bytes(self):
            self.memory.save('tasks', 'keep', 'plan', importance=5)
            before = self.path.read_bytes()
            for score in (None, True, False, 0, 6, -1, 3.0, '5', [], {},
                          float('nan'), float('inf')):
                with self.subTest(score=score), self.assertRaises(ValueError):
                    self.memory.save('tasks', 'keep', 'changed', importance=score)
                self.assertEqual(self.path.read_bytes(), before)

        def test_v4_messy_snapshots_and_corrupt_store(self):
            self.memory.save('tasks', 'keep', 'plan', importance=5)
            before = self.path.read_bytes()
            for metadata in (None, [], {'unknown': {}}, {'tasks': []},
                             {'tasks': {'missing': 4}}, {'tasks': {'keep': True}},
                             {'tasks': {'keep': 6}}, {'tasks': {'keep': '5'}}):
                data = json.loads(before)
                data['_importance'] = metadata
                broken = json.dumps(data)
                with self.subTest(metadata=metadata):
                    with self.assertRaises(ValueError):
                        self.memory.import_json(broken)
                    self.assertEqual(self.path.read_bytes(), before)
                    self.path.write_text(broken, encoding='utf-8')
                    raw = self.path.read_bytes()
                    with self.assertRaises(ValueError):
                        self.memory.recall()
                    with self.assertRaises(ValueError):
                        self.memory.save('tasks', 'new', 1)
                    self.assertEqual(self.path.read_bytes(), raw)
                    self.path.write_bytes(before)
            partial = before.decode('utf-8')[:-1]
            with self.assertRaises(ValueError):
                self.memory.import_json(partial)
            self.assertEqual(self.path.read_bytes(), before)

        def test_v4_forget_and_expiry_cleanup(self):
            with patch.object(time, 'time', return_value=1000):
                self.memory.save('tasks', 'short', 'plan', tags=['work'],
                                 expires_in=10, importance=5)
                self.memory.save('tasks', 'keep', 2, importance=3)
                snapshot = self.memory.export_json()
            with patch.object(time, 'time', return_value=1010):
                self.assertEqual(self.memory.recall('tasks'), {'keep': 2})
                data = json.loads(self.memory.export_json())
                self.assertEqual(data['_importance'], {'tasks': {'keep': 3}})
                self.assertNotIn('_tags', data)
                self.assertNotIn('_expires', data)
                self.assertEqual(self.memory.import_json(snapshot), 1)
                self.assertIs(self.memory.forget('tasks', 'keep'), True)
                self.assertNotIn('_importance', json.loads(self.memory.export_json()))
            self.memory.save('tasks', 'bulk', 'plan', importance=4)
            self.assertEqual(self.memory.forget(keyword='PLAN'), 1)
            self.assertNotIn('_importance', json.loads(self.memory.export_json()))

        def test_v4_failed_write_preserves_rank_and_metadata(self):
            self.memory.save('tasks', 'keep', 1, importance=5)
            before = self.path.read_bytes()
            with patch.object(os, 'replace', side_effect=OSError('disk failure')):
                with self.assertRaises(OSError):
                    self.memory.save('tasks', 'keep', 2, importance=2)
                with self.assertRaises(OSError):
                    self.memory.forget('tasks', 'keep')
                with self.assertRaises(OSError):
                    self.memory.import_json(before.decode('utf-8'))
            self.assertEqual(self.path.read_bytes(), before)
            self.assertEqual(list(self.path.parent.iterdir()), [self.path])

        def test_round_trip(self):
            for category, value in zip(CATEGORIES, ['हिन्दी', ['hello'], {'done': False}]):
                self.memory.save(category, 'same-key', value)
                self.assertEqual(Memory(self.path).recall(category, 'same-key'), value)
            self.memory.save('tasks', 'same-key', None)
            self.assertIsNone(self.memory.recall('tasks', 'same-key'))
            self.assertTrue(self.memory.forget('tasks', 'same-key'))
            self.assertFalse(self.memory.forget('tasks', 'same-key'))
            self.assertEqual(self.memory.recall('tasks'), {})
            self.assertEqual(self.memory.recall('conversations'), {'same-key': ['hello']})

        def test_empty_and_bad_input(self):
            self.assertEqual(self.memory.recall('tasks'), {})
            with self.assertRaises(KeyError):
                self.memory.recall('tasks', 'missing')
            for category, key, value in [('unknown', 'k', 0), ('tasks', '  ', 0),
                                         ('tasks', 'x' * 129, 0), ('tasks', 'k', float('nan')),
                                         ('tasks', 'k', {1: 'coercion'}), ('tasks', 'k', object())]:
                with self.subTest(category=category, key=key), self.assertRaises(ValueError):
                    self.memory.save(category, key, value)
            self.assertFalse(self.path.exists())

        def test_corrupt_or_incomplete_data_is_preserved(self):
            for raw in (b'', b'{"tasks":', b'{"tasks":{}}', b'\xff',
                        b'{"tasks":{},"tasks":{},"preferences":{},"conversations":{}}',
                        b' ' * (MAX_STORE_BYTES + 1)):
                with self.subTest(raw=raw[:40]):
                    self.path.write_bytes(raw)
                    with self.assertRaises(ValueError):
                        self.memory.save('tasks', 'k', 1)
                    with self.assertRaises(ValueError):
                        self.memory.forget('tasks', 'k')
                    self.assertEqual(self.path.read_bytes(), raw)

        def test_limits_preserve_existing_data(self):
            self.memory.save('tasks', 'k', 1)
            before = self.path.read_bytes()
            tests = [(MAX_RECORD_BYTES, 'é' * MAX_RECORD_BYTES, MAX_RECORDS, MAX_STORE_BYTES),
                     (MAX_RECORD_BYTES, 2, 1, MAX_STORE_BYTES),
                     (MAX_RECORD_BYTES, 2, MAX_RECORDS, len(before))]
            for record_limit, value, count_limit, store_limit in tests:
                with patch.multiple(sys.modules[__name__], MAX_RECORD_BYTES=record_limit,
                                    MAX_RECORDS=count_limit, MAX_STORE_BYTES=store_limit):
                    with self.assertRaises(ValueError):
                        self.memory.save('tasks', 'other', value)
                self.assertEqual(self.path.read_bytes(), before)

        def test_failed_replace(self):
            self.memory.save('tasks', 'k', 1)
            before = self.path.read_bytes()
            with patch.object(os, 'replace', side_effect=OSError('simulated failure')):
                with self.assertRaises(OSError):
                    self.memory.save('tasks', 'k', 2)
            self.assertEqual(self.path.read_bytes(), before)
            self.assertEqual(list(self.path.parent.iterdir()), [self.path])

        def test_v2_search_and_snapshot(self):
            self.path.write_text('{"preferences":{},"conversations":{},"tasks":{"old":1}}',
                                 encoding='utf-8')
            self.assertEqual(self.memory.recall('tasks', 'old'), 1)
            self.memory.save('tasks', 'Trip', {'city': 'Straße'}, tags=[' Work ', 'WORK', 'Urgent'])
            expected = {'Trip': {'city': 'Straße'}}
            self.assertEqual(self.memory.recall('tasks', keyword='STRASSE',
                                                tags=['urgent', 'work']), expected)
            self.assertEqual(self.memory.recall(keyword='trip')['tasks'], expected)
            self.assertEqual(self.memory.recall('tasks', tags=['missing']), {})
            snapshot = self.memory.export_json()
            other = Memory(self.path.with_name('restored.json'))
            self.assertEqual(other.import_json(snapshot), 2)
            self.assertEqual(other.recall('tasks', tags=['WORK']), expected)
            self.assertTrue(other.forget('tasks', 'Trip'))
            self.assertNotIn('_tags', _decode(other.export_json().encode('utf-8')))

        def test_v2_invalid_import_preserves_store(self):
            self.memory.save('tasks', 'keep', 1)
            before = self.path.read_bytes()
            for raw in ('{', '{}', ' ' * (MAX_STORE_BYTES + 1),
                        '{"tasks":{},"preferences":{},"conversations":{},"_tags":{"tasks":{"missing":["x"]}}}'):
                with self.subTest(raw=raw[:40]), self.assertRaises(ValueError):
                    self.memory.import_json(raw)
                self.assertEqual(self.path.read_bytes(), before)
            for tags in ('work', [' '], [None]):
                with self.assertRaises(ValueError):
                    self.memory.save('tasks', 'keep', 2, tags=tags)
            with patch.object(os, 'replace', side_effect=OSError('simulated failure')):
                with self.assertRaises(OSError):
                    self.memory.import_json(self.memory.export_json())
            self.assertEqual(self.path.read_bytes(), before)

        def test_v3_topic_keyword_and_category(self):
            self.memory.save('tasks', 'Trip', {'city': 'Straße'}, tags=['work'])
            self.memory.save('conversations', 'Trip', 'train', tags=['travel'])
            self.memory.save('preferences', 'keep', 'Hindi')
            self.assertEqual(self.memory.forget(keyword='  STRASSE  '), 1)
            self.assertEqual(self.memory.forget(topic='Trip'), 1)
            self.assertEqual(self.memory.forget(topic='Trip'), 0)
            self.assertEqual(self.memory.recall('preferences'), {'keep': 'Hindi'})
            self.assertEqual(self.memory.forget('preferences'), 1)
            self.assertEqual(self.memory.forget('preferences'), 0)
            self.assertNotIn('_tags', json.loads(self.memory.export_json()))

        def test_v3_combined_filters_and_legacy_bool(self):
            self.memory.save('tasks', 'a', 'meeting')
            self.memory.save('conversations', 'a', 'meeting')
            self.assertIs(self.memory.forget('tasks', 'a', keyword='absent'), False)
            self.assertIs(self.memory.forget('tasks', topic='a', keyword='MEET'), True)
            self.assertIs(self.memory.forget('tasks', 'a'), False)
            self.assertEqual(self.memory.recall('conversations', 'a'), 'meeting')

        def test_v3_invalid_forget_preserves_store(self):
            self.memory.save('tasks', 'keep', 'yes')
            before = self.path.read_bytes()
            for args in ({}, {'category': 'unknown'}, {'keyword': '  '},
                         {'keyword': 3}, {'topic': ''}, {'topic': []},
                         {'key': 'x', 'topic': 'y'}):
                with self.subTest(args=args), self.assertRaises(ValueError):
                    self.memory.forget(**args)
                self.assertEqual(self.path.read_bytes(), before)

        def test_v3_expiry_boundary_restart_and_metadata(self):
            with patch.object(time, 'time', return_value=1000):
                self.memory.save('tasks', 'short', 'secret', tags=['work'], expires_in=10)
                self.memory.save('tasks', 'forever', 1)
                snapshot = self.memory.export_json()
            with patch.object(time, 'time', return_value=1009):
                self.assertEqual(Memory(self.path).recall('tasks', 'short'), 'secret')
            with patch.object(time, 'time', return_value=1010):
                self.assertEqual(Memory(self.path).recall('tasks'), {'forever': 1})
                with self.assertRaises(KeyError):
                    self.memory.recall('tasks', 'short')
                data = json.loads(self.path.read_text(encoding='utf-8'))
                self.assertNotIn('_expires', data)
                self.assertNotIn('_tags', data)
                self.assertEqual(self.memory.import_json(snapshot), 1)

V24: Yaad ID (category, key) ki jori hai. link(yaad_id, doosri_yaad_id,
rishta) aur related(yaad_id) seedhe, dono-rukhi, naam-walay rishtay dete hain.
Misal: m.link(('tasks', 'a'), ('preferences', 'b'), 'madad').
Graph <store>.graph.json mein atomic, private JSON hai; purana chaar-argument
link aur do-argument related bilkul alag aur waisay hi hain. related(ID) list
mein yaad_id, rishta, value deta hai; missing yaad KeyError hai. Rishta nonblank
text (128 tak) hai. Sirf zinda endpoints nazar aate hain; ID dobara banane se
purana rishta phir nazar aa sakta hai. Graph backup/export/import ka hissa nahin;
dono files ko saath rakhein. Ek writer aur trusted directory istemal karein.

Run: python3 skills/vazir/memory/vazir_memory.py --test
Example: m = Memory('private-memory.json'); m.save('preferences', 'language', 'Hindi')
         m.recall('preferences', 'language'); m.forget('preferences', 'language')
V14: between(start, end, category=None) returns detached recent-shaped live records
whose saved UTC calendar date is within inclusive ISO YYYY-MM-DD bounds.
Legacy unknown timestamps are excluded; reversed/invalid bounds raise ValueError.
Example: m.between("2026-01-01", "2026-12-31", "tasks").
V15: edit(category, key, value) updates an existing live value atomically, preserving
its tags, importance, pins, links and expiry. saved_at is retained; history records
the edit. Missing keys raise KeyError; invalid/oversized JSON raises ValueError.
Unlike save, edit never deduplicates or creates a key. Example: m.edit("tasks", "a", 2).
V16: tag_count(category=None) returns sorted normalized tag -> live record counts.
Archives are excluded, pins/expiry match recall; bad categories raise ValueError.
Example: m.tag_count("tasks") -> {"work": 2}. No history writes.
V17: oldest(category=None) / newest(category=None) return one detached recent-shaped
live record, or None when no dated record exists. Unknown legacy dates are excluded.
Ties use category/key ascending; archives excluded. Example: m.oldest("tasks").
V18: importance_range(minimum=1, maximum=5, category=None) returns detached
{category, key, value, importance} live hits within inclusive scores 1..5.
Pins rank first, then importance descending, category/key ascending. Legacy score
is 1; archives excluded. Invalid/reversed bounds raise ValueError.
Example: m.importance_range(4, 5, "tasks").
V19: backup(destination) creates a new complete JSON snapshot including archives,
links, metadata and history; returns the path string. Restore with import_json.
Example: m.backup("private-backup.json"). Plaintext, NOT encrypted: keep private.
Creates mode 0600 file via fsynced temp + exclusive hard link (never overwrites).
Existing destinations/symlinks raise FileExistsError; source path raises ValueError;
corruption and filesystem errors propagate, with no partial backup published.
Needs a filesystem supporting hard links; one writer, trusted destination directory.
V20: merge(category, key, other_key) explicitly merges two JSON-equal live records
into key, returning None. Unlike automatic dedupe, the caller chooses the survivor.
Object key order is ignored, but types/case/whitespace/list order are not; unequal
values and self-merge raise ValueError, missing endpoints raise KeyError.
Union tags, max importance/pin/latest saved time, latest expiry (indefinite wins),
and redirected links follow dedupe rules; survivor history retained, loser dropped.
Archives untouched; all changes atomic. Example: m.merge("tasks", "keep", "copy").
V21: memory_of_the_day(category=None) picks one random detached recent-shaped live
record, or None for an empty pool. A fresh uniform choice is made on each call
(not a persisted daily selection); legacy undated records are eligible.
Example: m.memory_of_the_day("tasks"). Archives excluded; expiry/pin rules apply,
no history is added. Not a cryptographic random selection; stdlib random only.
V22: export_diary(destination, category=None) writes a private UTF-8 human-readable
text file of live memories (UTC saved day, category, JSON-quoted key, indented JSON
value), oldest first, undated legacy records last. Archives/history/metadata are
not diary entries; use backup for a complete restorable snapshot.
Example: m.export_diary("diary.txt", "tasks"). Returns path string. Plaintext;
exclusive mode-0600 publication and failures match backup; never overwrites a file.
V23: on_this_day(day=None, category=None) recalls detached recent-shaped live
memories saved on the same UTC month/day in strictly earlier years. day is an ISO
YYYY-MM-DD date, defaulting to today in UTC. Example: m.on_this_day("2028-02-29").
February 29 matches only February 29; unknown legacy dates, same-year/future
records and archives are excluded. Newest-first ordering and expiry/pin rules
match recent; invalid dates/categories raise ValueError, read errors propagate.
No history is added and no timezone or calendar-day substitutions are guessed.
V13: categories() lists all {category, count} live buckets, including empty ones,
sorted by count descending then category name. Archives are excluded; normal
expiry/pin rules and atomic cleanup apply. Returns detached data, adds no history.
Example: m.categories() -> [{'category': 'tasks', 'count': 2}, ...].
V12: recent(limit=5, category=None) returns detached newest-save-first live
{category, key, value, saved_at} records. saved_at is Unix seconds, or None for
legacy records with no save timestamp (sorted last). Ties use category/key order.
Only save/log refresh timestamps; pins, edits to metadata and archive moves do
not. Archives are excluded; expiry/pin rules match recall. Invalid limits or
categories raise ValueError before reading. Offline, stdlib-only.
V11: recall(..., fuzzy=True, min_score=0.5) opts into scored fuzzy recall.
Use exactly one key or keyword (3..128 normalized characters). Returns a list of
{category, key, value, similarity} hits: exact key/substring matches first, then
normalized Levenshtein similarity (0..1) descending; pin/importance break ties.
Key queries match key text/words; keyword queries also match JSON value text.
Example: recall('tasks', key='homedai', fuzzy=True) can find 'homework due'
with score 0.5 via 'homework'. This is approximate spelling, not semantic search;
raise min_score to reduce false positives. Unicode casefold and whitespace are
normalized only; Roman Urdu is never translated or rewritten. Tags remain exact,
archives stay excluded, expiry is pruned normally, and recall adds no history.
Without fuzzy=True every legacy return type, ordering and failure is unchanged.
No persisted schema changes; the existing Vazir router forwards these options.
V10: log(category, key, value, **save_options) is a save-compatible revision write.
All successful value/metadata/link changes automatically record timestamps, action
and state; history(category, key, archived=False) returns detached oldest-first
events. No-op writes add nothing. Legacy records have no invented creation time.
Archive moves retain history; forget/expiry and dedupe losers discard their own
history. Snapshots preserve history; importing is replacement, not a new revision.
History is plaintext, shares the store byte limit and is not tamper-proof. If full,
writes fail atomically (export/forget to reclaim space); no silent truncation.
V2: save(category, key, value, tags=['work']); recall(category, keyword='plan',
    tags=['work']); export_json() returns JSON text; import_json(text) replaces
    the store atomically and returns its record count. Exports are plaintext.
Search matches keys and JSON values case-insensitively, with all tags required.
Omit category to return matching mappings grouped by category. V1 data is readable.
V3: forget(category=None, key=None, *, topic=None, keyword=None). Topic is an
exact key alias; keyword searches keys/JSON values case-insensitively. Category
alone clears that category. Exact-key deletion returns bool (V1 compatible);
bulk deletion returns a count. An unfiltered global deletion is rejected.
Optional save(..., expires_in=seconds) sets a positive finite lifetime. Omit
or pass None to keep indefinitely (also clears a replaced key's old expiry).
Expired records, tags and expiry metadata are atomically removed on the next
store operation, not by a background scheduler. Legacy records never expire.
Snapshots preserve absolute Unix expiry times; importing drops expired records.
V4: save(..., importance=1) accepts an integer from 1 (default) to 5.
Recall/filter searches return key/value mappings ordered by descending importance
within each category; equal scores retain insertion order. Exact-key recall and
the grouped category order are unchanged. Legacy records have importance 1.
V8 merges retain the maximum existing importance. Snapshots retain importance metadata;
forget and expiry remove it. Invalid scores are rejected without modifying data.
V5: stats() returns total live records, per-category counts, normalized tag
record counts, importance counts for scores 1..5, and expired records pruned by
this call (not a cumulative history). Empty categories/scores have zero counts.
Example: m.stats()['total']. Normal validation and atomic expiry cleanup apply.
V6: pin(category, key, pinned=True) marks an existing live record (False unpins).
Pinned records rank before unpinned records within each category, then by
importance with stable ties; filters and exact-key results remain unchanged.
Pins survive restart, replacement and snapshots, and prevent expiry pruning.
Unpinning restores the original expiry (pruned on the next operation). Explicit
forget still deletes pins. Missing/expired keys raise KeyError; pinned must be
a bool. Example: m.pin('tasks', 'release'). No background work or network.
V8: save merges same-category keys or exact JSON values, retaining the requested
key/latest value and save expiry; normalized tags are unioned, importance is the
maximum and pins survive. Other categories and archives remain independent.
dedupe(category=None) cleans imported/legacy live duplicates, retaining the first
key, merged metadata and the latest expiry (indefinite wins); returns removed count.
JSON object key order is ignored, but types/case/whitespace/list order are not.
Tag unions above 32 fail without truncation. No fuzzy matching or aliases.
V7: archive(category, key) moves one live record into the separate _archive
store inside the same JSON file; unarchive(category, key) restores it. Both
return None, raise KeyError when missing, and commit value and all metadata in
one atomic replacement (no two-file partial moves). Archives survive restarts
and snapshots but are excluded from recall/search, stats, pin and forget.
Archived expiry deadlines are retained, not pruned while archived; after
restoration normal expiry/pin rules apply on the next operation. Restore appends
to the category and refuses an existing live key with ValueError (never clobbers).
Save may reuse an archived key; archive refuses an existing archived key too.
Limits cover both stores together. import_json still returns the live count.
Example: m.archive('tasks', 'release'); m.unarchive('tasks', 'release').
V9: link(category, key, other_category, other_key) adds an undirected,
idempotent relationship between two distinct live memories (returns None).
related(category, key) returns direct neighbors as category/key/value mappings,
including empty categories, ranked like recall (pins, importance, stable ties).
Missing/expired/archived endpoints raise KeyError; invalid inputs/self-links
raise ValueError. No transitive traversal. Relationships survive restart and
snapshots. Save/dedupe redirect merged endpoints, removing self/duplicate edges.
Forget, expiry and archive remove incident links; unarchive does not recreate
them. Values, tags, pins and the existing archive behavior are unchanged.
Example: m.link('tasks', 'release', 'preferences', 'language');
         m.related('tasks', 'release'). Legacy snapshots have no relationships.
Inputs: a caller-owned path, a category, a nonblank string key and a strict
JSON value. Category-only recall returns a key/value mapping. Save replaces
an existing key; forget returns whether a key was removed. Missing keys
raise KeyError. Bad inputs, corrupt stores and limits raise ValueError;
filesystem errors propagate. No network or third-party dependencies.
Use one writer (serialize mutations across processes); no encryption or
secure erasure. Keep the file out of Git and in a private local directory.
"""

import json
import math
import time
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

CATEGORIES = ('preferences', 'conversations', 'tasks')
MAX_RECORDS = 256
MAX_RECORD_BYTES = 16_384
MAX_STORE_BYTES = 262_144
MAX_KEY_LENGTH = 128


def _edit_similarity(left, right):
    """Normalized Levenshtein score, using O(min(n, m)) working space."""
    if left == right:
        return 1.0
    if len(left) < len(right):
        left, right = right, left
    previous = list(range(len(right) + 1))
    for row, char in enumerate(left, 1):
        current = [row]
        for col, other in enumerate(right, 1):
            current.append(min(current[-1] + 1, previous[col] + 1,
                               previous[col - 1] + (char != other)))
        previous = current
    return 1.0 - previous[-1] / max(len(left), len(right), 1)


def _fuzzy_similarity(query, text):
    # Unicode casefold/whitespace only: no transliteration or Roman Urdu rewriting.
    text = ' '.join(text.casefold().split())
    if query in text:
        return 1.0
    words = text.split()
    width = len(query.split())
    # Compare a phrase and its words, not a short query against an entire JSON blob.
    candidates = (words if width == 1 else
                  (' '.join(words[i:i + width]) for i in range(len(words))))
    best = 0.0
    for candidate in candidates:
        if len(candidate) <= MAX_KEY_LENGTH:
            # Length bound skips candidates which cannot reach the default cutoff.
            if min(len(query), len(candidate)) * 2 >= max(len(query), len(candidate)):
                best = max(best, _edit_similarity(query, candidate))
    if len(text) <= MAX_KEY_LENGTH:
        best = max(best, _edit_similarity(query, text))
    return best


def _reject_constant(text):
    raise ValueError('Invalid JSON constant: ' + text)


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate JSON key')
        result[key] = value
    return result


def _encode(value):
    try:
        return json.dumps(value, ensure_ascii=False, allow_nan=False,
                          separators=(',', ':')).encode('utf-8')
    except (TypeError, ValueError, RecursionError) as exc:
        raise ValueError('Expected a JSON value') from exc


def _decode(raw):
    return json.loads(raw.decode('utf-8'), parse_constant=_reject_constant,
                      object_pairs_hook=_unique_object)


def _validate_key(key):
    if not isinstance(key, str) or not key.strip() or len(key) > MAX_KEY_LENGTH:
        raise ValueError('Key must be nonblank text of at most 128 characters')


def _tags(tags):
    if type(tags) not in (list, tuple) or len(tags) > 32:
        raise ValueError('Expected a list or tuple of at most 32 tags')
    result = []
    for tag in tags:
        if type(tag) is not str or not tag.strip() or len(tag) > 64:
            raise ValueError('Expected nonblank tags of at most 64 characters')
        tag = tag.strip().casefold()
        if len(tag) > 64:
            raise ValueError('Normalized tag exceeds 64 characters')
        _encode(tag)
        if tag not in result:
            result.append(tag)
    return result


def _importance(score):
    if type(score) is not int or not 1 <= score <= 5:
        raise ValueError('Importance must be an integer from 1 to 5')


class Memory:
    """Read and update one size-limited local store, with atomic replacement."""

    def __init__(self, path):
        self.path = Path(path)

    def _read(self, *, with_expired=False):
        try:
            handle = self.path.open('rb')
        except FileNotFoundError:
            data = {category: {} for category in CATEGORIES}
            return (data, 0) if with_expired else data
        with handle:
            raw = handle.read(MAX_STORE_BYTES + 1)
        if len(raw) > MAX_STORE_BYTES:
            raise ValueError('Store exceeds byte limit')
        try:
            data = _decode(raw)
            self._validate(data)
        except (ValueError, RecursionError) as exc:
            raise ValueError('Invalid memory store; not overwritten') from exc
        expired = self._prune(data)
        if expired:
            self._write(data)
        return (data, expired) if with_expired else data

    @staticmethod
    def _validate(data):
        if type(data) is not dict or set(data) - {'_tags', '_expires', '_importance', '_pinned', '_archive', '_links', '_history', '_saved'} != set(CATEGORIES):
            raise ValueError('Invalid memory store categories')
        if any(type(bucket) is not dict for bucket in (data[c] for c in CATEGORIES)):
            raise ValueError('Invalid memory category')
        if sum(map(len, (data[c] for c in CATEGORIES))) > MAX_RECORDS:
            raise ValueError('Too many records')
        for bucket in (data[c] for c in CATEGORIES):
            for key, value in bucket.items():
                _validate_key(key)
                _encode(key)
                if len(_encode(value)) > MAX_RECORD_BYTES:
                    raise ValueError('Record exceeds byte limit')

        saved = data.get('_saved', {})
        if type(saved) is not dict or set(saved) - set(CATEGORIES):
            raise ValueError('Invalid saved timestamp categories')
        for cat, entries in saved.items():
            if type(entries) is not dict or set(entries) - set(data[cat]):
                raise ValueError('Invalid saved timestamp references')
            for at in entries.values():
                if (type(at) not in (int, float) or at < 0
                        or at > sys.float_info.max or not math.isfinite(at)):
                    raise ValueError('Invalid saved timestamp')
        histories = data.get('_history', {})
        if type(histories) is not dict or set(histories) - set(CATEGORIES):
            raise ValueError('Invalid history categories')
        for cat, entries in histories.items():
            if type(entries) is not dict or set(entries) - set(data[cat]):
                raise ValueError('Invalid history references')
            for history_key, events in entries.items():
                if type(events) is not list or not events:
                    raise ValueError('Invalid history events')
                last = 0
                for event in events:
                    if type(event) is not dict or set(event) != {'at', 'action', 'state'}:
                        raise ValueError('Invalid history event')
                    at = event['at']
                    if (type(at) not in (int, float) or not math.isfinite(at)
                            or at < last):
                        raise ValueError('Invalid history timestamp')
                    last = at
                    if event['action'] not in ('created', 'updated', 'archived', 'unarchived'):
                        raise ValueError('Invalid history action')
                    state = event['state']
                    if type(state) is not dict or set(state) != {
                            'value', 'tags', 'expires', 'importance', 'pinned', 'links'}:
                        raise ValueError('Invalid history state')
                    if len(_encode(state['value'])) > MAX_RECORD_BYTES:
                        raise ValueError('Historical record exceeds byte limit')
                    if type(state['tags']) is not list or state['tags'] != _tags(state['tags']):
                        raise ValueError('Invalid historical tags')
                    _importance(state['importance'])
                    if type(state['pinned']) is not bool:
                        raise ValueError('Invalid historical pin')
                    deadline = state['expires']
                    if deadline is not None and (type(deadline) not in (int, float)
                            or not math.isfinite(deadline) or deadline <= 0):
                        raise ValueError('Invalid historical expiry')
                    # Historical endpoints may have been deleted, unlike live links.
                    if type(state['links']) is not list:
                        raise ValueError('Invalid historical links')
                    seen_edges = set()
                    for edge in state['links']:
                        if type(edge) is not list or len(edge) != 2:
                            raise ValueError('Invalid historical edge')
                        for endpoint in edge:
                            if type(endpoint) is not list or len(endpoint) != 2:
                                raise ValueError('Invalid historical endpoint')
                            c, k = endpoint
                            if type(c) is not str or c not in CATEGORIES:
                                raise ValueError('Invalid historical category')
                            _validate_key(k)
                        token = _encode(edge)
                        if edge[0] >= edge[1] or [cat, history_key] not in edge or token in seen_edges:
                            raise ValueError('Invalid historical relationship')
                        seen_edges.add(token)

        links = data.get('_links', [])
        if type(links) is not list:
            raise ValueError('Invalid relationships')
        seen = set()
        for edge in links:
            if type(edge) is not list or len(edge) != 2:
                raise ValueError('Invalid relationship edge')
            for endpoint in edge:
                if type(endpoint) is not list or len(endpoint) != 2:
                    raise ValueError('Invalid relationship endpoint')
                cat, key = endpoint
                if type(cat) is not str or cat not in CATEGORIES:
                    raise ValueError('Invalid relationship category')
                _validate_key(key)
                if key not in data[cat]:
                    raise ValueError('Dangling relationship endpoint')
            if edge[0] >= edge[1]:
                raise ValueError('Relationships must be distinct and canonical')
            token = tuple(tuple(endpoint) for endpoint in edge)
            if token in seen:
                raise ValueError('Duplicate relationship')
            seen.add(token)

        if '_archive' in data:
            archived = data['_archive']
            if type(archived) is not dict or '_archive' in archived:
                raise ValueError('Invalid archive store')
            Memory._validate(archived)
            if sum(len(store[cat]) for store in (data, archived)
                   for cat in CATEGORIES) > MAX_RECORDS:
                raise ValueError('Too many records including archive')

        metadata = data.get('_tags', {})
        if type(metadata) is not dict or set(metadata) - set(CATEGORIES):
            raise ValueError('Invalid tag categories')
        for category, entries in metadata.items():
            if type(entries) is not dict or set(entries) - set(data[category]):
                raise ValueError('Invalid tag references')
            for tags in entries.values():
                if type(tags) is not list or not tags or tags != _tags(tags):
                    raise ValueError('Invalid stored tags')

        importance = data.get('_importance', {})
        if type(importance) is not dict or set(importance) - set(CATEGORIES):
            raise ValueError('Invalid importance categories')
        for category, entries in importance.items():
            if type(entries) is not dict or set(entries) - set(data[category]):
                raise ValueError('Invalid importance references')
            for score in entries.values():
                _importance(score)

        pins = data.get('_pinned', {})
        if type(pins) is not dict or set(pins) - set(CATEGORIES):
            raise ValueError('Invalid pin categories')
        for category, entries in pins.items():
            if type(entries) is not dict or set(entries) - set(data[category]):
                raise ValueError('Invalid pin references')
            if any(value is not True for value in entries.values()):
                raise ValueError('Stored pins must be true')

        expiry = data.get('_expires', {})
        if type(expiry) is not dict or set(expiry) - set(CATEGORIES):
            raise ValueError('Invalid expiry categories')
        for category, entries in expiry.items():
            if type(entries) is not dict or set(entries) - set(data[category]):
                raise ValueError('Invalid expiry references')
            for deadline in entries.values():
                if (type(deadline) not in (int, float) or deadline <= 0
                        or deadline > sys.float_info.max or not math.isfinite(deadline)):
                    raise ValueError('Invalid expiry timestamp')

    @staticmethod
    def _drop(data, category, key):
        del data[category][key]
        Memory._store_links(data, [edge for edge in data.get('_links', [])
                                  if [category, key] not in edge])
        for name in ('_tags', '_expires', '_importance', '_pinned', '_history', '_saved'):
            Memory._set_metadata(data, name, category, key, None)

    @staticmethod
    def _prune(data):
        now = time.time()
        expired = [(cat, key) for cat, entries in data.get('_expires', {}).items()
                   for key, deadline in entries.items() if deadline <= now
                   and not data.get('_pinned', {}).get(cat, {}).get(key, False)]
        for cat, key in expired:
            Memory._drop(data, cat, key)
        return len(expired)

    def _write(self, data, *, record_history=True):
        self._validate(data)
        if record_history:
            try:
                with self.path.open('rb') as handle:
                    previous = _decode(handle.read(MAX_STORE_BYTES + 1))
                self._validate(previous)
            except FileNotFoundError:
                previous = {cat: {} for cat in CATEGORIES}
            self._record_changes(data, previous)
            self._validate(data)
        raw = _encode(data)
        if len(raw) > MAX_STORE_BYTES:
            raise ValueError('Store exceeds byte limit')
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(dir=self.path.parent, delete=False) as f:
                temporary = f.name
                f.write(raw)
                f.flush()
                os.fsync(f.fileno())
            os.replace(temporary, self.path)
        finally:
            if temporary is not None:
                Path(temporary).unlink(missing_ok=True)

    @staticmethod
    def _category(category):
        if category not in CATEGORIES:
            raise ValueError('Expected preferences, conversations or tasks')

    @staticmethod
    def _value_token(value):
        # JSON types remain distinct (not Python's True == 1); object order does not.
        return json.dumps(value, ensure_ascii=False, sort_keys=True,
                          separators=(',', ':'), allow_nan=False)

    @staticmethod
    def _merge_metadata(data, category, target, sources, *, labels=(), score=1):
        labels = list(labels)
        pinned = False
        for key in sources:
            for tag in data.get('_tags', {}).get(category, {}).get(key, []):
                if tag not in labels:
                    labels.append(tag)
            score = max(score, data.get('_importance', {}).get(category, {}).get(key, 1))
            pinned = pinned or data.get('_pinned', {}).get(category, {}).get(key, False)
        times = [data.get('_saved', {}).get(category, {}).get(k) for k in sources]
        known = [at for at in times if at is not None]
        Memory._set_metadata(data, '_saved', category, target,
                             max(known) if known else None)
        # Fail closed instead of truncating tags when their union exceeds the limit.
        Memory._set_tags(data, category, target, _tags(labels))
        Memory._set_metadata(data, '_importance', category, target,
                             score if score != 1 else None)
        Memory._set_metadata(data, '_pinned', category, target, True if pinned else None)

    @staticmethod
    def _store_links(data, links):
        if links:
            data['_links'] = links
        else:
            data.pop('_links', None)

    @staticmethod
    def _merge_links(data, category, target, sources):
        links, seen = [], set()
        for edge in data.get('_links', []):
            endpoints = [[category, target] if cat == category and key in sources
                         else [cat, key] for cat, key in edge]
            endpoints.sort()
            token = tuple(tuple(endpoint) for endpoint in endpoints)
            if endpoints[0] != endpoints[1] and token not in seen:
                links.append(endpoints)
                seen.add(token)
        Memory._store_links(data, links)

    @staticmethod
    def _yaad_id(value):
        """Yaad ki pehchan (category, key) jori se nikalo."""
        if type(value) not in (tuple, list) or len(value) != 2:
            raise ValueError('Yaad ID must be a (category, key) pair')
        category, key = value
        if type(category) is not str or category not in CATEGORIES:
            raise ValueError('Invalid yaad category')
        _validate_key(key)
        _encode(key)
        return [category, key]

    @property
    def graph_path(self):
        """Har memory store ki alag chhoti graph JSON file ka rasta do."""
        return self.path.with_name(self.path.name + '.graph.json')

    def _read_graph(self):
        """Graph parho; kharab ya bari file ko badle baghair rad karo."""
        try:
            with self.graph_path.open('rb') as handle:
                raw = handle.read(MAX_STORE_BYTES + 1)
        except FileNotFoundError:
            return []
        if len(raw) > MAX_STORE_BYTES:
            raise ValueError('Graph exceeds byte limit')
        graph = _decode(raw)
        if type(graph) is not list:
            raise ValueError('Invalid graph')
        seen = set()
        for edge in graph:
            if type(edge) is not dict or set(edge) != {'ids', 'rishta'}:
                raise ValueError('Invalid graph edge')
            ids = edge['ids']
            if type(ids) is not list or len(ids) != 2:
                raise ValueError('Invalid graph endpoints')
            endpoints = [self._yaad_id(value) for value in ids]
            if endpoints != sorted(endpoints) or endpoints[0] == endpoints[1]:
                raise ValueError('Invalid graph endpoint order')
            _validate_key(edge['rishta'])
            token = _encode(edge)
            if token in seen:
                raise ValueError('Duplicate graph edge')
            seen.add(token)
        return graph

    def _link_graph(self, yaad_id, doosri_yaad_id, rishta):
        """Do zinda yaadon ko rishtay se joro; dohrana be-asar hai."""
        ids = sorted([self._yaad_id(yaad_id), self._yaad_id(doosri_yaad_id)])
        _validate_key(rishta)
        if ids[0] == ids[1]:
            raise ValueError('Cannot link a memory to itself')
        data = self._read()
        for category, key in ids:
            if key not in data[category]:
                raise KeyError(key)
        graph = self._read_graph()
        edge = {'ids': ids, 'rishta': rishta}
        if edge in graph:
            return None
        raw = _encode(graph + [edge])
        if len(raw) > MAX_STORE_BYTES:
            raise ValueError('Graph exceeds byte limit')
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(dir=self.path.parent, delete=False) as handle:
                temporary = handle.name
                handle.write(raw)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary, self.graph_path)
        finally:
            if temporary is not None:
                Path(temporary).unlink(missing_ok=True)

    def _related_graph(self, yaad_id):
        """Seedhi judi zinda yaadein rishtay samait nayi list mein lao."""
        endpoint = self._yaad_id(yaad_id)
        data = self._read()
        category, key = endpoint
        if key not in data[category]:
            raise KeyError(key)
        result = []
        for edge in self._read_graph():
            if endpoint not in edge['ids']:
                continue
            other = next(value for value in edge['ids'] if value != endpoint)
            cat, name = other
            if name in data[cat]:
                result.append({'yaad_id': other[:], 'rishta': edge['rishta'],
                               'value': data[cat][name]})
        return sorted(result, key=lambda hit: (hit['yaad_id'], hit['rishta']))

    def link(self, category, key, other_category=None, other_key=None):
        """Purana link rakho; ID joriyon aur rishtay se v24 graph banao."""
        if other_key is None:
            return self._link_graph(category, key, other_category)
        for cat, name in ((category, key), (other_category, other_key)):
            self._category(cat)
            _validate_key(name)
            _encode(name)
        edge = sorted([[category, key], [other_category, other_key]])
        if edge[0] == edge[1]:
            raise ValueError('Cannot link a memory to itself')
        data = self._read()
        for cat, name in edge:
            if name not in data[cat]:
                raise KeyError(name)
        links = data.get('_links', [])
        if edge not in links:
            self._store_links(data, links + [edge])
            self._write(data)

    def related(self, category, key=None):
        """Purane neighbors ya ek yaad ID ke rishtay wapas lao."""
        if key is None:
            return self._related_graph(category)
        self._category(category)
        _validate_key(key)
        data = self._read()
        if key not in data[category]:
            raise KeyError(key)
        endpoint = [category, key]
        neighbors = {tuple(other) for edge in data.get('_links', [])
                     if endpoint in edge for other in edge if other != endpoint}
        result = {}
        for cat in CATEGORIES:
            scores = data.get('_importance', {}).get(cat, {})
            pins = data.get('_pinned', {}).get(cat, {})
            names = sorted(data[cat], key=lambda name: (
                not pins.get(name, False), -scores.get(name, 1)))
            result[cat] = {name: data[cat][name] for name in names
                           if (cat, name) in neighbors}
        return result

    def dedupe(self, category=None):
        """Merge equal live values per category; return the number removed.

        The first inserted key survives. Archives are deliberately untouched.
        Expiry is the latest deadline, or indefinite if any member is indefinite.
        """
        if category is not None:
            self._category(category)
        data = self._read()
        removed = 0
        for cat in (CATEGORIES if category is None else (category,)):
            groups = {}
            for key, value in data[cat].items():
                groups.setdefault(self._value_token(value), []).append(key)
            for keys in groups.values():
                if len(keys) < 2:
                    continue
                target = keys[0]
                deadlines = [data.get('_expires', {}).get(cat, {}).get(k) for k in keys]
                deadline = None if None in deadlines else max(deadlines)
                self._merge_metadata(data, cat, target, keys)
                self._merge_links(data, cat, target, keys)
                self._set_metadata(data, '_expires', cat, target, deadline)
                for key in keys[1:]:
                    self._drop(data, cat, key)
                    removed += 1
        if removed:
            self._write(data)
        return removed

    def log(self, category, key, value, *, tags=(), expires_in=None, importance=1):
        """Save a revision, using exactly the save API and atomic guarantees."""
        return self.save(category, key, value, tags=tags,
                         expires_in=expires_in, importance=importance)

    def history(self, category, key, *, archived=False):
        """Return detached oldest-first events; legacy records start with []."""
        self._category(category)
        _validate_key(key)
        if type(archived) is not bool:
            raise ValueError('Archived must be a bool')
        data = self._read()
        if archived:
            data = data.get('_archive', {cat: {} for cat in CATEGORIES})
        if key not in data[category]:
            raise KeyError(key)
        return _decode(_encode(data.get('_history', {}).get(category, {}).get(key, [])))

    @staticmethod
    def _state(data, category, key):
        return dict(value=data[category][key],
                    tags=data.get('_tags', {}).get(category, {}).get(key, []),
                    expires=data.get('_expires', {}).get(category, {}).get(key),
                    importance=data.get('_importance', {}).get(category, {}).get(key, 1),
                    pinned=data.get('_pinned', {}).get(category, {}).get(key, False),
                    links=[edge for edge in data.get('_links', [])
                           if [category, key] in edge])

    @staticmethod
    def _record_changes(data, previous):
        # Compare before/after inside the same atomic transaction as the mutation.
        for archived in (False, True):
            target = data.get('_archive', {}) if archived else data
            old = previous.get('_archive', {}) if archived else previous
            other = previous if archived else previous.get('_archive', {})
            for cat in CATEGORIES:
                for key in target.get(cat, {}):
                    state = Memory._state(target, cat, key)
                    moved = key not in old.get(cat, {}) and key in other.get(cat, {})
                    origin = other if moved else old
                    exists = key in origin.get(cat, {})
                    before = Memory._state(origin, cat, key) if exists else None
                    if not moved and exists and Memory._value_token(before) == Memory._value_token(state):
                        continue
                    events = target.get('_history', {}).get(cat, {}).get(key, [])
                    now = time.time()
                    if type(now) not in (int, float) or not math.isfinite(now) or now < 0:
                        raise ValueError('Invalid history timestamp')
                    # Wall-clock rollback must not reverse the revision timeline.
                    now = max(now, events[-1]['at'] if events else 0)
                    action = ('archived' if archived else 'unarchived') if moved else (
                        'updated' if exists else 'created')
                    event = dict(at=now, action=action, state=state)
                    Memory._set_metadata(target, '_history', cat, key, events + [event])

    def save(self, category, key, value, *, tags=(), expires_in=None, importance=1):
        self._category(category)
        _validate_key(key)
        raw = _encode(value)
        if len(raw) > MAX_RECORD_BYTES:
            raise ValueError('Record exceeds byte limit')
        try:
            normalized = _decode(raw)
        except RecursionError as exc:
            raise ValueError('Value is nested too deeply') from exc
        if type(value) is not type(normalized) or value != normalized:
            raise ValueError('Value must round-trip as JSON without conversion')
        labels = _tags(tags)
        _importance(importance)
        deadline = None
        if expires_in is not None:
            if (type(expires_in) not in (int, float) or expires_in <= 0
                    or expires_in > sys.float_info.max or not math.isfinite(expires_in)):
                raise ValueError('Expiry must be positive finite seconds')
            deadline = time.time() + expires_in
            if not math.isfinite(deadline) or deadline <= 0:
                raise ValueError('Expiry timestamp out of range')
        data = self._read()
        token = self._value_token(normalized)
        sources = [name for name, saved in data[category].items()
                   if name == key or self._value_token(saved) == token]
        # Preserve save's requested key and latest value/expiry contract.
        data[category][key] = normalized
        self._merge_metadata(data, category, key, sources, labels=labels, score=importance)
        self._merge_links(data, category, key, sources)
        self._set_metadata(data, '_expires', category, key, deadline)
        for name in sources:
            if name != key:
                self._drop(data, category, name)
        now = time.time()
        if (type(now) not in (int, float) or now < 0
                or now > sys.float_info.max or not math.isfinite(now)):
            raise ValueError('Invalid save timestamp')
        self._set_metadata(data, '_saved', category, key, now)
        self._write(data)

    @staticmethod
    def _day(value):
        from datetime import date
        if type(value) is not str:
            raise ValueError('Expected ISO YYYY-MM-DD date')
        try:
            result = date.fromisoformat(value)
        except ValueError as exc:
            raise ValueError('Expected ISO YYYY-MM-DD date') from exc
        if result.isoformat() != value:
            raise ValueError('Expected ISO YYYY-MM-DD date')
        return result

    @staticmethod
    def _utc_day(stamp):
        from datetime import datetime, timezone
        try:
            return datetime.fromtimestamp(stamp, timezone.utc).date()
        except (ValueError, OverflowError, OSError):
            return None

    def between(self, start, end, category=None):
        """Inclusive UTC saved-date search, newest first; no history writes."""
        start, end = self._day(start), self._day(end)
        if start > end:
            raise ValueError('Start must not follow end')
        return [hit for hit in self.recent(MAX_RECORDS, category)
                if hit['saved_at'] is not None
                and (day := self._utc_day(hit['saved_at'])) is not None
                and start <= day <= end]

    def edit(self, category, key, value):
        """Replace an existing value only, retaining all metadata and links."""
        self._category(category)
        _validate_key(key)
        raw = _encode(value)
        if len(raw) > MAX_RECORD_BYTES:
            raise ValueError('Record exceeds byte limit')
        value = _decode(raw)
        data = self._read()
        if key not in data[category]:
            raise KeyError(key)
        data[category][key] = value
        self._write(data)

    def tag_count(self, category=None):
        """Count each normalized tag once per live record, optionally by category."""
        if category is not None:
            self._category(category)
        data = self._read()
        result = {}
        for cat in CATEGORIES if category is None else (category,):
            for key in data[cat]:
                for tag in data.get('_tags', {}).get(cat, {}).get(key, ()):
                    result[tag] = result.get(tag, 0) + 1
        return dict(sorted(result.items()))

    def oldest(self, category=None):
        """Return the oldest dated live record or None; stable lexical ties."""
        hits = [hit for hit in self.recent(MAX_RECORDS, category)
                if hit['saved_at'] is not None]
        return min(hits, key=lambda hit: (hit['saved_at'], hit['category'],
                                         hit['key']), default=None)

    def newest(self, category=None):
        """Return the newest dated live record or None; stable lexical ties."""
        hits = [hit for hit in self.recent(MAX_RECORDS, category)
                if hit['saved_at'] is not None]
        return hits[0] if hits else None

    def importance_range(self, minimum=1, maximum=5, category=None):
        """Find live memories within inclusive importance bounds."""
        _importance(minimum)
        _importance(maximum)
        if minimum > maximum:
            raise ValueError('Minimum must not exceed maximum')
        if category is not None:
            self._category(category)
        data = self._read()
        hits = []
        for cat in CATEGORIES if category is None else (category,):
            for key, value in data[cat].items():
                score = data.get('_importance', {}).get(cat, {}).get(key, 1)
                if minimum <= score <= maximum:
                    hits.append(dict(category=cat, key=key, value=value,
                                     importance=score))
        hits.sort(key=lambda hit: (
            not data.get('_pinned', {}).get(hit['category'], {}).get(hit['key'], False),
            -hit['importance'], hit['category'], hit['key']))
        return _decode(_encode(hits))

    def _snapshot_file(self, destination, raw):
        """Publish a private complete file exclusively; never clobber any path."""
        destination = Path(destination)
        if destination.resolve() == self.path.resolve():
            raise ValueError('Destination must differ from memory store')
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(dir=destination.parent,
                                             prefix='.memory-', delete=False) as handle:
                temporary = Path(handle.name)
                handle.write(raw)
                handle.flush()
                os.fsync(handle.fileno())
            os.link(temporary, destination)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
        return str(destination)

    def backup(self, destination):
        """Create a complete plaintext JSON snapshot at a new private path."""
        if Path(destination).resolve() == self.path.resolve():
            raise ValueError('Destination must differ from memory store')
        raw = self.export_json().encode('utf-8')
        return self._snapshot_file(destination, raw)

    def merge(self, category, key, other_key):
        """Merge one exact-value duplicate into a caller-selected survivor."""
        self._category(category)
        _validate_key(key)
        _validate_key(other_key)
        if key == other_key:
            raise ValueError('Merge needs two distinct keys')
        data = self._read()
        for name in (key, other_key):
            if name not in data[category]:
                raise KeyError(name)
        if self._value_token(data[category][key]) != self._value_token(data[category][other_key]):
            raise ValueError('Merge requires equal JSON values')
        keys = [key, other_key]
        deadlines = [data.get('_expires', {}).get(category, {}).get(k) for k in keys]
        deadline = None if None in deadlines else max(deadlines)
        self._merge_metadata(data, category, key, keys)
        self._merge_links(data, category, key, keys)
        self._set_metadata(data, '_expires', category, key, deadline)
        self._drop(data, category, other_key)
        self._write(data)

    def memory_of_the_day(self, category=None):
        """Pick one random live memory, returning None if none are available."""
        import random
        hits = self.recent(MAX_RECORDS, category)
        return random.choice(hits) if hits else None

    def export_diary(self, destination, category=None):
        """Write a human-readable chronological live-memory diary to a new file."""
        if Path(destination).resolve() == self.path.resolve():
            raise ValueError('Destination must differ from memory store')
        hits = self.recent(MAX_RECORDS, category)
        hits.sort(key=lambda hit: (hit['saved_at'] is None,
                                  hit['saved_at'] or 0,
                                  hit['category'], hit['key']))
        lines = ['Vazir memory diary (UTC)', '']
        for hit in hits:
            day = (self._utc_day(hit['saved_at'])
                   if hit['saved_at'] is not None else None)
            label = str(day) if day is not None else 'unknown date'
            key = json.dumps(hit['key'], ensure_ascii=False)
            lines.append(f"{label} | {hit['category']} | {key}")
            lines.append(json.dumps(hit['value'], ensure_ascii=False,
                                    allow_nan=False, indent=2))
            lines.append('')
        raw = ('\n'.join(lines) + '\n').encode('utf-8')
        return self._snapshot_file(destination, raw)

    def on_this_day(self, day=None, category=None):
        """Return live memories with the same month/day from earlier UTC years."""
        target = self._utc_day(time.time()) if day is None else self._day(day)
        if target is None:
            raise ValueError('Current UTC date is out of range')
        hits = self.recent(MAX_RECORDS, category)
        result = []
        for hit in hits:
            saved = (self._utc_day(hit['saved_at'])
                     if hit['saved_at'] is not None else None)
            if (saved is not None and saved.year < target.year
                    and (saved.month, saved.day) == (target.month, target.day)):
                result.append(hit)
        return result

    def recent(self, limit=5, category=None):
        """Return at most limit live records, newest save first; legacy time None."""
        if type(limit) is not int or limit < 0:
            raise ValueError('Limit must be a nonnegative integer')
        if category is not None:
            self._category(category)
        data = self._read()
        result = [dict(category=cat, key=key, value=value,
                       saved_at=data.get('_saved', {}).get(cat, {}).get(key))
                  for cat in (CATEGORIES if category is None else (category,))
                  for key, value in data[cat].items()]
        result.sort(key=lambda hit: (hit['saved_at'] is None,
                                    -(hit['saved_at'] or 0),
                                    hit['category'], hit['key']))
        return _decode(_encode(result[:limit]))

    @staticmethod
    def _set_metadata(data, name, category, key, value):
        if value is not None:
            data.setdefault(name, {}).setdefault(category, {})[key] = value
        elif category in data.get(name, {}):
            data[name][category].pop(key, None)
            if not data[name][category]:
                del data[name][category]
            if not data[name]:
                del data[name]

    @staticmethod
    def _set_tags(data, category, key, tags):
        Memory._set_metadata(data, '_tags', category, key, tags or None)

    def pin(self, category, key, pinned=True):
        """Pin/unpin an existing live record atomically; return None like save."""
        self._category(category)
        _validate_key(key)
        if type(pinned) is not bool:
            raise ValueError('Pinned must be a bool')
        data = self._read()
        if key not in data[category]:
            raise KeyError(key)
        self._set_metadata(data, '_pinned', category, key, True if pinned else None)
        self._write(data)

    def archive(self, category, key):
        """Move a live record and its metadata to the durable archive store."""
        self._move_archive(category, key, restore=False)

    def unarchive(self, category, key):
        """Restore an archived record without overwriting a live record."""
        self._move_archive(category, key, restore=True)

    def _move_archive(self, category, key, *, restore):
        self._category(category)
        _validate_key(key)
        data = self._read()
        archived = data.get('_archive', {cat: {} for cat in CATEGORIES})
        origin, target = (archived, data) if restore else (data, archived)
        if key not in origin[category]:
            raise KeyError(key)
        if key in target[category]:
            raise ValueError('Destination already contains key')
        target[category][key] = origin[category][key]
        for name in ('_tags', '_expires', '_importance', '_pinned', '_history', '_saved'):
            value = origin.get(name, {}).get(category, {}).get(key)
            self._set_metadata(target, name, category, key, value)
        self._drop(origin, category, key)
        if any(archived[cat] for cat in CATEGORIES):
            data['_archive'] = archived
        else:
            data.pop('_archive', None)
        self._write(data)

    def categories(self):
        """List all live categories as {category, count}, highest count first.

        Empty categories are included; equal counts use category-name order.
        Archived records are excluded. Normal validation and atomic expiry
        cleanup apply (pinned expired records still count); errors propagate.
        The returned list/dicts are detached and no history is added.
        """
        data = self._read()
        return sorted(({'category': cat, 'count': len(data[cat])}
                       for cat in CATEGORIES),
                      key=lambda row: (-row['count'], row['category']))

    def stats(self):
        """Return live totals and the expired count pruned by this call.

        Categories include empty buckets; tags count live records per normalized
        label, and importance includes every score 1..5 (legacy defaults to 1).
        Expired is not historical: earlier operations may already have pruned it.
        Uses normal validation and atomic expiry cleanup; errors propagate.
        """
        data, expired = self._read(with_expired=True)
        categories = {cat: len(data[cat]) for cat in CATEGORIES}
        tags = {}
        importance = {score: 0 for score in range(1, 6)}
        for cat in CATEGORIES:
            for key in data[cat]:
                score = data.get('_importance', {}).get(cat, {}).get(key, 1)
                importance[score] += 1
                for tag in data.get('_tags', {}).get(cat, {}).get(key, ()):
                    tags[tag] = tags.get(tag, 0) + 1
        return {'total': sum(categories.values()), 'categories': categories,
                'tags': dict(sorted(tags.items())), 'importance': importance,
                'expired': expired}

    def _recall_fuzzy(self, data, category, key, keyword, wanted, min_score):
        if (key is None) == (keyword is None):
            raise ValueError('Fuzzy recall needs exactly one key or keyword')
        if key is not None:
            _validate_key(key)
        query = ' '.join((key if key is not None else keyword).casefold().split())
        if len(query) < 3 or len(query) > MAX_KEY_LENGTH:
            raise ValueError('Fuzzy query must contain 3 to 128 characters')
        ranked = []
        for cat in CATEGORIES if category is None else (category,):
            for name, value in data[cat].items():
                labels = data.get('_tags', {}).get(cat, {}).get(name, ())
                if not wanted.issubset(labels):
                    continue
                score = _fuzzy_similarity(query, name)
                if keyword is not None:
                    score = max(score, _fuzzy_similarity(
                        query, _encode(value).decode('utf-8')))
                if score < min_score:
                    continue
                exact = name == key if key is not None else score == 1.0
                pinned = data.get('_pinned', {}).get(cat, {}).get(name, False)
                importance = data.get('_importance', {}).get(cat, {}).get(name, 1)
                ranked.append(((not exact, -score, not pinned, -importance),
                               {'category': cat, 'key': name, 'value': value,
                                'similarity': score}))
        ranked.sort(key=lambda item: item[0])
        return [item[1] for item in ranked]

    def recall(self, category=None, key=None, *, keyword=None, tags=(),
               fuzzy=False, min_score=0.5):
        if type(fuzzy) is not bool:
            raise ValueError('fuzzy must be a boolean')
        if (type(min_score) not in (int, float) or not 0.5 <= min_score <= 1
                or not math.isfinite(min_score)):
            raise ValueError('min_score must be a finite number from 0.5 to 1')
        if category is not None or key is not None:
            self._category(category)
        wanted = set(_tags(tags))
        if keyword is not None:
            if type(keyword) is not str or not keyword.strip():
                raise ValueError('Keyword must be nonblank text')
            keyword = keyword.strip().casefold()
        data = self._read()
        if fuzzy:
            return self._recall_fuzzy(data, category, key, keyword, wanted, min_score)

        def matches(cat, name, value):
            labels = data.get('_tags', {}).get(cat, {}).get(name, ())
            return wanted.issubset(labels) and (
                keyword is None or keyword in name.casefold()
                or keyword in _encode(value).decode('utf-8').casefold())

        def bucket(cat):
            scores = data.get('_importance', {}).get(cat, {})
            pins = data.get('_pinned', {}).get(cat, {})
            names = sorted(data[cat], key=lambda name: (
                not pins.get(name, False), -scores.get(name, 1)))
            return {name: data[cat][name] for name in names
                    if matches(cat, name, data[cat][name])}

        if key is not None:
            _validate_key(key)
            value = data[category][key]
            if not matches(category, key, value):
                raise KeyError(key)
            return value
        if category is not None:
            return bucket(category)
        return {cat: bucket(cat) for cat in CATEGORIES}

    def forget(self, category=None, key=None, *, topic=None, keyword=None):
        if category is not None:
            self._category(category)
        if topic is not None:
            if key is not None:
                raise ValueError('Use key or topic, not both')
            key = topic
        if key is not None:
            _validate_key(key)
        if keyword is not None:
            if type(keyword) is not str or not keyword.strip():
                raise ValueError('Keyword must be nonblank text')
            keyword = keyword.strip().casefold()
        if category is None and key is None and keyword is None:
            raise ValueError('A category, topic/key or keyword is required')
        data = self._read()
        selected = [(cat, name) for cat in (CATEGORIES if category is None else (category,))
                    for name, value in data[cat].items()
                    if (key is None or name == key) and (
                        keyword is None or keyword in name.casefold()
                        or keyword in _encode(value).decode('utf-8').casefold())]
        for cat, name in selected:
            self._drop(data, cat, name)
        if selected:
            self._write(data)
        if category is not None and key is not None:
            return bool(selected)
        return len(selected)

    def export_json(self):
        return _encode(self._read()).decode('utf-8')

    def import_json(self, snapshot):
        if type(snapshot) is not str or len(snapshot) > MAX_STORE_BYTES:
            raise ValueError('Expected size-limited JSON text')
        try:
            raw = snapshot.encode('utf-8')
            if len(raw) > MAX_STORE_BYTES:
                raise ValueError('Store exceeds byte limit')
            data = _decode(raw)
            self._validate(data)
        except (ValueError, RecursionError) as exc:
            raise ValueError('Invalid memory snapshot') from exc
        self._read()  # Do not overwrite a corrupt existing store.
        self._prune(data)
        self._write(data, record_history=False)
        return sum(len(data[cat]) for cat in CATEGORIES)


def selftest():
    class MemoryTests(unittest.TestCase):
        def setUp(self):
            directory = self.enterContext(tempfile.TemporaryDirectory())
            self.path = Path(directory) / 'memory.json'
            self.memory = Memory(self.path)

        def test_v24_link_related_restart(self):
            """Naya rishta, ulta rukh aur restart ke baad graph jaancho."""
            m = self.memory
            m.save('tasks', 'a', {'note': [1]})
            m.save('preferences', 'b', 2)
            before = self.path.read_bytes()
            a, b = ('tasks', 'a'), ('preferences', 'b')
            m.link(a, b, 'madad')
            raw = m.graph_path.read_bytes()
            m.link(b, a, 'madad')
            self.assertEqual(m.graph_path.read_bytes(), raw)
            self.assertEqual(self.path.read_bytes(), before)
            self.assertEqual(len(json.loads(raw)), 1)
            self.assertEqual(Memory(self.path).related(a), [
                {'yaad_id': list(b), 'rishta': 'madad', 'value': 2}])
            hits = m.related(b)
            hits[0]['value']['note'].append(9)
            self.assertEqual(m.recall('tasks', 'a'), {'note': [1]})
            m.link(a, b, 'agla')
            self.assertEqual([hit['rishta'] for hit in m.related(a)], ['agla', 'madad'])
            m.forget('preferences', 'b')
            self.assertEqual(m.related(a), [])

        def test_v24_legacy_unchanged(self):
            """Purana save, recall aur chaar daleelon wala link waisa rahe."""
            m = self.memory
            m.save('tasks', 'a', 1)
            m.save('tasks', 'b', 2)
            m.link('tasks', 'a', 'tasks', 'b')
            self.assertEqual(m.related('tasks', 'a'),
                             {'preferences': {}, 'conversations': {}, 'tasks': {'b': 2}})
            self.assertEqual(m.recall('tasks', 'a'), 1)
            self.assertFalse(m.graph_path.exists())
            self.assertEqual(m.related(('tasks', 'a')), [])

        def test_v24_invalid_and_atomic_graph(self):
            """Ghalat input aur disk ki nakaami se graph mehfooz rahe."""
            m = self.memory
            m.save('tasks', 'a', 1)
            m.save('tasks', 'b', 2)
            a, b = ('tasks', 'a'), ('tasks', 'b')
            m.link(a, b, 'saath')
            before = m.graph_path.read_bytes()
            for args in [(a, a, 'x'), (a, b, ''), ('a', b, 'x'),
                         (('bad', 'a'), b, 'x')]:
                with self.assertRaises(ValueError):
                    m.link(*args)
                self.assertEqual(m.graph_path.read_bytes(), before)
            with self.assertRaises(KeyError):
                m.link(a, ('tasks', 'missing'), 'x')
            with patch.object(os, 'replace', side_effect=OSError('disk')):
                with self.assertRaises(OSError):
                    m.link(a, b, 'naya')
            self.assertEqual(m.graph_path.read_bytes(), before)
            m.graph_path.write_text('{', encoding='utf-8')
            with self.assertRaises(ValueError):
                m.related(a)
            self.assertEqual(m.graph_path.read_text(), '{')

        def test_v14_between(self):
            m = self.memory
            with patch.object(time, 'time', return_value=86400):
                m.save('tasks', 'a', [1])
            with patch.object(time, 'time', return_value=172799):
                m.save('preferences', 'b', 2)
            self.assertEqual(len(m.between('1970-01-02', '1970-01-02')), 2)
            hits = m.between('1970-01-02', '1970-01-02', 'tasks')
            hits[0]['value'].append(9)
            self.assertEqual(m.recall('tasks', 'a'), [1])
            self.assertEqual(m.between('2000-01-01', '2000-01-02'), [])
            for bounds in [('x', '1970-01-02'), ('1970-01-03', '1970-01-02'),
                           (None, '1970-01-02'), ('19700102', '1970-01-02')]:
                with self.assertRaises(ValueError):
                    m.between(*bounds)
            with self.assertRaises(ValueError):
                m.between('1970-01-01', '1970-01-02', 'bad')
            before = self.path.read_bytes()
            self.path.write_text('{', encoding='utf-8')
            with self.assertRaises(ValueError):
                m.between('1970-01-01', '1970-01-02')
            self.assertEqual(self.path.read_text(), '{')
            self.path.write_bytes(before)

        def test_v15_edit(self):
            m = self.memory
            m.save('tasks', 'a', [1], tags=['Work'], importance=4)
            m.pin('tasks', 'a')
            m.save('tasks', 'b', 2)
            m.link('tasks', 'a', 'tasks', 'b')
            stamp = m.recent()[0]['saved_at']
            m.edit('tasks', 'a', {'new': [2]})
            self.assertEqual(m.recall('tasks', 'a'), {'new': [2]})
            self.assertEqual(m.stats()['tags'], {'work': 1})
            self.assertEqual(m.related('tasks', 'a'), {'preferences': {}, 'conversations': {}, 'tasks': {'b': 2}})
            self.assertEqual(m.history('tasks', 'a')[-1]['action'], 'updated')
            before = self.path.read_bytes()
            for value in (set(), float('nan'), 'x' * MAX_RECORD_BYTES):
                with self.assertRaises(ValueError):
                    m.edit('tasks', 'a', value)
                self.assertEqual(self.path.read_bytes(), before)
            with self.assertRaises(KeyError):
                m.edit('tasks', 'missing', 1)
            with patch.object(os, 'replace', side_effect=OSError('disk')):
                with self.assertRaises(OSError):
                    m.edit('tasks', 'a', 9)
            self.assertEqual(self.path.read_bytes(), before)

        def test_v16_tag_count(self):
            m = self.memory
            self.assertEqual(m.tag_count(), {})
            m.save('tasks', 'a', 1, tags=[' WORK ', 'work', 'Home'])
            m.save('preferences', 'b', 2, tags=['work'])
            m.save('tasks', 'c', 3, tags=['archive'])
            m.archive('tasks', 'c')
            self.assertEqual(m.tag_count(), {'home': 1, 'work': 2})
            self.assertEqual(m.tag_count('tasks'), {'home': 1, 'work': 1})
            result = m.tag_count()
            result['work'] = 99
            self.assertEqual(m.tag_count(), m.stats()['tags'])
            with self.assertRaises(ValueError):
                m.tag_count('bad')
            with patch.object(time, 'time', return_value=1000):
                m.save('tasks', 'expiry', 4, tags=['old'], expires_in=1)
            self.assertNotIn('old', m.tag_count())
            self.path.write_text('{', encoding='utf-8')
            with self.assertRaises(ValueError):
                m.tag_count()
            self.assertEqual(self.path.read_text(), '{')

        def test_v17_extremes(self):
            m = self.memory
            self.assertIsNone(m.oldest())
            self.assertIsNone(m.newest())
            with patch.object(time, 'time', return_value=100):
                m.save('tasks', 'z', [1])
                m.save('tasks', 'a', 2)
            with patch.object(time, 'time', return_value=200):
                m.save('preferences', 'b', 3)
            self.assertEqual(m.oldest()['key'], 'a')
            self.assertEqual(m.newest()['key'], 'b')
            self.assertEqual(m.newest('tasks')['key'], 'a')
            m.archive('preferences', 'b')
            self.assertEqual(m.newest()['key'], 'a')
            m.edit('tasks', 'a', [9])
            result = m.oldest()
            result['value'].append(10)
            self.assertEqual(m.recall('tasks', 'a'), [9])
            data = json.loads(m.export_json())
            data.pop('_saved', None)
            m.import_json(json.dumps(data))
            self.assertIsNone(m.oldest())
            self.assertIsNone(m.newest())
            for method in (m.oldest, m.newest):
                with self.assertRaises(ValueError):
                    method('bad')
            self.path.write_text('{', encoding='utf-8')
            with self.assertRaises(ValueError):
                m.oldest()

        def test_v18_importance_range(self):
            m = self.memory
            self.assertEqual(m.importance_range(), [])
            m.save('tasks', 'low', [1])
            m.save('tasks', 'high', 2, importance=5)
            m.save('preferences', 'mid', 3, importance=3)
            m.pin('tasks', 'low')
            self.assertEqual([h['key'] for h in m.importance_range()], ['low', 'high', 'mid'])
            self.assertEqual([h['key'] for h in m.importance_range(3, 5)], ['high', 'mid'])
            self.assertEqual(m.importance_range(5, 5, 'preferences'), [])
            hit = m.importance_range(1, 1)[0]
            hit['value'].append(9)
            self.assertEqual(m.recall('tasks', 'low'), [1])
            m.archive('tasks', 'high')
            self.assertEqual(m.importance_range(4, 5), [])
            before = self.path.read_bytes()
            for bounds in [(0, 5), (1, 6), (True, 5), (3, 2), ('1', 5), (1.0, 5)]:
                with self.assertRaises(ValueError):
                    m.importance_range(*bounds)
                self.assertEqual(self.path.read_bytes(), before)
            with self.assertRaises(ValueError):
                m.importance_range(category='bad')
            self.path.write_text('{', encoding='utf-8')
            with self.assertRaises(ValueError):
                m.importance_range()

        def test_v19_backup(self):
            m = self.memory
            m.save('tasks', 'a', {'Urdu': 'yaad'}, tags=['work'], importance=4)
            m.save('preferences', 'b', 2)
            m.link('tasks', 'a', 'preferences', 'b')
            m.pin('tasks', 'a')
            m.save('conversations', 'old', 3)
            m.archive('conversations', 'old')
            destination = self.path.with_name('backup.json')
            before = self.path.read_bytes()
            self.assertEqual(m.backup(destination), str(destination))
            self.assertEqual(destination.read_bytes(), before)
            if os.name == 'posix':
                self.assertEqual(destination.stat().st_mode & 0o777, 0o600)
            restored = Memory(self.path.with_name('restored.json'))
            restored.import_json(destination.read_text(encoding='utf-8'))
            self.assertEqual(restored.export_json(), m.export_json())
            with self.assertRaises(FileExistsError):
                m.backup(destination)
            with self.assertRaises(ValueError):
                m.backup(self.path)
            failed = self.path.with_name('failed.json')
            with patch.object(os, 'link', side_effect=OSError('disk')):
                with self.assertRaises(OSError):
                    m.backup(failed)
            self.assertFalse(failed.exists())
            self.assertEqual(list(self.path.parent.glob('.memory-*')), [])
            self.assertEqual(self.path.read_bytes(), before)
            self.path.write_text('{', encoding='utf-8')
            with self.assertRaises(ValueError):
                m.backup(failed)
            self.assertFalse(failed.exists())

        def test_v20_merge(self):
            m = self.memory
            m.save('tasks', 'keep', {'x': [1]}, tags=['home'])
            m.save('tasks', 'copy', 2, tags=['work'], importance=5)
            m.pin('tasks', 'copy')
            m.save('preferences', 'neighbor', 3)
            m.link('tasks', 'copy', 'preferences', 'neighbor')
            m.edit('tasks', 'copy', {'x': [1]})
            before = self.path.read_bytes()
            with patch.object(os, 'replace', side_effect=OSError('disk')):
                with self.assertRaises(OSError):
                    m.merge('tasks', 'keep', 'copy')
            self.assertEqual(self.path.read_bytes(), before)
            self.assertIsNone(m.merge('tasks', 'keep', 'copy'))
            self.assertEqual(m.recall('tasks'), {'keep': {'x': [1]}})
            self.assertEqual(m.stats()['tags'], {'home': 1, 'work': 1})
            self.assertEqual(m.importance_range(5, 5)[0]['key'], 'keep')
            self.assertEqual(m.related('tasks', 'keep')['preferences'], {'neighbor': 3})
            m.save('tasks', 'different', False)
            before = self.path.read_bytes()
            for args, error in [(('tasks', 'keep', 'keep'), ValueError),
                                (('tasks', 'keep', 'missing'), KeyError),
                                (('tasks', 'keep', 'different'), ValueError),
                                (('bad', 'keep', 'different'), ValueError)]:
                with self.assertRaises(error):
                    m.merge(*args)
                self.assertEqual(self.path.read_bytes(), before)
            self.assertEqual(Memory(self.path).recall('tasks', 'keep'), {'x': [1]})

        def test_v21_memory_of_the_day(self):
            m = self.memory
            self.assertIsNone(m.memory_of_the_day())
            m.save('tasks', 'a', [1])
            m.save('preferences', 'b', 2)
            m.save('tasks', 'hidden', 3)
            m.archive('tasks', 'hidden')
            before = self.path.read_bytes()
            with patch('random.choice', side_effect=lambda hits: hits[0]) as chooser:
                hit = m.memory_of_the_day('tasks')
                self.assertEqual(hit['key'], 'a')
                self.assertEqual(len(chooser.call_args.args[0]), 1)
                hit['value'].append(9)
                self.assertEqual(m.recall('tasks', 'a'), [1])
            self.assertEqual(self.path.read_bytes(), before)
            with self.assertRaises(ValueError):
                m.memory_of_the_day('bad')
            with patch.object(time, 'time', return_value=1000):
                m.save('conversations', 'expired', 4, expires_in=1)
            self.assertIsNone(m.memory_of_the_day('conversations'))
            self.path.write_text('{', encoding='utf-8')
            with self.assertRaises(ValueError):
                m.memory_of_the_day()
            self.assertEqual(self.path.read_text(), '{')

        def test_v22_diary_export(self):
            m = self.memory
            destination = self.path.with_name('diary.txt')
            with patch.object(time, 'time', return_value=86400):
                m.save('tasks', 'a\nheading', {'Urdu': 'یاد', 'items': [1, None]})
            with patch.object(time, 'time', return_value=172800):
                m.save('preferences', 'b', False)
            m.save('tasks', 'hidden', 'secret archive')
            m.archive('tasks', 'hidden')
            before = self.path.read_bytes()
            self.assertEqual(m.export_diary(destination), str(destination))
            text = destination.read_text(encoding='utf-8')
            self.assertIn('یاد', text)
            self.assertIn('1970-01-02 | tasks | "a\\nheading"', text)
            self.assertLess(text.index('1970-01-02'), text.index('1970-01-03'))
            self.assertNotIn('secret archive', text)
            self.assertEqual(self.path.read_bytes(), before)
            with self.assertRaises(FileExistsError):
                m.export_diary(destination)
            with self.assertRaises(ValueError):
                m.export_diary(self.path)
            other = self.path.with_name('other.txt')
            with self.assertRaises(ValueError):
                m.export_diary(other, 'bad')
            with patch.object(os, 'link', side_effect=OSError('disk')):
                with self.assertRaises(OSError):
                    m.export_diary(other)
            self.assertFalse(other.exists())
            self.assertEqual(list(self.path.parent.glob('.memory-*')), [])
            m.export_diary(other, 'conversations')
            self.assertEqual(other.read_text(), 'Vazir memory diary (UTC)\n\n')
            self.path.write_text('{', encoding='utf-8')
            with self.assertRaises(ValueError):
                m.export_diary(self.path.with_name('broken.txt'))

        def test_v23_on_this_day(self):
            from datetime import datetime, timezone
            def stamp(value):
                return datetime.fromisoformat(value).replace(tzinfo=timezone.utc).timestamp()
            m = self.memory
            self.assertEqual(m.on_this_day('2028-02-29'), [])
            for day, cat, key in [('2020-02-29', 'tasks', 'old'),
                                  ('2024-02-29', 'tasks', 'new'),
                                  ('2024-03-01', 'tasks', 'other-day'),
                                  ('2020-02-29', 'preferences', 'preference')]:
                with patch.object(time, 'time', return_value=stamp(day)):
                    m.save(cat, key, [key])
            before = self.path.read_bytes()
            self.assertEqual([h['key'] for h in m.on_this_day('2024-02-29', 'tasks')], ['old'])
            self.assertEqual([h['key'] for h in m.on_this_day('2028-02-29', 'tasks')], ['new', 'old'])
            self.assertEqual(m.on_this_day('2025-02-28'), [])
            with patch.object(time, 'time', return_value=stamp('2028-02-29')):
                self.assertEqual(m.on_this_day(), m.on_this_day('2028-02-29'))
            hits = m.on_this_day('2028-02-29', 'tasks')
            hits[0]['value'].append('changed')
            self.assertEqual(m.recall('tasks', 'new'), ['new'])
            self.assertEqual(self.path.read_bytes(), before)
            for day in ('2025-02-29', 'tomorrow', '20280229', True, 123):
                with self.assertRaises(ValueError):
                    m.on_this_day(day)
                self.assertEqual(self.path.read_bytes(), before)
            with self.assertRaises(ValueError):
                m.on_this_day('2028-02-29', 'bad')
            m.archive('tasks', 'new')
            self.assertEqual([h['key'] for h in m.on_this_day('2028-02-29', 'tasks')], ['old'])
            data = json.loads(m.export_json())
            data['_saved']['tasks'].pop('old')
            m.import_json(json.dumps(data))
            self.assertEqual(m.on_this_day('2028-02-29', 'tasks'), [])
            self.path.write_text('{', encoding='utf-8')
            with self.assertRaises(ValueError):
                m.on_this_day('2028-02-29')
            self.assertEqual(self.path.read_text(), '{')

        def test_v13_categories_empty_order_counts_and_detachment(self):
            m = self.memory
            empty = [{'category': c, 'count': 0} for c in sorted(CATEGORIES)]
            self.assertEqual(m.categories(), empty)
            self.assertFalse(self.path.exists())
            m.save('tasks', 'a', {'nested': [1]}, tags=[' Work '], importance=5)
            m.save('tasks', 'b', False)
            m.save('preferences', 'a', None)
            m.save('conversations', 'a', '')
            before = self.path.read_bytes()
            expected = [{'category': 'tasks', 'count': 2},
                        {'category': 'conversations', 'count': 1},
                        {'category': 'preferences', 'count': 1}]
            result = m.categories()
            self.assertEqual(result, expected)
            self.assertEqual({r['category']: r['count'] for r in result},
                             m.stats()['categories'])
            result[0]['count'] = 999
            result.append({'category': 'invented', 'count': 1})
            self.assertEqual(Memory(self.path).categories(), expected)
            self.assertEqual(self.path.read_bytes(), before)
            m.forget('tasks', 'b')
            self.assertEqual([r['category'] for r in m.categories()], sorted(CATEGORIES))

        def test_v13_categories_expiry_pin_archive_and_snapshot(self):
            m = self.memory
            with patch.object(time, 'time', return_value=1000):
                m.save('tasks', 'expired', 1, expires_in=10)
                m.save('tasks', 'pinned', 2, expires_in=10)
                m.pin('tasks', 'pinned')
                m.save('tasks', 'archived', 3)
                m.archive('tasks', 'archived')
                snapshot = m.export_json()
            with patch.object(time, 'time', return_value=1010):
                counts = {r['category']: r['count'] for r in m.categories()}
                self.assertEqual(counts, dict(conversations=0, preferences=0, tasks=1))
                self.assertNotIn('expired', m.recall('tasks'))
                other = Memory(self.path.parent / 'copy.json')
                other.import_json(snapshot)
                self.assertEqual(other.categories(), m.categories())
                m.unarchive('tasks', 'archived')
                self.assertEqual(m.categories()[0], {'category': 'tasks', 'count': 2})
                m.pin('tasks', 'pinned', False)
                self.assertEqual(m.categories()[0]['count'], 1)

        def test_v13_categories_legacy_partial_messy_and_dedupe(self):
            m = self.memory
            legacy = {cat: {} for cat in CATEGORIES}
            legacy['tasks'] = {'  Roman Urdu  ': {'note': [None, False, 'یاد']},
                               'same': {'note': [None, False, 'یاد']}}
            legacy['preferences'] = {'empty': []}
            m.import_json(json.dumps(legacy))
            before = self.path.read_bytes()
            self.assertEqual(m.categories()[0], {'category': 'tasks', 'count': 2})
            self.assertEqual(self.path.read_bytes(), before)
            self.assertEqual(m.dedupe('tasks'), 1)
            self.assertEqual(sum(r['count'] for r in m.categories()), 2)
            self.assertEqual(m.history('preferences', 'empty'), [])
            m.forget('tasks')
            m.forget('preferences')
            self.assertEqual(sum(r['count'] for r in m.categories()), 0)

        def test_v13_categories_corruption_and_io_failures(self):
            m = self.memory
            for raw in (b'', b'{', b'{"tasks":', b'{}',
                        b'{"tasks":{},"preferences":{},"conversations":[],"_saved":{}}'):
                self.path.write_bytes(raw)
                with self.subTest(raw=raw), self.assertRaises(ValueError):
                    m.categories()
                self.assertEqual(self.path.read_bytes(), raw)
            self.path.unlink()
            with patch.object(Path, 'open', side_effect=PermissionError('denied')):
                with self.assertRaises(PermissionError):
                    m.categories()
            with patch.object(time, 'time', return_value=1000):
                m.save('tasks', 'expired', 1, expires_in=10)
            before = self.path.read_bytes()
            with patch.object(time, 'time', return_value=1010), \
                    patch.object(os, 'replace', side_effect=OSError('disk full')):
                with self.assertRaises(OSError):
                    m.categories()
            self.assertEqual(self.path.read_bytes(), before)

        def test_v12_recent_order_limit_filter_and_detachment(self):
            m = self.memory
            self.assertEqual(m.recent(), [])
            for i in range(7):
                with patch.object(time, 'time', return_value=1000 + i):
                    m.save('tasks' if i % 2 else 'preferences', str(i), {'i': i})
            before = self.path.read_bytes()
            hits = m.recent()
            self.assertEqual([h['key'] for h in hits], ['6', '5', '4', '3', '2'])
            self.assertEqual([h['saved_at'] for h in hits], [1006, 1005, 1004, 1003, 1002])
            self.assertEqual([h['key'] for h in m.recent(10, 'tasks')], ['5', '3', '1'])
            self.assertEqual(m.recent(0), [])
            hits[0]['value']['i'] = -1
            self.assertEqual(Memory(self.path).recall('preferences', '6'), {'i': 6})
            self.assertEqual(self.path.read_bytes(), before)

        def test_v12_recent_save_metadata_archive_and_snapshot(self):
            m = self.memory
            with patch.object(time, 'time', return_value=1000):
                m.save('tasks', 'a', 1, expires_in=10)
                m.save('tasks', 'b', 2)
            with patch.object(time, 'time', return_value=1005):
                m.pin('tasks', 'a')
                m.link('tasks', 'a', 'tasks', 'b')
                m.archive('tasks', 'b')
            self.assertEqual(m.recent()[0]['saved_at'], 1000)
            self.assertEqual(len(m.recent()), 1)
            m.unarchive('tasks', 'b')
            self.assertEqual(m.recent()[1]['saved_at'], 1000)
            with patch.object(time, 'time', return_value=1006):
                m.save('tasks', 'b', 2)
            self.assertEqual(m.recent()[0]['key'], 'b')
            self.assertEqual(m.recent()[0]['saved_at'], 1006)
            snapshot = m.export_json()
            m.import_json(snapshot)
            self.assertEqual(m.recent()[0]['saved_at'], 1006)
            with patch.object(time, 'time', return_value=1010):
                self.assertEqual(len(m.recent()), 2)
                m.pin('tasks', 'a', False)
                self.assertEqual([h['key'] for h in m.recent()], ['b'])

        def test_v12_recent_legacy_messy_and_failures(self):
            m = self.memory
            legacy = {cat: {} for cat in CATEGORIES}
            legacy['tasks'] = {'old': {'nested': [1]}}
            m.import_json(json.dumps(legacy))
            self.assertIsNone(m.recent()[0]['saved_at'])
            before = self.path.read_bytes()
            for limit in (None, True, -1, 1.5, '5', [], {}):
                with self.subTest(limit=limit), self.assertRaises(ValueError):
                    m.recent(limit)
                self.assertEqual(self.path.read_bytes(), before)
            for cat in ('bad', '', [], {}):
                with self.assertRaises(ValueError):
                    m.recent(category=cat)
            for saved in (None, [], {'bad': {}}, {'tasks': []},
                          {'tasks': {'missing': 1}}, {'tasks': {'old': True}},
                          {'tasks': {'old': -1}}, {'tasks': {'old': 'today'}}):
                broken = dict(legacy, _saved=saved)
                with self.assertRaises(ValueError):
                    m.import_json(json.dumps(broken))
                self.assertEqual(self.path.read_bytes(), before)
            for raw in (b'', b'{', b'{"_saved":'):
                self.path.write_bytes(raw)
                with self.assertRaises(ValueError):
                    m.recent()
                self.assertEqual(self.path.read_bytes(), raw)
            self.path.write_bytes(before)
            with patch.object(Path, 'open', side_effect=PermissionError('denied')):
                with self.assertRaises(PermissionError):
                    m.recent()
            with patch.object(os, 'replace', side_effect=OSError('disk full')):
                with self.assertRaises(OSError):
                    m.save('tasks', 'new', 2)
            self.assertEqual(self.path.read_bytes(), before)

        def test_v11_exact_then_closest_and_default_contract(self):
            m = self.memory
            m.save('tasks', 'homework due', 'kal', importance=5)
            m.pin('tasks', 'homework due')
            m.save('tasks', 'homedai', 'exact')
            before = self.path.read_bytes()
            hits = m.recall('tasks', key='homedai', fuzzy=True)
            self.assertEqual([h['key'] for h in hits], ['homedai', 'homework due'])
            self.assertEqual([h['similarity'] for h in hits], [1.0, 0.5])
            self.assertEqual(m.recall('tasks', 'homedai'), 'exact')
            self.assertEqual(m.recall('tasks'), {'homework due': 'kal', 'homedai': 'exact'})
            with self.assertRaises(KeyError):
                m.recall('tasks', 'homewor')
            self.assertEqual(self.path.read_bytes(), before)

        def test_v11_roman_urdu_messy_keyword_and_tags(self):
            m = self.memory
            m.save('tasks', 'Kal dawa lena', {'note': 'Ammi ko dawa deni hai'}, tags=[' Ghar '])
            m.save('tasks', 'kal dawat', 2, tags=['work'])
            hits = m.recall('tasks', keyword='  DAWA   DENI HAI  ', tags=['ghar'], fuzzy=True)
            self.assertEqual(len(hits), 1)
            self.assertEqual(hits[0]['key'], 'Kal dawa lena')
            self.assertEqual(hits[0]['similarity'], 1.0)
            hits = m.recall('tasks', key='kal dawa lenaa', fuzzy=True)
            self.assertEqual(hits[0]['key'], 'Kal dawa lena')
            self.assertGreater(hits[0]['similarity'], 0.9)
            self.assertEqual(m.recall('tasks', key='kal dawa lenaa', tags=['missing'], fuzzy=True), [])
            hits[0]['value']['note'] = 'changed'
            self.assertEqual(m.recall('tasks', 'Kal dawa lena')['note'], 'Ammi ko dawa deni hai')

        def test_v11_closest_before_pin_and_stable_ties(self):
            m = self.memory
            m.save('tasks', 'planer', 1)
            m.save('tasks', 'planner', 2)
            m.save('tasks', 'planet', 3, importance=5)
            m.pin('tasks', 'planet')
            hits = m.recall('tasks', key='planer', fuzzy=True)
            self.assertEqual(hits[0]['key'], 'planer')
            self.assertEqual(hits[1]['key'], 'planner')
            self.assertEqual(hits[2]['key'], 'planet')
            self.assertEqual(m.recall('tasks', key='planer', fuzzy=True, min_score=1), [hits[0]])
            m.save('preferences', 'planer', False)
            grouped = m.recall(keyword='planer', fuzzy=True)
            self.assertEqual([h['category'] for h in grouped[:2]], ['preferences', 'tasks'])
            self.assertIs(grouped[0]['value'], False)

        def test_v11_expiry_archive_history_and_snapshot(self):
            m = self.memory
            with patch.object(time, 'time', return_value=1000):
                m.save('tasks', 'homework due', 0, expires_in=10)
                m.save('tasks', 'homework done', None)
                m.archive('tasks', 'homework done')
                snapshot = m.export_json()
                history = m.history('tasks', 'homework due')
                self.assertEqual(len(m.recall('tasks', key='homedai', fuzzy=True)), 1)
                self.assertEqual(m.history('tasks', 'homework due'), history)
                other = Memory(self.path.with_name('copy.json'))
                other.import_json(snapshot)
                self.assertEqual(other.recall('tasks', key='homedai', fuzzy=True)[0]['value'], 0)
            with patch.object(time, 'time', return_value=1010):
                self.assertEqual(m.recall('tasks', key='homedai', fuzzy=True), [])
                self.assertEqual(other.recall('tasks', key='homedai', fuzzy=True), [])

        def test_v11_empty_partial_unrelated_and_unicode(self):
            m = self.memory
            self.assertEqual(m.recall('tasks', key='adhura', fuzzy=True), [])
            m.save('tasks', 'homework due', 1)
            self.assertEqual(m.recall('tasks', key='zzzzzzz', fuzzy=True), [])
            self.assertEqual(m.recall('tasks', keyword='home', fuzzy=True)[0]['similarity'], 1.0)
            self.assertEqual(m.recall('tasks', keyword='home'), {'homework due': 1})
            self.assertEqual(_edit_similarity('kitten', 'sitting'), 1 - 3 / 7)
            self.assertEqual(_edit_similarity('', ''), 1.0)
            self.assertEqual(_edit_similarity('abc', ''), 0.0)
            m.save('preferences', 'زبان اردو', 'اردو')
            self.assertEqual(m.recall('preferences', key='زبان ارد', fuzzy=True)[0]['key'], 'زبان اردو')

        def test_v11_invalid_requests_are_non_destructive(self):
            m = self.memory
            m.save('tasks', 'keep', 1)
            before = self.path.read_bytes()
            bad = [dict(), dict(key='keep', keyword='keep'), dict(key=''),
                   dict(key='ab'), dict(key='x' * 129), dict(keyword=7),
                   dict(key='keep', min_score=True), dict(key='keep', min_score=0.49),
                   dict(key='keep', min_score=1.01), dict(key='keep', min_score='0.5'),
                   dict(key='keep', min_score=float('nan')),
                   dict(key='keep', min_score=float('inf')),
                   dict(key='keep', min_score=10 ** 400)]
            for fields in bad:
                with self.subTest(fields=fields), self.assertRaises(ValueError):
                    m.recall('tasks', fuzzy=True, **fields)
                self.assertEqual(self.path.read_bytes(), before)
            with self.assertRaises(ValueError):
                m.recall('tasks', key='keep', fuzzy='yes')
            with self.assertRaises(ValueError):
                m.recall('unknown', key='keep', fuzzy=True)

        def test_v11_corrupt_and_io_failures(self):
            self.path.write_text('{"tasks":', encoding='utf-8')
            before = self.path.read_bytes()
            with self.assertRaises(ValueError):
                self.memory.recall('tasks', key='homework', fuzzy=True)
            self.assertEqual(self.path.read_bytes(), before)
            self.path.unlink()
            with patch.object(Path, 'open', side_effect=PermissionError('denied')):
                with self.assertRaises(PermissionError):
                    self.memory.recall('tasks', key='homework', fuzzy=True)

        def test_v10_history_normal_restart_and_snapshot(self):
            m = self.memory
            with patch.object(time, 'time', return_value=1000):
                self.assertIsNone(m.log('tasks', 'plan', {'step': 1}, tags=[' Work ']))
            with patch.object(time, 'time', return_value=1010):
                m.save('tasks', 'plan', {'step': 2}, importance=4)
                m.pin('tasks', 'plan')
            events = m.history('tasks', 'plan')
            self.assertEqual([e['at'] for e in events], [1000, 1010, 1010])
            self.assertEqual([e['action'] for e in events], ['created', 'updated', 'updated'])
            self.assertEqual(events[0]['state']['value'], {'step': 1})
            self.assertTrue(events[-1]['state']['pinned'])
            events[0]['state']['value']['step'] = 99
            self.assertEqual(Memory(self.path).history('tasks', 'plan')[0]['state']['value'],
                             {'step': 1})
            before = self.path.read_bytes()
            m.pin('tasks', 'plan')
            self.assertEqual(self.path.read_bytes(), before)
            other = Memory(self.path.parent / 'copy.json')
            other.import_json(m.export_json())
            self.assertEqual(other.history('tasks', 'plan'), m.history('tasks', 'plan'))
            with patch.object(time, 'time', return_value=900):
                m.log('tasks', 'plan', False)
                m.log('tasks', 'plan', 0)
            self.assertEqual(len(m.history('tasks', 'plan')), 5)
            self.assertEqual(m.history('tasks', 'plan')[-1]['at'], 1010)

        def test_v10_legacy_archive_links_forget_and_expiry(self):
            m = self.memory
            legacy = {cat: {} for cat in CATEGORIES}
            legacy['tasks']['legacy'] = 1
            m.import_json(json.dumps(legacy))
            self.assertEqual(m.history('tasks', 'legacy'), [])
            m.log('tasks', 'legacy', 2)
            self.assertEqual(m.history('tasks', 'legacy')[0]['action'], 'updated')
            m.save('preferences', 'peer', 3)
            m.link('tasks', 'legacy', 'preferences', 'peer')
            self.assertTrue(m.history('tasks', 'legacy')[-1]['state']['links'])
            m.archive('tasks', 'legacy')
            self.assertEqual(m.history('tasks', 'legacy', archived=True)[-1]['action'], 'archived')
            m.unarchive('tasks', 'legacy')
            self.assertEqual(m.history('tasks', 'legacy')[-1]['action'], 'unarchived')
            m.forget('tasks', 'legacy')
            with self.assertRaises(KeyError):
                m.history('tasks', 'legacy')
            with patch.object(time, 'time', return_value=1000):
                m.log('tasks', 'short', 'soon', expires_in=10)
            with patch.object(time, 'time', return_value=1010):
                with self.assertRaises(KeyError):
                    m.history('tasks', 'short')
            self.assertNotIn('short', json.loads(m.export_json()).get('_history', {}).get('tasks', {}))

        def test_v10_messy_incomplete_and_invalid_snapshots(self):
            m = self.memory
            m.log('tasks', 'keep', 1)
            before = self.path.read_bytes()
            for call in (lambda: m.log('bad', 'keep', 2),
                         lambda: m.log('tasks', '', 2),
                         lambda: m.log('tasks', 'keep', {1, 2}),
                         lambda: m.history('tasks', None),
                         lambda: m.history('tasks', 'keep', archived=1)):
                with self.assertRaises(ValueError):
                    call()
                self.assertEqual(self.path.read_bytes(), before)
            for malformed in (None, [], {'bad': {}}, {'tasks': []},
                              {'tasks': {'missing': []}}, {'tasks': {'keep': []}},
                              {'tasks': {'keep': [{}]}},
                              {'tasks': {'keep': [dict(at=True, action='created', state={})]}}):
                data = json.loads(before)
                data['_history'] = malformed
                with self.subTest(malformed=malformed), self.assertRaises(ValueError):
                    m.import_json(json.dumps(data))
                self.assertEqual(self.path.read_bytes(), before)
            for field, value in [('at', -1), ('action', 'unknown'), ('state', None)]:
                data = json.loads(before)
                data['_history']['tasks']['keep'][0][field] = value
                with self.assertRaises(ValueError):
                    m.import_json(json.dumps(data))
                self.assertEqual(self.path.read_bytes(), before)
            for raw in (b'', b'{', b'{"_history":'):
                self.path.write_bytes(raw)
                for call in (lambda: m.log('tasks', 'keep', 2),
                             lambda: m.history('tasks', 'keep')):
                    with self.assertRaises(ValueError):
                        call()
                    self.assertEqual(self.path.read_bytes(), raw)

        def test_v10_failed_writes_and_history_limit_are_atomic(self):
            m = self.memory
            m.log('tasks', 'keep', 'first')
            before = self.path.read_bytes()
            with patch.object(os, 'replace', side_effect=OSError('disk full')):
                with self.assertRaises(OSError):
                    m.log('tasks', 'keep', 'second')
            self.assertEqual(self.path.read_bytes(), before)
            with patch.dict(globals(), MAX_STORE_BYTES=len(before)):
                with self.assertRaises(ValueError):
                    m.log('tasks', 'keep', 'second')
            self.assertEqual(self.path.read_bytes(), before)
            self.assertEqual(list(self.path.parent.iterdir()), [self.path])
            self.assertEqual(len(m.history('tasks', 'keep')), 1)

        def test_v9_links_normal_restart_snapshot_and_ranking(self):
            m = self.memory
            m.save('tasks', 'root', 'release')
            for key, score in [('low', 1), ('high', 5), ('tie', 5), ('pin', 1)]:
                m.save('preferences', key, key, importance=score, tags=[' Work '])
                self.assertIsNone(m.link('tasks', 'root', 'preferences', key))
            m.pin('preferences', 'pin')
            expected = ['pin', 'high', 'tie', 'low']
            self.assertEqual(list(m.related('tasks', 'root')['preferences']), expected)
            self.assertEqual(m.related('preferences', 'low')['tasks'], {'root': 'release'})
            before = self.path.read_bytes()
            m.link('preferences', 'low', 'tasks', 'root')
            self.assertEqual(self.path.read_bytes(), before)
            self.assertEqual(Memory(self.path).related('tasks', 'root'), m.related('tasks', 'root'))
            exported = m.export_json()
            self.assertEqual(m.import_json(exported), 5)
            self.assertEqual(list(m.related('tasks', 'root')['preferences']), expected)
            result = m.related('tasks', 'root')
            result['preferences'].clear()
            self.assertEqual(len(m.related('tasks', 'root')['preferences']), 4)
            self.assertEqual(m.recall('preferences', tags=['work'])['low'], 'low')

        def test_v9_invalid_missing_and_self_links_preserve_bytes(self):
            m = self.memory
            m.save('tasks', 'keep', 1)
            before = self.path.read_bytes()
            for args in [('bad', 'keep', 'tasks', 'keep'),
                         ('tasks', '', 'tasks', 'keep'),
                         ('tasks', 'keep', [], 'keep'),
                         ('tasks', 'keep', 'tasks', None),
                         ('tasks', 'keep', 'tasks', 'keep')]:
                with self.subTest(args=args), self.assertRaises(ValueError):
                    m.link(*args)
                self.assertEqual(self.path.read_bytes(), before)
            for operation in (lambda: m.link('tasks', 'keep', 'tasks', 'missing'),
                              lambda: m.related('tasks', 'missing')):
                with self.assertRaises(KeyError):
                    operation()
                self.assertEqual(self.path.read_bytes(), before)
            for cat, key in [('bad', 'keep'), ('tasks', ''), ('tasks', None)]:
                with self.assertRaises(ValueError):
                    m.related(cat, key)
            self.assertEqual(m.related('tasks', 'keep'), {c: {} for c in CATEGORIES})

        def test_v9_save_and_dedupe_redirect_relationships(self):
            m = self.memory
            for key, value in [('a', 'same'), ('b', 'different'), ('c', 'third')]:
                m.save('tasks', key, value)
            m.link('tasks', 'a', 'tasks', 'b')
            m.link('tasks', 'a', 'tasks', 'c')
            m.link('tasks', 'b', 'tasks', 'c')
            m.save('tasks', 'b', 'same')
            self.assertEqual(m.recall('tasks'), {'b': 'same', 'c': 'third'})
            self.assertEqual(m.related('tasks', 'b')['tasks'], {'c': 'third'})
            self.assertEqual(len(json.loads(m.export_json())['_links']), 1)
            data = json.loads(m.export_json())
            data['tasks']['d'] = 'same'
            data['_links'].append([['tasks', 'c'], ['tasks', 'd']])
            m.import_json(json.dumps(data))
            self.assertEqual(m.dedupe(), 1)
            self.assertEqual(m.related('tasks', 'c')['tasks'], {'b': 'same'})
            m.save('tasks', 'b', 'changed')
            self.assertEqual(m.related('tasks', 'c')['tasks'], {'b': 'changed'})

        def test_v9_cleanup_expiry_pin_archive_and_forget(self):
            m = self.memory
            with patch.object(time, 'time', return_value=1000):
                m.save('tasks', 'a', 'alpha')
                m.save('tasks', 'b', 'beta', expires_in=10)
                m.link('tasks', 'a', 'tasks', 'b')
                m.pin('tasks', 'b')
            with patch.object(time, 'time', return_value=1010):
                self.assertEqual(m.related('tasks', 'a')['tasks'], {'b': 'beta'})
                m.pin('tasks', 'b', False)
                self.assertEqual(m.related('tasks', 'a')['tasks'], {})
                with self.assertRaises(KeyError):
                    m.related('tasks', 'b')
            m.save('tasks', 'b', 'beta')
            m.link('tasks', 'a', 'tasks', 'b')
            m.archive('tasks', 'b')
            self.assertEqual(m.related('tasks', 'a')['tasks'], {})
            with self.assertRaises(KeyError):
                m.link('tasks', 'a', 'tasks', 'b')
            m.unarchive('tasks', 'b')
            self.assertEqual(m.related('tasks', 'b')['tasks'], {})
            m.link('tasks', 'a', 'tasks', 'b')
            self.assertEqual(m.forget(keyword='beta'), 1)
            self.assertEqual(m.related('tasks', 'a')['tasks'], {})
            self.assertNotIn('_links', json.loads(m.export_json()))

        def test_v9_messy_incomplete_snapshots_and_corruption(self):
            m = self.memory
            m.save('tasks', 'a', 1)
            m.save('tasks', 'b', 2)
            m.link('tasks', 'a', 'tasks', 'b')
            before = self.path.read_bytes()
            malformed = [None, {}, [None], [[]], [[['tasks', 'a']]],
                         [[['bad', 'a'], ['tasks', 'b']]],
                         [[['tasks', 'missing'], ['tasks', 'b']]],
                         [[['tasks', None], ['tasks', 'b']]],
                         [[['tasks', 'b'], ['tasks', 'a']]],
                         [[['tasks', 'a'], ['tasks', 'a']]],
                         [[['tasks', 'a'], ['tasks', 'b']]] * 2]
            for links in malformed:
                data = json.loads(before)
                data['_links'] = links
                with self.subTest(links=links), self.assertRaises(ValueError):
                    m.import_json(json.dumps(data))
                self.assertEqual(self.path.read_bytes(), before)
            legacy = json.loads(before)
            del legacy['_links']
            m.import_json(json.dumps(legacy))
            self.assertEqual(m.related('tasks', 'a')['tasks'], {})
            for raw in (b'{', b'{}', b'{"_links":', b''):
                self.path.write_bytes(raw)
                for operation in (lambda: m.link('tasks', 'a', 'tasks', 'b'),
                                  lambda: m.related('tasks', 'a')):
                    with self.assertRaises(ValueError):
                        operation()
                    self.assertEqual(self.path.read_bytes(), raw)

        def test_v9_failed_writes_and_limits_are_atomic(self):
            m = self.memory
            m.save('tasks', 'a', 1)
            m.save('tasks', 'b', 2)
            before = self.path.read_bytes()
            with patch.object(os, 'replace', side_effect=OSError('disk failure')):
                with self.assertRaises(OSError):
                    m.link('tasks', 'a', 'tasks', 'b')
            self.assertEqual(self.path.read_bytes(), before)
            with patch.dict(globals(), MAX_STORE_BYTES=len(before)):
                with self.assertRaises(ValueError):
                    m.link('tasks', 'a', 'tasks', 'b')
            self.assertEqual(self.path.read_bytes(), before)
            m.link('tasks', 'a', 'tasks', 'b')
            before = self.path.read_bytes()
            for operation in (lambda: m.save('tasks', 'b', 1),
                              lambda: m.archive('tasks', 'a'),
                              lambda: m.forget('tasks', 'a')):
                with patch.object(os, 'replace', side_effect=OSError('disk failure')):
                    with self.assertRaises(OSError):
                        operation()
                self.assertEqual(self.path.read_bytes(), before)
            self.assertEqual(list(self.path.parent.iterdir()), [self.path])

        def test_v8_save_merges_key_value_metadata_and_restart(self):
            self.memory.save('tasks', 'first', {'a': [1, False], 'b': 'हिंदी'},
                             tags=[' Work '], importance=5)
            self.memory.pin('tasks', 'first')
            self.memory.save('tasks', 'second', {'b': 'हिंदी', 'a': [1, False]},
                             tags=['HOME', 'work'], importance=2)
            self.assertEqual(self.memory.stats()['total'], 1)
            self.assertEqual(list(self.memory.recall('tasks')), ['second'])
            with self.assertRaises(KeyError):
                self.memory.recall('tasks', 'first')
            self.memory.save('tasks', 'second', 'latest', tags=['new'])
            other = Memory(self.path)
            self.assertEqual(other.recall('tasks', 'second', tags=['home', 'work', 'new']), 'latest')
            data = json.loads(other.export_json())
            self.assertEqual(data['_importance']['tasks']['second'], 5)
            self.assertTrue(data['_pinned']['tasks']['second'])
            self.assertEqual(other.dedupe(), 0)
            other.archive('tasks', 'second')
            other.save('tasks', 'live', 'latest')
            self.assertEqual(other.dedupe(), 0)
            other.unarchive('tasks', 'second')
            self.assertEqual(other.dedupe(), 1)
            self.assertEqual(other.stats()['total'], 1)
            self.assertIs(other.forget('tasks', 'live'), True)

        def test_v8_dedupe_import_metadata_expiry_and_scope(self):
            data = {cat: {} for cat in CATEGORIES}
            data['tasks'] = {'first': {'b': 2, 'a': 1}, 'second': {'a': 1, 'b': 2},
                             'third': {'a': 1, 'b': 2}, 'bool': True, 'int': 1,
                             'float': 1.0, 'text': '1', 'list': [1]}
            data['preferences'] = {'a': 7, 'b': 7}
            data['_tags'] = {'tasks': {'first': ['work'], 'second': ['home']}}
            data['_importance'] = {'tasks': {'second': 5}}
            data['_pinned'] = {'tasks': {'second': True}}
            data['_expires'] = {'tasks': {'first': 1010, 'second': 1020, 'third': 1030}}
            with patch.object(time, 'time', return_value=1000):
                self.assertEqual(self.memory.import_json(json.dumps(data)), 10)
                self.assertEqual(self.memory.dedupe('tasks'), 2)
                snapshot = json.loads(self.memory.export_json())
                self.assertEqual(snapshot['_expires']['tasks']['first'], 1030)
                self.assertEqual(snapshot['_tags']['tasks']['first'], ['work', 'home'])
                self.assertEqual(snapshot['_importance']['tasks']['first'], 5)
                self.assertTrue(snapshot['_pinned']['tasks']['first'])
                self.assertEqual(self.memory.dedupe(), 1)
                self.assertEqual(self.memory.dedupe(), 0)
                self.assertEqual(self.memory.stats()['total'], 7)
                other = Memory(self.path.with_name('copy.json'))
                other.import_json(self.memory.export_json())
                self.assertEqual(other.export_json(), self.memory.export_json())
            with patch.object(time, 'time', return_value=1030):
                self.assertEqual(self.memory.stats()['total'], 7)
                self.memory.pin('tasks', 'first', False)
                self.assertEqual(self.memory.stats()['expired'], 1)

        def test_v8_messy_partial_and_failed_merges(self):
            data = {cat: {} for cat in CATEGORIES}
            data['tasks'] = {'a': 'same', 'b': 'same'}
            self.memory.import_json(json.dumps(data))
            before = self.path.read_bytes()
            for operation in (lambda: self.memory.dedupe(),
                              lambda: self.memory.save('tasks', 'c', 'same')):
                with patch.object(os, 'replace', side_effect=OSError('disk failure')):
                    with self.assertRaises(OSError):
                        operation()
                self.assertEqual(self.path.read_bytes(), before)
                self.assertEqual(list(self.path.parent.iterdir()), [self.path])
            with self.assertRaises(ValueError):
                self.memory.dedupe('unknown')
            self.assertEqual(self.path.read_bytes(), before)
            data['_tags'] = {'tasks': {'a': ['a' + str(i) for i in range(32)], 'b': ['extra']}}
            self.memory.import_json(json.dumps(data))
            before = self.path.read_bytes()
            for operation in (lambda: self.memory.dedupe(),
                              lambda: self.memory.save('tasks', 'a', 'same', tags=['more'])):
                with self.assertRaises(ValueError):
                    operation()
                self.assertEqual(self.path.read_bytes(), before)
            for raw in (b'{', b'{}', b'{"tasks":', b''):
                self.path.write_bytes(raw)
                with self.assertRaises(ValueError):
                    self.memory.dedupe()
                self.assertEqual(self.path.read_bytes(), raw)

        def test_v8_indefinite_expired_and_empty(self):
            self.assertEqual(self.memory.dedupe(), 0)
            self.assertFalse(self.path.exists())
            data = {cat: {} for cat in CATEGORIES}
            data['tasks'] = {'a': 'same', 'b': 'same', 'gone': 'same'}
            data['_expires'] = {'tasks': {'a': 1010, 'gone': 999}}
            with patch.object(time, 'time', return_value=1000):
                self.assertEqual(self.memory.import_json(json.dumps(data)), 2)
                self.assertEqual(self.memory.dedupe(), 1)
                self.assertNotIn('_expires', json.loads(self.memory.export_json()))
            with patch.object(time, 'time', return_value=2000):
                self.assertEqual(self.memory.recall('tasks'), {'a': 'same'})

        def test_v7_archive_normal_messy_restart_and_snapshot(self):
            for cat in CATEGORIES:
                self.memory.save(cat, ' काम ', {'note': ['Plan', None, True]},
                                 tags=[' WORK ', 'work', 'हिंदी'], importance=5)
                self.memory.pin(cat, ' काम ')
                self.assertIsNone(self.memory.archive(cat, ' काम '))
                with self.assertRaises(KeyError):
                    self.memory.recall(cat, ' काम ')
            self.assertEqual(self.memory.recall(keyword='plan', tags=['work']),
                             dict.fromkeys(CATEGORIES, {}))
            self.assertEqual(self.memory.stats()['total'], 0)
            snapshot = self.memory.export_json()
            other = Memory(self.path.with_name('copy.json'))
            self.assertEqual(other.import_json(snapshot), 0)
            self.assertEqual(other.export_json(), snapshot)
            for cat in CATEGORIES:
                self.assertEqual(self.memory.forget(cat), 0)
                with self.assertRaises(KeyError):
                    self.memory.pin(cat, ' काम ')
                self.assertIsNone(other.unarchive(cat, ' काम '))
                self.assertEqual(other.recall(cat, tags=['हिंदी', 'work']),
                                 {' काम ': {'note': ['Plan', None, True]}})
                data = json.loads(other.export_json())
                self.assertIs(data['_pinned'][cat][' काम '], True)
                self.assertEqual(data['_importance'][cat][' काम '], 5)
            self.assertNotIn('_archive', json.loads(other.export_json()))
            self.assertEqual(other.stats()['total'], 3)
            self.assertEqual(Memory(other.path).recall(), other.recall())

        def test_v7_archive_expiry_and_pins(self):
            with patch.object(time, 'time', return_value=1000):
                for key in ('plain', 'pinned'):
                    self.memory.save('tasks', key, key, expires_in=10)
                self.memory.pin('tasks', 'pinned')
                self.memory.archive('tasks', 'plain')
                self.memory.archive('tasks', 'pinned')
            with patch.object(time, 'time', return_value=1010):
                self.assertEqual(self.memory.stats()['expired'], 0)
                archived = json.loads(self.memory.export_json())['_archive']
                self.assertEqual(archived['_expires']['tasks']['plain'], 1010)
                self.memory.unarchive('tasks', 'plain')
                self.assertEqual(self.memory.stats()['expired'], 1)
                self.memory.unarchive('tasks', 'pinned')
                self.assertEqual(self.memory.recall('tasks'), {'pinned': 'pinned'})
                self.memory.pin('tasks', 'pinned', False)
                self.assertEqual(self.memory.recall('tasks'), {})
                with self.assertRaises(KeyError):
                    self.memory.archive('tasks', 'plain')

        def test_v7_archive_collision_preserves_both_records(self):
            self.memory.save('tasks', 'k', 'old', tags=['old'], importance=4)
            self.memory.archive('tasks', 'k')
            self.memory.save('tasks', 'k', 'new')
            before = self.path.read_bytes()
            for method in (self.memory.archive, self.memory.unarchive):
                with self.assertRaises(ValueError):
                    method('tasks', 'k')
                self.assertEqual(self.path.read_bytes(), before)
            self.assertIs(self.memory.forget('tasks', 'k'), True)
            self.memory.unarchive('tasks', 'k')
            self.assertEqual(self.memory.recall('tasks', tags=['old']), {'k': 'old'})
            self.assertEqual(self.memory.stats()['importance'][4], 1)

        def test_v7_archive_bad_inputs_missing_and_legacy(self):
            for method in (self.memory.archive, self.memory.unarchive):
                with self.assertRaises(KeyError):
                    method('tasks', 'missing')
                self.assertFalse(self.path.exists())
                for cat, key in [('bad', 'k'), ('tasks', ''), ('tasks', None),
                                 ('tasks', 'x' * (MAX_KEY_LENGTH + 1))]:
                    with self.assertRaises(ValueError):
                        method(cat, key)
                self.assertFalse(self.path.exists())
            self.path.write_text(json.dumps({cat: {'k': 1} for cat in CATEGORIES}),
                                 encoding='utf-8')
            self.memory.archive('tasks', 'k')
            self.memory.unarchive('tasks', 'k')
            self.assertEqual(self.memory.recall('tasks', 'k'), 1)

        def test_v7_archive_incomplete_corrupt_snapshots(self):
            self.memory.save('tasks', 'keep', 1)
            before = self.path.read_bytes()
            empty = {cat: {} for cat in CATEGORIES}
            malformed = [None, [], {}, {'tasks': {}},
                         dict(empty, _archive=empty),
                         dict(empty, _pinned={'tasks': {'missing': True}}),
                         dict(empty, tasks={'k': 1}, _tags={'tasks': {'k': [' WORK ']}})]
            for archive in malformed:
                data = json.loads(before)
                data['_archive'] = archive
                with self.subTest(archive=archive), self.assertRaises(ValueError):
                    self.memory.import_json(json.dumps(data))
                self.assertEqual(self.path.read_bytes(), before)
            for raw in (b'{"_archive":', b'not json', b''):
                self.path.write_bytes(raw)
                for method in (self.memory.archive, self.memory.unarchive):
                    with self.assertRaises(ValueError):
                        method('tasks', 'keep')
                    self.assertEqual(self.path.read_bytes(), raw)

        def test_v7_archive_atomic_move_failures(self):
            self.memory.save('tasks', 'keep', {'v': 1}, tags=['work'], importance=3)
            self.memory.pin('tasks', 'keep')
            for method in (self.memory.archive, self.memory.unarchive):
                before = self.path.read_bytes()
                with patch.object(os, 'replace', side_effect=OSError('disk failure')):
                    with self.assertRaises(OSError):
                        method('tasks', 'keep')
                self.assertEqual(self.path.read_bytes(), before)
                self.assertEqual(list(self.path.parent.iterdir()), [self.path])
                method('tasks', 'keep')
            self.assertEqual(self.memory.recall('tasks', 'keep'), {'v': 1})

        def test_v7_archive_shared_limits_and_no_data_loss(self):
            data = {cat: {} for cat in CATEGORIES}
            data['tasks'] = {str(i): i for i in range(MAX_RECORDS)}
            self.memory.import_json(json.dumps(data))
            self.memory.archive('tasks', '0')
            before = self.path.read_bytes()
            with self.assertRaises(ValueError):
                self.memory.save('preferences', 'extra', 1)
            self.assertEqual(self.path.read_bytes(), before)
            self.memory.unarchive('tasks', '0')
            self.assertEqual(self.memory.stats()['total'], MAX_RECORDS)
            self.assertEqual(self.memory.recall('tasks', '0'), 0)

        def test_v6_pin_rank_filters_restart_and_replacement(self):
            for cat in CATEGORIES:
                for key, score in [('high', 5), ('first', 1), ('second', 1)]:
                    self.memory.save(cat, key, 'Plan हिंदी' if key == 'first' else 'Plan ' + key, tags=[' Work '],
                                     importance=score)
                self.assertIsNone(self.memory.pin(cat, 'first'))
                self.memory.pin(cat, 'second')
            other = Memory(self.path)
            for cat in CATEGORIES:
                self.assertEqual(list(other.recall(cat)), ['first', 'second', 'high'])
                self.assertEqual(list(other.recall(cat, keyword='PLAN', tags=['work'])),
                                 ['first', 'second', 'high'])
                self.assertEqual(other.recall(cat, 'first'), 'Plan हिंदी')
                with self.assertRaises(KeyError):
                    other.recall(cat, 'first', tags=['absent'])
                other.save(cat, 'first', 'replacement', importance=5)
                self.assertEqual(list(other.recall(cat)), ['first', 'second', 'high'])
                other.pin(cat, 'first', False)
                self.assertEqual(list(other.recall(cat)), ['second', 'high', 'first'])
            self.assertEqual(list(other.recall()), list(CATEGORIES))

        def test_v6_pin_expiry_import_stats_and_forget(self):
            with patch.object(time, 'time', return_value=1000):
                for key in ('keep', 'gone'):
                    self.memory.save('tasks', key, 'Plan' if key == 'keep' else 'Plan gone', tags=['work'],
                                     importance=4, expires_in=10)
                self.memory.pin('tasks', 'keep')
                snapshot = self.memory.export_json()
            with patch.object(time, 'time', return_value=1010):
                result = self.memory.stats()
                self.assertEqual((result['total'], result['expired']), (1, 1))
                self.assertEqual(result['tags'], {'work': 1})
                self.assertEqual(result['importance'][4], 1)
                other = Memory(self.path.with_name('copy.json'))
                self.assertEqual(other.import_json(snapshot), 1)
                self.assertEqual(other.recall('tasks'), {'keep': 'Plan'})
                self.assertEqual(json.loads(other.export_json())['_pinned'],
                                 {'tasks': {'keep': True}})
                other.pin('tasks', 'keep', False)
                self.assertEqual(other.stats()['expired'], 1)
                self.assertEqual(other.recall('tasks'), {})
                self.assertEqual(self.memory.forget(keyword='plan'), 1)
                self.assertNotIn('_pinned', json.loads(self.memory.export_json()))
                with self.assertRaises(KeyError):
                    self.memory.pin('tasks', 'gone')

        def test_v6_pin_invalid_and_incomplete_preserve_bytes(self):
            self.memory.save('tasks', 'keep', 1)
            before = self.path.read_bytes()
            for args in [('unknown', 'keep', True), ('tasks', ' ', True),
                         ('tasks', 'keep', 1), ('tasks', 'keep', None),
                         ('tasks', 'keep', 'true'), ('tasks', 'keep', [])]:
                with self.subTest(args=args), self.assertRaises(ValueError):
                    self.memory.pin(*args)
                self.assertEqual(self.path.read_bytes(), before)
            with self.assertRaises(KeyError):
                self.memory.pin('tasks', 'missing')
            self.assertEqual(self.path.read_bytes(), before)
            for pins in (None, [], {'other': {}}, {'tasks': []},
                         {'tasks': {'missing': True}}, {'tasks': {'keep': 1}},
                         {'tasks': {'keep': False}}, {'tasks': {'keep': 'yes'}}):
                data = json.loads(before)
                data['_pinned'] = pins
                with self.subTest(pins=pins), self.assertRaises(ValueError):
                    self.memory.import_json(json.dumps(data))
                self.assertEqual(self.path.read_bytes(), before)
            broken = b'{"tasks":{},"_pinned":'
            self.path.write_bytes(broken)
            with self.assertRaises(ValueError):
                self.memory.pin('tasks', 'keep')
            self.assertEqual(self.path.read_bytes(), broken)

        def test_v6_pin_atomic_failures_and_explicit_delete(self):
            self.memory.save('tasks', 'keep', 1)
            for pinned in (True, False):
                if not pinned:
                    self.memory.pin('tasks', 'keep')
                before = self.path.read_bytes()
                with patch.object(os, 'replace', side_effect=OSError('disk failure')):
                    with self.assertRaises(OSError):
                        self.memory.pin('tasks', 'keep', pinned)
                self.assertEqual(self.path.read_bytes(), before)
                self.assertEqual(list(self.path.parent.iterdir()), [self.path])
            self.assertIs(self.memory.forget('tasks', 'keep'), True)
            self.assertNotIn('_pinned', json.loads(self.memory.export_json()))

        def test_v5_stats_empty_legacy_and_detached(self):
            expected = {'total': 0, 'categories': dict.fromkeys(CATEGORIES, 0),
                        'tags': {}, 'importance': dict.fromkeys(range(1, 6), 0),
                        'expired': 0}
            self.assertEqual(self.memory.stats(), expected)
            self.assertFalse(self.path.exists())
            data = {cat: {} for cat in CATEGORIES}
            data['tasks']['old'] = {'nested': [None, True, 'हिंदी']}
            self.path.write_text(json.dumps(data), encoding='utf-8')
            before = self.path.read_bytes()
            result = self.memory.stats()
            self.assertEqual(result['total'], 1)
            self.assertEqual(result['categories'], dict(preferences=0, conversations=0, tasks=1))
            self.assertEqual(result['importance'], {1: 1, 2: 0, 3: 0, 4: 0, 5: 0})
            result['categories']['tasks'] = 100
            self.assertEqual(self.memory.stats()['categories']['tasks'], 1)
            self.assertEqual(self.path.read_bytes(), before)

        def test_v5_stats_messy_tags_and_roundtrip(self):
            for score in range(1, 6):
                self.memory.save(CATEGORIES[(score - 1) % 3], str(score),
                                 [score, {'text': 'Plan'}], importance=score,
                                 tags=[' Work ', 'WORK', 'हिंदी'])
            before = self.path.read_bytes()
            result = self.memory.stats()
            self.assertEqual(result, {'total': 5,
                'categories': dict(preferences=2, conversations=2, tasks=1),
                'tags': {'work': 5, 'हिंदी': 5},
                'importance': dict.fromkeys(range(1, 6), 1), 'expired': 0})
            self.assertEqual(self.path.read_bytes(), before)
            other = Memory(self.path.with_name('copy.json'))
            other.import_json(self.memory.export_json())
            self.assertEqual(other.stats(), result)
            self.memory.save('preferences', '1', 'replacement')
            self.assertEqual(self.memory.stats()['tags']['work'], 5)
            self.memory.forget('tasks')
            self.assertEqual(self.memory.stats()['importance'][3], 0)
            self.assertEqual(self.memory.recall('conversations', keyword='plan',
                                              tags=['work']),
                             {'5': [5, {'text': 'Plan'}], '2': [2, {'text': 'Plan'}]})

        def test_v5_stats_expiry_boundary_and_restart(self):
            with patch.object(time, 'time', return_value=1000):
                self.memory.save('tasks', 'short', 1, tags=['gone'],
                                 importance=5, expires_in=10)
                self.memory.save('preferences', 'keep', 2, importance=2)
            with patch.object(time, 'time', return_value=1009):
                self.assertEqual(self.memory.stats()['total'], 2)
                self.assertEqual(self.memory.stats()['expired'], 0)
            with patch.object(time, 'time', return_value=1010):
                result = Memory(self.path).stats()
                self.assertEqual(result, {'total': 1,
                    'categories': dict(preferences=1, conversations=0, tasks=0),
                    'tags': {}, 'importance': {1: 0, 2: 1, 3: 0, 4: 0, 5: 0},
                    'expired': 1})
                self.assertEqual(self.memory.stats()['expired'], 0)
                data = json.loads(self.path.read_text(encoding='utf-8'))
                self.assertNotIn('_tags', data)
                self.assertNotIn('_expires', data)
                self.assertEqual(data['_importance'], {'preferences': {'keep': 2}})

        def test_v5_stats_corrupt_incomplete_and_io_failures(self):
            for raw in (b'', b'{"tasks":', b'{"tasks":{}}', b'\xff',
                        b' ' * (MAX_STORE_BYTES + 1)):
                self.path.write_bytes(raw)
                with self.subTest(raw=raw[:30]), self.assertRaises(ValueError):
                    self.memory.stats()
                self.assertEqual(self.path.read_bytes(), raw)
            self.path.unlink()
            with patch.object(time, 'time', return_value=1000):
                self.memory.save('tasks', 'short', 1, expires_in=10, importance=5)
            before = self.path.read_bytes()
            with patch.object(time, 'time', return_value=1010):
                with patch.object(os, 'replace', side_effect=OSError('disk failure')):
                    with self.assertRaises(OSError):
                        self.memory.stats()
                self.assertEqual(self.path.read_bytes(), before)
                self.assertEqual(list(self.path.parent.iterdir()), [self.path])
                self.assertEqual(self.memory.stats()['expired'], 1)
            with patch.object(Path, 'open', side_effect=PermissionError('denied')):
                with self.assertRaises(PermissionError):
                    self.memory.stats()

        def test_v4_rank_filter_restart_and_ties(self):
            for category in CATEGORIES:
                self.memory.save(category, 'legacy', 'plan', tags=['work'])
                self.memory.save(category, 'high', {'plan': 'हिन्दी'},
                                 tags=[' Work ', 'work'], importance=5)
                self.memory.save(category, 'tie', 'PLAN', tags=['work'], importance=5)
                self.memory.save(category, 'middle', 'plan middle', tags=['home'], importance=3)
            other = Memory(self.path)
            for category in CATEGORIES:
                self.assertEqual(list(other.recall(category)),
                                 ['high', 'tie', 'middle', 'legacy'])
                self.assertEqual(list(other.recall(category, keyword=' PLAN ', tags=['WORK'])),
                                 ['high', 'tie', 'legacy'])
                self.assertEqual(other.recall(category, 'high'), {'plan': 'हिन्दी'})
                with self.assertRaises(KeyError):
                    other.recall(category, 'high', tags=['home'])
            grouped = other.recall(keyword='plan', tags=['work'])
            self.assertEqual(list(grouped), list(CATEGORIES))
            for bucket in grouped.values():
                self.assertEqual(list(bucket), ['high', 'tie', 'legacy'])

        def test_v4_legacy_replacement_and_roundtrip(self):
            legacy = {cat: {} for cat in CATEGORIES}
            legacy['tasks'] = {'first': 1, 'second': 2}
            self.path.write_text(json.dumps(legacy), encoding='utf-8')
            self.assertEqual(list(self.memory.recall('tasks')), ['first', 'second'])
            self.memory.save('tasks', 'second', 2, importance=4)
            snapshot = self.memory.export_json()
            other = Memory(self.path.with_name('other.json'))
            self.assertEqual(other.import_json(snapshot), 2)
            self.assertEqual(other.export_json(), snapshot)
            self.assertEqual(list(other.recall('tasks')), ['second', 'first'])
            other.save('tasks', 'second', 3)
            self.assertEqual(json.loads(other.export_json())['_importance']['tasks']['second'], 4)
            self.assertEqual(list(other.recall('tasks')), ['second', 'first'])
            other.save('tasks', 'first', 1, importance=2)
            other.save('tasks', 'second', 3, importance=1)
            self.assertEqual(other.recall('tasks', 'second'), 3)

        def test_v4_invalid_scores_preserve_bytes(self):
            self.memory.save('tasks', 'keep', 'plan', importance=5)
            before = self.path.read_bytes()
            for score in (None, True, False, 0, 6, -1, 3.0, '5', [], {},
                          float('nan'), float('inf')):
                with self.subTest(score=score), self.assertRaises(ValueError):
                    self.memory.save('tasks', 'keep', 'changed', importance=score)
                self.assertEqual(self.path.read_bytes(), before)

        def test_v4_messy_snapshots_and_corrupt_store(self):
            self.memory.save('tasks', 'keep', 'plan', importance=5)
            before = self.path.read_bytes()
            for metadata in (None, [], {'unknown': {}}, {'tasks': []},
                             {'tasks': {'missing': 4}}, {'tasks': {'keep': True}},
                             {'tasks': {'keep': 6}}, {'tasks': {'keep': '5'}}):
                data = json.loads(before)
                data['_importance'] = metadata
                broken = json.dumps(data)
                with self.subTest(metadata=metadata):
                    with self.assertRaises(ValueError):
                        self.memory.import_json(broken)
                    self.assertEqual(self.path.read_bytes(), before)
                    self.path.write_text(broken, encoding='utf-8')
                    raw = self.path.read_bytes()
                    with self.assertRaises(ValueError):
                        self.memory.recall()
                    with self.assertRaises(ValueError):
                        self.memory.save('tasks', 'new', 1)
                    self.assertEqual(self.path.read_bytes(), raw)
                    self.path.write_bytes(before)
            partial = before.decode('utf-8')[:-1]
            with self.assertRaises(ValueError):
                self.memory.import_json(partial)
            self.assertEqual(self.path.read_bytes(), before)

        def test_v4_forget_and_expiry_cleanup(self):
            with patch.object(time, 'time', return_value=1000):
                self.memory.save('tasks', 'short', 'plan', tags=['work'],
                                 expires_in=10, importance=5)
                self.memory.save('tasks', 'keep', 2, importance=3)
                snapshot = self.memory.export_json()
            with patch.object(time, 'time', return_value=1010):
                self.assertEqual(self.memory.recall('tasks'), {'keep': 2})
                data = json.loads(self.memory.export_json())
                self.assertEqual(data['_importance'], {'tasks': {'keep': 3}})
                self.assertNotIn('_tags', data)
                self.assertNotIn('_expires', data)
                self.assertEqual(self.memory.import_json(snapshot), 1)
                self.assertIs(self.memory.forget('tasks', 'keep'), True)
                self.assertNotIn('_importance', json.loads(self.memory.export_json()))
            self.memory.save('tasks', 'bulk', 'plan', importance=4)
            self.assertEqual(self.memory.forget(keyword='PLAN'), 1)
            self.assertNotIn('_importance', json.loads(self.memory.export_json()))

        def test_v4_failed_write_preserves_rank_and_metadata(self):
            self.memory.save('tasks', 'keep', 1, importance=5)
            before = self.path.read_bytes()
            with patch.object(os, 'replace', side_effect=OSError('disk failure')):
                with self.assertRaises(OSError):
                    self.memory.save('tasks', 'keep', 2, importance=2)
                with self.assertRaises(OSError):
                    self.memory.forget('tasks', 'keep')
                with self.assertRaises(OSError):
                    self.memory.import_json(before.decode('utf-8'))
            self.assertEqual(self.path.read_bytes(), before)
            self.assertEqual(list(self.path.parent.iterdir()), [self.path])

        def test_round_trip(self):
            for category, value in zip(CATEGORIES, ['हिन्दी', ['hello'], {'done': False}]):
                self.memory.save(category, 'same-key', value)
                self.assertEqual(Memory(self.path).recall(category, 'same-key'), value)
            self.memory.save('tasks', 'same-key', None)
            self.assertIsNone(self.memory.recall('tasks', 'same-key'))
            self.assertTrue(self.memory.forget('tasks', 'same-key'))
            self.assertFalse(self.memory.forget('tasks', 'same-key'))
            self.assertEqual(self.memory.recall('tasks'), {})
            self.assertEqual(self.memory.recall('conversations'), {'same-key': ['hello']})

        def test_empty_and_bad_input(self):
            self.assertEqual(self.memory.recall('tasks'), {})
            with self.assertRaises(KeyError):
                self.memory.recall('tasks', 'missing')
            for category, key, value in [('unknown', 'k', 0), ('tasks', '  ', 0),
                                         ('tasks', 'x' * 129, 0), ('tasks', 'k', float('nan')),
                                         ('tasks', 'k', {1: 'coercion'}), ('tasks', 'k', object())]:
                with self.subTest(category=category, key=key), self.assertRaises(ValueError):
                    self.memory.save(category, key, value)
            self.assertFalse(self.path.exists())

        def test_corrupt_or_incomplete_data_is_preserved(self):
            for raw in (b'', b'{"tasks":', b'{"tasks":{}}', b'\xff',
                        b'{"tasks":{},"tasks":{},"preferences":{},"conversations":{}}',
                        b' ' * (MAX_STORE_BYTES + 1)):
                with self.subTest(raw=raw[:40]):
                    self.path.write_bytes(raw)
                    with self.assertRaises(ValueError):
                        self.memory.save('tasks', 'k', 1)
                    with self.assertRaises(ValueError):
                        self.memory.forget('tasks', 'k')
                    self.assertEqual(self.path.read_bytes(), raw)

        def test_limits_preserve_existing_data(self):
            self.memory.save('tasks', 'k', 1)
            before = self.path.read_bytes()
            tests = [(MAX_RECORD_BYTES, 'é' * MAX_RECORD_BYTES, MAX_RECORDS, MAX_STORE_BYTES),
                     (MAX_RECORD_BYTES, 2, 1, MAX_STORE_BYTES),
                     (MAX_RECORD_BYTES, 2, MAX_RECORDS, len(before))]
            for record_limit, value, count_limit, store_limit in tests:
                with patch.multiple(sys.modules[__name__], MAX_RECORD_BYTES=record_limit,
                                    MAX_RECORDS=count_limit, MAX_STORE_BYTES=store_limit):
                    with self.assertRaises(ValueError):
                        self.memory.save('tasks', 'other', value)
                self.assertEqual(self.path.read_bytes(), before)

        def test_failed_replace(self):
            self.memory.save('tasks', 'k', 1)
            before = self.path.read_bytes()
            with patch.object(os, 'replace', side_effect=OSError('simulated failure')):
                with self.assertRaises(OSError):
                    self.memory.save('tasks', 'k', 2)
            self.assertEqual(self.path.read_bytes(), before)
            self.assertEqual(list(self.path.parent.iterdir()), [self.path])

        def test_v2_search_and_snapshot(self):
            self.path.write_text('{"preferences":{},"conversations":{},"tasks":{"old":1}}',
                                 encoding='utf-8')
            self.assertEqual(self.memory.recall('tasks', 'old'), 1)
            self.memory.save('tasks', 'Trip', {'city': 'Straße'}, tags=[' Work ', 'WORK', 'Urgent'])
            expected = {'Trip': {'city': 'Straße'}}
            self.assertEqual(self.memory.recall('tasks', keyword='STRASSE',
                                                tags=['urgent', 'work']), expected)
            self.assertEqual(self.memory.recall(keyword='trip')['tasks'], expected)
            self.assertEqual(self.memory.recall('tasks', tags=['missing']), {})
            snapshot = self.memory.export_json()
            other = Memory(self.path.with_name('restored.json'))
            self.assertEqual(other.import_json(snapshot), 2)
            self.assertEqual(other.recall('tasks', tags=['WORK']), expected)
            self.assertTrue(other.forget('tasks', 'Trip'))
            self.assertNotIn('_tags', _decode(other.export_json().encode('utf-8')))

        def test_v2_invalid_import_preserves_store(self):
            self.memory.save('tasks', 'keep', 1)
            before = self.path.read_bytes()
            for raw in ('{', '{}', ' ' * (MAX_STORE_BYTES + 1),
                        '{"tasks":{},"preferences":{},"conversations":{},"_tags":{"tasks":{"missing":["x"]}}}'):
                with self.subTest(raw=raw[:40]), self.assertRaises(ValueError):
                    self.memory.import_json(raw)
                self.assertEqual(self.path.read_bytes(), before)
            for tags in ('work', [' '], [None]):
                with self.assertRaises(ValueError):
                    self.memory.save('tasks', 'keep', 2, tags=tags)
            with patch.object(os, 'replace', side_effect=OSError('simulated failure')):
                with self.assertRaises(OSError):
                    self.memory.import_json(self.memory.export_json())
            self.assertEqual(self.path.read_bytes(), before)

        def test_v3_topic_keyword_and_category(self):
            self.memory.save('tasks', 'Trip', {'city': 'Straße'}, tags=['work'])
            self.memory.save('conversations', 'Trip', 'train', tags=['travel'])
            self.memory.save('preferences', 'keep', 'Hindi')
            self.assertEqual(self.memory.forget(keyword='  STRASSE  '), 1)
            self.assertEqual(self.memory.forget(topic='Trip'), 1)
            self.assertEqual(self.memory.forget(topic='Trip'), 0)
            self.assertEqual(self.memory.recall('preferences'), {'keep': 'Hindi'})
            self.assertEqual(self.memory.forget('preferences'), 1)
            self.assertEqual(self.memory.forget('preferences'), 0)
            self.assertNotIn('_tags', json.loads(self.memory.export_json()))

        def test_v3_combined_filters_and_legacy_bool(self):
            self.memory.save('tasks', 'a', 'meeting')
            self.memory.save('conversations', 'a', 'meeting')
            self.assertIs(self.memory.forget('tasks', 'a', keyword='absent'), False)
            self.assertIs(self.memory.forget('tasks', topic='a', keyword='MEET'), True)
            self.assertIs(self.memory.forget('tasks', 'a'), False)
            self.assertEqual(self.memory.recall('conversations', 'a'), 'meeting')

        def test_v3_invalid_forget_preserves_store(self):
            self.memory.save('tasks', 'keep', 'yes')
            before = self.path.read_bytes()
            for args in ({}, {'category': 'unknown'}, {'keyword': '  '},
                         {'keyword': 3}, {'topic': ''}, {'topic': []},
                         {'key': 'x', 'topic': 'y'}):
                with self.subTest(args=args), self.assertRaises(ValueError):
                    self.memory.forget(**args)
                self.assertEqual(self.path.read_bytes(), before)

        def test_v3_expiry_boundary_restart_and_metadata(self):
            with patch.object(time, 'time', return_value=1000):
                self.memory.save('tasks', 'short', 'secret', tags=['work'], expires_in=10)
                self.memory.save('tasks', 'forever', 1)
                snapshot = self.memory.export_json()
            with patch.object(time, 'time', return_value=1009):
                self.assertEqual(Memory(self.path).recall('tasks', 'short'), 'secret')
            with patch.object(time, 'time', return_value=1010):
                self.assertEqual(Memory(self.path).recall('tasks'), {'forever': 1})
                with self.assertRaises(KeyError):
                    self.memory.recall('tasks', 'short')
                data = json.loads(self.path.read_text(encoding='utf-8'))
                self.assertNotIn('_expires', data)
                self.assertNotIn('_tags', data)
                self.assertEqual(self.memory.import_json(snapshot), 1)
                self.assertEqual(self.memory.recall('tasks'), {'forever': 1})

        def test_v3_expiry_roundtrip_and_replacement(self):
            with patch.object(time, 'time', return_value=1000):
                self.memory.save('tasks', 'k', 1, expires_in=20)
                snapshot = self.memory.export_json()
                other = Memory(self.path.with_name('other.json'))
                self.assertEqual(other.import_json(snapshot), 1)
                self.assertEqual(other.export_json(), snapshot)
                self.assertIs(other.forget('tasks', 'k'), True)
                self.assertNotIn('_expires', json.loads(other.export_json()))
                self.memory.save('tasks', 'k', 2)
            with patch.object(time, 'time', return_value=2000):
                self.assertEqual(self.memory.recall('tasks', 'k'), 2)
                self.assertNotIn('_expires', json.loads(self.memory.export_json()))

        def test_v3_invalid_expiry_and_incomplete_metadata(self):
            self.memory.save('tasks', 'keep', 1)
            before = self.path.read_bytes()
            for expiry in (0, -1, True, '10', [], float('nan'), float('inf'), 10 ** 400):
                with self.subTest(expiry=repr(expiry)), self.assertRaises(ValueError):
                    self.memory.save('tasks', 'keep', 2, expires_in=expiry)
                self.assertEqual(self.path.read_bytes(), before)
            for metadata in ([], {'unknown': {}}, {'tasks': []},
                             {'tasks': {'missing': 1000}}, {'tasks': {'keep': True}},
                             {'tasks': {'keep': 'tomorrow'}}, {'tasks': {'keep': -1}}):
                data = json.loads(before)
                data['_expires'] = metadata
                with self.subTest(metadata=metadata), self.assertRaises(ValueError):
                    self.memory.import_json(json.dumps(data))
                self.assertEqual(self.path.read_bytes(), before)
            self.path.write_text('{"tasks":{},"_expires":', encoding='utf-8')
            broken = self.path.read_bytes()
            with self.assertRaises(ValueError):
                self.memory.recall()
            self.assertEqual(self.path.read_bytes(), broken)

        def test_v3_delete_and_expiry_write_failures(self):
            with patch.object(time, 'time', return_value=1000):
                self.memory.save('tasks', 'k', 1, tags=['work'], expires_in=10)
                before = self.path.read_bytes()
                with patch.object(os, 'replace', side_effect=OSError('disk failure')):
                    with self.assertRaises(OSError):
                        self.memory.forget(keyword='k')
                self.assertEqual(self.path.read_bytes(), before)
            with patch.object(time, 'time', return_value=1010):
                with patch.object(os, 'replace', side_effect=OSError('disk failure')):
                    with self.assertRaises(OSError):
                        self.memory.recall()
                self.assertEqual(self.path.read_bytes(), before)
                self.assertEqual(list(self.path.parent.iterdir()), [self.path])
                self.assertEqual(self.memory.recall('tasks'), {})

    return unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(MemoryTests)).wasSuccessful()


if __name__ == '__main__':
    if sys.argv[1:] == ['--test']:
        sys.exit(0 if selftest() else 1)
    print(__doc__)
    sys.exit(2 if sys.argv[1:] else 0)
