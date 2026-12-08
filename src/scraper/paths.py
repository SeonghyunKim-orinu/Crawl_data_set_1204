"""과정(course)·Unit별 파일 경로 (CLAUDE.md 2장 "단계 간 전달 파일")."""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TARGETS = ROOT / "docs" / "targets.csv"
# 버전마다 새 폴더에 두고 이전 결과는 덮어쓰지 않는다(사용자 결정 2026-12-07).
# 산출물: outputs/1_st(v1), 2_nd(v2), 3_rd(v3), 4_th(v4). 중간 파일: data/interim(v1)·interim_v2·interim_v3·interim_v4.
# 캐시: data/raw(v1~v3, requests), data/raw_v4(v4, Scrapy + Playwright 렌더링). 이전 버전 폴더는 읽기만 한다.
OUTPUTS = ROOT / "outputs" / "4_th"
INTERIM = ROOT / "data" / "interim_v4"
RAW = ROOT / "data" / "raw_v4"


def unit_dir(course: str, unit: str) -> Path:
    return INTERIM / course / f"unit{unit}"


def output_csv(course: str, unit: str) -> Path:
    return OUTPUTS / course / f"Unit_{unit}" / f"Chapter{unit}.tsv"


def targets(course: str) -> list[dict]:
    with open(TARGETS, encoding="utf-8", newline="") as f:
        return [r for r in csv.DictReader(f) if r["course"] == course]


def units(course: str) -> list[str]:
    """targets.csv에 나오는 순서대로 Unit 이름."""
    return list(dict.fromkeys(r["unit"] for r in targets(course)))
