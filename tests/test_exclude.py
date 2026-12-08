"""--exclude(항목 단위 제외): 캐시만 쓴다. 네트워크 없음."""

import pytest

from scraper import pages
from scraper.fetch import get
from scraper.parse import drop_excluded

URL = "/nemeth/unit7a"


def test_drop_excluded_removes_only_matching_pair():
    rows = pages.extract_lesson(pages.content_of(get(URL)))
    target = rows[23][1]  # #24
    left = drop_excluded(rows, [target])
    assert len(left) == len(rows) - 1
    assert all(b != target for _, b in left)
    assert left == rows[:23] + rows[24:]


def test_no_exclude_is_identity():
    rows = [("a", "⠁"), ("b", "⠃")]
    assert drop_excluded(rows, []) is rows


def test_analyze_exclude_missing_braille_fails(monkeypatch):
    from scraper import paths
    from scraper.analyze import analyze
    monkeypatch.setattr(paths, "RAW", paths.ROOT / "data" / "raw")  # v4 analyze는 캐시만 읽는다(이름 규칙은 v3와 같다)
    with pytest.raises(ValueError):
        analyze("Nemeth", "7", [], exclude=[[URL, "⠿⠿⠿"]])


def test_analyze_exclude_practice_choice():
    """연습 객관식의 사이트 오류 한 쌍도 뺀다(2장 "사용자 결정 반영" 3번, UEB_Advanced practice/2a Q5)."""
    from scraper import paths
    from scraper.analyze import analyze
    if not (paths.RAW / "answers_uebadvanced_practice_2a_choice1.html").exists():
        pytest.skip("v4 캐시 없음")
    bad = "⠰⠰⠭⠢⠣⠽⠔⠼⠃⠜"
    full = {p["url"]: p for p in analyze("UEB_Advanced", "2", [])["pages"]}
    plan = {p["url"]: p for p in analyze("UEB_Advanced", "2", [], exclude=[["/uebadvanced/practice/2a", bad]])["pages"]}
    page = plan["/uebadvanced/practice/2a"]
    assert page["exclude"] == [bad]
    assert page["expected_count"] == full["/uebadvanced/practice/2a"]["expected_count"] - 1
