"""과정(course)·Unit별 파일 경로 (CLAUDE.md 2장 "단계 간 전달 파일")."""

import csv
from pathlib import Path

from scraper.fetch import ROOT

TARGETS = ROOT / "docs" / "targets.csv"
# 버전마다 새 폴더에 두고 이전 결과는 덮어쓰지 않는다(사용자 결정 2026-12-07).
# 산출물은 수집 차수별 폴더: outputs/1_st(v1, 1차 수집), 2_nd(v2, 재수집), 3_rd(v3, v2에서 문제 Unit만 고침).
# 중간 파일은 data/interim(v1)·interim_v2·interim_v3
OUTPUTS = ROOT / "outputs" / "3_rd"
INTERIM = ROOT / "data" / "interim_v3"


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
