"""과정(course)·Unit별 파일 경로 (CLAUDE.md 2장 "단계 간 전달 파일")."""

import csv
from pathlib import Path

from scraper.fetch import ROOT

TARGETS = ROOT / "targets.csv"
# 재수집 결과는 기존 outputs/·data/interim/을 덮어쓰지 않고 새 폴더에 둔다(사용자 결정 2026-12-07)
OUTPUTS = ROOT / "outputs_v2"
INTERIM = ROOT / "data" / "interim_v2"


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
