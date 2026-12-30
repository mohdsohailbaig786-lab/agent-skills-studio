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

VERSION = 4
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
            if not isinstance(data, dict):
                return result(error="invalid API response")
            error = data.get("error")
            if data.get("ok") is False or (error and (not isinstance(error, dict) or error.get("code") != "ok")):
                return result(error="platform rejected request")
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



class YouTube(Connector):
    def __init__(self, **kwargs):
        super().__init__("youtube", **kwargs)

    def list_resource(self, resource, **params):
        if resource not in ("channels", "search", "commentThreads"):
            return result(error="invalid resource")
        return self.request("https://www.googleapis.com/youtube/v3/" + resource + "?" + urllib.parse.urlencode(params))

    def stats(self, channel_id):
        if not isinstance(channel_id, str) or not channel_id.strip():
            return result(error="channel id required")
        return self.list_resource("channels", part="statistics,snippet", id=channel_id.strip())

    def latest_videos(self, channel_id, limit=5):
        if not isinstance(channel_id, str) or not channel_id.strip() or type(limit) is not int or not 1 <= limit <= 50:
            return result(error="invalid channel or limit")
        return self.list_resource("search", part="snippet", channelId=channel_id.strip(), type="video", order="date", maxResults=limit)

    def comments(self, video_id, limit=20):
        if not isinstance(video_id, str) or not video_id.strip() or type(limit) is not int or not 1 <= limit <= 100:
            return result(error="invalid video or limit")
        return self.list_resource("commentThreads", part="snippet", videoId=video_id.strip(), maxResults=limit)


    def upload(self, video_file, title, description="", approved=False):
        """Private-by-default upload; OAuth youtube.upload scope and owner approval required."""
        if not approved:
            return result(error="owner approval required")
        if not self.online:
            return result(error="offline")
        if not self.env.get(KEYS["youtube"], "").strip():
            return result(error="key nahi hai")
        if not isinstance(title, str) or not title.strip() or len(title) > 100 or not isinstance(description, str):
            return result(error="invalid title or description")
        try:
            if os.path.getsize(video_file) > 25 * 1024 * 1024:
                return result(error="video exceeds 25 MiB limit")
            with open(video_file, "rb") as stream:
                video = stream.read(25 * 1024 * 1024 + 1)
        except (OSError, TypeError, ValueError):
            return result(error="video file nahi mila")
        if not video or len(video) > 25 * 1024 * 1024:
            return result(error="invalid video size")
        boundary = "vazir_" + __import__("uuid").uuid4().hex
        metadata = json.dumps({"snippet": {"title": title.strip(), "description": description}, "status": {"privacyStatus": "private"}}).encode()
        body = ("--" + boundary + "\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n").encode() + metadata
        body += ("\r\n--" + boundary + "\r\nContent-Type: application/octet-stream\r\n\r\n").encode() + video + ("\r\n--" + boundary + "--\r\n").encode()
        return self.request("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=multipart&part=snippet,status", "POST", headers={"Content-Type": "multipart/related; boundary=" + boundary}, raw=body)


def feature_test_2():
    import io
    calls = []
    def mock(req, timeout):
        calls.append(req.full_url)
        return io.BytesIO(b'{"items":[]}')
    c = YouTube(online=True, env={"YOUTUBE_ACCESS_TOKEN": "fixture"}, transport=mock)
    assert c.stats("channel")["ok"]
    assert c.latest_videos("channel")["ok"]
    assert c.comments("video")["ok"]
    assert "order=date" in calls[1]
    assert not c.stats("  ")["ok"]
    assert not c.latest_videos(None)["ok"]
    assert not c.comments("video", 101)["ok"]
    assert YouTube(env={}).stats("channel")["error"] == "offline"


def feature_test_3():
    import io
    import tempfile
    calls = []
    def mock(req, timeout):
        calls.append(req)
        return io.BytesIO(b'{"id":"uploaded"}')
    c = YouTube(online=True, env={"YOUTUBE_ACCESS_TOKEN": "fixture"}, transport=mock)
    assert not c.upload("absent", "title")["ok"]
    assert c.upload("absent", "title", approved=True)["error"] == "video file nahi mila"
    with tempfile.NamedTemporaryFile() as f:
        f.write(b"mock-video"); f.flush()
        assert c.upload(f.name, "Title", "Description", approved=True)["ok"]
        assert b"mock-video" in calls[0].data
        assert b'"privacyStatus": "private"' in calls[0].data
        assert not c.upload(f.name, "", approved=True)["ok"]
    assert not YouTube(env={}).upload("x", "title", approved=True)["ok"]



class Telegram(Connector):
    def __init__(self, **kwargs):
        super().__init__("telegram", **kwargs)

    def call(self, method, payload=None):
        if method not in ("getMe", "getUpdates", "sendMessage"):
            return result(error="invalid Telegram method")
        token = self.env.get(KEYS["telegram"], "")
        return self.request("https://api.telegram.org/bot" + urllib.parse.quote(token, safe=":") + "/" + method, "POST", payload or {})

    def send(self, chat_id, text, approved=False):
        if not approved:
            return result(error="owner approval required")
        if not isinstance(chat_id, (str, int)) or not str(chat_id).strip() or not isinstance(text, str) or not 1 <= len(text) <= 4096:
            return result(error="invalid chat or text")
        return self.call("sendMessage", {"chat_id": chat_id, "text": text})

    def read(self, offset=0, limit=20):
        if type(offset) is not int or offset < 0 or type(limit) is not int or not 1 <= limit <= 100:
            return result(error="invalid offset or limit")
        return self.call("getUpdates", {"offset": offset, "limit": limit, "timeout": 0, "allowed_updates": ["message"]})


def feature_test_4():
    import io
    calls = []
    def mock(req, timeout):
        calls.append(req)
        return io.BytesIO(b'{"ok":true,"result":[]}')
    c = Telegram(online=True, env={"TELEGRAM_BOT_TOKEN": "fixture"}, transport=mock)
    assert c.send(1, "hello", approved=True)["ok"]
    assert c.read(5)["ok"]
    assert json.loads(calls[1].data)["offset"] == 5
    assert not c.send(1, "hello")["ok"]
    assert not c.send(None, "", approved=True)["ok"]
    assert not c.read(-1)["ok"]
    assert Telegram(env={}).read()["error"] == "offline"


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
    feature_test_2()
    feature_test_3()
    feature_test_4()
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Tests)
    return unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful()


if __name__ == "__main__":
    import sys
    if "--test" in sys.argv:
        sys.exit(0 if selftest() else 1)
    print(json.dumps({"version": VERSION, "mode": "offline", "platforms": list(KEYS)}))
