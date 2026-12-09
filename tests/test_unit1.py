"""캐시된 Unit 1 원본으로 추출·정제 결과가 sample/Chapter1.csv와 같은지 확인한다(네트워크 없음)."""

import csv
from pathlib import Path

import pytest

from scraper import pages
from scraper.fetch import RAW_DIR
from scraper.write import split_sentences

ROOT = Path(__file__).resolve().parents[1]

UNIT1 = [
    ("uebliterary_unit1.html", None, "lesson"),
    ("uebliterary_practice_1a.html", "answers_uebliterary_practice_1a.html", "practice"),
    ("uebliterary_practice_1b.html", "answers_uebliterary_practice_1b.html", "practice"),
    ("uebliterary_unit1reading.html", None, "reading"),
]


@pytest.mark.skipif(not (RAW_DIR / "answers_uebliterary_practice_1b.html").exists(), reason="Unit 1 캐시 없음(analyze/parse --course UEB_Foundation --unit 1 먼저 실행)")
def test_unit1_matches_sample():
    got, table_rows = [], []
    for page, answers, page_type in UNIT1:
        content = pages.content_of((RAW_DIR / page).read_text(encoding="utf-8"))
        assert pages.classify(content) == page_type
        if page_type == "lesson":
            rows = pages.extract_lesson(content)
            table_rows = [r for t in content.select("table.brailletable") for r in pages._table_pairs(t)]
        elif page_type == "practice":
            rows = pages.extract_practice(content, pages.content_of((RAW_DIR / answers).read_text(encoding="utf-8")))
        else:
            rows = pages.extract_reading(content)
        assert len(rows) == pages.expected_count(content, page_type)
        got += [[pages.section(content), *split_sentences(p, b)] for p, b in rows]

    # sample/Chapter1.csv는 표를 수집하기 전에 만든 정답 예시다. 표에서 나온 칸 쌍(알파벳 26 + 숫자 10)을 빼면 같아야 한다
    assert len(table_rows) == 36 and table_rows[0] == ("a", "⠁") and table_rows[-1] == ("0", "⠼⠚")
    non_table = [r for r in got if (r[1], r[2]) not in set(table_rows)]
    with open(ROOT / "sample" / "Chapter1.csv", encoding="utf-8-sig", newline="") as f:
        assert non_table == list(csv.reader(f))[1:]


@pytest.mark.parametrize("print_text, braille, expected", [
    # 두 문장 → 셀 안에서 줄바꿈 (sample/예상 산출물.csv Unit 3 Practice)
    ("Can you call me? I will wait for you.", "⠠⠉⠀⠽⠀⠉⠁⠇⠇⠀⠍⠑⠦⠀⠠⠊⠀⠺⠀⠺⠁⠊⠞⠀⠿⠀⠽⠲",
     ("Can you call me?\nI will wait for you.", "⠠⠉⠀⠽⠀⠉⠁⠇⠇⠀⠍⠑⠦\n⠠⠊⠀⠺⠀⠺⠁⠊⠞⠀⠿⠀⠽⠲")),
    # 한 단어짜리 감탄사는 나누지 않음
    ("Hey! The score is a tie!", "⠠⠓⠑⠽⠖⠀⠠⠮⠀⠎⠉⠕⠗⠑⠀⠊⠎⠀⠁⠀⠞⠊⠑⠖",
     ("Hey! The score is a tie!", "⠠⠓⠑⠽⠖⠀⠠⠮⠀⠎⠉⠕⠗⠑⠀⠊⠎⠀⠁⠀⠞⠊⠑⠖")),
    # 대문자 종료 기호(⠠⠄)가 붙은 문장 끝 (sample/예상 산출물.csv Unit 13)
    ("He drove by the sign that said ONE WAY ONLY! He didn't see the oncoming cars.",
     "⠠⠓⠑⠀⠙⠗⠕⠧⠑⠀⠃⠽⠀⠮⠀⠎⠊⠛⠝⠀⠞⠀⠎⠙⠀⠠⠠⠠⠐⠕⠀⠺⠁⠽⠀⠕⠝⠇⠽⠖⠠⠄⠀⠠⠓⠑⠀⠙⠊⠙⠝⠄⠞⠀⠎⠑⠑⠀⠮⠀⠕⠝⠉⠕⠍⠬⠀⠉⠜⠎⠲",
     ("He drove by the sign that said ONE WAY ONLY!\nHe didn't see the oncoming cars.",
      "⠠⠓⠑⠀⠙⠗⠕⠧⠑⠀⠃⠽⠀⠮⠀⠎⠊⠛⠝⠀⠞⠀⠎⠙⠀⠠⠠⠠⠐⠕⠀⠺⠁⠽⠀⠕⠝⠇⠽⠖⠠⠄\n⠠⠓⠑⠀⠙⠊⠙⠝⠄⠞⠀⠎⠑⠑⠀⠮⠀⠕⠝⠉⠕⠍⠬⠀⠉⠜⠎⠲")),
    # 약어는 문장 끝이 아님
    ("Mr. Goodman paid your bill.", "⠠⠍⠗⠲⠀⠠⠛⠙⠍⠁⠝⠀⠏⠙⠀⠽⠗⠀⠃⠊⠇⠇⠲",
     ("Mr. Goodman paid your bill.", "⠠⠍⠗⠲⠀⠠⠛⠙⠍⠁⠝⠀⠏⠙⠀⠽⠗⠀⠃⠊⠇⠇⠲")),
    # 마지막 조각이 문장부호로 끝나지 않으면 나누지 않음
    ("Refer to doc. A §2", "⠠⠗⠑⠋⠻⠀⠞⠕⠀⠙⠕⠉⠲⠀⠠⠁⠀⠘⠎⠼⠃",
     ("Refer to doc. A §2", "⠠⠗⠑⠋⠻⠀⠞⠕⠀⠙⠕⠉⠲⠀⠠⠁⠀⠘⠎⠼⠃")),
])
def test_split_sentences(print_text, braille, expected):
    assert split_sentences(print_text, braille) == expected


def test_split_sentences_unalignable():
    # 영문과 점자의 단어 수가 다르면 위치를 맞출 수 없으므로 None(사용자 확인)
    assert split_sentences("It is. We go.", "⠭⠀⠊⠎⠲⠀⠺⠑⠛⠕⠲") is None


def _passage(name):
    from bs4 import BeautifulSoup
    html = (RAW_DIR / name).read_text(encoding="utf-8")
    return pages._passage_pairs(BeautifulSoup(html, "html.parser").select_one("#content"))


def test_passage_title_vs_publisher_not_ambiguous():
    # ②(제목 빼기)와 ③(Publisher 빼기)이 다른 문단을 빼므로 ④로 넘어가 올바른 쌍이 나온다
    pairs = _passage("uebfa_practice_07_lp_assessment_b_the_nose.html")
    if pairs is not None:  # ④도 실패하면 None(오쌍보다 낫다)
        assert pairs[0] == ("The Nose", "⠠⠮⠀⠠⠝⠕⠎⠑")
        assert pairs[1][0] == "By: Nicholas Gogol"
    assert not any(p.startswith("Publisher") for p, _ in pairs or [])


def test_passage_wordlist_same_skip_kept():
    pairs = _passage("uebfa_wordlist01A.html")
    assert pairs and pairs[0][0] != "LIST 1A"


def test_passage_wordlistppk_many_skips_keeps_title_skip():
    pairs = _passage("uebfa_wordlistppkA.html")
    assert len(pairs) == 15 and pairs[0] == ("bat", "⠃⠁⠞")


def _para_pairs(html):
    from bs4 import BeautifulSoup
    return pages._paragraph_pairs(BeautifulSoup(html, "html.parser"))


def test_untagged_text_before_math_pair_dropped():
    m = '<math><mi>x</mi><annotation encoding="application/x-tex">x</annotation></math>'
    assert _para_pairs(f"<div>Carbon-14:  {m}<p>⠉⠁⠗⠃⠕⠝⠤⠼⠁⠙⠒⠀⠭</p></div>") == {}
    assert _para_pairs(f"<div>{m}<p>⠭</p></div>") != {}


def test_untagged_text_before_math_skips_empty_tags():
    m = '<math><mi>x</mi><annotation encoding="application/x-tex">x</annotation></math>'
    html = f'<div><p>Plus/minus<span class="brlemphasis"><br/></span>{m}</p><p>⠭</p></div>'
    assert _para_pairs(html) == {}


def test_advanced_unit7_untagged_example_name_dropped():
    from bs4 import BeautifulSoup
    html = (RAW_DIR / "uebadvanced_unit7.html").read_text(encoding="utf-8")
    content = BeautifulSoup(html, "html.parser").select_one("#content")
    assert not [p for p, _ in pages.extract_lesson(content) if p.startswith("Plus/minus")]
    assert len(pages.extract_lesson(content)) == 9 + 13 + 10 + 3 + 2  # 유니코드 그대로 쓰는 기호 ⨯ ≉(⑦, 2026-12-09), 보이는 문자 𝑒 𝒾 *(⑤, 2026-12-09), 기호 이름표 13개(사용자 결정 2026-12-09), MathML 대응표 보강 10개(2026-12-09)


def test_conjunction_or_pairs_dropped_in_advanced_unit3():
    from bs4 import BeautifulSoup
    html = (RAW_DIR / "uebadvanced_unit3.html").read_text(encoding="utf-8")
    content = BeautifulSoup(html, "html.parser").select_one("#content")
    assert not [p for p, _ in pages._paragraph_pairs(content).values() if p.strip().lower() in ("or", "and")]
    notes = [n for n in pages.excluded_pairs(content) if n.startswith("접속어 한 단어 문단 제외")]
    assert len(notes) == 1
    assert len(pages.extract_lesson(content)) == 11  # or 쌍이 빠져 12 -> 11


def test_single_math_pair_needs_one_braille_word():
    m = r'<math><mi>x</mi><annotation encoding="application/x-tex">\overline{x}</annotation></math>'
    assert _para_pairs(f"<div>{m}<p>⠭⠀⠊⠎⠀⠞⠓⠑⠀⠍⠑⠁⠝</p></div>") == {}
    assert len(_para_pairs(f"<div>{m}<p>⠭⠱</p></div>")) == 1
    eq = '<math><mi>x</mi><annotation encoding="application/x-tex">x = 1</annotation></math>'
    assert len(_para_pairs(f"<div>{eq}<p>⠭⠀⠐⠶⠀⠼⠁</p></div>")) == 1


def test_advanced_unit8_single_math_pair_dropped():
    from bs4 import BeautifulSoup
    html = (RAW_DIR / "uebadvanced_unit8.html").read_text(encoding="utf-8")
    content = BeautifulSoup(html, "html.parser").select_one("#content")
    assert not [p for p, _ in pages.extract_lesson(content) if p == r"$\overline{x}$"]
    assert any(n.startswith("단일 수식 쌍 제외") for n in pages.excluded_pairs(content))


def test_nemeth_unit4_switch_with_punctuation_pairs_kept():
    from bs4 import BeautifulSoup
    html = (RAW_DIR / "nemeth_unit4a.html").read_text(encoding="utf-8")
    content = BeautifulSoup(html, "html.parser").select_one("#content")
    prints = [p for p, _ in pages.extract_lesson(content)]
    assert "What is 75% of 30?" in prints and "2x2x2x2 is not 2x4." in prints
    assert len(prints) == 6  # 두 줄로 나뉜 점자를 이은 "Is twenty-five times five the same as 125÷25?" 포함(M17)
