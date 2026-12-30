"""Vazir CONNECTER: optional owner-authorized platform adapters.
Usage: python3 skills/vazir/connecter/vazir_connecter.py --test
Inputs: environment credentials and explicit online=True; never prints secrets.
Outputs: JSON-compatible status dictionaries. Offline by default, stdlib only.
Failures: key nahi hai, offline, net nahi mila, or sanitized API errors.
Network: HTTPS only when explicitly enabled; selftest uses mock transports.

Environment: YOUTUBE_ACCESS_TOKEN, TELEGRAM_BOT_TOKEN, TIKTOK_ACCESS_TOKEN,
META_ACCESS_TOKEN, X_ACCESS_TOKEN, GMAIL_ACCESS_TOKEN, GITHUB_TOKEN.
OAuth tokens are obtained by the owner, never generated, saved or logged here.
Example: YouTube().latest_videos("channel-id") returns offline, no network.
Example: Telegram(online=True).send(chat_id, "hello", approved=True).
TikTok/Meta/X require enabled=True and free_access=True after independent
no-cost entitlement review. This flag is not proof a platform plan is free.
Gmail requires standard_tier=True (Standard Tier never incurs Cloud charges).
Never enable paid/scaled tiers. No route buys quota, ads, paid broadcasts or plans.
Multi-post targets are explicit named adapter/options tuples; success may be
partial and no failed/uncertain write is retried automatically.
YouTube uploads are private, <=25 MiB. TikTok needs an approved app, video.publish
scope and verified hosted media; Instagram requires a professional linked account.
GitHub management is read-only: owner repos, latest deployment, sampled Actions.
No OAuth refresh flow or secret persistence. Expired credentials return API errors.

"""
import json
import os
import socket
import urllib.error
import urllib.parse
import urllib.request

VERSION = 10
KEYS = {"youtube": "YOUTUBE_ACCESS_TOKEN", "telegram": "TELEGRAM_BOT_TOKEN",
        "tiktok": "TIKTOK_ACCESS_TOKEN", "meta": "META_ACCESS_TOKEN",
        "x": "X_ACCESS_TOKEN", "email": "GMAIL_ACCESS_TOKEN", "github": "GITHUB_TOKEN"}


def result(ok=False, error=None, data=None):
    return {"ok": ok, "error": error, "data": data}


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _open(req, timeout):
    return urllib.request.build_opener(_NoRedirect()).open(req, timeout=timeout)


class Connector:
    def __init__(self, platform, online=False, env=None, transport=None):
        if platform not in KEYS:
            raise ValueError("unknown platform")
        self.platform = platform
        self.online = online is True
        self.env = os.environ if env is None else env
        self.transport = transport or _open

    def request(self, url, method="GET", payload=None, headers=None, raw=None):
        if not self.online:
            return result(error="offline")
        token = self.env.get(KEYS[self.platform], "")
        if not isinstance(token, str) or not token.strip():
            return result(error="key nahi hai")
        token = token.strip()
        if not isinstance(url, str) or not url.startswith("https://"):
            return result(error="HTTPS required")
        hosts = {"youtube": "www.googleapis.com", "telegram": "api.telegram.org",
                 "tiktok": "open.tiktokapis.com", "meta": "graph.facebook.com",
                 "x": "api.x.com", "email": "gmail.googleapis.com", "github": "api.github.com"}
        parsed = urllib.parse.urlsplit(url)
        if parsed.netloc != hosts[self.platform]:
            return result(error="platform host required")
        try:
            body = raw if raw is not None else (json.dumps(payload).encode() if payload is not None else None)
            h = {"Authorization": "Bearer " + token, "Content-Type": "application/json"}
            h.update(headers or {})
            req = urllib.request.Request(url, data=body, headers=h, method=method)
            with self.transport(req, timeout=15) as response:
                data = json.loads(response.read(2097152).decode("utf-8"))
            if self.platform == "github" and isinstance(data, list):
                return result(True, data=data)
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
                "telegram": "https://api.telegram.org/bot" + str(self.env.get(KEYS["telegram"], "") or "") + "/getMe",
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
        token = str(self.env.get(KEYS["telegram"], "") or "")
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



class OptionalConnector(Connector):
    """Explicit enable plus reviewed no-cost account entitlement; no paid routes."""
    def __init__(self, platform, enabled=False, free_access=False, **kwargs):
        super().__init__(platform, **kwargs)
        self.enabled = enabled is True
        self.free_access = free_access is True

    def request(self, *args, **kwargs):
        if not self.enabled:
            return result(error="connector default off")
        if not self.free_access:
            return result(error="free API access not verified")
        return super().request(*args, **kwargs)


class TikTok(OptionalConnector):
    """Official Direct Post API; app approval, video.publish scope and verified-domain URL required.
    Reference: https://developers.tiktok.com/doc/content-posting-api-get-started/
    A successful init is pending processing, not a confirmed public post.
    """
    def __init__(self, app_approved=False, **kwargs):
        super().__init__("tiktok", **kwargs)
        self.app_approved = app_approved is True

    def post(self, text, video_url=None, approved=False, verified_domain=False):
        if not approved or not self.app_approved:
            return result(error="owner and TikTok app approval required")
        if not isinstance(text, str) or not 1 <= len(text) <= 2200 or not isinstance(video_url, str) or not video_url.startswith("https://") or not verified_domain:
            return result(error="title and verified HTTPS video URL required")
        info = self.request("https://open.tiktokapis.com/v2/post/publish/creator_info/query/", "POST", {})
        if not info["ok"]:
            return info
        privacy = info["data"].get("data", {}).get("privacy_level_options", [])
        if "SELF_ONLY" not in privacy:
            return result(error="private posting unavailable")
        return self.request("https://open.tiktokapis.com/v2/post/publish/video/init/", "POST", {
            "post_info": {"title": text, "privacy_level": "SELF_ONLY", "disable_comment": True, "disable_duet": True, "disable_stitch": True},
            "source_info": {"source": "PULL_FROM_URL", "video_url": video_url}})

    def status(self, publish_id):
        if not isinstance(publish_id, str) or not publish_id.strip():
            return result(error="publish id required")
        return self.request("https://open.tiktokapis.com/v2/post/publish/status/fetch/", "POST", {"publish_id": publish_id})


def feature_test_5():
    import io
    calls = []
    def mock(req, timeout):
        calls.append(req)
        return io.BytesIO(b'{"data":{"privacy_level_options":["SELF_ONLY"],"publish_id":"p"},"error":{"code":"ok"}}')
    kwargs = {"online": True, "env": {"TIKTOK_ACCESS_TOKEN": "fixture"}, "transport": mock}
    c = TikTok(enabled=True, free_access=True, app_approved=True, **kwargs)
    assert c.post("title", "https://example.com/video.mp4", True, True)["ok"]
    assert len(calls) == 2
    assert c.status("p")["ok"]
    assert not c.post("title", "https://example.com/video.mp4")["ok"]
    assert not c.post("title", "http://example.com/video.mp4", True, True)["ok"]
    assert not TikTok(**kwargs).test_connection()["ok"]
    assert not TikTok(enabled=True, **kwargs).test_connection()["ok"]



class Meta(OptionalConnector):
    """Graph API for owner Pages and linked Instagram professional accounts.
    Reference: https://developers.facebook.com/docs/instagram-platform/content-publishing/
    Facebook Page token: pages_manage_posts; Instagram: instagram_content_publish.
    """
    def __init__(self, **kwargs):
        super().__init__("meta", **kwargs)

    def graph(self, object_id, edge="", payload=None):
        if not isinstance(object_id, str) or not object_id.isdigit():
            return result(error="numeric Graph id required")
        url = "https://graph.facebook.com/v22.0/" + object_id + ("/" + edge if edge else "")
        return self.request(url, "POST" if payload is not None else "GET", payload)

    def facebook(self, page_id, text, approved=False):
        if not approved:
            return result(error="owner approval required")
        if not isinstance(text, str) or not text.strip():
            return result(error="text required")
        return self.graph(page_id, "feed", {"message": text})

    def instagram(self, account_id, text, image_url, approved=False):
        if not approved:
            return result(error="owner approval required")
        if not isinstance(text, str) or not isinstance(image_url, str) or not image_url.startswith("https://"):
            return result(error="caption and public HTTPS JPEG URL required")
        container = self.graph(account_id, "media", {"image_url": image_url, "caption": text})
        if not container["ok"]:
            return container
        cid = container["data"].get("id")
        if not isinstance(cid, str) or not cid.isdigit():
            return result(error="invalid container response")
        ready = self.request("https://graph.facebook.com/v22.0/" + cid + "?fields=status_code")
        if not ready["ok"]:
            return ready
        if ready["data"].get("status_code") != "FINISHED":
            return result(error="container not ready; inspect status before publishing", data={"container_id": cid})
        return self.graph(account_id, "media_publish", {"creation_id": cid})

    def post(self, text, page_id=None, account_id=None, image_url=None, approved=False):
        if page_id and not account_id:
            return self.facebook(page_id, text, approved)
        if account_id and not page_id:
            return self.instagram(account_id, text, image_url, approved)
        return result(error="choose exactly one Facebook Page or Instagram account")


def feature_test_6():
    import io
    calls = []
    def mock(req, timeout):
        calls.append(req)
        return io.BytesIO(b'{"id":"123","status_code":"FINISHED"}')
    c = Meta(online=True, enabled=True, free_access=True, env={"META_ACCESS_TOKEN": "fixture"}, transport=mock)
    assert c.facebook("123", "hello", True)["ok"]
    assert c.instagram("123", "caption", "https://example.com/image.jpg", True)["ok"]
    assert len(calls) == 4
    assert not c.facebook("../me", "hello", True)["ok"]
    assert not c.facebook("123", "hello")["ok"]
    assert not c.instagram("123", "caption", None, True)["ok"]
    assert not Meta(env={}).test_connection()["ok"]
    c.transport = lambda req, timeout: io.BytesIO(b'{"id":"123","status_code":"IN_PROGRESS"}')
    assert not c.instagram("123", "caption", "https://example.com/image.jpg", True)["ok"]



class X(OptionalConnector):
    """X API v2; disabled unless no-cost access is independently verified.
    No paid plan is selected, purchased or assumed. OAuth user-context token required.
    Reference: https://docs.x.com/x-api/posts/create-post
    """
    def __init__(self, **kwargs):
        super().__init__("x", **kwargs)

    def post(self, text, approved=False):
        if not approved:
            return result(error="owner approval required")
        if not isinstance(text, str) or not text.strip() or len(text) > 280:
            return result(error="text must be 1 to 280 characters")
        return self.request("https://api.x.com/2/tweets", "POST", {"text": text})


def feature_test_7():
    import io
    calls = []
    def mock(req, timeout):
        calls.append(req)
        return io.BytesIO(b'{"data":{"id":"tweet"}}')
    c = X(online=True, enabled=True, free_access=True, env={"X_ACCESS_TOKEN": "fixture"}, transport=mock)
    assert c.post("hello", True)["ok"]
    assert json.loads(calls[0].data) == {"text": "hello"}
    assert not c.post("hello")["ok"]
    assert not c.post(" " * 281, True)["ok"]
    assert not c.post(None, True)["ok"]
    assert not X(env={}).test_connection()["ok"]
    assert not X(enabled=True, online=True, env={}).post("hello", True)["ok"]



def multi_post(text, targets, approved=False):
    """One explicit owner-approved post across selected accounts, concurrently.
    targets: {label: (adapter, options)}; partial failures retained, never auto-retried.
    Disabled adapters report skipped/failure, never fabricate a successful post.
    YouTube options need video_file; TikTok needs a verified-domain video_url;
    Instagram needs image_url+account_id; Telegram needs chat_id; X needs no options.
    """
    from concurrent.futures import ThreadPoolExecutor
    if not approved:
        return result(error="owner approval required")
    if not isinstance(text, str) or not text.strip() or not isinstance(targets, dict) or not 1 <= len(targets) <= 8:
        return result(error="invalid text or targets")
    for label, target in targets.items():
        if not isinstance(label, str) or not label or not isinstance(target, tuple) or len(target) != 2 or not isinstance(target[1], dict):
            return result(error="invalid target plan")
        if not isinstance(target[0], (YouTube, Telegram, TikTok, Meta, X)) or any(k in target[1] for k in ("text", "approved", "title")):
            return result(error="unsupported target or reserved option")
    def send(item):
        label, (adapter, options) = item
        try:
            if isinstance(adapter, YouTube):
                answer = adapter.upload(title=text, approved=True, **options)
            elif isinstance(adapter, Telegram):
                answer = adapter.send(text=text, approved=True, **options)
            else:
                answer = adapter.post(text=text, approved=True, **options)
            return label, answer
        except Exception:
            return label, result(error="target failed; inspect before retry")
    with ThreadPoolExecutor(max_workers=min(8, len(targets))) as pool:
        answers = dict(pool.map(send, targets.items()))
    return result(all(a["ok"] for a in answers.values()), data=answers)


def feature_test_8():
    import io
    def mock(req, timeout):
        return io.BytesIO(b'{"ok":true,"data":{"id":"p"}}')
    telegram = Telegram(online=True, env={"TELEGRAM_BOT_TOKEN": "fixture"}, transport=mock)
    x = X(online=True, enabled=True, free_access=True, env={"X_ACCESS_TOKEN": "fixture"}, transport=mock)
    answer = multi_post("hello", {"telegram": (telegram, {"chat_id": 1}), "x": (x, {})}, True)
    assert answer["ok"] and len(answer["data"]) == 2
    answer = multi_post("hello", {"telegram": (telegram, {"chat_id": 1}), "x": (X(env={}), {})}, True)
    assert not answer["ok"] and answer["data"]["telegram"]["ok"]
    assert not multi_post("hello", {}, True)["ok"]
    assert not multi_post("hello", {"t": (telegram, {})})["ok"]
    assert not multi_post("hello", {"t": (telegram, {"approved": True})}, True)["ok"]



class Gmail(Connector):
    """Gmail REST API using owner OAuth gmail.readonly/gmail.send scopes.
    Standard Tier only; no Scaled Tier route, no OAuth token refresh or storage.
    Reference: https://developers.google.com/workspace/gmail/api/guides/quotas
    """
    ROOT = "https://gmail.googleapis.com/gmail/v1/users/me"

    def __init__(self, standard_tier=False, **kwargs):
        super().__init__("email", **kwargs)
        self.standard_tier = standard_tier is True

    def request(self, *args, **kwargs):
        if not self.standard_tier:
            return result(error="confirm free Standard Tier first")
        return super().request(*args, **kwargs)

    def read(self, message_id=None, query="", limit=10):
        if message_id is not None:
            if not isinstance(message_id, str) or not message_id.isalnum():
                return result(error="invalid message id")
            return self.request(self.ROOT + "/messages/" + message_id + "?format=full")
        if not isinstance(query, str) or type(limit) is not int or not 1 <= limit <= 100:
            return result(error="invalid query or limit")
        return self.request(self.ROOT + "/messages?" + urllib.parse.urlencode({"q": query, "maxResults": limit}))

    def send(self, to, subject, body, approved=False, thread_id=None, reply_id=None, references=None):
        import base64
        from email.message import EmailMessage
        from email.utils import parseaddr
        if not approved:
            return result(error="owner approval required")
        if not all(isinstance(x, str) for x in (to, subject, body)) or not body.strip():
            return result(error="recipient, subject and body required")
        address = parseaddr(to)[1]
        if "@" not in address or any(ch in to + subject for ch in "\r\n"):
            return result(error="invalid email headers")
        if thread_id is not None and (not isinstance(thread_id, str) or not thread_id.isalnum()):
            return result(error="invalid thread id")
        if any(value is not None and (not isinstance(value, str) or "\n" in value or "\r" in value) for value in (reply_id, references)):
            return result(error="invalid reply headers")
        message = EmailMessage()
        message["To"] = to
        message["Subject"] = subject
        if reply_id:
            message["In-Reply-To"] = reply_id
        if references:
            message["References"] = references
        message.set_content(body)
        payload = {"raw": base64.urlsafe_b64encode(message.as_bytes()).decode("ascii")}
        if thread_id:
            payload["threadId"] = thread_id
        return self.request(self.ROOT + "/messages/send", "POST", payload)

    def reply(self, message_id, body, approved=False):
        if not approved:
            return result(error="owner approval required")
        original = self.read(message_id)
        if not original["ok"]:
            return original
        message = original["data"]
        payload = message.get("payload")
        if not isinstance(payload, dict):
            return result(error="incomplete reply metadata")
        headers = payload.get("headers", [])
        if not isinstance(headers, list) or not all(isinstance(h, dict) and isinstance(h.get("name"), str) and isinstance(h.get("value"), str) for h in headers):
            return result(error="invalid message headers")
        values = {h.get("name", "").lower(): h.get("value", "") for h in headers}
        to = values.get("reply-to") or values.get("from", "")
        mid = values.get("message-id")
        thread = message.get("threadId")
        subject = values.get("subject", "")
        if not isinstance(subject, str) or not isinstance(mid, str) or not mid or not thread:
            return result(error="incomplete reply metadata")
        if not subject.lower().startswith("re:"):
            subject = "Re: " + subject
        refs = (values.get("references", "") + " " + mid).strip()
        return self.send(to, subject, body, True, thread, mid, refs)


def feature_test_9():
    import io
    import base64
    from email import message_from_bytes
    calls = []
    def mock(req, timeout):
        calls.append(req)
        if req.method == "GET" and "/messages/" in req.full_url:
            return io.BytesIO(json.dumps({"threadId": "abc", "payload": {"headers": [
                {"name": "From", "value": "sender@example.com"}, {"name": "Subject", "value": "Hello"},
                {"name": "Message-ID", "value": "<original@example.com>"}]}}).encode())
        return io.BytesIO(b'{"id":"abc"}')
    c = Gmail(standard_tier=True, online=True, env={"GMAIL_ACCESS_TOKEN": "fixture"}, transport=mock)
    assert c.read(query="is:unread")["ok"]
    assert c.send("a@example.com", "Hi", "body", True)["ok"]
    assert c.reply("abc", "Reply body", True)["ok"]
    payload = json.loads(calls[-1].data)
    mail = message_from_bytes(base64.urlsafe_b64decode(payload["raw"]))
    assert payload["threadId"] == "abc" and mail["In-Reply-To"] == "<original@example.com>"
    assert mail["To"] == "sender@example.com"
    assert not c.send("a@example.com\nBcc:bad@example.com", "Hi", "body", True)["ok"]
    assert not c.reply("abc", "body")["ok"]
    assert not c.read("../")["ok"]
    assert not Gmail(env={}).read()["ok"]



class GitHub(Connector):
    """Read-only owner repository management: deploy health and Actions statistics.
    Uses existing free REST read endpoints, never triggers a billable workflow.
    Reference: https://docs.github.com/en/rest/actions/workflow-runs
    """
    ROOT = "https://api.github.com"

    def __init__(self, **kwargs):
        super().__init__("github", **kwargs)

    def get(self, route):
        return self.request(self.ROOT + route, headers={"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"})

    def repos(self):
        return self.get("/user/repos?affiliation=owner&per_page=100")

    def owner_route(self, repo):
        import re
        if not isinstance(repo, str) or not re.fullmatch(r"[A-Za-z0-9_-]+(?:[.][A-Za-z0-9_-]+)*/[A-Za-z0-9_.-]+", repo) or repo.split("/")[1] in (".", ".."):
            return result(error="owner/repo required")
        identity = self.get("/user")
        if not identity["ok"]:
            return identity
        if not isinstance(identity["data"], dict):
            return result(error="invalid identity response")
        login = identity["data"].get("login", "")
        if not isinstance(login, str) or login.lower() != repo.split("/")[0].lower():
            return result(error="owner repositories only")
        return result(True, data="/repos/" + repo)

    def actions_stats(self, repo, limit=30):
        if type(limit) is not int or not 1 <= limit <= 100:
            return result(error="limit must be 1 to 100")
        route = self.owner_route(repo)
        if not route["ok"]:
            return route
        runs = self.get(route["data"] + "/actions/runs?per_page=" + str(limit))
        if not runs["ok"]:
            return runs
        if not isinstance(runs["data"], dict):
            return result(error="invalid Actions response")
        rows = runs["data"].get("workflow_runs")
        if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
            return result(error="invalid Actions response")
        counts = {}
        for row in rows:
            state = row.get("conclusion") or row.get("status") or "unknown"
            if not isinstance(state, str):
                return result(error="invalid Actions state")
            counts[state] = counts.get(state, 0) + 1
        return result(True, data={"sample_count": len(rows), "total_count": runs["data"].get("total_count"), "counts": counts, "runs": rows})

    def deploy_status(self, repo):
        route = self.owner_route(repo)
        if not route["ok"]:
            return route
        deployments = self.get(route["data"] + "/deployments?per_page=1")
        if not deployments["ok"]:
            return deployments
        rows = deployments["data"]
        if not isinstance(rows, list):
            return result(error="invalid deployments response")
        if not rows:
            return result(True, data={"deployment": None, "statuses": []})
        deployment = rows[0]
        did = deployment.get("id") if isinstance(deployment, dict) else None
        if type(did) is not int or did <= 0:
            return result(error="invalid deployment id")
        statuses = self.get(route["data"] + "/deployments/" + str(did) + "/statuses?per_page=10")
        if not statuses["ok"]:
            return statuses
        if not isinstance(statuses["data"], list):
            return result(error="invalid deployment statuses")
        return result(True, data={"deployment": deployment, "statuses": statuses["data"]})


def feature_test_10():
    import io
    calls = []
    def mock(req, timeout):
        calls.append(req.full_url)
        if req.full_url.endswith("/user"):
            payload = {"login": "owner"}
        elif "/actions/runs" in req.full_url:
            payload = {"total_count": 3, "workflow_runs": [{"conclusion": "success"}, {"conclusion": "failure"}, {"status": "in_progress"}]}
        elif "/statuses" in req.full_url:
            payload = [{"state": "success"}]
        elif "/deployments" in req.full_url:
            payload = [{"id": 1}]
        else:
            payload = [{"name": "repo"}]
        return io.BytesIO(json.dumps(payload).encode())
    c = GitHub(online=True, env={"GITHUB_TOKEN": "fixture"}, transport=mock)
    assert c.actions_stats("owner/repo")["data"]["counts"]["success"] == 1
    assert c.deploy_status("owner/repo")["data"]["statuses"][0]["state"] == "success"
    assert c.repos()["ok"]
    assert c.request("https://example.com")["error"] == "platform host required"
    assert _NoRedirect().redirect_request(None, None, 302, "", {}, "https://example.com") is None
    assert not c.actions_stats("stranger/repo")["ok"]
    assert not c.deploy_status("owner/..")["ok"]
    assert not c.actions_stats("owner/repo", 101)["ok"]
    assert GitHub(env={}).actions_stats("owner/repo")["error"] == "offline"
    c.transport = lambda req, timeout: io.BytesIO(b"[]")
    assert not c.actions_stats("owner/repo")["ok"]
    assert Connector("github", True, {"GITHUB_TOKEN": None}).test_connection()["error"] == "key nahi hai"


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
    feature_test_5()
    feature_test_6()
    feature_test_7()
    feature_test_8()
    feature_test_9()
    feature_test_10()
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Tests)
    return unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful()


if __name__ == "__main__":
    import sys
    if "--test" in sys.argv:
        sys.exit(0 if selftest() else 1)
    print(json.dumps({"version": VERSION, "mode": "offline", "platforms": list(KEYS)}))
