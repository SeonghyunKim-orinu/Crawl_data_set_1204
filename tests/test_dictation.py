"""받아쓰기 낭독 표시 제거 (CLAUDE.md 1장 "영문은 실제 영어만")."""

from scraper.write import normalize

TEXT = "When old gold coins are found, (comma) they look as good as the day they were made."


def test_dictation_cue_removed():
    item = {"print": TEXT, "braille": "⠺⠑⠝", "source_url": "/uebfa/audio/Dict_04_A"}
    p, _, reasons = normalize(item)
    assert p == "When old gold coins are found, they look as good as the day they were made."
    assert "dictation_cue_removed" in reasons


def test_dictation_parens_kept_when_braille_has_parens():
    item = {
        "print": "Abraham Lincoln (1809-1865) was",
        "braille": "⠠⠁⠃⠗⠁⠓⠁⠍⠀⠠⠇⠊⠝⠉⠕⠇⠝⠀⠐⠣⠼⠁⠓⠚⠊⠤⠼⠁⠓⠋⠑⠐⠜⠀⠺⠁⠎",
        "source_url": "/uebfa/audio/Dict_11_A",
    }
    p, _, reasons = normalize(item)
    assert p == "Abraham Lincoln (1809-1865) was"
    assert "dictation_cue_removed" not in reasons


def test_non_dictation_unchanged():
    item = {"print": "Say (comma) now", "braille": "⠎⠁⠽", "source_url": "/uebfa/short01A"}
    assert normalize(item)[0] == "Say (comma) now"
