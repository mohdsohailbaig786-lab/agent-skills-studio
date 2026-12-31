"""KHABAR v1: RSS aur Atom ki khabrein, talash nahin; sirf stdlib."""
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


class Khabar:
    """Disk cache ko pehle padho; taza feed sirf wazeh refresh par lao."""
    def __init__(self, cache_dir=None, timeout=10):
        """Cache ki jagah aur network ki muddat tay karo."""
        if isinstance(timeout, bool) or not math.isfinite(timeout) or timeout <= 0:
            raise ValueError('timeout musbat hona chahiye')
        self.cache_dir = Path(cache_dir) if cache_dir is not None else Path.home() / '.cache' / 'vazir' / 'khabar'
        self.timeout = timeout

    def read(self, url, refresh=False, offline=False, limit=20):
        """Surkhiyan do; network nakam ho to purana cache aur warning do."""
        parts = parse.urlsplit(url)
        if parts.scheme not in ('http', 'https') or not parts.hostname or parts.username or parts.password:
            raise ValueError('sirf HTTP(S) feed URL baghair credentials do')
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 1000:
            raise ValueError('limit 1 se 1000 tak ho')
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
            return {'ok': ok, 'url': url, 'headlines': rows[:limit], 'source': source, 'warning': issue}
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
    parser.add_argument('url', nargs='?')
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
        value = Khabar(args.cache_dir).read(args.url, args.refresh, args.offline, args.limit)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(value, ensure_ascii=False))
    return 0 if value['ok'] else 1


if __name__ == '__main__':
    sys.exit(main())
