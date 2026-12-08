"""targets.csv(사이트 목차)에 있는 Unit의 페이지들을 분석해 파싱 계획(plan.json)을 만든다.

uv run python -m scraper.analyze --course C --unit N [--skip URL ...] [--sentence-table URL#i ...] [--word-table URL#i ...] [--exclude URL BRAILLE ...] [--site-grade1 URL ...]

v4: 네트워크를 쓰지 않고 data/raw_v4 캐시만 읽는다(paths.load). 캐시가 없으면 종료 코드 1(collector로 돌려보낸다).
"""

import argparse
import json
import re
import sys

from scraper import pages, paths
from scraper.paths import ROOT, CacheMissing, load as get

WRITING_NOTE = "Writing Workout: 사이트에 점자 정답이 없어 수집하지 않음(사용자 결정 2026-12-04)"
WORD_TABLES_ONLY_NOTE = "축약어 표·단어 목록만 있어 수집할 문장이 없음(Unit 2 이후 축약어 단독 수집 안 함, 사용자 결정 2026-12-04). 문장 표가 있으면 --sentence-table로 지정"
NO_PAIRS_NOTE = "점자는 있지만 1:1 쌍이 없는 페이지(공간 배치·점자 서식 등)라 수집하지 않음(수집 원칙)."
CHOICE_NOTE ="객관식만 있는 페이지: 영문-점자 쌍이 공개되지 않아 수집하지 않음(사용자 원칙 2026-12-04)"


def analyze(course: str, unit: str, skip: list[str], sentence_tables: list[str] = (), word_table_args: list[str] = (),
            exclude: list[list[str]] = (), site_grade1: list[str] = ()) -> dict:
    rows = [r for r in paths.targets(course) if r["unit"] == unit]
    urls = [r["url"] for r in rows]
    for ex_url, _ in exclude:
        if ex_url not in urls:
            raise ValueError(f"--exclude URL이 {course} Unit {unit}에 없음: {ex_url} (Bash라면 MSYS_NO_PATHCONV=1을 붙여 실행)")
    plan_pages, issues, notes = [], [], []
    if not urls:
        issues.append(f"targets.csv에 {course} Unit {unit} 페이지가 없음")
    for i, url in enumerate(urls):
        content = pages.content_of(get(url))
        title, title_note = pages.section(content), ""
        if not title and rows[i]["title"]:
            # h1이 빈 페이지(예: Brain Boost 21c)는 목차의 링크 제목을 Section 이름으로 쓴다
            title, title_note = rows[i]["title"], "h1이 비어 있어 목차 제목을 Section으로 사용"
        try:
            page_type, note = pages.classify(content), ""
        except ValueError as e:  # 예: TeX annotation이 없는 수식처럼 1:1 쌍을 확인할 수 없는 내용
            page_type, note = "unknown", str(e)
        if url in skip:
            page_type, note = "skip", "사용자 지시로 제외"
        elif page_type == "writing":
            page_type, note = "skip", WRITING_NOTE
        elif page_type == "choice_only":
            page_type, note = "skip", CHOICE_NOTE
        elif page_type == "no_pairs":
            excluded = pages.excluded_pairs(content)
            page_type, note = "skip", NO_PAIRS_NOTE + (f" 제외 내역: {' / '.join(excluded[:3])}" if excluded else "")
        elif page_type == "practice" and content.select('input[type="radio"]'):
            note = "옮겨 쓰기 문항 + 보기별 채점 화면으로 정답이 확인된 영문→점자 객관식만 추출(3장 \"객관식\"), 그 밖의 객관식은 제외"
        elif page_type == "assessment":
            note = "지문만 추출, 객관식 문항은 정답이 공개되지 않아 제외"
        # 표 정책(사용자 결정 2026-12-07): 축약어 자체를 나열한 표는 수집하지 않는다. 축약이 든 실제 단어 예시 표는
        # --word-table URL#번호로, 문장 표는 --sentence-table URL#번호(또는 끝 칸 문장부호)로 지정한다. Foundation Unit 1은 모든 표
        chosen_words = sorted(int(s.split("#")[1]) for s in word_table_args if s.split("#")[0] == url)
        word_tables = True if (course == "UEB_Foundation" and unit == "1") else chosen_words
        chosen = sorted(int(s.split("#")[1]) for s in sentence_tables if s.split("#")[0] == url)
        count = 0 if page_type == "skip" else pages.expected_count(content, page_type, word_tables if word_tables is True else tuple(word_tables), tuple(chosen))
        if page_type == "practice" and pages.choice_questions(content):
            # 영문↔점자 객관식·Yes/No는 보기별 채점(POST)으로 정답을 확인해야 개수를 안다(U10·U12)
            from scraper.parse import extract_page
            count = len(extract_page({"type": "practice", "url": url}, content))
            note = "; ".join(filter(None, [note, f"객관식·Yes/No {len(pages.choice_questions(content))}문항 중 정답 확인된 쌍 포함"]))
        tables = pages.table_candidates(content) if page_type == "lesson" else []
        ex_list = [b for u, b in exclude if u == url]
        ex_sentences = []
        if ex_list:
            from scraper.parse import drop_excluded, extract_page
            # 2장 "사용자 결정 반영" 3번(이 항목만 제외)은 유형을 가리지 않는다: 연습 객관식의 사이트 오류 한 쌍도 뺀다
            # (2026-12-08 UEB_Advanced practice/2a Q5, 영문 x_{y^z} ↔ 점자 위첨자 ⠼⠃, CLAUDE.md 0장)
            if page_type not in ("lesson", "reading", "assessment", "practice", "dictation"):
                raise ValueError(f"--exclude는 lesson/reading/assessment/practice/dictation만 지원: {url} ({page_type})")
            rows_ = extract_page({"type": page_type, "url": url, "word_tables": word_tables, "sentence_tables": chosen}, content)
            if page_type in ("reading", "assessment"):
                # 지문 문단 안의 문장 하나만 사이트 오류일 때(사용자 결정 2026-12-08): 문단은 두고 writer가 문장을 나눈 뒤 그 문장만 뺀다
                flat = [re.sub(r"[\s⠀]", "", r[1]) for r in rows_]
                ex_sentences = [b for b in ex_list if all(b != r[1] for r in rows_)
                                and any(re.sub(r"[\s⠀]", "", b) in f for f in flat)]
                ex_list = [b for b in ex_list if b not in ex_sentences]
            missing = [b for b in ex_list if all(b != r[1] for r in rows_)]
            if missing:
                raise ValueError(f"--exclude 점자가 {url} 추출 결과에 없음: {missing}")
            count -= len(rows_) - len(drop_excluded(rows_, ex_list))
            note = "; ".join(filter(None, [note, "사용자 결정으로 제외: " + " / ".join(ex_list + ex_sentences)]))
        if page_type == "lesson" and count == 0:
            # 축약어 표·단어 목록만 있는 본문(예: Foundation 3a, 7a). 문장 표가 있으면 --sentence-table로 지정한다
            page_type, note = "skip", WORD_TABLES_ONLY_NOTE
        if page_type == "lesson" and (excluded := pages.excluded_pairs(content)):
            note = "; ".join(filter(None, [note, f"단어 수가 맞지 않아 제외 {len(excluded)}건: " + " / ".join(excluded[:5])]))

        if page_type == "unknown":
            issues.append(f"{url}: 카탈로그의 어느 유형에도 맞지 않음" + (f" ({note})" if note else ""))
        elif page_type != "skip" and count == 0:
            issues.append(f"{url}: 기대 항목 수가 0")
        if page_type != "skip" and not title:
            issues.append(f"{url}: h1(Section 이름)이 비어 있음")

        # 목차 순서와 페이지의 Next 링크가 어긋나면 목차에 없는 페이지가 끼어 있을 수 있다
        nxt = pages.next_url(content)
        if nxt and i + 1 < len(urls) and nxt != urls[i + 1]:
            notes.append(f"{url}의 Next가 목차의 다음 페이지({urls[i + 1]})가 아니라 {nxt}")

        plan_pages.append({
            "order": i + 1, "url": url, "type": page_type, "section": title,
            # 사이트 점자가 처음부터 비축약인 페이지만 1(analyst가 --site-grade1로 지정, CLAUDE.md 1장 "Grade 행 규칙")
            "site_grade": 1 if url in site_grade1 else 2,
            "expected_count": count, "word_tables": word_tables, "sentence_tables": chosen, "tables": tables,
            **({"exclude": ex_list} if ex_list else {}),
            **({"exclude_sentences": ex_sentences} if ex_sentences else {}),
            "signals": _signals(content), "notes": "; ".join(n for n in (note, title_note) if n),
        })

    prev = _compare_previous(course, unit, plan_pages)
    return {
        "course": course,
        "unit": unit,
        "status": "needs_review" if issues else "ready",
        "pages": plan_pages,
        "source": "targets.csv",
        "notes": "; ".join(n for n in [*notes, prev] if n),
        "issues": issues,
    }


def _signals(content) -> str:
    return (
        f"form={bool(content.find('form'))}, "
        f"Question입력={len(content.select('input[name^=Question]'))}, "
        f"label.braille={len(content.select('label.braille'))}, "
        f"div.braille={len(content.select('div.braille'))}, "
        f".colcontent={len(content.select('.colcontent'))}, "
        f"점자전용<p>={sum(pages.is_braille(''.join(p.get_text().split())) for p in content.find_all('p'))}, "
        f"uncontracted표시={bool(re.search(r'uncontracted|grade 1 braille', content.get_text(), re.I))}"
    )


def _compare_previous(course: str, unit: str, plan_pages: list[dict]) -> str:
    order = paths.units(course)
    i = order.index(unit) if unit in order else 0
    if i == 0:
        return ""
    prev_unit = order[i - 1]
    prev_path = paths.unit_dir(course, prev_unit) / "plan.json"
    if not prev_path.exists():
        return ""
    prev = json.loads(prev_path.read_text(encoding="utf-8"))["pages"]

    def kinds(ps):
        return {t: sum(p["type"] == t for p in ps) for t in sorted({p["type"] for p in ps})}

    a, b = kinds(prev), kinds(plan_pages)
    return "" if a == b else f"유형별 페이지 수가 Unit {prev_unit}과 다름: {a} -> {b}"


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # 윈도우 콘솔(cp949)에서도 한글·점자 출력이 깨지지 않게
    ap = argparse.ArgumentParser()
    ap.add_argument("--course", required=True, help="targets.csv의 course 값 (예: UEB_Foundation)")
    ap.add_argument("--unit", required=True, help="targets.csv의 unit 값 (예: 1, PPK)")
    ap.add_argument("--skip", action="extend", nargs="+", default=[], help="사용자가 제외하라고 지시한 URL")
    ap.add_argument("--sentence-table", action="extend", nargs="+", default=[], dest="sentence_tables",
                    help="한 문장을 단어별 칸으로 나눈 예시 표: URL#표번호 (analyst가 단원 내용을 보고 판단)")
    ap.add_argument("--exclude", action="append", nargs=2, default=[], metavar=("URL", "BRAILLE"),
                    help="사용자가 제외하라고 지시한 쌍(페이지 URL과 그 쌍의 점자). 여러 번 쓸 수 있다")
    ap.add_argument("--word-table", action="extend", nargs="+", default=[], dest="word_tables",
                    help="축약이 든 실제 단어 예시 표: URL#표번호. 축약어 자체를 나열한 표·기호 이름표는 지정하지 않는다")
    ap.add_argument("--site-grade1", action="extend", nargs="+", default=[], dest="site_grade1",
                    help="사이트 점자가 처음부터 비축약(grade 1)으로 표시된 페이지 URL")
    args = ap.parse_args()
    try:
        plan = analyze(args.course, args.unit, args.skip, args.sentence_tables, args.word_tables, args.exclude,
                       args.site_grade1)
    except CacheMissing as e:
        print(f"CACHE_MISSING {e}")
        return 1
    except ValueError as e:
        print(f"ERROR {e}")
        return 1

    out = paths.unit_dir(args.course, args.unit) / "plan.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"status={plan['status']} pages={len(plan['pages'])} -> {out.relative_to(ROOT)}")
    for p in plan["pages"]:
        print(f"  {p['order']:>2} {p['type']:<8} {p['expected_count']:>3}  {p['url']}  | {p['section']}")
    if plan["notes"]:
        print(f"notes: {plan['notes']}")
    for i in plan["issues"]:
        print(f"ISSUE {i}")
    return 0 if plan["status"] == "ready" else 2


if __name__ == "__main__":
    sys.exit(main())
