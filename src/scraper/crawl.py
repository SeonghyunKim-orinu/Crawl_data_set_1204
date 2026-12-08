"""v4 1단계 동적 수집: Scrapy + scrapy-playwright(Chromium, 화면 없음) (CLAUDE.md 4장).

uv run python -m scraper.crawl --course C --unit N
종료 코드: 0=완료, 4=실행당 요청 한도(60회)로 중단(같은 명령으로 이어 받는다), 1=네트워크 오류, 3=차단

- Scrapy가 페이지 순서를 정하고 요청을 하나씩 보낸다(동시 요청 1, 브라우저 페이지 1).
- 페이지에서 하는 일(Answers·Text Version 펼치기, 연습 채점 제출, 보기별 클릭 제출)은 PageMethod 콜백으로
  Playwright 쪽에서 실행한다. 페이지 이동과 제출 하나하나가 요청 1회이고, 요청 사이는 2~3.5초 무작위로 쉰다.
- MathJax 등 수식 표시 스크립트와 이미지·폰트·미디어 요청은 막는다(<math>·<annotation>을 그대로 저장하기 위해).
- 차단 신호(429·403, #content 없는 화면, Retry-After 120초 초과)는 즉시 멈춘다. 우회하지 않는다.
- 정상 화면(#content가 있는 HTML)만 캐시하고, 캐시가 있으면 다시 받지 않는다.
"""

import argparse
import asyncio
import json
import random
import sys
import time
from datetime import datetime

import scrapy
from scrapy.crawler import CrawlerProcess
from scrapy_playwright.page import PageMethod

from scraper import pages, paths

BASE = "https://braillebrain.aphtech.org"
DELAY = (2.0, 3.5)          # 요청 사이 간격(초)
TIMEOUT_MS = 30_000
BACKOFF = (5, 15, 45)       # 연결 오류·타임아웃·일시적 5xx 재시도 간격(초)
MAX_RETRY_AFTER = 120
MAX_REQUESTS = 60           # 한 번 실행의 요청 한도(페이지 이동 + 제출)
BLOCKED_RESOURCES = {"image", "font", "media"}
# 수식 렌더러: <math>를 <mjx-container>로 바꿔 원저자 TeX(<annotation>)를 없앤다(CLAUDE.md 4장)
BLOCKED_SCRIPTS = ("mathjax", "tex-mml-chtml", "/js/nemeth.js")

EXIT_OK, EXIT_NETWORK, EXIT_BLOCKED, EXIT_LIMIT = 0, 1, 3, 4


def should_abort(request) -> bool:
    """PLAYWRIGHT_ABORT_REQUEST: 막을 하위 요청."""
    url = request.url.lower()
    return request.resource_type in BLOCKED_RESOURCES or any(s in url for s in BLOCKED_SCRIPTS)


class Blocked(Exception):
    pass


class NetworkError(Exception):
    pass


class LimitReached(Exception):
    pass


def required_screens(content) -> list[tuple[str, int | None]]:
    """GET 화면 말고 더 받아야 할 화면 [(종류, k)] (CLAUDE.md 4장 "캐시 규칙").
    - Answers 버튼이 있는 지문(reading·assessment), Text Version이 있는 받아쓰기 → reveal
    - 옮겨 쓰기 문제가 있는 연습, 받아쓰기 → answers(마지막 보기로 제출)
    - 영문↔점자 객관식이 있는 연습 → answers + 마지막 보기를 뺀 choice{k}
    점자 보기만 있는 객관식(choice_only)과 지문 평가의 객관식은 수집하지 않으므로 제출하지 않는다."""
    form = content.find("form")
    need = []
    dictation = bool(form and content.find("audio") and pages._text_version(content) is not None)
    if dictation or any(b.get_text(strip=True) == "Answers" for b in content.select("button.collapsible")):
        need.append(("reveal", None))
    if form is None:
        return need
    choices = pages.choice_questions(content) if content.select("label.braille") else []
    if dictation or pages._translate_labels(content) or choices:
        need.append(("answers", None))
    if choices:
        need += [("choice", k) for k in range(pages.max_choices(content) - 1)]
    return need


class Session:
    """한 번 실행의 공유 상태. Scrapy 스레드와 Playwright 스레드가 번갈아 쓰지만 동시에 쓰지는 않는다."""

    def __init__(self, course: str, unit: str, limit: int = MAX_REQUESTS):
        self.course, self.unit, self.limit = course, unit, limit
        self.count = 0
        self.last = time.monotonic()  # 프로세스 시작 직후 첫 요청도 간격을 지킨다
        self.log: list[dict] = []
        self.outcome = EXIT_OK
        self.message = ""
        self.new_screens = 0

    def wait_seconds(self) -> float:
        return max(0.0, random.uniform(*DELAY) - (time.monotonic() - self.last))

    def take(self):
        """요청 하나를 쓴다. 한도에 닿았으면 LimitReached."""
        if self.count >= self.limit:
            raise LimitReached(f"요청 한도 {self.limit}회")
        self.count += 1
        self.last = time.monotonic()

    def done(self):
        """응답(페이지 이동·채점 화면)이 끝난 때. 다음 요청까지 쉬는 시간은 여기서부터 센다(4장 "요청 사이는 2~3.5초")."""
        self.last = time.monotonic()

    def record(self, url, action, kind, k, status):
        f = paths.cache_file(url, kind, k)
        self.log.append({"url": url, "action": action, "file": str(f.relative_to(paths.ROOT)).replace("\\", "/"),
                         "status": status, "time": datetime.now().isoformat(timespec="seconds")})


def action_name(kind: str, k: int | None) -> str:
    return {"page": "get", "answers": "answers", "reveal": "reveal"}.get(kind, f"choice{k}")


def save(url: str, kind: str, k: int | None, html: str):
    if 'id="content"' not in html:
        raise Blocked(f"{url} {kind}: #content가 없는 화면(챌린지로 보고 멈춤)")
    if "<mjx-container" in html:
        raise NetworkError(f"{url} {kind}: MathJax가 수식을 바꾼 화면이라 저장하지 않음(스크립트 차단 확인 필요)")
    path = paths.cache_file(url, kind, k)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html, encoding="utf-8")


class PageJob:
    """한 페이지에서 할 일. run()은 Playwright 쪽 이벤트 루프에서 실행된다."""

    def __init__(self, session: Session, url: str, revisit: bool = False):
        self.s, self.url, self.revisit = session, url, revisit
        self.saved = 0  # 이번 방문에서 새로 저장한 화면 수
        self.error: Exception | None = None
        self.current: tuple[str, int | None] = ("page", None)  # 실패하면 fetch_log에 남길 화면

    async def pause(self):
        await asyncio.sleep(self.s.wait_seconds())

    def check_response(self, status: int | None, headers: dict, what: str):
        if status in (429, 403):
            raise Blocked(f"{what} -> {status} (차단 또는 요청 과다 신호, 즉시 중단)")
        ra = (headers or {}).get("retry-after", "")
        if ra.isdigit() and int(ra) > MAX_RETRY_AFTER:
            raise Blocked(f"{what} -> {status}, Retry-After {ra}초 (즉시 중단)")

    async def request(self, page, do, what: str) -> int | None:
        """요청 하나(페이지 이동 또는 제출). 연결 오류·타임아웃·5xx는 5·15·45초 뒤 다시 시도한다. 상태 코드를 돌려준다."""
        error = ""
        for attempt in range(len(BACKOFF) + 1):
            await self.pause()
            self.s.take()
            try:
                resp = await do()
            except Exception as e:  # playwright TimeoutError·Error(연결 끊김 등)
                self.s.done()
                if isinstance(e, (Blocked, LimitReached)):
                    raise
                error = f"{type(e).__name__}: {str(e)[:200]}"
            else:
                self.s.done()
                status = resp.status if resp is not None else None
                headers = await resp.all_headers() if resp is not None else {}
                self.check_response(status, headers, what)
                if status is None or status < 500:
                    return status
                error = f"HTTP {status}"
                ra = headers.get("retry-after", "")
                if ra.isdigit():
                    await asyncio.sleep(int(ra))
            if attempt < len(BACKOFF):
                await asyncio.sleep(BACKOFF[attempt])
        raise NetworkError(f"{what} -> {error} (재시도 {len(BACKOFF)}회 실패)")

    async def goto(self, page):
        status = await self.request(page, lambda: page.goto(BASE + self.url, timeout=TIMEOUT_MS), f"GET {self.url}")
        if status is not None and status >= 400:
            raise NetworkError(f"GET {self.url} -> {status}")

    async def pick_choices(self, page, pick) -> list[str]:
        """객관식마다 pick(보기 수)번째 보기를 고른다. 고른 문항 이름 목록."""
        names = await page.evaluate(
            "() => [...new Set([...document.querySelectorAll('#content form input[type=radio]')].map(r => r.name))]")
        # 사이트 페이지 끝의 빈 div.cf_modal_container가 화면 전체를 덮어 좌표 클릭을 가로챈다(2026-12-08 확인).
        # 그래서 요소에 클릭 이벤트를 직접 보낸다. 사이트 스크립트·양식 제출은 실제 클릭과 같게 동작한다.
        for name in names:
            radios = page.locator(f'#content form input[type=radio][name="{name}"]')
            target = radios.nth(pick(await radios.count()))
            await target.dispatch_event("click")
            if not await target.is_checked():
                raise LookupError(f"보기 선택이 반영되지 않음({name})")
        return names

    async def submit(self, page, pick) -> str:
        """객관식마다 pick(보기 수)번째 보기를 실제로 클릭하고 제출 버튼을 눌러 채점 화면 HTML을 돌려준다.
        옮겨 쓰기 칸은 비워 둔다. 419(CSRF 만료)나 채점 화면이 안 뜨면 문제 페이지를 새로 열어 한 번만 다시 제출한다."""
        for attempt in range(2):
            if attempt:
                await self.goto(page)
            names = await self.pick_choices(page, pick)
            button = page.locator("#content form input[type=submit], #content form button[type=submit]").first
            if not await button.count():
                raise LookupError(f"제출 버튼(화면 {page.url}, 채점 화면 {'Your score' in await page.content()})")

            async def click():
                async with page.expect_navigation(timeout=TIMEOUT_MS) as nav:
                    await button.dispatch_event("click")
                return await nav.value
            status = await self.request(page, click, f"POST {self.url}")
            html = await page.content()
            if status != 419 and "Page Expired" not in html and 'id="content"' in html:
                return html
        raise NetworkError(f"{self.url}: 채점 제출 실패(CSRF 만료 반복 또는 채점 화면 없음)")

    async def reveal(self, page) -> str:
        """Answers·Text Version 버튼을 눌러 펼친 화면. 네트워크 요청이 아니므로 요청 수에 넣지 않는다."""
        for b in await page.locator("#content button.collapsible").all():
            if (await b.inner_text()).strip() == "Answers":
                await b.dispatch_event("click")  # 덮는 div 때문에 이벤트로 누른다(submit 참고)
        for b in await page.locator("#content button").all():
            if "Text Version" in (await b.inner_text()):
                try:  # 받아쓰기 텍스트 내려받기 버튼(본문은 그대로다)
                    async with page.expect_download(timeout=5000):
                        await b.dispatch_event("click")
                except Exception:
                    pass
        return await page.content()

    async def run(self, page):
        try:
            await self._run(page)
        except Exception as e:  # Scrapy 쪽 콜백에서 판정한다
            self.error = e

    async def _run(self, page):
        self.s.done()  # Scrapy가 보낸 첫 이동의 응답이 끝난 때
        for ctx in list(page.context.browser.contexts):  # 지난 방문의 컨텍스트를 닫는다(열린 페이지는 늘 하나)
            if ctx is not page.context:
                await ctx.close()
        status = await page.evaluate(
            "() => (performance.getEntriesByType('navigation')[0] || {}).responseStatus || null")
        self.check_response(status, {}, f"GET {self.url}")
        if status is not None and status >= 500:
            await self.goto(page)  # 첫 이동이 일시적 5xx면 재시도 규칙으로 다시 연다
        elif status is not None and status >= 400:
            raise NetworkError(f"GET {self.url} -> {status}")
        html = await page.content()
        if 'id="content"' not in html:  # GET 캐시가 있어 다시 방문한 경우에도 먼저 본다(챌린지 화면 → 즉시 차단)
            raise Blocked(f"GET {self.url}: #content가 없는 화면(챌린지로 보고 멈춤)")
        if self.revisit:
            pass  # 같은 페이지를 새 브라우저 컨텍스트로 다시 연 것(아래 "제출은 방문마다 한 번"). GET은 이미 기록했다
        elif paths.cache_file(self.url).exists():
            self.s.record(self.url, "get", "page", None, "cached")
        else:
            save(self.url, "page", None, html)
            self.s.new_screens += 1
            self.s.record(self.url, "get", "page", None, "ok")
        need = required_screens(pages.content_of(html))
        todo = [(kind, k) for kind, k in need if not paths.cache_file(self.url, kind, k).exists()]
        for kind, k in need:
            if (kind, k) not in todo and not self.revisit:
                self.s.record(self.url, action_name(kind, k), kind, k, "cached")
        # 제출은 방문(브라우저 컨텍스트)마다 한 번만 한다. 사이트는 같은 브라우저에서 한 번 제출한 연습 페이지를 다시 열면
        # 문제 대신 채점 결과를 보여 준다(2026-12-08 Foundation practice/3, 사이트 세션 쿠키만 지워서는 풀리지 않음).
        # 남은 제출 화면은 spider가 새 컨텍스트로 페이지를 다시 열어 받는다. 펼치기는 제출 전에 문제 페이지에서 한다.
        submitted = False
        for kind, k in sorted(todo, key=lambda t: t[0] != "reveal"):
            if kind != "reveal" and submitted:
                break
            self.current = (kind, k)
            try:
                if kind == "reveal":
                    out = await self.reveal(page)
                else:
                    submitted = True
                    out = await self.submit(page, (lambda n: n - 1) if kind == "answers" else (lambda n, k=k: min(k, n - 1)))
            except LookupError as e:
                self.s.record(self.url, action_name(kind, k), kind, k, "missing")
                self.s.message += f"{self.url} {action_name(kind, k)}: 찾지 못함({e}); "
                continue
            save(self.url, kind, k, out)
            self.saved += 1
            self.s.new_screens += 1
            self.s.record(self.url, action_name(kind, k), kind, k, "ok")


def needs_visit(url: str) -> bool:
    """페이지를 열어야 하는지: GET 캐시가 없거나, 캐시된 GET으로 본 필요한 화면 중 없는 것이 있으면."""
    if not paths.cache_file(url).exists():
        return True
    content = pages.content_of(paths.load(url))
    return any(not paths.cache_file(url, kind, k).exists() for kind, k in required_screens(content))


class UnitSpider(scrapy.Spider):
    name = "braillebrain_v4"

    def __init__(self, session: Session, urls: list[str], **kw):
        super().__init__(**kw)
        self.s, self.urls = session, list(urls)
        self.pos = 0
        self.retries = 0
        self.visits = 0      # 브라우저 컨텍스트 이름(방문마다 새 컨텍스트)
        self.revisit = False  # 지금 페이지를 남은 제출 화면 때문에 다시 여는지

    def next_request(self):
        """다음으로 열어야 할 페이지의 요청. 캐시만으로 끝나는 페이지는 기록만 한다."""
        while self.pos < len(self.urls):
            url = self.urls[self.pos]
            if needs_visit(url):
                return self.make_request(url)
            self.s.record(url, "get", "page", None, "cached")
            for kind, k in required_screens(pages.content_of(paths.load(url))):
                self.s.record(url, action_name(kind, k), kind, k, "cached")
            self.pos += 1
        return None

    def make_request(self, url: str):
        """방문마다 새 브라우저 컨텍스트(쿠키·저장소가 빈 상태)를 쓴다. 지난 방문의 컨텍스트는 PageJob._run이 처음에 닫는다."""
        job = PageJob(self.s, url, self.revisit)
        self.visits += 1
        return scrapy.Request(BASE + url, callback=self.parse, errback=self.failed, dont_filter=True,
                              meta={"playwright": True, "job": job, "playwright_context": f"visit{self.visits}",
                                    "playwright_page_methods": [PageMethod(lambda page, job=job: job.run(page))]})


    async def take_and_wait(self):
        await asyncio.sleep(self.s.wait_seconds())
        self.s.take()

    async def start(self):
        req = self.next_request()
        if req is not None:
            try:
                await self.take_and_wait()
            except LimitReached:
                self.s.outcome = EXIT_LIMIT
                return
            yield req

    async def parse(self, response):
        job: PageJob = response.meta["job"]
        if job.error is None and response.status in (429, 403):
            job.error = Blocked(f"GET {job.url} -> {response.status}")
        if job.error is not None:
            if self.stop_for(job.error, job):
                return
        self.retries = 0
        # 이번 방문에서 화면을 받았는데 남은 제출 화면이 있으면 같은 페이지를 새 컨텍스트로 다시 연다
        self.revisit = job.saved > 0 and needs_visit(job.url)
        if not self.revisit:
            self.pos += 1
        req = self.make_request(job.url) if self.revisit else self.next_request()
        if req is None:
            return
        try:
            await self.take_and_wait()
        except LimitReached:
            self.s.outcome = EXIT_LIMIT
            return
        yield req

    def stop_for(self, e: Exception, job: "PageJob | None" = None) -> bool:
        if isinstance(e, LimitReached):
            self.s.outcome = EXIT_LIMIT
            return True
        status = "blocked" if isinstance(e, Blocked) else "error"
        if job is not None:  # 실패한 화면도 fetch_log에 남긴다(2장 fetch_log 형식)
            kind, k = job.current
            self.s.record(job.url, action_name(kind, k), kind, k, status)
        if isinstance(e, Blocked):
            self.s.outcome, self.s.message = EXIT_BLOCKED, self.s.message + str(e)
        else:
            self.s.outcome, self.s.message = EXIT_NETWORK, self.s.message + f"{type(e).__name__}: {e}"
        return True

    def failed(self, failure):
        """첫 페이지 이동의 연결 오류·타임아웃: 5·15·45초 뒤 다시 시도(최대 3회)하고, 그래도 안 되면 종료 코드 1."""
        url = self.urls[self.pos]
        if self.retries >= len(BACKOFF):
            self.s.outcome = EXIT_NETWORK
            self.s.record(url, "get", "page", None, "error")
            self.s.message += f"GET {url} -> {failure.value!r} (재시도 {len(BACKOFF)}회 실패)"
            return
        if self.s.count >= self.s.limit:
            self.s.outcome = EXIT_LIMIT
            return
        time.sleep(BACKOFF[self.retries] + self.s.wait_seconds())  # 동시 요청이 없으므로 여기서 기다려도 된다
        self.retries += 1
        self.s.take()
        yield self.make_request(url)


SETTINGS = {
    "DOWNLOAD_HANDLERS": {"http": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
                          "https": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler"},
    "TWISTED_REACTOR": "twisted.internet.asyncioreactor.AsyncioSelectorReactor",
    "CONCURRENT_REQUESTS": 1,
    "CONCURRENT_REQUESTS_PER_DOMAIN": 1,
    "DOWNLOAD_DELAY": 0,            # 간격은 Session이 2~3.5초로 관리한다(제출도 같은 간격)
    "DOWNLOAD_TIMEOUT": 30,
    "RETRY_ENABLED": False,         # 재시도는 4장 규칙(5·15·45초, 3회)대로 직접 한다
    "REDIRECT_ENABLED": False,
    "HTTPERROR_ALLOW_ALL": True,
    "ROBOTSTXT_OBEY": False,        # robots.txt는 전체 허용(3장). 요청 수를 늘리지 않는다
    "COOKIES_ENABLED": False,       # 쿠키는 브라우저가 관리한다
    "TELNETCONSOLE_ENABLED": False,
    "LOG_LEVEL": "WARNING",
    "PLAYWRIGHT_BROWSER_TYPE": "chromium",
    "PLAYWRIGHT_LAUNCH_OPTIONS": {"headless": True},
    "PLAYWRIGHT_MAX_CONTEXTS": 2,   # 방문마다 새 컨텍스트를 열고 지난 것은 바로 닫는다(동시 요청·열린 페이지는 하나)
    "PLAYWRIGHT_MAX_PAGES_PER_CONTEXT": 1,
    "PLAYWRIGHT_DEFAULT_NAVIGATION_TIMEOUT": TIMEOUT_MS,
    "PLAYWRIGHT_ABORT_REQUEST": "scraper.crawl.should_abort",
    "PLAYWRIGHT_PROCESS_REQUEST_HEADERS": None,  # 헤더를 바꾸지 않고 브라우저 기본값을 쓴다
}


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--course", required=True)
    ap.add_argument("--unit", required=True)
    args = ap.parse_args()
    urls = [r["url"] for r in paths.targets(args.course) if r["unit"] == args.unit]
    if not urls:
        print(f"ERROR targets.csv에 {args.course} Unit {args.unit} 페이지가 없음")
        return EXIT_NETWORK
    session = Session(args.course, args.unit)
    process = CrawlerProcess(SETTINGS)
    process.crawl(UnitSpider, session=session, urls=urls)
    process.start()

    log_path = paths.unit_dir(args.course, args.unit) / "fetch_log.jsonl"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, "w", encoding="utf-8") as f:  # 실행마다 처음부터 다시 쓴다(이전 실행에서 받은 화면은 cached)
        for entry in session.log:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    by_status = {}
    for e in session.log:
        by_status[e["status"]] = by_status.get(e["status"], 0) + 1
    label = {EXIT_OK: "OK", EXIT_LIMIT: "LIMIT", EXIT_NETWORK: "NETWORK_ERROR", EXIT_BLOCKED: "BLOCKED"}[session.outcome]
    print(f"{label} requests={session.count} new_screens={session.new_screens} screens={by_status} -> "
          f"{log_path.relative_to(paths.ROOT)}")
    if session.message:
        print(f"MESSAGE {session.message}")
    if session.outcome == EXIT_OK and by_status.get("missing"):
        return EXIT_OK  # 버튼·양식을 찾지 못한 화면은 fetch_log의 missing으로 보고한다
    return session.outcome


if __name__ == "__main__":
    sys.exit(main())
