"""요청과 캐시 (CLAUDE.md 4장 규칙).

사이트는 Cloudflare 뒤에 있다. 빠른 요청은 429(1015)나 챌린지 페이지(403/503)로 막히므로
- 요청 간격은 2~3.5초(무작위)로, 프로세스가 새로 시작될 때도 먼저 쉰다.
- 차단 신호가 보이면 다시 시도하지 않고 Blocked로 즉시 멈춘다.
- 정상 페이지(#content가 있는 HTML)만 캐시한다.
"""

import random
import time
from pathlib import Path

import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "data" / "raw"
BASE = "https://braillebrain.aphtech.org"

DELAY = (2.0, 3.5)          # 요청 사이 간격(초), 이 범위에서 무작위
TIMEOUT = 30
BACKOFF = (5, 15, 45)       # 연결 오류·일시적 5xx 재시도 간격(초)
MAX_RETRY_AFTER = 120       # Retry-After를 이보다 길게 요구하면 기다리지 않고 멈춘다
MAX_REQUESTS = 60           # 한 번 실행에서 보낼 수 있는 최대 요청 수(무한 순회 방지)
BLOCK_MARKERS = ("cf-chl", "challenge-platform", "Just a moment", "Attention Required", "cf-error-code", "Error 1015")

_session = requests.Session()
_session.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/130.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
})
_last_request = time.monotonic()  # 프로세스 시작 직후 첫 요청도 간격을 지킨다(analyze → parse 연속 실행 대비)
_request_count = 0


class FetchError(Exception):
    """일시적인 네트워크 실패. 재시도 한도 안에서 다시 실행할 수 있다."""


class Blocked(FetchError):
    """차단 또는 요청 과다 신호. 다시 시도하지 말고 전체 작업을 멈추고 사용자에게 보고한다."""


def cache_path(url: str) -> Path:
    return RAW_DIR / (url.strip("/").replace("/", "_") + ".html")


def answers_path(url: str) -> Path:
    # 과정마다 같은 문제 ID(예: practice/2a)가 있으므로 전체 경로로 이름을 짓는다
    return RAW_DIR / ("answers_" + url.strip("/").replace("/", "_") + ".html")


def looks_blocked(html: str) -> bool:
    # 정상 페이지에도 Cloudflare 스크립트가 끼어들 수 있으므로 본문(#content)이 없을 때만 차단으로 본다
    return 'id="content"' not in html and any(m in html for m in BLOCK_MARKERS)


def _wait():
    global _last_request
    wait = random.uniform(*DELAY) - (time.monotonic() - _last_request)
    if wait > 0:
        time.sleep(wait)
    _last_request = time.monotonic()


def _request(method: str, url: str, **kwargs) -> requests.Response:
    global _request_count
    if not url.startswith("/") or ":" in url:
        # Git Bash가 /uebliterary/... 인자를 C:/Program Files/Git/... 로 바꾼 경우 등
        raise FetchError(f"사이트 경로가 아님: {url!r} (Bash라면 MSYS_NO_PATHCONV=1을 붙여 실행)")
    error = ""
    for attempt in range(len(BACKOFF) + 1):
        if _request_count >= MAX_REQUESTS:
            raise Blocked(f"한 번 실행의 요청 한도({MAX_REQUESTS}회)에 도달. 순회 범위를 확인해야 함")
        _wait()
        _request_count += 1
        try:
            r = _session.request(method, BASE + url, timeout=TIMEOUT, **kwargs)
        except (requests.ConnectionError, requests.Timeout) as e:
            error = f"{type(e).__name__}: {e}"
        else:
            if r.status_code == 429 or r.status_code == 403 or looks_blocked(r.text):
                raise Blocked(f"{method} {url} -> {r.status_code} (Cloudflare 차단 또는 요청 과다 신호, 즉시 중단)")
            if r.status_code < 400 or r.status_code == 419:
                return r
            if r.status_code < 500:
                raise FetchError(f"{method} {url} -> {r.status_code}")
            retry_after = r.headers.get("Retry-After", "")
            if retry_after.isdigit() and int(retry_after) > MAX_RETRY_AFTER:
                raise Blocked(f"{method} {url} -> {r.status_code}, Retry-After {retry_after}초 (즉시 중단)")
            error = f"HTTP {r.status_code}"
            if retry_after.isdigit():
                time.sleep(int(retry_after))
        if attempt < len(BACKOFF):
            time.sleep(BACKOFF[attempt])
    raise FetchError(f"{method} {url} -> {error} (재시도 {len(BACKOFF)}회 실패)")


def _save(path: Path, html: str) -> str:
    # 정상 페이지만 캐시한다. 챌린지·오류 페이지가 캐시되면 이후 실행이 계속 잘못된 HTML을 쓰게 된다.
    if 'id="content"' not in html:
        raise FetchError(f"{path.name}: #content가 없는 응답이라 캐시하지 않음")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html, encoding="utf-8")
    return html


def get(url: str) -> str:
    """페이지 HTML. 캐시가 있으면 요청하지 않는다."""
    path = cache_path(url)
    if path.exists():
        return path.read_text(encoding="utf-8")
    r = _request("GET", url)
    if r.status_code != 200:
        raise FetchError(f"GET {url} -> {r.status_code}")
    return _save(path, r.text)


def submit_practice(url: str) -> str:
    """연습 문제에 빈 답안을 제출한 채점 결과 HTML. 캐시가 있으면 요청하지 않는다."""
    path = answers_path(url)
    if path.exists():
        return path.read_text(encoding="utf-8")
    for _ in range(2):  # 419(CSRF 만료)면 문제 페이지를 새로 받아 한 번만 다시 제출
        # CSRF 토큰은 세션별이라 캐시가 아니라 같은 세션에서 새로 받은 문제 페이지를 쓴다
        form = BeautifulSoup(_request("GET", url).text, "lxml").select_one("#content form")
        if form is None:
            raise FetchError(f"{url}: 문제 페이지에 form이 없음")
        data = {i["name"]: i.get("value", "") for i in form.find_all("input") if i.get("name")}
        r = _request("POST", form["action"], data=data)
        if r.status_code == 200 and "Page Expired" not in r.text:
            return _save(path, r.text)
    raise FetchError(f"{url}: 채점 제출 실패 (CSRF 만료 반복)")


def submit_choice(url: str, k: int) -> str:
    """객관식 문항을 모두 보기 k(0부터, 보기가 그보다 적으면 마지막 보기)로 골라 제출한 채점 결과 HTML(U10·U12).

    submit_practice는 같은 이름의 라디오 값이 덮여 모든 문항에 마지막 보기를 고른 결과와 같다.
    캐시: answers_{경로}_choice{k}.html. 캐시가 있으면 요청하지 않는다."""
    path = answers_path(url).with_name(answers_path(url).stem + f"_choice{k}.html")
    if path.exists():
        return path.read_text(encoding="utf-8")
    for _ in range(2):  # 419(CSRF 만료)면 문제 페이지를 새로 받아 한 번만 다시 제출
        form = BeautifulSoup(_request("GET", url).text, "lxml").select_one("#content form")
        if form is None:
            raise FetchError(f"{url}: 문제 페이지에 form이 없음")
        data, radios = {}, {}
        for i in form.find_all("input"):
            if not i.get("name"):
                continue
            if i.get("type") == "radio":
                radios.setdefault(i["name"], []).append(i.get("value", ""))
            else:
                data[i["name"]] = i.get("value", "")
        for name, values in radios.items():
            data[name] = values[min(k, len(values) - 1)]
        r = _request("POST", form["action"], data=data)
        if r.status_code == 200 and "Page Expired" not in r.text:
            return _save(path, r.text)
    raise FetchError(f"{url}: 채점 제출 실패 (CSRF 만료 반복)")
