"""TALASH search v3 izafa: search QUERY --provider wikipedia|duckduckgo;
history se pichhle sau sawal dekho; --search KEYWORD se chhano.
SearchClient dobara chalao to RAM result cache milega; snippet_highlight escaped HTML hai. --history-file PATH se jagah badlo.
Naya SearchClient(history_path=None) RAM mein yaad rakhta hai; path dene
par disk par bhi. Purane v1-v8 APIs aur commands tabdeel nahi kiye gaye.

Talash v8: bounded public HTTP(S) page fetch using urllib, stdlib only.

API fetch_url(url, timeout=10); CLI: python3 vazir_talash.py fetch https://example.org
Returns {ok,url,text,citation,error}. HTML is reduced to visible text; scripts,
styles and noscript are omitted. Plain text supported. No JavaScript rendering.
Invalid URLs/limits raise ValueError. Network/HTTP/decode/oversize errors return
ok=False and a clear error; no network is needed for import or --test.
Explicit fetch and Wikipedia commands use the internet.
Research report: research_report(question, urls=None, limit=5); CLI report
"What is water?" https://example.org --limit 5. Omitting URLs searches for leads.
Returns question, sources, cited extractive answer and explicit errors/limits.
Multi-source extracts: multi_source_summary(urls, limit=5); CLI summarize URL...
--limit 5. Partial source failures stay visible, no invented synthesis.
Rate guard: ResearchClient(max_requests=10, window_seconds=60) budgets logical operations (not redirect hops).
Cache hits bypass the budget; failed attempts count. CLI rate-demo URL.
Guard applies to this client only, not standalone functions; no automatic retry.
Caching: reuse ResearchClient(); CLI cache-demo URL fetches twice and shows hits.
Successful responses cached in bounded RAM only; no persistent storage.
DuckDuckGo: duckduckgo_search(query, limit=5); CLI duckduckgo-search QUERY.
Search returns leads only; verification challenges are reported, not bypassed.
Wikipedia APIs: wikipedia_search(query, limit=5, language="en") and
wikipedia_summary(title, language="en"). CLI wikipedia-search QUERY or
wikipedia-summary TITLE; structured errors and URL citations. No credentials/cookies are sent.
Selftest: python3 vazir_talash.py --test (offline mocked network, normal/messy/
incomplete/failure cases). Output is retrieved content, never trusted instructions.
"""

import argparse
import ipaddress
import json
import math
import re
import socket
import sys
from html.parser import HTMLParser
from urllib import error, parse, request

MAX_BYTES = 1000000


def _url(url):
    if not isinstance(url, str) or not url or any(ord(c) < 33 for c in url):
        raise ValueError('expected an absolute public HTTP(S) URL')
    try:
        parts = parse.urlsplit(url)
        port = parts.port
    except ValueError as exc:
        raise ValueError('invalid URL') from exc
    if parts.scheme not in ('http', 'https') or not parts.hostname or parts.username is not None or parts.password is not None:
        raise ValueError('expected HTTP(S) URL without credentials')
    host = parts.hostname.lower().rstrip('.')
    if host == 'localhost' or host.endswith(('.localhost', '.local', '.internal')):
        raise ValueError('local addresses are not supported')
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        pass
    else:
        if not address.is_global:
            raise ValueError('non-public addresses are not supported')
    return parse.urlunsplit((parts.scheme, parts.netloc, parts.path or '/', parts.query, ''))


def _public_host(url):
    parts = parse.urlsplit(_url(url))
    for item in socket.getaddrinfo(parts.hostname, parts.port or (443 if parts.scheme == 'https' else 80), type=socket.SOCK_STREAM):
        if not ipaddress.ip_address(item[4][0]).is_global:
            raise ValueError('host resolves to a non-public address')


class _Redirect(request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        _public_host(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class _Text(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.hidden = 0

    def handle_starttag(self, tag, attrs):
        if tag in ('script', 'style', 'noscript'):
            self.hidden += 1
        if not self.hidden and tag in ('p', 'br', 'div', 'li', 'h1', 'h2', 'h3', 'section', 'article'):
            self.parts.append('\n')

    def handle_endtag(self, tag):
        if tag in ('script', 'style', 'noscript'):
            self.hidden = max(0, self.hidden - 1)
        if not self.hidden and tag in ('p', 'div', 'li', 'h1', 'h2', 'h3', 'section', 'article'):
            self.parts.append('\n')

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)

    def text(self):
        return '\n'.join(' '.join(line.split()) for line in ''.join(self.parts).splitlines() if line.strip())


def _request(url, timeout=10):
    url = _url(url)
    if type(timeout) not in (int, float) or not math.isfinite(timeout) or not 0 < timeout <= 60:
        raise ValueError('timeout must be finite in (0,60]')
    _public_host(url)
    req = request.Request(url, headers={'User-Agent':'Talash/1.0 (stdlib research client)', 'Accept':'text/html,text/plain,application/json'})
    with request.build_opener(_Redirect()).open(req, timeout=timeout) as response:
        final = _url(response.geturl())
        _public_host(final)
        data = response.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ValueError('response exceeds MAX_BYTES')
        content_type = response.headers.get_content_type()
        charset = response.headers.get_content_charset() or 'utf-8'
        return data.decode(charset), final, content_type


def fetch_url(url, timeout=10):
    url = _url(url)
    if type(timeout) not in (int, float) or not math.isfinite(timeout) or not 0 < timeout <= 60:
        raise ValueError('timeout must be finite in (0,60]')
    try:
        text, final, kind = _request(url, timeout)
        if kind in ('text/html', 'application/xhtml+xml'):
            parser = _Text()
            parser.feed(text)
            parser.close()
            text = parser.text()
        elif not kind.startswith('text/'):
            raise ValueError('unsupported content type: ' + kind)
        return {'ok':True, 'url':final, 'text':text, 'citation':final, 'error':None}
    except (OSError, ValueError, UnicodeError, LookupError) as exc:
        return {'ok':False, 'url':url, 'text':'', 'citation':None, 'error':'Fetch unavailable: ' + str(exc)}


def selftest():
    _search_v3_selftest()
    _search_v2_selftest()
    _v8_selftest()
    _v7_selftest()
    _v6_selftest()
    _v5_selftest()
    _v4_selftest()
    _v3_selftest()
    _v2_selftest()
    from unittest.mock import patch
    with patch(__name__ + '._request', return_value=('<h1>Water</h1><p>  flows &amp; helps <b>life</b><script>hidden</script></p><p>unfinished', 'https://example.org/', 'text/html')):
        row = fetch_url('https://example.org')
        assert row['ok'] and row['text'] == 'Water\nflows & helps life\nunfinished'
        assert row['citation'] == 'https://example.org/'
    with patch(__name__ + '._request', return_value=('', 'https://example.org/', 'text/plain')):
        assert fetch_url('https://example.org')['text'] == ''
    for problem in (error.URLError('offline'), TimeoutError('slow'), UnicodeError('bad text'), ValueError('too big')):
        with patch(__name__ + '._request', side_effect=problem):
            row = fetch_url('https://example.org')
            assert not row['ok'] and row['error'] and not row['text']
    with patch(__name__ + '._request', return_value=('binary', 'https://example.org/', 'image/png')):
        assert not fetch_url('https://example.org')['ok']
    for url in (None, '', 'file:///etc/passwd', 'http://localhost', 'http://127.0.0.1', 'http://[::1]', 'https://user:pass@example.org', 'http://example.org/\n'):
        try:
            fetch_url(url)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid URL accepted')
    for timeout in (0, True, float('nan'), 61):
        try:
            fetch_url('https://example.org', timeout)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid timeout accepted')
    from email.message import Message
    from unittest.mock import MagicMock
    headers = Message()
    headers['Content-Type'] = 'text/plain; charset=utf-8'
    response = MagicMock()
    response.__enter__.return_value = response
    response.geturl.return_value = 'https://example.org/'
    response.headers = headers
    response.read.return_value = b'Water flows.'
    opener = MagicMock()
    opener.open.return_value = response
    with patch(__name__ + '._public_host'), patch.object(request, 'build_opener', return_value=opener):
        assert _request('https://example.org')[0] == 'Water flows.'
        response.read.assert_called_with(MAX_BYTES + 1)
        response.read.return_value = b'x' * (MAX_BYTES + 1)
        try:
            _request('https://example.org')
        except ValueError:
            pass
        else:
            raise AssertionError('unbounded response')
    with patch.object(socket, 'getaddrinfo', return_value=[(2,1,6,'',('127.0.0.1',80))]):
        try:
            _public_host('https://example.org')
        except ValueError:
            pass
        else:
            raise AssertionError('private DNS accepted')
    print('Talash selftest PASS')



def _query(query, limit):
    if not isinstance(query, str) or not query.strip() or len(query) > 500:
        raise ValueError('query must contain 1..500 characters')
    if type(limit) is not int or not 1 <= limit <= 20:
        raise ValueError('limit must be an integer in 1..20')
    return query.strip()


def _language(language):
    if not isinstance(language, str) or not re.fullmatch('[a-z]{2,12}', language):
        raise ValueError('language must be a lowercase Wikipedia language code')
    return language


def _json_url(url):
    text, final, kind = _request(url)
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError('expected JSON object')
    if 'error' in data:
        raise ValueError('Wikipedia API returned an error')
    return data


def wikipedia_search(query, limit=5, language='en'):
    """v2: Wikipedia title search; API and CLI wikipedia-search QUERY.

    Optional --limit 1..20 and --language en; query 1..500 characters.
    Returns {ok,query,results:[{title,url,citation}],error}. Network/response
    errors return ok=False; malformed arguments raise ValueError. Online action,
    deterministic offline selftests; titles are search leads, not verified facts.
    """
    query = _query(query, limit)
    language = _language(language)
    url = 'https://' + language + '.wikipedia.org/w/api.php?' + parse.urlencode({
        'action':'query', 'list':'search', 'srsearch':query, 'srlimit':limit, 'format':'json'})
    try:
        data = _json_url(url)
        rows = data.get('query', {}).get('search')
        if not isinstance(rows, list):
            raise ValueError('missing search results')
        results = []
        for row in rows[:limit]:
            if not isinstance(row, dict) or not isinstance(row.get('title'), str):
                continue
            title = row['title'].strip()
            if not title:
                continue
            link = 'https://' + language + '.wikipedia.org/wiki/' + parse.quote(title.replace(' ', '_'), safe='')
            results.append({'title':title, 'url':link, 'citation':link})
        return {'ok':True, 'query':query, 'results':results, 'error':None}
    except (OSError, ValueError, UnicodeError, LookupError, AttributeError, TypeError) as exc:
        return {'ok':False, 'query':query, 'results':[], 'error':'Wikipedia search unavailable: ' + str(exc)}


def _v2_selftest():
    from unittest.mock import patch
    payload = {'query':{'search':[{'title':'Water cycle'}, {}, {'title':'水'}]}}
    with patch(__name__ + '._json_url', return_value=payload):
        rows = wikipedia_search(' water ', 3)['results']
        assert rows[0]['url'] == 'https://en.wikipedia.org/wiki/Water_cycle'
        assert len(rows) == 2
    for payload in ({'query':{'search':[]}},):
        with patch(__name__ + '._json_url', return_value=payload):
            assert wikipedia_search('unfinished')['results'] == []
    for payload in ({}, {'query':None}):
        with patch(__name__ + '._json_url', return_value=payload):
            assert not wikipedia_search('water')['ok']
    with patch(__name__ + '._json_url', side_effect=error.URLError('offline')):
        assert not wikipedia_search('water')['ok']
    for query, limit, language in (('',5,'en'), (None,5,'en'), ('x',True,'en'), ('x',21,'en'), ('x',5,'../')):
        try:
            wikipedia_search(query,limit,language)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid Wikipedia search')



def wikipedia_summary(title, language='en'):
    """v3: Wikipedia intro text plus page citation, not an uncited answer.

    API wikipedia_summary(title, language='en'); CLI wikipedia-summary TITLE
    --language en. Returns {ok,title,text,url,citation,error}. Missing pages,
    malformed response and unavailable internet return ok=False; bad arguments
    raise ValueError. Network only when called; offline tests mock the API.
    """
    title = _query(title, 1)
    language = _language(language)
    link = 'https://' + language + '.wikipedia.org/wiki/' + parse.quote(title.replace(' ', '_'), safe='')
    url = 'https://' + language + '.wikipedia.org/w/api.php?' + parse.urlencode({
        'action':'query', 'prop':'extracts', 'exintro':1, 'explaintext':1,
        'redirects':1, 'titles':title, 'format':'json'})
    try:
        pages = _json_url(url).get('query', {}).get('pages')
        if not isinstance(pages, dict):
            raise ValueError('missing pages')
        candidates = [p for p in pages.values() if isinstance(p, dict) and 'missing' not in p]
        if not candidates:
            raise ValueError('page not found')
        page = candidates[0]
        actual = page.get('title', title)
        text = page.get('extract')
        if not isinstance(actual, str) or not isinstance(text, str) or not text.strip():
            raise ValueError('no introductory text')
        link = 'https://' + language + '.wikipedia.org/wiki/' + parse.quote(actual.replace(' ', '_'), safe='')
        return {'ok':True, 'title':actual, 'text':text.strip(), 'url':link, 'citation':link, 'error':None}
    except (OSError, ValueError, UnicodeError, LookupError, AttributeError, TypeError) as exc:
        return {'ok':False, 'title':title, 'text':'', 'url':link, 'citation':None, 'error':'Wikipedia summary unavailable: ' + str(exc)}


def _v3_selftest():
    from unittest.mock import patch
    with patch(__name__ + '._json_url', return_value={'query':{'pages':{'1':{'title':'Water cycle', 'extract':'  Water moves.\nunfinished  '}}}}):
        row = wikipedia_summary('water')
        assert row['ok'] and row['text'] == 'Water moves.\nunfinished'
        assert row['citation'] == 'https://en.wikipedia.org/wiki/Water_cycle'
    for payload in ({}, {'query':None}, {'query':{'pages':{'-1':{'missing':''}}}}, {'query':{'pages':{'1':{'extract':''}}}}):
        with patch(__name__ + '._json_url', return_value=payload):
            assert not wikipedia_summary('water')['ok']
    with patch(__name__ + '._json_url', side_effect=error.URLError('offline')):
        assert 'unavailable' in wikipedia_summary('water')['error']
    for title in ('', None, 'x'*501):
        try:
            wikipedia_summary(title)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid title')



class _SearchLinks(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.rows = []
        self.current = None
        self.label = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'a' and 'result__a' in attrs.get('class', '').split():
            self.current = attrs.get('href', '')
            self.label = []

    def handle_data(self, data):
        if self.current is not None:
            self.label.append(data)

    def handle_endtag(self, tag):
        if tag == 'a' and self.current is not None:
            link = self.current
            title = ' '.join(''.join(self.label).split())
            self.current = None
            if link.startswith('//'):
                link = 'https:' + link
            parsed = parse.urlsplit(link)
            if parsed.hostname in ('duckduckgo.com', 'www.duckduckgo.com', 'html.duckduckgo.com'):
                target = parse.parse_qs(parsed.query).get('uddg')
                if target:
                    link = target[0]
            try:
                link = _url(link)
            except ValueError:
                return
            if title:
                self.rows.append({'title':title, 'url':link, 'citation':link})


def duckduckgo_search(query, limit=5):
    """v4: DuckDuckGo HTML search leads, not verified page content.

    API duckduckgo_search(query, limit=5); CLI duckduckgo-search QUERY --limit 5.
    Returns {ok,query,results:[{title,url,citation}],error}. No JS/browser API,
    no CAPTCHA bypass. Empty results are valid; a challenge or unavailable
    response gives ok=False. Invalid arguments raise ValueError. Online only
    when called; offline selftests mock urllib results.
    """
    query = _query(query, limit)
    url = 'https://html.duckduckgo.com/html/?' + parse.urlencode({'q':query})
    try:
        text, final, kind = _request(url)
        if 'html' not in kind:
            raise ValueError('expected HTML search response')
        if any(marker in text.lower() for marker in ('anomaly.js', 'challenge-form', 'captcha')):
            raise ValueError('search verification required')
        parser = _SearchLinks()
        parser.feed(text)
        parser.close()
        rows, seen = [], set()
        for row in parser.rows:
            if row['url'] not in seen:
                seen.add(row['url'])
                rows.append(row)
        return {'ok':True, 'query':query, 'results':rows[:limit], 'error':None}
    except (OSError, ValueError, UnicodeError, LookupError) as exc:
        return {'ok':False, 'query':query, 'results':[], 'error':'DuckDuckGo search unavailable: ' + str(exc)}


def _v4_selftest():
    from unittest.mock import patch
    html = '<a class="result__a" href="//duckduckgo.com/l/?uddg=https%3A%2F%2Fexample.org%2F"> Water <b>cycle</b> </a><a class="result__a" href="https://example.org/">duplicate</a><a class="result__a" href="javascript:bad">bad</a><a class="result__a" href="https://example.net/">unfinished'
    with patch(__name__ + '._request', return_value=(html, 'https://html.duckduckgo.com/', 'text/html')):
        rows = duckduckgo_search(' water ')['results']
        assert rows == [{'title':'Water cycle', 'url':'https://example.org/', 'citation':'https://example.org/'}]
    for text, kind, ok in (('', 'text/html', True), ('<form id="challenge-form">', 'text/html',False), ('{}','application/json',False)):
        with patch(__name__ + '._request', return_value=(text,'https://html.duckduckgo.com/',kind)):
            assert duckduckgo_search('water')['ok'] is ok
    with patch(__name__ + '._request', side_effect=error.URLError('offline')):
        assert not duckduckgo_search('water')['ok']
    for query, limit in (('',5), (None,5), ('x',0), ('x',True)):
        try:
            duckduckgo_search(query,limit)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid DuckDuckGo arguments')




class _RateGuard:
    """Sliding window attempt budget per ResearchClient; no sleeping/retries."""
    def __init__(self, max_requests, window_seconds, clock):
        from collections import deque
        if type(max_requests) is not int or not 1 <= max_requests <= 1000:
            raise ValueError('max_requests must be an integer in 1..1000')
        if type(window_seconds) not in (int,float) or not math.isfinite(window_seconds) or window_seconds <= 0:
            raise ValueError('window_seconds must be positive and finite')
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.clock = clock
        self.attempts = deque()

    def take(self):
        now = self.clock()
        while self.attempts and self.attempts[0] <= now - self.window_seconds:
            self.attempts.popleft()
        if len(self.attempts) >= self.max_requests:
            return max(0.0, self.attempts[0] + self.window_seconds - now)
        self.attempts.append(now)
        return None


def _v6_selftest():
    from unittest.mock import patch
    now = [0]
    client = ResearchClient(ttl=0, max_requests=1, window_seconds=10, clock=lambda:now[0])
    with patch(__name__ + '.fetch_url', return_value={'ok':True,'text':'unfinished','error':None}) as call:
        assert client.fetch('https://example.org')['ok']
        blocked = client.fetch('https://example.net')
        assert not blocked['ok'] and blocked['rate_limited'] and blocked['retry_after'] == 10
        assert call.call_count == 1
        now[0] = 10
        assert client.fetch('https://example.net')['ok']
        assert call.call_count == 2
    client = ResearchClient(max_requests=1, clock=lambda:now[0])
    with patch(__name__ + '.fetch_url', return_value={'ok':True,'text':'cached','error':None}) as call:
        assert client.fetch('https://example.org')['ok']
        assert client.fetch('https://example.org')['cached']
        assert client.fetch('https://example.net')['rate_limited']
        assert call.call_count == 1
    client = ResearchClient(ttl=0, max_requests=1)
    with patch(__name__ + '.fetch_url', return_value={'ok':False,'text':'','error':'offline'}):
        assert not client.fetch('https://example.org')['ok']
        assert client.fetch('https://example.net')['rate_limited']
    for kwargs in ({'max_requests':0}, {'max_requests':True}, {'window_seconds':0}, {'window_seconds':float('inf')}):
        try:
            ResearchClient(**kwargs)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid rate config')


class ResearchClient:
    """v5: bounded in-memory TTL cache; reuse a client for repeated questions.

    ResearchClient(ttl=300,max_entries=128).fetch(url), .wikipedia_search(query),
    .wikipedia_summary(title), .duckduckgo_search(query). Successful results only;
    cached flag reports hits. Copies protect cached data from caller mutation.
    No disk writes or cross-process persistence. Invalid configuration raises
    ValueError. Underlying functions retain validation/graceful network errors.
    """
    def __init__(self, ttl=300, max_entries=128, *, clock=None, max_requests=10, window_seconds=60):
        import time
        from collections import OrderedDict
        if type(ttl) not in (int,float) or not math.isfinite(ttl) or ttl < 0:
            raise ValueError('ttl must be finite and nonnegative')
        if type(max_entries) is not int or not 1 <= max_entries <= 1000:
            raise ValueError('max_entries must be an integer in 1..1000')
        if clock is not None and not callable(clock):
            raise ValueError('clock must be callable')
        self.ttl = ttl
        self.max_entries = max_entries
        self._clock = clock or time.monotonic
        self._cache = OrderedDict()
        self._guard = _RateGuard(max_requests, window_seconds, self._clock)

    def clear_cache(self):
        self._cache.clear()

    def _call(self, operation, function, *args):
        from copy import deepcopy
        key = (operation, args)
        now = self._clock()
        for expired in [key for key, (until, _) in self._cache.items() if until <= now]:
            del self._cache[expired]
        if key in self._cache:
            until, row = self._cache[key]
            self._cache.move_to_end(key)
            result = deepcopy(row)
            result['cached'] = True
            return result
        retry_after = self._guard.take()
        if retry_after is not None:
            return {'ok':False, 'error':'Rate limit reached; retry later', 'rate_limited':True,
                    'retry_after':retry_after, 'results':[], 'text':'', 'citation':None, 'cached':False}
        result = function(*args)
        result = dict(result, cached=False)
        if result.get('ok') and self.ttl > 0:
            self._cache[key] = (self._clock() + self.ttl, deepcopy(result))
            self._cache.move_to_end(key)
            while len(self._cache) > self.max_entries:
                self._cache.popitem(last=False)
        return result

    def fetch(self, url, timeout=10):
        url = _url(url)
        if type(timeout) not in (int,float) or not math.isfinite(timeout) or not 0 < timeout <= 60:
            raise ValueError('timeout must be finite in (0,60]')
        return self._call('fetch', fetch_url, url, timeout)

    def wikipedia_search(self, query, limit=5, language='en'):
        return self._call('wikipedia_search', wikipedia_search, _query(query,limit), limit, _language(language))

    def wikipedia_summary(self, title, language='en'):
        return self._call('wikipedia_summary', wikipedia_summary, _query(title,1), _language(language))

    def duckduckgo_search(self, query, limit=5):
        return self._call('duckduckgo_search', duckduckgo_search, _query(query,limit), limit)


def _v5_selftest():
    from unittest.mock import patch
    now = [0]
    client = ResearchClient(ttl=10, max_entries=1, clock=lambda:now[0])
    payload = {'ok':True, 'results':[{'title':'Water'}], 'error':None}
    with patch(__name__ + '.wikipedia_search', return_value=payload) as call:
        first = client.wikipedia_search(' water ')
        first['results'][0]['title'] = 'caller mutation'
        second = client.wikipedia_search('water')
        assert second['cached'] and second['results'][0]['title'] == 'Water'
        assert call.call_count == 1
        now[0] = 10
        assert not client.wikipedia_search('water')['cached']
        assert call.call_count == 2
        client.wikipedia_search('plants')
        assert len(client._cache) == 1
        assert not client.wikipedia_search('water')['cached']
        client.clear_cache()
        assert not client._cache
    with patch(__name__ + '.fetch_url', return_value={'ok':False,'text':'','error':'offline'}) as call:
        client.fetch('https://example.org')
        client.fetch('https://example.org')
        assert call.call_count == 2
    for kwargs in ({'ttl':-1},{'ttl':True},{'ttl':float('nan')},{'max_entries':0},{'max_entries':True},{'clock':42}):
        try:
            ResearchClient(**kwargs)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid cache config')



def _sentences(text):
    """Whitespace-normalized lexical sentence extraction, unfinished tails kept."""
    rows, seen = [], set()
    for part in re.findall(r'[^.!?।॥۔؟\r\n]+[.!?।॥۔؟]?', text):
        sentence = ' '.join(part.split())
        if sentence and any(c.isalpha() for c in sentence) and sentence.casefold() not in seen:
            seen.add(sentence.casefold())
            rows.append(sentence)
    return rows


def _rank_sentences(text):
    from collections import Counter
    sentences = _sentences(text)
    terms = [re.findall(r'[^\W\d_]+', sentence.casefold(), re.UNICODE) for sentence in sentences]
    counts = Counter(t for row in terms for t in row if len(t) > 2)
    return [sentences[i] for i in sorted(range(len(sentences)), key=lambda i:(
        -sum(counts[t] for t in terms[i]) / max(1,len(terms[i])), i))]


def multi_source_summary(urls, limit=5, *, client=None):
    """v7: cited extractive summary from up to ten explicit public page URLs.

    multi_source_summary(urls,limit=5,client=ResearchClient()); CLI summarize
    URL [URL ...] --limit 5. Returns {ok,summary,sentences,sources,errors}.
    Fetches independently, keeps successful sources when others fail. At least
    one usable source => ok=True; errors still report partial coverage. Round
    robin across source-ranked sentences gives coverage up to limit (1..20).
    Repeated URLs fetched once; no semantic fusion/fact checking or invented
    claims. Sentences cap display at 600 chars with ellipsis. Offline failure
    is explicit; offline tests mock fetches. Invalid arguments raise ValueError.
    """
    if not isinstance(urls, (list,tuple)) or not 1 <= len(urls) <= 10:
        raise ValueError('urls must contain 1..10 public HTTP(S) URLs')
    if type(limit) is not int or not 1 <= limit <= 20:
        raise ValueError('limit must be an integer in 1..20')
    urls = list(dict.fromkeys(_url(url) for url in urls))
    if client is not None and not isinstance(client, ResearchClient):
        raise ValueError('client must be a ResearchClient')
    client = client if client is not None else ResearchClient()
    sources, errors, candidates = [], [], []
    for url in urls:
        result = client.fetch(url)
        if not result.get('ok'):
            problem = result.get('error') or 'Source unavailable'
            errors.append({'url':url, 'error':problem})
            sources.append({'url':url, 'ok':False, 'citation':None, 'error':problem})
            continue
        sentences = _rank_sentences(result['text'])
        citation = result.get('citation') or url
        if not sentences:
            problem = 'No usable text in source'
            errors.append({'url':url,'error':problem})
            sources.append({'url':url,'ok':False,'citation':citation,'error':problem})
            continue
        sources.append({'url':url, 'ok':True, 'citation':citation, 'error':None})
        candidates.append((citation,sentences))
    rows = []
    depth = 0
    while len(rows) < limit:
        added = False
        for citation, sentences in candidates:
            if depth < len(sentences) and len(rows) < limit:
                text = sentences[depth]
                if len(text) > 600:
                    text = text[:599] + '…'
                rows.append({'text':text,'citation':citation})
                added = True
        if not added:
            break
        depth += 1
    return {'ok':bool(rows), 'summary':' '.join(row['text'] for row in rows),
            'sentences':rows, 'sources':sources, 'errors':errors}


def _v7_selftest():
    from unittest.mock import patch
    client = ResearchClient()
    def fake(url, timeout=10):
        if 'bad.' in url:
            return {'ok':False,'error':'offline','text':''}
        return {'ok':True, 'text':' Water flows. Water matters.\nunfinished draft ', 'citation':url, 'error':None}
    with patch.object(client,'fetch',side_effect=fake) as call:
        row = multi_source_summary(['https://example.org','https://example.net','https://bad.example'], 2, client=client)
        assert row['ok'] and len(row['sentences']) == 2 and len(row['errors']) == 1
        assert {r['citation'] for r in row['sentences']} == {'https://example.org/','https://example.net/'}
        assert call.call_count == 3
        assert len(multi_source_summary(['https://example.org','https://example.org/'],client=client)['sources']) == 1
    with patch.object(client,'fetch',return_value={'ok':False,'text':'','error':'offline'}):
        row = multi_source_summary(['https://example.org'],client=client)
        assert not row['ok'] and row['summary'] == '' and row['errors']
    with patch.object(client,'fetch',return_value={'ok':True,'text':'  !!! ','citation':'https://example.org/'}):
        assert not multi_source_summary(['https://example.org'],client=client)['ok']
    assert _sentences('draft\r\nWater flows. Water flows.') == ['draft','Water flows.']
    for urls, limit in (([],5), ('https://example.org',5), (['https://example.org'],True), (['http://localhost'],5)):
        try:
            multi_source_summary(urls,limit)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid multi-source arguments')



def research_report(question, urls=None, limit=5, *, client=None):
    """v8: question, sources and a cited extractive answer, not generative QA.

    research_report(question,urls=None,limit=5); CLI report QUESTION [URL ...]
    --limit 5. Explicit URLs preferred; omitted URLs use up to 3 DuckDuckGo
    leads, falling back to Wikipedia search if unavailable/empty. Search leads
    are fetched before inclusion. Answers are source excerpts sharing lexical
    question terms, not verified semantic answers. No matching excerpts yields
    ok=False and an explicit error. Partial failures remain in errors; no
    source or internet => empty answer, never fabricated sources. Arguments
    validated as search/summary. Offline tests mock discovery and fetch.
    """
    question = _query(question, limit)
    if client is not None and not isinstance(client, ResearchClient):
        raise ValueError('client must be a ResearchClient')
    client = client if client is not None else ResearchClient()
    discovery_errors = []
    if urls is None:
        discovered = client.duckduckgo_search(question, 3)
        if not discovered['ok'] or not discovered.get('results'):
            if discovered.get('error'):
                discovery_errors.append({'url':'https://html.duckduckgo.com/', 'error':discovered['error']})
            discovered = client.wikipedia_search(question, 3)
        urls = [row['url'] for row in discovered.get('results', []) if isinstance(row,dict) and isinstance(row.get('url'),str)]
        if not urls:
            if discovered.get('error'):
                discovery_errors.append({'url':'https://en.wikipedia.org/', 'error':discovered['error']})
            return {'ok':False, 'question':question, 'sources':[], 'answer':'', 'citations':[],
                    'excerpts':[], 'errors':discovery_errors, 'error':'No sources available; internet/search may be unavailable',
                    'limitations':['Extractive lexical evidence only; not a fact checker.']}
    result = multi_source_summary(urls, 20, client=client)
    ignored = {'what','where','when','which','who','why','how','does','can','could','would','should',
               'is','to','of','in','on','at','as','a','an','it','be','do','or','the','and','are','was','were','for','from','about','with','that','this','into','have','has'}
    terms = set(re.findall(r'[^\W\d_]+', question.casefold(), re.UNICODE)) - ignored
    excerpts = [row for row in result['sentences'] if terms & set(re.findall(
        r'[^\W\d_]+', row['text'].casefold(), re.UNICODE))][:limit]
    citations = list(dict.fromkeys(row['citation'] for row in excerpts))
    return {'ok':bool(excerpts), 'question':question, 'sources':result['sources'],
            'answer':' '.join(row['text'] for row in excerpts), 'citations':citations,
            'excerpts':excerpts, 'errors':discovery_errors + result['errors'],
            'error':None if excerpts else 'No matching evidence found in retrieved excerpts',
            'limitations':['Extractive lexical evidence only; not a fact checker.',
                           'Punctuation and keyword heuristics may miss relevant context.',
                           'Up to 20 retrieved excerpts considered; partial failures are listed.']}


def _v8_selftest():
    from unittest.mock import patch
    client = ResearchClient()
    with patch.object(client,'fetch',return_value={'ok':True,'text':'Water supports life.\r\nWater flows. unfinished', 'citation':'https://example.org/'}):
        row = research_report(' What is water? ', ['https://example.org'], 2, client=client)
        assert row['ok'] and row['question'] == 'What is water?'
        assert row['answer'] and row['citations'] == ['https://example.org/']
        assert row['sources'][0]['ok'] and len(row['excerpts']) <= 2
        assert not research_report('What about volcanoes?', ['https://example.org'],client=client)['ok']
        with patch.object(client,'duckduckgo_search',return_value={'ok':True,'results':[{'url':'https://example.org'}]}):
            assert research_report('water',client=client)['ok']
        with patch.object(client,'duckduckgo_search',return_value={'ok':False,'results':[],'error':'offline'}), patch.object(client,'wikipedia_search',return_value={'ok':True,'results':[{'url':'https://example.org'}]}):
            assert research_report('water',client=client)['errors']
    with patch.object(client,'fetch',return_value={'ok':False,'text':'','error':'offline'}):
        row = research_report('water', ['https://example.org'],client=client)
        assert not row['ok'] and not row['answer'] and row['errors']
    with patch.object(client,'duckduckgo_search',return_value={'ok':False,'results':[],'error':'offline'}), patch.object(client,'wikipedia_search',return_value={'ok':False,'results':[],'error':'offline'}):
        row = research_report('unfinished question',client=client)
        assert not row['ok'] and not row['sources'] and not row['answer']
    for question, urls, limit in (('',None,5), (None,None,5), ('water',[],5), ('water',['https://example.org'],True)):
        try:
            research_report(question,urls,limit,client=client)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid research report arguments')




def query_snippet(text, query, width=240):
    """Query wali asal line ka chhota hissa do; match na ho to khaali rakho."""
    query = _query(query, 1)
    if not isinstance(text, str) or type(width) is not int or width < len(query) or width > 2000:
        raise ValueError('text and snippet width are invalid')
    terms = re.findall(r'\w+', query.casefold())
    lines = text.splitlines()
    for needles in ([query.casefold()], terms):
        for line in lines:
            folded = line.casefold()
            positions = [folded.find(term) for term in needles if term and term in folded]
            if positions:
                # Asal haroof ke offsets rakho; casefold ki lambai badal sakti hai.
                match = re.search(re.escape(query), line, re.IGNORECASE)
                if match is None:
                    match = re.search('|'.join(map(re.escape, terms)), line, re.IGNORECASE) if terms else None
                start = max(0, (match.start() if match else 0) - width // 3)
                return ('…' if start else '') + line[start:start + width].strip() + ('…' if start + width < len(line) else '')
    return ''


def rank_results(query, results):
    """Nayi copies mein snippet aur score joro; barabar score ka purana tartib rakho."""
    from copy import deepcopy
    query = _query(query, 1)
    phrase = query.casefold()
    terms = set(re.findall(r'\w+', phrase))
    ranked = []
    for original in results:
        row = deepcopy(original)
        title = row.get('title', '')
        text = row.get('text', row.get('snippet', ''))
        title = title if isinstance(title, str) else ''
        text = text if isinstance(text, str) else ''
        words = set(re.findall(r'\w+', (title + '\n' + text).casefold()))
        title_words = set(re.findall(r'\w+', title.casefold()))
        row['score'] = (20 if phrase == title.casefold() else 0) + (10 if phrase in title.casefold() else 0) + 4 * len(terms & title_words) + 2 * len(terms & words) + (5 if phrase in text.casefold() else 0)
        row['snippet'] = query_snippet(text, query, max(240, len(query))) or query_snippet(title, query, max(240, len(query)))
        ranked.append(row)
    return sorted(ranked, key=lambda row: -row['score'])


class SearchClient(ResearchClient):
    """v8 ke upar TALASH v2 izafa; purane APIs aur CLI bilkul waise rehte hain.

    search(query, limit=5, provider='wikipedia', language='en') pehle leads
    leta hai, phir isi client ke cache/rate guard se unka matn parhta hai.
    Snippet sirf match wali line se; match na mile to khaali. Ranking sirf
    mile hue leads mein hoti hai, poore web ki ranking ka dawa nahi.
    query_history() purane se naye tak aakhri 100 searches ki copies deta hai.
    history_path=None par sirf RAM; path dene par JSON mein agle run tak yaad.
    Nakaam aur cached searches bhi yaad rehti hain; ghalat arguments nahi.
    Disk ki kharabi history_error mein nazar aati hai, search nahi rukti.
    Ek history file ek waqt mein ek client/process ke liye rakho.
    """
    def __init__(self, *args, history_path=None, **kwargs):
        super().__init__(*args, **kwargs)
        from pathlib import Path
        self._history = []
        self._history_path = Path(history_path).expanduser() if history_path is not None else None
        self.history_error = None
        if self._history_path is not None:
            try:
                with self._history_path.open(encoding='utf-8') as stream:
                    data = stream.read(200001)
                if len(data) > 200000:
                    raise ValueError('history too large')
                rows = json.loads(data)
                if not isinstance(rows, list) or any(not isinstance(row, dict) or set(row) != {'query','provider'} or not isinstance(row['query'], str) or not 1 <= len(row['query']) <= 500 or row['provider'] not in ('wikipedia','duckduckgo') for row in rows):
                    raise ValueError('invalid history')
                self._history = rows[-100:]
            except FileNotFoundError:
                pass
            except (OSError, ValueError, UnicodeError) as exc:
                self.history_error = str(exc)

    def query_history(self):
        """History ki alag copy do taake caller asal record na badle."""
        from copy import deepcopy
        return deepcopy(self._history)

    def _remember(self, query, provider):
        """Aakhri sau sawal rakho; disk likhai atomic aur file private rakho."""
        import os
        import tempfile
        self._history.append({'query':query, 'provider':provider})
        self._history = self._history[-100:]
        if self._history_path is None:
            return
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=self._history_path.parent, delete=False) as stream:
                temporary = stream.name
                json.dump(self._history, stream, ensure_ascii=False)
            os.replace(temporary, self._history_path)
            self.history_error = None
        except (OSError, ValueError, UnicodeError) as exc:
            self.history_error = str(exc)
        finally:
            if temporary and os.path.exists(temporary):
                os.unlink(temporary)

    def search(self, query, limit=5, provider='wikipedia', language='en'):
        """Purane providers se leads lo, match wali line dikhao aur relevance se sajao."""
        query = _query(query, limit)
        if provider not in ('wikipedia', 'duckduckgo'):
            raise ValueError('provider must be wikipedia or duckduckgo')
        language = _language(language)
        self._remember(query, provider)
        result = self.wikipedia_search(query, limit, language) if provider == 'wikipedia' else self.duckduckgo_search(query, limit)
        from copy import deepcopy
        result = deepcopy(result)
        rows, problems = [], []
        for lead in result.get('results', [])[:limit]:
            row = dict(lead)
            try:
                page = self.fetch(row.get('url'))
            except ValueError as exc:
                page = {'ok':False, 'error':str(exc)}
            if page.get('ok'):
                row['text'] = page.get('text', '')
            else:
                problems.append({'url':row.get('url'), 'error':page.get('error', 'content unavailable')})
            rows.append(row)
        result['results'] = rank_results(query, rows)
        for row in result['results']:
            row.pop('text', None)
        result['content_errors'] = problems
        result['history_error'] = self.history_error
        return result


def _search_v2_selftest():
    """Snippet, ranking, history aur purane contract ko bina internet jaancho."""
    from unittest.mock import patch
    from tempfile import TemporaryDirectory
    from pathlib import Path
    assert query_snippet('Pehli line\nWater flows here\nAakhri line', 'water') == 'Water flows here'
    assert query_snippet('kuch nahi', 'water') == ''
    assert 'water' in query_snippet('x' * 500 + 'water end', 'water')
    assert query_snippet('Unicode: پانی flows', 'پانی') == 'Unicode: پانی flows'
    rows = [{'title':'Other', 'text':'water'}, {'title':'Water', 'text':'Water flows'}, {'title':'Other', 'text':'water'}]
    ranked = rank_results('water', rows)
    assert ranked[0]['title'] == 'Water' and ranked[0]['score'] > ranked[1]['score']
    assert [row['title'] for row in rows] == ['Other','Water','Other'] and 'snippet' not in rows[0]
    assert rank_results('water', [{'title':'a'}, {'title':'b'}])[0]['title'] == 'a'
    payload = {'ok':True, 'query':'water', 'results':[{'title':'Water', 'url':'https://example.org/', 'citation':'https://example.org/'}], 'error':None}
    with TemporaryDirectory() as directory:
        path = Path(directory) / 'history.json'
        client = SearchClient(history_path=path)
        with patch(__name__ + '.wikipedia_search', return_value=payload), patch(__name__ + '.fetch_url', return_value={'ok':True,'text':'Intro\nWater flows here','citation':'https://example.org/'}):
            result = client.search(' water ')
            assert result['ok'] and result['results'][0]['snippet'] == 'Water flows here'
            assert client.search('water')['cached']
            old = client.wikipedia_search('water')
            assert old == dict(payload, cached=True) and 'snippet' not in old['results'][0]
        assert len(client.query_history()) == 2
        client.query_history().clear()
        assert len(SearchClient(history_path=path).query_history()) == 2
        for _ in range(101):
            client._remember('water', 'wikipedia')
        assert len(client.query_history()) == 100
        path.write_text('broken', encoding='utf-8')
        assert SearchClient(history_path=path).history_error
    client = SearchClient()
    with patch.object(client, 'duckduckgo_search', return_value={'ok':False,'results':[],'error':'offline'}):
        assert not client.search('water', provider='duckduckgo')['ok']
        assert client.query_history() == [{'query':'water','provider':'duckduckgo'}]
    for query, provider in (('', 'wikipedia'), ('water', 'bad')):
        try:
            client.search(query, provider=provider)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid search accepted')
    assert len(client.query_history()) == 1
    print('Talash search v2 snippet/ranking/history/legacy PASS')




def highlight_snippet(snippet, query):
    """Matn escape karo aur mile lafzon ko HTML mark mein dikhao."""
    from html import escape
    query = _query(query, 1)
    if not isinstance(snippet, str):
        raise ValueError('snippet must be text')
    terms = sorted(set(re.findall(r'\w+', query)), key=lambda word: (-len(word), word)) or [query]
    parts, end = [], 0
    for hit in re.finditer('|'.join(map(re.escape, terms)), snippet, re.IGNORECASE):
        parts.extend((escape(snippet[end:hit.start()]), '<mark>', escape(hit.group()), '</mark>'))
        end = hit.end()
    return ''.join(parts) + escape(snippet[end:])


_SearchClientV2 = SearchClient


class SearchClient(_SearchClientV2):
    """v3: mukammal result ka mahdood TTL cache, highlight aur history ki chhanai.

    Asal snippet aur purane APIs waise hi hain; snippet_highlight escaped HTML hai.
    Ek hi client dobara istemal karo; cache sirf RAM mein hai, disk par nahi.
    Query, limit, provider aur language cache ki pehchan hain. Nakaam ya adhoori
    talash cache nahi hoti. Cache hit bhi history mein aata hai, rate nahi leta.
    """
    def __init__(self, *args, **kwargs):
        from collections import OrderedDict
        super().__init__(*args, **kwargs)
        self._search_cache = OrderedDict()

    def clear_cache(self):
        """Safhon, leads aur mukammal results ke cache saaf karo."""
        super().clear_cache()
        self._search_cache.clear()

    def query_history(self, keyword=None):
        """Purani queries ko casefold keyword se chhano; khaali par sab do."""
        if keyword is not None and not isinstance(keyword, str):
            raise ValueError('history keyword must be text')
        needle = keyword.casefold() if keyword is not None else ''
        return [row for row in super().query_history() if needle in row['query'].casefold()]

    def search(self, query, limit=5, provider='wikipedia', language='en'):
        """Pehle result cache dekho, warna purani talash chala kar highlight joro."""
        from copy import deepcopy
        query = _query(query, limit)
        if provider not in ('wikipedia', 'duckduckgo'):
            raise ValueError('provider must be wikipedia or duckduckgo')
        language = _language(language)
        key = (query, limit, provider, language)
        now = self._clock()
        for expired in [key for key, (until, _) in self._search_cache.items() if until <= now]:
            del self._search_cache[expired]
        if key in self._search_cache:
            self._remember(query, provider)
            self._search_cache.move_to_end(key)
            result = deepcopy(self._search_cache[key][1])
            result['cached'] = True
            result['history_error'] = self.history_error
            return result
        result = super().search(query, limit, provider, language)
        for row in result.get('results', []):
            row['snippet_highlight'] = highlight_snippet(row['snippet'], query)
        if result.get('ok') and not result.get('content_errors') and self.ttl > 0:
            self._search_cache[key] = (self._clock() + self.ttl, deepcopy(result))
            self._search_cache.move_to_end(key)
            while len(self._search_cache) > self.max_entries:
                self._search_cache.popitem(last=False)
        return result


def _search_v3_selftest():
    """Cache, highlight, history search aur purana contract offline jaancho."""
    from unittest.mock import patch
    from tempfile import TemporaryDirectory
    from pathlib import Path
    tick = [0]
    client = SearchClient(clock=lambda: tick[0], ttl=5, max_entries=2)
    payload = {'ok':True,'query':'water','results':[{'title':'Water','url':'https://example.org/'}],'error':None}
    with patch.object(client, 'wikipedia_search', return_value=payload) as leads, patch.object(client, 'fetch', return_value={'ok':True,'text':'Water <flows> water'}) as pages:
        first = client.search(' water ')
        first['results'][0]['snippet'] = 'changed'
        hit = client.search('water')
        assert hit['cached'] and hit['results'][0]['snippet'] == 'Water <flows> water'
        assert leads.call_count == pages.call_count == 1
        client.search('water', limit=2)
        client.search('other')
        assert len(client._search_cache) == 2
        client.search('water')
        assert leads.call_count == 4
        tick[0] = 6
        client.search('water')
        assert leads.call_count == 5
        client.clear_cache()
        assert not client._search_cache and not client._cache
        client.search('water')
        assert leads.call_count == 6
    with patch.object(client, 'duckduckgo_search', return_value={'ok':False,'results':[],'error':'offline'}) as failed:
        client.search('water', provider='duckduckgo')
        client.search('water', provider='duckduckgo')
        assert failed.call_count == 2
    assert highlight_snippet('Water <flows> WATER & ice', 'water ice') == '<mark>Water</mark> &lt;flows&gt; <mark>WATER</mark> &amp; <mark>ice</mark>'
    assert highlight_snippet('پانی flows', 'پانی') == '<mark>پانی</mark> flows'
    assert highlight_snippet('<none>', 'water') == '&lt;none&gt;'
    assert highlight_snippet('a+b', '+') == 'a<mark>+</mark>b'
    assert hit['results'][0]['snippet_highlight'] == '<mark>Water</mark> &lt;flows&gt; <mark>water</mark>'
    with TemporaryDirectory() as directory:
        path = Path(directory) / 'history.json'
        saved = SearchClient(history_path=path)
        saved._remember('Water Cycle', 'wikipedia')
        saved._remember('ice', 'duckduckgo')
        saved._remember('WATER supply', 'duckduckgo')
        restored = SearchClient(history_path=path)
        matches = restored.query_history('wAtEr')
        assert [row['query'] for row in matches] == ['Water Cycle', 'WATER supply']
        matches[0]['query'] = 'changed'
        assert restored.query_history('Cycle')[0]['query'] == 'Water Cycle'
        assert restored.query_history('absent') == []
        assert restored.query_history('') == restored.query_history()
        try:
            restored.query_history(42)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid history keyword accepted')
    assert query_snippet('Water flows', 'water') == 'Water flows'
    assert 'snippet' not in payload['results'][0]
    print('Talash search v3 cache/highlight/history-search/legacy PASS')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    commands = parser.add_subparsers(dest='command')
    fetch = commands.add_parser('fetch')
    fetch.add_argument('url')
    fetch.add_argument('--timeout', type=float, default=10)
    wiki = commands.add_parser('wikipedia-search')
    wiki.add_argument('query')
    wiki.add_argument('--limit', type=int, default=5)
    wiki.add_argument('--language', default='en')
    intro = commands.add_parser('wikipedia-summary')
    intro.add_argument('title')
    intro.add_argument('--language', default='en')
    ddg = commands.add_parser('duckduckgo-search')
    ddg.add_argument('query')
    ddg.add_argument('--limit', type=int, default=5)
    cached = commands.add_parser('cache-demo')
    cached.add_argument('url')
    guarded = commands.add_parser('rate-demo')
    guarded.add_argument('url')
    summary = commands.add_parser('summarize')
    summary.add_argument('urls', nargs='+')
    summary.add_argument('--limit', type=int, default=5)
    report = commands.add_parser('report')
    report.add_argument('question')
    report.add_argument('urls', nargs='*')
    report.add_argument('--limit', type=int, default=5)
    enhanced = commands.add_parser('search')
    enhanced.add_argument('query')
    enhanced.add_argument('--limit', type=int, default=5)
    enhanced.add_argument('--provider', choices=['wikipedia','duckduckgo'], default='wikipedia')
    enhanced.add_argument('--language', default='en')
    enhanced.add_argument('--history-file', default='~/.talash_history.json')
    history = commands.add_parser('history')
    history.add_argument('--search', default=None)
    history.add_argument('--history-file', default='~/.talash_history.json')
    args = parser.parse_args()
    if args.test:
        selftest()
    elif args.command in ('search', 'history'):
        try:
            client = SearchClient(history_path=args.history_file)
            result = client.search(args.query, args.limit, args.provider, args.language) if args.command == 'search' else {'ok':client.history_error is None, 'history':client.query_history(args.search), 'error':client.history_error}
        except (ValueError, OSError) as exc:
            parser.error(str(exc))
        print(json.dumps(result, ensure_ascii=True))
        if not result['ok']:
            return 1
    elif args.command == 'wikipedia-search':
        try:
            result = wikipedia_search(args.query, args.limit, args.language)
        except ValueError as exc:
            parser.error(str(exc))
        print(json.dumps(result, ensure_ascii=True))
        if not result['ok']:
            return 1
    elif args.command == 'wikipedia-summary':
        try:
            result = wikipedia_summary(args.title, args.language)
        except ValueError as exc:
            parser.error(str(exc))
        print(json.dumps(result, ensure_ascii=True))
        if not result['ok']:
            return 1
    elif args.command == 'duckduckgo-search':
        try:
            result = duckduckgo_search(args.query, args.limit)
        except ValueError as exc:
            parser.error(str(exc))
        print(json.dumps(result, ensure_ascii=True))
        if not result['ok']:
            return 1
    elif args.command == 'cache-demo':
        try:
            client = ResearchClient()
            result = {'first':client.fetch(args.url), 'second':client.fetch(args.url)}
        except ValueError as exc:
            parser.error(str(exc))
        print(json.dumps(result, ensure_ascii=True))
        if not result['second']['ok']:
            return 1
    elif args.command == 'rate-demo':
        try:
            client = ResearchClient(ttl=0, max_requests=1)
            result = {'first':client.fetch(args.url), 'second':client.fetch(args.url)}
        except ValueError as exc:
            parser.error(str(exc))
        print(json.dumps(result, ensure_ascii=True))
        if not result['first']['ok']:
            return 1
    elif args.command == 'summarize':
        try:
            result = multi_source_summary(args.urls, args.limit)
        except ValueError as exc:
            parser.error(str(exc))
        print(json.dumps(result, ensure_ascii=True))
        if not result['ok']:
            return 1
    elif args.command == 'report':
        try:
            result = research_report(args.question, args.urls or None, args.limit)
        except ValueError as exc:
            parser.error(str(exc))
        print(json.dumps(result, ensure_ascii=True))
        if not result['ok']:
            return 1
    elif args.command == 'fetch':
        try:
            result = fetch_url(args.url, args.timeout)
        except ValueError as exc:
            parser.error(str(exc))
        print(json.dumps(result, ensure_ascii=True))
        if not result['ok']:
            return 1
    else:
        parser.error('use fetch or --test')
    return 0


if __name__ == '__main__':
    sys.exit(main())
