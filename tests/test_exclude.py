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


def test_analyze_exclude_missing_braille_fails():
    from scraper.analyze import analyze
    with pytest.raises(ValueError):
        analyze("Nemeth", "7", [], exclude=[[URL, "⠿⠿⠿"]])
