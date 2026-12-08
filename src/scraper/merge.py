"""Unit별 산출물을 하나의 CSV로 합친다(사용자 요청 2026-12-07).

uv run python -m scraper.merge [--src outputs/4_th] [--out "outputs/4_th/데이터 병합_v4.csv"]

- 입력: {src}/{course}/Unit_{N}/Chapter{N}.csv(1차 수집) 또는 .tsv(재수집, 셀 안 \\n 두 글자 = 줄바꿈)
- 헤더: v1~v3는 Section,Print,Braille, v4는 Section,Print,Braille,Grade. 한 번에 합치는 파일은 모두 같은 헤더여야 한다
- 순서: targets.csv의 과정 순서, 과정 안에서는 Unit 순서. 행 순서는 파일 그대로 둔다
- 출력: 입력과 같은 헤더의 CSV(utf-8-sig, csv.writer). 행을 고치거나 빼지 않는다
"""

import argparse
import csv
import re
import sys
from pathlib import Path

from scraper import paths
from scraper.paths import ROOT

# TSV 셀 안 줄바꿈은 두 글자 \n이다(CLAUDE.md 1장 "파일 형식"). TeX 명령 \neq \notin \nu …도 \n으로 시작하지만
# 언제나 소문자가 뒤따르고, 셀 안 줄바꿈은 문장 끝에만 있어 뒤에 소문자가 오지 않는다(다음 문장은 대문자·숫자로 시작, 점자 쪽은 점자 문자)
CELL_NL = re.compile(r"\\n(?![a-z])")


def decode_cell(v: str) -> str:
    """TSV 셀 값의 두 글자 \\n(뒤에 소문자가 없는 것)을 줄바꿈으로 바꾼다. TeX 명령(\\neq 등)은 그대로 둔다."""
    return CELL_NL.sub("\n", v)


HEADERS = (["Section", "Print", "Braille"], ["Section", "Print", "Braille", "Grade"])  # v1~v3, v4


def read_unit(path: Path, with_header: bool = False) -> list[list[str]]:
    with open(path, encoding="utf-8-sig", newline="") as f:
        if path.suffix == ".tsv":
            rows = [[decode_cell(v) for v in r] for r in csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)]
        else:
            rows = list(csv.reader(f))
    if not rows or rows[0] not in HEADERS:
        raise ValueError(f"{path}: 헤더가 {' 또는 '.join(map(str, HEADERS))}가 아님")
    width = len(rows[0])
    bad = [i for i, r in enumerate(rows[1:], 2) if len(r) != width]
    if bad:
        raise ValueError(f"{path}: 열이 {width}개가 아닌 행 {bad[:5]}")
    return rows if with_header else rows[1:]


def courses() -> list[str]:
    with open(paths.TARGETS, encoding="utf-8", newline="") as f:
        return list(dict.fromkeys(r["course"] for r in csv.DictReader(f)))


def merge(src: Path) -> tuple[list[str], list[list[str]], list[str]]:
    """(헤더, 합친 행, 과정·Unit별 행 수 보고)."""
    header, rows, report = None, [], []
    for course in courses():
        for unit in paths.units(course):
            found = [p for p in (src / course / f"Unit_{unit}" / f"Chapter{unit}{ext}" for ext in (".csv", ".tsv")) if p.exists()]
            if len(found) > 1:
                raise ValueError(f"{course} Unit {unit}: CSV와 TSV가 함께 있음")
            if not found:
                report.append(f"{course} {unit}: 파일 없음(수집할 항목이 없는 Unit이거나 미수집)")
                continue
            unit_header, *unit_rows = read_unit(found[0], with_header=True)
            if header is not None and unit_header != header:
                raise ValueError(f"{found[0]}: 헤더 {unit_header}가 앞 파일 {header}와 다름(버전을 섞지 않는다)")
            header = unit_header
            rows += unit_rows
            report.append(f"{course} {unit}: {len(unit_rows)}행")
    return header or HEADERS[-1], rows, report


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="outputs/4_th", help="Unit별 산출물 폴더(프로젝트 루트 기준, 예: outputs/3_rd, outputs/4_th)")
    ap.add_argument("--out", default="outputs/4_th/데이터 병합_v4.csv", help="합친 CSV 경로(프로젝트 루트 기준)")
    args = ap.parse_args()
    try:
        header, rows, report = merge(ROOT / args.src)
    except ValueError as e:
        print(f"ERROR {e}")
        return 1
    out = ROOT / args.out
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)
    for line in report:
        print(line)
    print(f"OK {len(rows)}행 -> {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
