"""차단 대응 규칙 확인(네트워크 없음, 세션을 가짜 응답으로 바꿔 끼운다)."""

import pytest
import requests

from scraper import fetch

NORMAL = '<html><div id="content"><h1>Unit 1</h1></div></html>'
CHALLENGE = "<html><title>Just a moment...</title><script src='/cdn-cgi/challenge-platform/x.js'></script></html>"


class FakeSession:
    def __init__(self, responses):
        self.responses, self.calls = list(responses), 0

    def request(self, method, url, **kwargs):
        self.calls += 1
        status, body, headers = self.responses.pop(0)
        r = requests.Response()
        r.status_code, r._content, r.headers = status, body.encode(), requests.structures.CaseInsensitiveDict(headers)
        return r


@pytest.fixture
def fake(monkeypatch):
    monkeypatch.setattr(fetch, "_wait", lambda: None)
    monkeypatch.setattr(fetch.time, "sleep", lambda s: None)
    monkeypatch.setattr(fetch, "_request_count", 0)

    def install(*responses):
        session = FakeSession(responses)
        monkeypatch.setattr(fetch, "_session", session)
        return session
    return install


def test_normal_page_not_blocked():
    assert not fetch.looks_blocked(NORMAL + "<script src='/cdn-cgi/challenge-platform/x.js'></script>")


@pytest.mark.parametrize("status, body", [(429, "Error 1015"), (403, CHALLENGE), (503, CHALLENGE), (200, CHALLENGE)])
def test_block_signals_stop_without_retry(fake, status, body):
    session = fake((status, body, {}))
    with pytest.raises(fetch.Blocked):
        fetch._request("GET", "/x")
    assert session.calls == 1


def test_transient_5xx_retries_then_succeeds(fake):
    session = fake((502, "bad gateway", {}), (200, NORMAL, {}))
    assert fetch._request("GET", "/x").status_code == 200
    assert session.calls == 2


def test_long_retry_after_stops(fake):
    fake((503, "maintenance", {"Retry-After": "3600"}))
    with pytest.raises(fetch.Blocked):
        fetch._request("GET", "/x")


def test_request_cap(fake, monkeypatch):
    monkeypatch.setattr(fetch, "_request_count", fetch.MAX_REQUESTS)
    fake()
    with pytest.raises(fetch.Blocked):
        fetch._request("GET", "/x")


def test_error_page_not_cached(tmp_path):
    with pytest.raises(fetch.FetchError):
        fetch._save(tmp_path / "x.html", "<html>oops</html>")
    assert not (tmp_path / "x.html").exists()
