"""Vazir CONNECTER: optional owner-authorized platform adapters.
Usage: python3 skills/vazir/connecter/vazir_connecter.py --test
Inputs: environment credentials and explicit online=True; never prints secrets.
Outputs: JSON-compatible status dictionaries. Offline by default, stdlib only.
Failures: key nahi hai, offline, net nahi mila, or sanitized API errors.
Network: HTTPS only when explicitly enabled; selftest uses mock transports.
"""
import json
import os
import socket
import urllib.error
import urllib.parse
import urllib.request

VERSION = 1
KEYS = {"youtube": "YOUTUBE_ACCESS_TOKEN", "telegram": "TELEGRAM_BOT_TOKEN",
        "tiktok": "TIKTOK_ACCESS_TOKEN", "meta": "META_ACCESS_TOKEN",
        "x": "X_ACCESS_TOKEN", "email": "GMAIL_ACCESS_TOKEN", "github": "GITHUB_TOKEN"}


def result(ok=False, error=None, data=None):
    return {"ok": ok, "error": error, "data": data}


class Connector:
    def __init__(self, platform, online=False, env=None, transport=None):
        if platform not in KEYS:
            raise ValueError("unknown platform")
        self.platform = platform
        self.online = online is True
        self.env = os.environ if env is None else env
        self.transport = transport or urllib.request.urlopen

    def request(self, url, method="GET", payload=None, headers=None, raw=None):
        if not self.online:
            return result(error="offline")
        token = self.env.get(KEYS[self.platform], "").strip()
        if not token:
            return result(error="key nahi hai")
        if not url.startswith("https://"):
            return result(error="HTTPS required")
        body = raw if raw is not None else (json.dumps(payload).encode() if payload is not None else None)
        h = {"Authorization": "Bearer " + token, "Content-Type": "application/json"}
        h.update(headers or {})
        try:
            req = urllib.request.Request(url, data=body, headers=h, method=method)
            with self.transport(req, timeout=15) as response:
                data = json.loads(response.read(2097152).decode("utf-8"))
            return result(True, data=data)
        except urllib.error.HTTPError as exc:
            return result(error="API HTTP " + str(exc.code))
        except (urllib.error.URLError, TimeoutError, socket.timeout, OSError):
            return result(error="net nahi mila")
        except (ValueError, UnicodeError, TypeError):
            return result(error="invalid API response")

    def test_connection(self):
        urls = {"youtube": "https://www.googleapis.com/youtube/v3/channels?part=id&mine=true",
                "telegram": "https://api.telegram.org/bot" + self.env.get(KEYS["telegram"], "") + "/getMe",
                "tiktok": "https://open.tiktokapis.com/v2/user/info/?fields=open_id",
                "meta": "https://graph.facebook.com/v22.0/me?fields=id",
                "x": "https://api.x.com/2/users/me",
                "email": "https://gmail.googleapis.com/gmail/v1/users/me/profile",
                "github": "https://api.github.com/user"}
        return self.request(urls[self.platform])


def selftest():
    import io
    import unittest
    class Tests(unittest.TestCase):
        def test_defaults(self):
            for platform in KEYS:
                self.assertEqual(Connector(platform, env={}).test_connection()["error"], "offline")
                self.assertEqual(Connector(platform, True, {}).test_connection()["error"], "key nahi hai")
        def test_mock(self):
            calls = []
            def transport(req, timeout):
                calls.append(req)
                return io.BytesIO(b'{"id":"ok"}')
            c = Connector("github", True, {"GITHUB_TOKEN": "fixture"}, transport)
            self.assertTrue(c.test_connection()["ok"])
            self.assertEqual(len(calls), 1)
            self.assertEqual(c.request("http://example.com")["error"], "HTTPS required")
        def test_failure(self):
            def broken(req, timeout):
                raise urllib.error.URLError("secret detail")
            c = Connector("github", True, {"GITHUB_TOKEN": "fixture"}, broken)
            self.assertEqual(c.test_connection()["error"], "net nahi mila")
            c.transport = lambda req, timeout: io.BytesIO(b'not json')
            self.assertEqual(c.test_connection()["error"], "invalid API response")
            with self.assertRaises(ValueError):
                Connector("missing")
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Tests)
    return unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful()


if __name__ == "__main__":
    import sys
    if "--test" in sys.argv:
        sys.exit(0 if selftest() else 1)
    print(json.dumps({"version": VERSION, "mode": "offline", "platforms": list(KEYS)}))
