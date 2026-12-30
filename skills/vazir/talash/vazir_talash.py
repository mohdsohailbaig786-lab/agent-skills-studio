"""Talash v1: bounded public HTTP(S) page fetch using urllib, stdlib only.

API fetch_url(url, timeout=10); CLI: python3 vazir_talash.py fetch https://example.org
Returns {ok,url,text,citation,error}. HTML is reduced to visible text; scripts,
styles and noscript are omitted. Plain text supported. No JavaScript rendering.
Invalid URLs/limits raise ValueError. Network/HTTP/decode/oversize errors return
ok=False and a clear error; no network is needed for import or --test.
Only explicit fetch commands use the internet. No credentials/cookies are sent.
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    commands = parser.add_subparsers(dest='command')
    fetch = commands.add_parser('fetch')
    fetch.add_argument('url')
    fetch.add_argument('--timeout', type=float, default=10)
    args = parser.parse_args()
    if args.test:
        selftest()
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
