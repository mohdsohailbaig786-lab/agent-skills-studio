"""KHABAR v2: RSS aur Atom ki khabrein, talash nahin; sirf stdlib."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import sys
import tempfile
from urllib import request, parse, error
import xml.etree.ElementTree as ET

MAX_BYTES = 2 * 1024 * 1024


def parse_feed(data):
    """Mehdood XML se RSS ya Atom ki surkhiyan nikalo."""
    if len(data) > MAX_BYTES:
        raise ValueError("feed bohat bari hai")
    root = ET.fromstring(data)
    def local(tag):
        return tag.rsplit('}', 1)[-1]
    kind = local(root.tag)
    if kind not in ('rss', 'RDF', 'feed'):
        raise ValueError("RSS ya Atom feed darkar hai")
    rows, seen = [], set()
    for node in root.iter():
        if local(node.tag) not in ('item', 'entry'):
            continue
        fields = {}
        link = ''
        for child in node:
            name = local(child.tag)
            fields[name] = ' '.join(''.join(child.itertext()).split())
            if name == 'link':
                if child.get('href') and child.get('rel', 'alternate') == 'alternate':
                    link = child.get('href')
                elif not child.get('href') and not link:
                    link = fields[name]
        title = fields.get('title', '')
        key = fields.get('id') or fields.get('guid') or link or title
        if not title or key in seen:
            continue
        seen.add(key)
        rows.append({'title': title, 'link': link,
                     'published': fields.get('pubDate') or fields.get('published') or fields.get('updated', '')})
    return rows


def _count(n, minimum=1):
    """Ginti ki hadd aur qisam jaancho."""
    if isinstance(n, bool) or not isinstance(n, int) or not minimum <= n <= 1000:
        raise ValueError('ginti %s se 1000 tak ho' % minimum)


def filter_headlines(rows, keywords=None):
    """Unwan mein kisi bhi lafz ka be-laag casefold milan karo."""
    if keywords is None:
        return list(rows)
    if isinstance(keywords, str):
        keywords = [keywords]
    words = list(keywords)
    if any(not isinstance(word, str) for word in words):
        raise ValueError('keywords sirf matn hon')
    words = [word.strip().casefold() for word in words if word.strip()]
    return [row for row in rows if not words or any(word in row['title'].casefold() for word in words)]


def _published(row):
    """RSS aur ISO waqt ko UTC mein lao; na-maloom waqt aakhir mein rakho."""
    raw = row.get('published', '')
    try:
        try:
            value = parsedate_to_datetime(raw)
        except (ValueError, TypeError, IndexError):
            value = datetime.fromisoformat(raw.replace('Z', '+00:00'))
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)
    except (ValueError, TypeError, OverflowError, AttributeError):
        return datetime.min.replace(tzinfo=timezone.utc)


def top(rows, n):
    """Sirf n sab se nayi surkhiyan do; barabar waqt ki tartib na badlo."""
    _count(n, 0)
    return sorted(rows, key=_published, reverse=True)[:n]


class Khabar:
    """Disk cache ko pehle padho; taza feed sirf wazeh refresh par lao."""
    def __init__(self, cache_dir=None, timeout=10):
        """Cache ki jagah aur network ki muddat tay karo."""
        if isinstance(timeout, bool) or not math.isfinite(timeout) or timeout <= 0:
            raise ValueError('timeout musbat hona chahiye')
        self.cache_dir = Path(cache_dir) if cache_dir is not None else Path.home() / '.cache' / 'vazir' / 'khabar'
        self.timeout = timeout

    def read(self, url, refresh=False, offline=False, limit=20, keywords=None):
        """Purana nateeja rakho; diye gaye lafzon ka chhan-na limit se pehle karo."""
        _count(limit)
        words = [keywords] if isinstance(keywords, str) else (list(keywords) if keywords is not None else None)
        filter_headlines([], words)
        value = self._read(url, refresh, offline)
        value['headlines'] = filter_headlines(value['headlines'], words)[:limit]
        return value

    def read_many(self, urls, refresh=False, offline=False, limit=20, keywords=None):
        """Kai feeds saath parho, duplicate hatao aur nayi surkhiyan pehle do."""
        _count(limit)
        if isinstance(urls, str):
            urls = [urls]
        urls = list(dict.fromkeys(urls))
        if not urls:
            raise ValueError('kam az kam ek feed URL darkar hai')
        words = [keywords] if isinstance(keywords, str) else (list(keywords) if keywords is not None else None)
        filter_headlines([], words)
        with ThreadPoolExecutor(max_workers=min(8, len(urls))) as pool:
            feeds = list(pool.map(lambda url: self._read(url, refresh, offline), urls))
        rows, seen = [], set()
        for feed in feeds:
            for row in feed['headlines']:
                key = row['link'] or (row['title'], row['published'])
                if key not in seen:
                    seen.add(key)
                    rows.append(row)
        issues = [feed['url'] + ': ' + feed['warning'] for feed in feeds if feed['warning']]
        return {'ok': all(feed['ok'] for feed in feeds), 'urls': urls,
                'headlines': top(filter_headlines(rows, words), limit),
                'source': 'merged', 'warning': '; '.join(issues) or None,
                'feeds': [{key: feed[key] for key in ('ok', 'url', 'source', 'warning')} for feed in feeds]}

    def top(self, n, urls, refresh=False, offline=False, keywords=None):
        """Feeds mein se n sab se nayi khabrein do; purana read na badlo."""
        _count(n, 0)
        value = self.read_many(urls, refresh, offline, max(n, 1), keywords)
        value['headlines'] = value['headlines'][:n]
        return value

    def _read(self, url, refresh=False, offline=False):
        """Surkhiyan do; network nakam ho to purana cache aur warning do."""
        parts = parse.urlsplit(url)
        if parts.scheme not in ('http', 'https') or not parts.hostname or parts.username or parts.password:
            raise ValueError('sirf HTTP(S) feed URL baghair credentials do')
        path = self.cache_dir / (hashlib.sha256(url.encode()).hexdigest() + '.xml')
        cached = None
        warning = None
        try:
            with path.open('rb') as handle:
                raw = handle.read(MAX_BYTES + 1)
            cached = parse_feed(raw)
        except (OSError, ValueError, ET.ParseError) as exc:
            warning = 'cache: ' + str(exc)
        def result(rows, source, ok=True, issue=None):
            return {'ok': ok, 'url': url, 'headlines': rows, 'source': source, 'warning': issue}
        if cached is not None and (offline or not refresh):
            return result(cached, 'cache')
        if offline:
            return result([], 'none', False, warning or 'cache dastiyab nahin')
        try:
            req = request.Request(url, headers={'User-Agent': 'Vazir-Khabar/1.0', 'Accept': 'application/rss+xml, application/atom+xml, application/xml'})
            with request.urlopen(req, timeout=self.timeout) as response:
                raw = response.read(MAX_BYTES + 1)
            rows = parse_feed(raw)
        except (OSError, ValueError, ET.ParseError, error.URLError) as exc:
            return result(cached or [], 'cache' if cached is not None else 'none', cached is not None, str(exc))
        temp = None
        try:
            self.cache_dir.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=self.cache_dir, delete=False) as handle:
                temp = Path(handle.name)
                handle.write(raw)
            os.replace(temp, path)
            warning = None
        except OSError as exc:
            warning = 'cache likhna nakam: ' + str(exc)
        finally:
            if temp is not None:
                temp.unlink(missing_ok=True)
        return result(rows, 'network', issue=warning)


def main(argv=None):
    """Command line se khabrein lao ya offline selftests chalao."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url', nargs='*')
    parser.add_argument('--keyword', action='append', dest='keywords')
    parser.add_argument('--top', type=int, dest='top_n')
    parser.add_argument('--cache-dir')
    parser.add_argument('--refresh', action='store_true')
    parser.add_argument('--offline', action='store_true')
    parser.add_argument('--limit', type=int, default=20)
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args(argv)
    if args.test:
        from selftest import run
        return run()
    if not args.url:
        parser.error('feed URL darkar hai')
    try:
        reader = Khabar(args.cache_dir)
        if args.top_n is not None:
            value = reader.top(args.top_n, args.url, args.refresh, args.offline, args.keywords)
        elif len(args.url) == 1:
            value = reader.read(args.url[0], args.refresh, args.offline, args.limit, args.keywords)
        else:
            value = reader.read_many(args.url, args.refresh, args.offline, args.limit, args.keywords)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(value, ensure_ascii=False))
    return 0 if value['ok'] else 1


if __name__ == '__main__':
    sys.exit(main())
