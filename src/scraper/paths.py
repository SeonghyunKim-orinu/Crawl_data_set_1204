"""과정(course)·Unit별 파일 경로 (CLAUDE.md 2장 "단계 간 전달 파일")."""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TARGETS = ROOT / "docs" / "targets.csv"
# 버전마다 새 폴더에 두고 이전 결과는 덮어쓰지 않는다(사용자 결정 2026-12-07).
# 산출물: outputs/1_st(v1), 2_nd(v2), 3_rd(v3), 4_th(v4). 중간 파일: data/interim(v1)·interim_v2·interim_v3·interim_v4.
# 캐시: data/raw(v1~v3, requests), data/raw_v4(v4, Scrapy + Playwright 렌더링). 이전 버전 폴더는 읽기만 한다.
# v5(2026-12-14)는 정제 단계만 새 차수라 1~4단계 경로는 v4 그대로다. v5 산출물은 scraper.clean이 쓰는
# outputs/5_th/braillebrain_clean_data.csv 하나다(CLAUDE.md 6장).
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


# ---- v4 캐시 이름 규칙과 캐시 전용 로더 (CLAUDE.md 4장 "캐시 규칙"). 2·3단계는 네트워크를 쓰지 않고 이것만 쓴다 ----
KINDS = ("page", "answers", "choice", "reveal")


class CacheMissing(Exception):
    """캐시에 없는 화면. 그 Unit을 1단계(collector)로 돌려보내야 한다."""


def cache_file(url: str, kind: str = "page", k: int | None = None) -> Path:
    """/uebliterary/practice/1a → uebliterary_practice_1a.html, answers_…, answers_…_choice{k}.html, reveal_…"""
    stem = url.strip("/").replace("/", "_")
    if kind == "page":
        return RAW / f"{stem}.html"
    if kind == "answers":
        return RAW / f"answers_{stem}.html"
    if kind == "choice":
        return RAW / f"answers_{stem}_choice{k}.html"
    if kind == "reveal":
        return RAW / f"reveal_{stem}.html"
    raise ValueError(f"알 수 없는 화면 종류: {kind}")


def load(url: str, kind: str = "page", k: int | None = None) -> str:
    path = cache_file(url, kind, k)
    if not path.exists():
        raise CacheMissing(f"캐시 없음: {path.name} (collector로 다시 받아야 함)")
    return path.read_text(encoding="utf-8")
