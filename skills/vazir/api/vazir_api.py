"""Vazir API v1: local stdlib HTTP health server.
Use: PORT=8000 python3 skills/vazir/api/vazir_api.py; GET /health -> ok.
Python: serve(port=None, host="127.0.0.1", server_factory=None).
Inputs: PORT (0..65535); outputs: HTTP text. Invalid ports raise ValueError.
No external network/dependencies. Local socket only when serve() is called.
--test uses mocked server lifecycle and in-memory HTTP, never binds a port.
Unauthenticated local tool; do not expose to an untrusted network.
"""
import io
import os
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from unittest.mock import Mock, patch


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

    def do_GET(self):
        if self.path == "/health":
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
    assert b"501" in request(method="POST")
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
    print("vazir api v1 selftest PASS")


if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        selftest()
    elif sys.argv[1:]:
        raise SystemExit("Use --test or no arguments; configure PORT in environment")
    else:
        serve()
