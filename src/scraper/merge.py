"""Unit별 산출물을 하나의 CSV로 합친다(사용자 요청 2026-12-07).

uv run python -m scraper.merge [--src outputs/3_rd] [--out "outputs/3_rd/데이터 병합_v3.csv"]

- 입력: {src}/{course}/Unit_{N}/Chapter{N}.csv(1차 수집) 또는 .tsv(재수집, 셀 안 \\n 두 글자 = 줄바꿈)
- 순서: targets.csv의 과정 순서, 과정 안에서는 Unit 순서. 행 순서는 파일 그대로 둔다
- 출력: 1장 규격의 CSV(헤더 Section,Print,Braille, utf-8-sig, csv.writer). 행을 고치거나 빼지 않는다
"""

import argparse
import csv
import sys
from pathlib import Path

from scraper import paths
from scraper.fetch import ROOT

HEADER = ["Section", "Print", "Braille"]


def read_unit(path: Path) -> list[list[str]]:
    with open(path, encoding="utf-8-sig", newline="") as f:
        if path.suffix == ".tsv":
            rows = [[v.replace("\\n", "\n") for v in r] for r in csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)]
        else:
            rows = list(csv.reader(f))
    if not rows or rows[0] != HEADER:
        raise ValueError(f"{path}: 헤더가 {HEADER}가 아님")
    bad = [i for i, r in enumerate(rows[1:], 2) if len(r) != 3]
    if bad:
        raise ValueError(f"{path}: 열이 3개가 아닌 행 {bad[:5]}")
    return rows[1:]


def courses() -> list[str]:
    with open(paths.TARGETS, encoding="utf-8", newline="") as f:
        return list(dict.fromkeys(r["course"] for r in csv.DictReader(f)))


def merge(src: Path) -> tuple[list[list[str]], list[str]]:
    """(합친 행, 과정·Unit별 행 수 보고)."""
    rows, report = [], []
    for course in courses():
        for unit in paths.units(course):
            found = [p for p in (src / course / f"Unit_{unit}" / f"Chapter{unit}{ext}" for ext in (".csv", ".tsv")) if p.exists()]
            if len(found) > 1:
                raise ValueError(f"{course} Unit {unit}: CSV와 TSV가 함께 있음")
            if not found:
                report.append(f"{course} {unit}: 파일 없음(수집할 항목이 없는 Unit이거나 미수집)")
                continue
            unit_rows = read_unit(found[0])
            rows += unit_rows
            report.append(f"{course} {unit}: {len(unit_rows)}행")
    return rows, report


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="outputs/3_rd", help="Unit별 산출물 폴더(프로젝트 루트 기준, 예: outputs/1_st, outputs/2_nd, outputs/3_rd)")
    ap.add_argument("--out", default="outputs/3_rd/데이터 병합_v3.csv", help="합친 CSV 경로(프로젝트 루트 기준)")
    args = ap.parse_args()
    try:
        rows, report = merge(ROOT / args.src)
    except ValueError as e:
        print(f"ERROR {e}")
        return 1
    out = ROOT / args.out
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(HEADER)
        writer.writerows(rows)
    for line in report:
        print(line)
    print(f"OK {len(rows)}행 -> {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
