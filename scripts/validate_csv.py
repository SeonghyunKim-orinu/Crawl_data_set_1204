"""산출물 검사 A(형식)·B(정합성). braille-validator가 실행한다.

uv run python scripts/validate_csv.py --course C --unit N
"""

import argparse
import csv
import re
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from scraper import paths  # noqa: E402  경로는 paths.py 한곳에서 정한다(현재 v3)

HEADER = ["Section", "Print", "Braille"]


def check(course: str, unit: str) -> list[tuple[str, bool, str]]:
    csv_path = paths.output_csv(course, unit)
    out_dir = csv_path.parent
    unit_dir = paths.unit_dir(course, unit)
    results = []

    def add(name, ok, detail=""):
        results.append((name, bool(ok), detail))

    parsed_path = unit_dir / "parsed.jsonl"
    if not csv_path.exists() and parsed_path.exists() and parsed_path.stat().st_size == 0:
        add("빈 Unit: 수집할 항목이 없어 TSV가 없음", True)
        return results
    raw = csv_path.read_bytes()
    # 탭 구분·따옴표 처리 없음. 셀 안 줄바꿈은 두 글자 \n으로 적혀 있다(CLAUDE.md 1장 "파일 형식")
    rows = [[v.replace(r"\n", "\n") for v in r] for r in
            csv.reader(open(csv_path, encoding="utf-8-sig", newline=""), delimiter="\t", quoting=csv.QUOTE_NONE)]
    header, data = rows[0], rows[1:]

    # A. 형식
    add("A1 BOM", raw.startswith(b"\xef\xbb\xbf"))
    bad = [i for i, r in enumerate(data, 2) if len(r) != 3]
    add("A2 헤더/열 3개", header == HEADER and not bad, f"header={header} 행={bad[:5]}")
    bad = [i for i, r in enumerate(data, 2) if not all(r)]
    add("A3 빈 셀 없음", not bad, f"행={bad[:5]}")
    bad = [i for i, r in enumerate(data, 2) if not all(0x2800 <= ord(c) <= 0x28FF or c == "\n" for c in r[2])]
    add("A4 Braille 문자 범위", not bad, f"행={bad[:5]}")
    bad = [i for i, r in enumerate(data, 2)
           if any(v != v.strip() or "\r" in v for v in r) or (len(r) == 3 and r[2] != r[2].strip("⠀"))]
    add("A5 앞뒤 공백/\\r 없음", not bad, f"행={bad[:5]}")
    bad = [i for i, r in enumerate(data, 2) if len(r) == 3 and r[1].count("\n") != r[2].count("\n")]
    add("A6 Print/Braille 줄 수 같음", not bad, f"행={bad[:5]}")
    add("A6-1 CRLF 줄바꿈", b"\r\n" in raw)
    bad = [i for i, r in enumerate(data, 2) if len(r) == 3 and re.search("[\x01-\x08\x10\x11]", r[1])]
    add("A6-3 Print에 내부 표지(첨자·서체 표지 문자)가 남지 않음", not bad, f"행={bad[:5]}")
    extra = sorted(p.name for p in out_dir.iterdir() if p.name != csv_path.name)
    add("A6-2 Unit 폴더에 다른 파일 없음", not extra, f"{extra}")

    # B. 정합성
    items = [json.loads(l) for l in (unit_dir / "parsed.jsonl").read_text(encoding="utf-8").splitlines() if l]
    log_path = unit_dir / "normalize_log.jsonl"
    log, excluded = {}, set()
    if log_path.exists():
        for l in log_path.read_text(encoding="utf-8").splitlines():
            if l:
                e = json.loads(l)
                if e["field"] == "row":  # 정책으로 제외한 행(영단어 하나짜리 항목)
                    excluded.add(e["line"])
                else:
                    log[(e["line"], e["field"])] = e["after"]
    kept = [(n, item) for n, item in enumerate(items, 1) if n not in excluded]
    add("B7 CSV 행 수 = parsed 행 수 - 제외 행", len(data) == len(kept),
        f"CSV {len(data)} / parsed {len(items)} / 제외 {len(excluded)}")
    bad = []
    for (n, item), row in zip(kept, data):
        expect = [item["section"], log.get((n, "print"), item["print"]), log.get((n, "braille"), item["braille"])]
        if expect != row:
            bad.append(n)
    add("B8 CSV = parsed + 정제 로그", not bad, f"parsed 줄={bad[:5]}")
    quotes = "\"“”"
    bad = [n for (n, item), row in zip(kept, data)
           if sum(row[1].count(q) for q in quotes) != sum(item["print"].count(q) for q in quotes)]
    add("B10 영문 따옴표 수 = 사이트 원문", not bad, f"parsed 줄={bad[:5]}")
    plan = json.loads((unit_dir / "plan.json").read_text(encoding="utf-8"))
    want = [(p["url"], p["expected_count"]) for p in plan["pages"] if p["expected_count"]]
    got_counts = Counter(i["source_url"] for i in items)
    got = [(u, got_counts[u]) for u in dict.fromkeys(i["source_url"] for i in items)]
    add("B9 페이지별 행 수·순서 = plan", want == got, f"plan {want} / parsed {got}")
    return results


def suspects(course: str, unit: str) -> list[str]:
    """사이트 불일치 의심 줄(FAIL 아님, 사용자가 눈으로 확인): 점자 단어 수가 영문 단어 수보다 적은 줄(M22).
    UEB는 축약이 있어도 단어 수가 영문과 거의 같다. 숫자·기호가 든 줄과 문장부호만 있는 영문 토큰(. . . —)은 세지 않는다."""
    path = paths.output_csv(course, unit)
    if not path.exists():
        return []
    out = []
    rows = list(csv.reader(open(path, encoding="utf-8-sig", newline=""), delimiter="\t", quoting=csv.QUOTE_NONE))[1:]
    for i, r in enumerate(rows, 2):
        for p, b in zip(r[1].split(r"\n"), r[2].split(r"\n")):
            if re.search(r"\d", p):
                continue
            pw = [w for w in p.split() if any(c.isalnum() for c in w)]
            bw = [w for w in b.split("⠀") if w]
            if len(bw) < len(pw):
                out.append(f"점자 단어가 영문보다 {len(pw) - len(bw)}개 적음(사이트 불일치 의심) 행 {i}: {p[:60]!r}")
    return out


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # 윈도우 콘솔(cp949)에서도 한글·점자 출력이 깨지지 않게
    ap = argparse.ArgumentParser()
    ap.add_argument("--course", required=True)
    ap.add_argument("--unit", required=True)
    args = ap.parse_args()
    try:
        results = check(args.course, args.unit)
    except (FileNotFoundError, KeyError, json.JSONDecodeError, IndexError) as e:
        print(f"ERROR 검사를 할 수 없음: {type(e).__name__}: {e}")
        return 2
    for name, ok, detail in results:
        print(f"{'PASS' if ok else 'FAIL'} {name}" + ("" if ok else f"  {detail}"))
    for note in suspects(args.course, args.unit):
        print(f"NOTE {note}")
    passed = all(ok for _, ok, _ in results)
    print("RESULT", "PASS" if passed else "FAIL")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
