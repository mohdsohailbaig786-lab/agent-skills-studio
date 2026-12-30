"""Vazir API v4: local stdlib HTTP health server.
Use: PORT=8000 python3 skills/vazir/api/vazir_api.py; GET /health -> ok.
GET /docs -> Roman Urdu guide with bounded original docstring excerpts,
function signatures and a /call example; class APIs are not exposed.
GET /skills or /modules -> installed modules and public Python function commands.
Unavailable components have an explicit error, not a silent omission.
POST /call application/json: {"module":"language","command":"analyze",
"args":{"text":"kaise ho?"}} -> exact function JSON result. args may also be a list.
Only public functions defined in installed Vazir components are callable, not tests/main.
Commands can write files or need optional runtimes; trusted local callers only.
Python: serve(port=None, host="127.0.0.1", server_factory=None).
Inputs: PORT (0..65535); outputs: HTTP text. Invalid ports raise ValueError.
API wrapper needs no external dependencies/network; explicitly called component
commands retain their own file/network/runtime requirements.
Router imports are preferred; on import failure, the same existing component is
imported directly so sibling router failures do not disable this API.
Local socket only when serve() is called.
--test uses mocked server lifecycle and in-memory HTTP, never binds a port.
Unauthenticated local tool; do not expose to an untrusted network.
"""
import io
import importlib
import inspect
import json
from pathlib import Path
import os
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from unittest.mock import Mock, patch

ROUTED = ('language', 'planner', 'memory', 'knowledge', 'voice', 'vision')
EXCLUDED = {'main', 'selftest', 'serve', 'request', 'load_module', 'call_skill', 'list_skills', 'docs'}


def module_names():
    root = Path(__file__).resolve().parents[1]
    return sorted(p.name for p in root.iterdir()
                  if p.is_dir() and p.name != 'api'
                  and (p / ('vazir_' + p.name + '.py')).is_file())


def load_module(name):
    if not isinstance(name, str) or name not in module_names():
        raise ValueError('anjaan module')
    root = str(Path(__file__).resolve().parents[3])
    added = root not in sys.path
    if added:
        sys.path.insert(0, root)
    try:
        if name in ROUTED:
            try:
                return getattr(importlib.import_module('skills.vazir.vazir'), name)
            except (ImportError, SyntaxError, AttributeError):
                # A broken sibling router must not disable the same local skill.
                # Never repair/edit it here; use its existing component directly.
                pass
        return importlib.import_module('skills.vazir.' + name + '.vazir_' + name)
    finally:
        if added:
            sys.path.remove(root)


def commands(module):
    return {name: fn for name, fn in vars(module).items()
            if not name.startswith('_') and name not in EXCLUDED
            and inspect.isfunction(fn) and fn.__module__ == module.__name__}


def call_skill(payload):
    if not isinstance(payload, dict) or set(payload) != {'module', 'command', 'args'}:
        raise ValueError('module, command aur args zaroori hain')
    name, command, args = (payload[k] for k in ('module', 'command', 'args'))
    if not isinstance(command, str) or not isinstance(args, (dict, list)):
        raise ValueError('command naam aur args object ya list chahiye')
    fn = commands(load_module(name)).get(command)
    if fn is None:
        raise ValueError('is module ka command nahi mila')
    if isinstance(args, dict):
        inspect.signature(fn).bind(**args)
        return fn(**args)
    inspect.signature(fn).bind(*args)
    return fn(*args)


def encode_json(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False).encode('utf-8')


def _reject_constant(value):
    raise ValueError('nonfinite JSON')


def _call_tests():
    payload = {'module': 'language', 'command': 'analyze', 'args': {'text': '  kaise ho? موسم  '}}
    assert call_skill(payload) == load_module('language').analyze(payload['args']['text'])
    assert call_skill(dict(payload, args=[''])) == load_module('language').analyze('')
    for invalid in (None, [], {}, dict(payload, module='os'),
                    dict(payload, command='selftest'), dict(payload, command='plan'),
                    dict(payload, args='bad'), dict(payload, args={}),
                    dict(payload, module='../language')):
        try:
            call_skill(invalid)
        except (ValueError, TypeError):
            pass
        else:
            raise AssertionError(invalid)
    body = encode_json(payload)
    headers = b'Content-Type: application/json\r\nContent-Length: ' + str(len(body)).encode() + b'\r\n'
    response = request('POST', '/call', body, headers)
    assert b'200 OK' in response
    assert json.loads(response.split(b'\r\n\r\n', 1)[1]) == call_skill(payload)
    assert b'404' in request('POST', '/missing')
    assert b'411' in request('POST', '/call')
    for raw, hdr, status in (
        (b'{', b'Content-Length: 1\r\nContent-Type: application/json\r\n', b'400'),
        (b'', b'Content-Length: -1\r\n', b'400'),
        (b'', b'Content-Length: 65537\r\n', b'413'),
        (b'', b'Content-Length: 0\r\n', b'415'),
        (b'', b'Content-Length: 10\r\nContent-Type: application/json\r\n', b'400')):
        assert status in request('POST', '/call', raw, hdr)
    with patch(__name__ + '.call_skill', side_effect=RuntimeError('private detail')):
        response = request('POST', '/call', body, headers)
        assert b'500' in response and b'private detail' not in response
    for name in ('talash', 'dimaag', 'connecter', 'cli', 'plugin'):
        assert load_module(name).__name__.endswith('.vazir_' + name)


def list_skills():
    """Installed module names mapped to their public Python function commands."""
    result = {}
    for name in module_names():
        try:
            result[name] = {'commands': sorted(commands(load_module(name)))}
        except Exception:
            result[name] = {'commands': [], 'error': 'module import nahi hua; local runtime jaancho'}
    return result


def _list_tests():
    skills = list_skills()
    assert set(skills) == set(module_names())
    assert 'analyze' in skills['language']['commands']
    assert 'plan' in skills['planner']['commands']
    assert 'plan' not in skills['language']['commands']
    assert 'selftest' not in skills['language']['commands']
    for name, row in skills.items():
        assert 'error' not in row, (name, row)
        assert row['commands'] == sorted(commands(load_module(name)))
    for path in ('/skills', '/modules'):
        response = request(path=path)
        assert b'200 OK' in response
        assert json.loads(response.split(b'\r\n\r\n', 1)[1]) == skills
    with patch(__name__ + '.load_module', side_effect=ImportError('secret')):
        assert all(row['error'] and row['commands'] == [] for row in list_skills().values())
        assert 'secret' not in json.dumps(list_skills())


# Short Roman Urdu glosses of the installed components' usage docstrings.
# The bounded original excerpt remains alongside each gloss for traceability.
_PURPOSES = {
    'language': 'Hindi, Urdu aur Hinglish matn ka tajziya aur lafzi talaash.',
    'planner': 'Kaam chalaye baghair wazeh qadam aur unki tarteeb ka mansuba banao.',
    'memory': 'Pasand, guftagu aur kaamon ki yaad local JSON mein rakho; class API alag hai.',
    'knowledge': 'Local matn mein talaash karo aur asal satron ke hawale pao.',
    'voice': 'Matn ke taqreebi awaazi tokens aur WAV cues; qudrati awaaz ki guarantee nahi.',
    'vision': 'Local tasveer se OCR matn nikalo; local OCR runtime alag chahiye.',
    'talash': 'Web safhe ka matn aur hawale nikalo; fetch aur search ko internet chahiye.',
    'dimaag': 'Ikhtiyari madadgar aur offline skill mashwara; khud koi skill nahi chalata.',
    'connecter': 'Malik ki ijazat wale platform adapters; aam tor par offline, class API alag hai.',
    'cli': 'Module aur uska wazeh command terminal se chalao; history local aur plaintext hai.',
    'plugin': 'Sirf bharosemand local Python plugins lagao, dekho ya hatao; yeh sandbox nahi.',
    'haath': 'Wazeh hukm par local file copy, move ya rename karo; overwrite nahi hota.',
    'kaan': 'Local audio se matn nikalo; pehle se laga Vosk aur munasib model chahiye.',
    'chor': 'Local video ki editing ki tarteeb samjho; media kaam ko local ffmpeg chahiye.',
}


def docs():
    """Brief Roman Urdu guide with current, bounded module-docstring evidence."""
    rows = {}
    for name in module_names():
        try:
            module = load_module(name)
            source = inspect.getdoc(module) or ''
            available = commands(module)
            sample = sorted(available)[:6]
            rows[name] = {
                'maqsad': (_PURPOSES.get(name, 'Is module ka kaam asal docstring ke hawale mein dekho.')
                           if source else 'Is module ki docstring dastiyab nahi; maqsad ka andaza nahi lagaya.'),
                'asal_docstring': ' '.join(source.split())[:240],
                'commands': {key: str(inspect.signature(available[key]))[:240] for key in sample},
                'baqi_commands': max(0, len(available) - len(sample)),
                'tareeqa': 'POST /call mein module=' + name + ', usi ka command aur args object ya list bhejo.',
            }
        except Exception:
            rows[name] = {'error': 'Module ki madad nahi khul saki; local runtime jaancho.'}
    return {
        'madad': 'Pehle /skills se tamam commands dekho. Neeche docstrings ka chhota Roman Urdu khulasa aur asal hawala hai.',
        'misaal': {'module': 'language', 'command': 'analyze', 'args': {'text': 'kaise ho?'}},
        'had': 'Sirf public Python functions; classes, private helpers aur main/selftest nahi. Asal hawala apni zaban mein hai, poora tarjuma nahi. Local bharosemand istemaal; file aur internet wale commands soch kar chalao.',
        'modules': rows,
    }


def _docs_tests():
    original_import = importlib.import_module
    def broken_router(path):
        if path == 'skills.vazir.vazir':
            raise SyntaxError('sibling router broken')
        return original_import(path)
    with patch.object(importlib, 'import_module', side_effect=broken_router):
        assert load_module('language').analyze('hello') == call_skill(
            {'module': 'language', 'command': 'analyze', 'args': ['hello']})
        assert 'analyze' in list_skills()['language']['commands']
        assert 'error' not in docs()['modules']['language']
    result = docs()
    assert set(result['modules']) == set(module_names())
    assert 'Roman Urdu' in result['madad']
    assert result['misaal']['command'] == 'analyze'
    for name, row in result['modules'].items():
        assert 'error' not in row, (name, row)
        assert row['asal_docstring'] == ' '.join((inspect.getdoc(load_module(name)) or '').split())[:240]
        assert len(row['commands']) <= 6
        assert set(row['commands']) <= set(commands(load_module(name)))
        assert 'POST /call' in row['tareeqa']
    response = request(path='/docs')
    assert b'200 OK' in response and b'application/json' in response
    assert json.loads(response.split(b'\r\n\r\n', 1)[1]) == result
    assert b'404' in request(path='/docs-missing')
    with patch(__name__ + '.module_names', return_value=['unknown']):
        with patch(__name__ + '.load_module', side_effect=ImportError('private path')):
            assert 'error' in docs()['modules']['unknown']
            assert 'private path' not in json.dumps(docs())
        from types import ModuleType
        empty = ModuleType('empty')
        with patch(__name__ + '.load_module', return_value=empty):
            row = docs()['modules']['unknown']
            assert row['asal_docstring'] == '' and row['commands'] == {}
            assert 'dastiyab nahi' in row['maqsad']
            empty.__doc__ = 'A new component without a curated gloss.'
            assert 'asal docstring' in docs()['modules']['unknown']['maqsad']


def port_number(value):
    if isinstance(value, bool):
        raise ValueError("invalid port")
    try:
        result = int(value)
    except (TypeError, ValueError):
        raise ValueError("invalid port") from None
    if str(result) != str(value) or not 0 <= result <= 65535:
        raise ValueError("invalid port")
    return result


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, status, body, content_type="text/plain; charset=utf-8"):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path != '/call':
            self.reply(404, b'not found')
            return
        try:
            if self.headers.get('Transfer-Encoding') is not None:
                self.reply(400, b'unsupported transfer encoding')
                return
            lengths = self.headers.get_all('Content-Length', [])
            if not lengths:
                self.reply(411, b'content length required')
                return
            if len(lengths) != 1 or not lengths[0].isascii() or not lengths[0].isdigit():
                raise ValueError('invalid length')
            length = int(lengths[0])
            if length > 65536:
                self.reply(413, b'body too large')
                return
            if self.headers.get_content_type() != 'application/json':
                self.reply(415, b'application/json required')
                return
            raw = self.rfile.read(length)
            if len(raw) != length:
                raise ValueError('incomplete body')
            payload = json.loads(raw.decode('utf-8'), parse_constant=_reject_constant)
            body = encode_json(call_skill(payload))
        except (ValueError, TypeError, KeyError, UnicodeError):
            self.reply(400, b'invalid request or command arguments')
            return
        except Exception:
            self.reply(500, b'local command failed; check local runtime')
            return
        self.reply(200, body, 'application/json; charset=utf-8')

    def do_GET(self):
        if self.path in ("/skills", "/modules"):
            self.reply(200, encode_json(list_skills()), "application/json; charset=utf-8")
        elif self.path == "/docs":
            self.reply(200, encode_json(docs()), "application/json; charset=utf-8")
        elif self.path == "/health":
            self.reply(200, b"ok")
        else:
            self.reply(404, b"not found")


def serve(port=None, host="127.0.0.1", server_factory=None):
    port = port_number(os.environ.get("PORT", "8000") if port is None else port)
    factory = HTTPServer if server_factory is None else server_factory
    server = factory((host, port), Handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


def request(method="GET", path="/health", body=b"", headers=b""):
    """In-memory HTTP harness; no socket or real port."""
    connection = Mock()
    connection.makefile.return_value = io.BytesIO(
        method.encode() + b" " + path.encode() + b" HTTP/1.0\r\n"
        + headers + b"\r\n" + body)
    Handler(connection, ("127.0.0.1", 1234), Mock())
    return b"".join(call.args[0] for call in connection.sendall.call_args_list)


def selftest():
    assert request().endswith(b"\r\nok")
    assert b"200 OK" in request()
    assert b"404" in request(path="/missing")
    assert b"404" in request(method="POST")
    _call_tests()
    _list_tests()
    _docs_tests()
    for value in ("oops", "", -1, 65536, None, True, 1.5):
        try:
            port_number(value)
        except ValueError:
            pass
        else:
            raise AssertionError(value)
    for value in (0, 8000, 65535):
        assert port_number(value) == value
    factory = Mock()
    with patch.dict(os.environ, {"PORT": "8123"}):
        serve(server_factory=factory)
    factory.assert_called_once_with(("127.0.0.1", 8123), Handler)
    factory.return_value.serve_forever.assert_called_once_with()
    factory.return_value.server_close.assert_called_once_with()
    for error in (KeyboardInterrupt(), RuntimeError("start failed")):
        factory = Mock()
        factory.return_value.serve_forever.side_effect = error
        try:
            serve(0, server_factory=factory)
        except RuntimeError:
            assert isinstance(error, RuntimeError)
        factory.return_value.server_close.assert_called_once_with()
    with patch(__name__ + ".HTTPServer") as factory:
        try:
            serve("bad")
        except ValueError:
            pass
        else:
            raise AssertionError("bad port accepted")
        factory.assert_not_called()
    print("vazir api v4 selftest PASS")


if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        selftest()
    elif sys.argv[1:]:
        raise SystemExit("Use --test or no arguments; configure PORT in environment")
    else:
        serve()
