"""plan.json대로 페이지를 추출해 parsed.jsonl을 만든다. 값은 출처 그대로(정제 전)다.

uv run python -m scraper.parse --course C --unit N

v4: 네트워크를 쓰지 않고 data/raw_v4 캐시만 읽는다(paths.load). 지문·받아쓰기는 펼친 화면(reveal_)을 쓴다.
"""

import argparse
import json
import sys

from scraper import pages, paths
from scraper.paths import ROOT, CacheMissing, load


def get(url: str) -> str:
    return load(url)


def parse_page(page: dict) -> list[tuple[str, str]]:
    content = pages.content_of(get(page["url"]))
    actual = pages.classify(content)
    if actual != page["type"]:
        raise ValueError(f"계획과 HTML 불일치: 계획 {page['type']} / 실제 {actual}")
    return drop_excluded(extract_page(page, content), page.get("exclude", []))


def graded_pages(url: str, content) -> dict:
    """보기 번호 k → 모든 객관식에 보기 k를 골라 제출한 채점 페이지(U10·U12). 마지막 보기는 submit_practice 결과다.
    영문↔점자 객관식이 없으면 submit_practice 하나만 쓴다(요청을 늘리지 않는다)."""
    m = pages.max_choices(content) if pages.choice_questions(content) else 1
    graded = {max(m - 1, 0): pages.content_of(load(url, "answers"))}
    for k in range(m - 1):
        graded[k] = pages.content_of(load(url, "choice", k))
    return graded


def drop_excluded(rows: list[tuple[str, str]], exclude: list[str]) -> list[tuple[str, str]]:
    """사용자 결정(--exclude)으로 제외한 점자와 같은 쌍을 뺀다."""
    return [r for r in rows if r[1] not in exclude] if exclude else rows


def extract_page(page: dict, content) -> list[tuple[str, str]]:
    if page["type"] == "lesson":
        return pages.extract_lesson(content, wt if (wt := page.get("word_tables", False)) is True else tuple(wt or ()),
                                    tuple(page.get("sentence_tables", [])))
    if page["type"] == "practice":
        return pages.extract_practice_all(content, graded_pages(page["url"], content))
    if page["type"] in ("reading", "assessment"):
        return pages.extract_passage(pages.content_of(load(page["url"], "reveal")))  # Answers를 펼친 화면
    if page["type"] == "dictation":
        return pages.extract_dictation(pages.content_of(load(page["url"], "reveal")),
                                       pages.content_of(load(page["url"], "answers")))
    raise ValueError(f"추출 규칙이 없는 유형: {page['type']}")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # 윈도우 콘솔(cp949)에서도 한글·점자 출력이 깨지지 않게
    ap = argparse.ArgumentParser()
    ap.add_argument("--course", required=True)
    ap.add_argument("--unit", required=True)
    args = ap.parse_args()

    unit_dir = paths.unit_dir(args.course, args.unit)
    plan_path, out = unit_dir / "plan.json", unit_dir / "parsed.jsonl"
    out.unlink(missing_ok=True)  # 실패하면 파일을 남기지 않는다
    if not plan_path.exists():
        print(f"FAIL plan.json 없음: {plan_path.relative_to(ROOT)}")
        return 1
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    if plan["status"] != "ready":
        print(f"FAIL plan status={plan['status']}")
        return 1

    records, failures = [], []
    for page in plan["pages"]:
        if page["type"] == "skip":
            print(f"  skip      {page['url']}")
            continue
        try:
            rows = parse_page(page)
        except CacheMissing as e:
            failures.append(f"[캐시 없음] {page['url']}: {e}")
            continue
        except ValueError as e:
            failures.append(f"[계획과 HTML 불일치] {page['url']}: {e}")
            continue
        mark = "ok" if len(rows) == page["expected_count"] else "MISMATCH"
        print(f"  {mark:<8} {len(rows):>3}/{page['expected_count']:<3} {page['url']}")
        if mark != "ok":
            failures.append(f"[계획과 HTML 불일치] {page['url']}: 기대 {page['expected_count']} / 추출 {len(rows)}")
        records += [{"section": page["section"], "print": p, "braille": b, "source_url": page["url"],
                     "type": page["type"], "site_grade": page.get("site_grade", 2)} for p, b in rows]

    if failures:
        for f in failures:
            print(f"FAIL {f}")
        return 1
    with open(out, "w", encoding="utf-8") as f:  # 항목이 0개여도 빈 파일을 남긴다(수집할 것이 없는 Unit)
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"OK {len(records)} items -> {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
