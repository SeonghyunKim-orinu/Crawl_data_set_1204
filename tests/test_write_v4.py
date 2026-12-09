"""v4 writer: LaTeX 표기(1장 "LaTeX 표기"), 지문 문장 행 분리, M38."""

import pytest

from scraper.write import build_rows, plain_math, to_latex


@pytest.mark.parametrize("marked, latex", [
    # CLAUDE.md 1장 표 그대로. 원문 띄어쓰기를 따른다(UEB 11.2.2)
    ("9÷3 = 3", r"$9\div3 = 3$"),
    ("It is 90° outside.", r"It is $90^\circ$ outside."),
    ("1¼ cups", r"$1\frac{1}{4}$ cups"),
    ("C = 2πr", r"$C = 2\pi r$"),
    ("$H_{2}O$", r"$H_{2}O$"),
    (r"$7\cdot 8$", r"$7\cdot 8$"),
    ("Is 5 > 3?", r"Is $5 > 3$?"),
    # 연산자로 이은 숫자 낱말도 비교 기호 사이에서는 수식 범위에 든다(Foundation 4 practice)
    ("27-15 > 10", r"$27-15 > 10$"),
    ("7 = 11-4", r"$7 = 11-4$"),
    ("8x4 = 32", r"$8x4 = 32$"),
])
def test_latex_ok(marked, latex):
    assert to_latex(marked) == (latex, "ok")


@pytest.mark.parametrize("marked, status", [
    ("floor 18", "no_math"), ("Pages 12-15", "no_math"), ("100x52", "no_math"), ("10-2", "no_math"), (r"\$500 prize", "no_math"),
    (r"\$5.00 × 3", "latex_currency_conflict"), 
    ("A ∪ B = {1, 2}", "latex_unsupported"),
    # 서체 태그는 수식이 아니다(Foundation 13a): <i>Love의 i>L을 비교식으로 보지 않는다
    ("<i>Love the life you live.</i>", "no_math"), ("I will <b>not</b> go", "no_math"),  # 범위 끝에 연산자가 걸려 범위를 확정할 수 없다
])
def test_latex_none(marked, status):
    assert to_latex(marked) == ("", status)


def test_m38_degree_braces():
    assert plain_math(r"$30{^\circ}$") == "30°"


ITEM = {"section": "S", "source_url": "/u", "type": "reading", "site_grade": 2}


def test_reading_split_rows():
    rows = build_rows(ITEM, "I ran. You sat.", "⠠⠊⠀⠗⠁⠝⠲⠀⠠⠽⠀⠎⠁⠞⠲", "UEB_Foundation")
    assert [(r["print"], r["braille"], r["split"]) for r in rows] == [
        ("I ran.", "⠠⠊⠀⠗⠁⠝⠲", "split"), ("You sat.", "⠠⠽⠀⠎⠁⠞⠲", "split")]


def test_reading_unsplit_keeps_paragraph():
    # 점자 문장 끝이 영문과 다르면 나누지 않고 문단 전체 한 행(결정 2026-12-08)
    rows = build_rows(ITEM, "I ran. You sat.", "⠠⠊⠀⠗⠁⠝⠂⠀⠠⠽⠀⠎⠁⠞⠲", "UEB_Foundation")
    assert len(rows) == 1 and rows[0]["split"] == "unsplit" and "\n" not in rows[0]["print"]


def test_non_reading_sentence_rows_and_grade1():
    # 문장이 둘 이상이면 셀 안 \n 대신 문장마다 행(사용자 결정 2026-12-09)
    item = {**ITEM, "type": "practice"}
    rows = build_rows(item, "Can you call me? I will wait for you.",
                      "⠠⠉⠀⠽⠀⠉⠁⠇⠇⠀⠍⠑⠦⠀⠠⠊⠀⠺⠀⠺⠁⠊⠞⠀⠿⠀⠽⠲", "UEB_Foundation")
    assert [r["print"] for r in rows] == ["Can you call me?", "I will wait for you."]
    assert [r["braille"] for r in rows] == ["⠠⠉⠀⠽⠀⠉⠁⠇⠇⠀⠍⠑⠦", "⠠⠊⠀⠺⠀⠺⠁⠊⠞⠀⠿⠀⠽⠲"]
    assert [r["grade1"] for r in rows] == ["⠠⠉⠁⠝⠀⠽⠕⠥⠀⠉⠁⠇⠇⠀⠍⠑⠦", "⠠⠊⠀⠺⠊⠇⠇⠀⠺⠁⠊⠞⠀⠋⠕⠗⠀⠽⠕⠥⠲"]
    assert all(r["split"] == "split" and r["grade1_status"] == "candidate" and r["latex_status"] == "no_math" for r in rows)


def test_one_word_sentence_stays_attached():
    # 한 단어짜리 문장(Hey!)은 떼지 않으므로 한 행 그대로다(1장 "문장 단위 줄바꿈")
    rows = build_rows({**ITEM, "type": "practice"}, "Hey! The score is a tie!",
                      "⠠⠓⠑⠽⠖⠀⠠⠮⠀⠎⠉⠕⠗⠑⠀⠊⠎⠀⠁⠀⠞⠊⠑⠖", "UEB_Foundation")
    assert len(rows) == 1 and rows[0]["split"] == ""


def test_site_grade1():
    rows = build_rows({**ITEM, "type": "lesson", "site_grade": 1}, "cat", "⠉⠁⠞", "UEB_Foundation")
    assert rows[0]["grade1"] == "⠉⠁⠞" and rows[0]["grade1_status"] == "site"


def test_table_cell_edge_space_not_doubled():
    from scraper.pages import join_sentence_cells
    cells = [("I", "⠠⠊"), ("brought", "⠀⠃⠗⠐⠳"), (".", "⠲")]
    assert join_sentence_cells(cells) == ("I brought.", "⠠⠊⠀⠃⠗⠐⠳⠲")


@pytest.mark.parametrize("print_, braille", [("10-2", "⠼⠁⠚⠐⠤⠼⠃"), ("100x52", "⠼⠁⠚⠚⠐⠦⠼⠑⠃"),
                                            ("2. phone \"", "⠼⠃⠲⠀⠏⠓⠐⠕⠀⠀⠀⠀⠀⠐⠂")])
def test_grade1_dropped_when_operation_sign_differs(print_, braille):
    # 사이트 점자의 빼기·곱하기 기호(UEB 3.17)·반복 기호(UEB 3.12)를 붙임표·글자·따옴표로 옮긴 후보는 만들지 않는다(사용자 결정 2026-12-08)
    from scraper.write import grade1_for
    assert grade1_for(print_, print_, braille, "UEB_Foundation", 2) == ("", "g1_unsupported")


def test_grade1_kept_when_operation_signs_same():
    from scraper.write import grade1_for
    g, st = grade1_for("floor 18", "floor 18", "⠋⠇⠕⠕⠗⠀⠼⠁⠓", "UEB_Foundation", 2)
    assert st == "candidate" and g == "⠋⠇⠕⠕⠗⠀⠼⠁⠓"


def test_print_and_braille_in_one_paragraph():
    # 한 <p> 안에 영문 줄과 점자 줄이 <br>로 나뉜 배치(사용자 결정 2026-12-08, Foundation 5a·4)
    from bs4 import BeautifulSoup
    from scraper.pages import extract_lesson
    html = ('<div id="content"><p>Bob makes a pass<span class="brlemphasis"><strong>;</strong></span> we score.<br>\n'
            '<span class="braille">⠠⠃⠕⠃⠀⠍⠁⠅⠑⠎⠀⠁⠀⠏⠁⠎⠎</span><span class="brlemphasis"><strong><span class="braille">⠆</span>'
            '</strong></span><span class="braille">⠀⠺⠑⠀⠎⠉⠕⠗⠑⠲</span></p>'
            '<p>A tally mark is a line.<br>see <span class="braille">⠸</span></p></div>')
    content = BeautifulSoup(html, "lxml").select_one("#content")
    assert extract_lesson(content) == [("Bob makes a pass; we score.", "⠠⠃⠕⠃⠀⠍⠁⠅⠑⠎⠀⠁⠀⠏⠁⠎⠎⠆⠀⠺⠑⠀⠎⠉⠕⠗⠑⠲")]


@pytest.mark.parametrize("prompt, want", [
    ("Is this number brailled correctly for 1,345?", "1,345"),
    ("Is this sentence brailled correctly for: Typical sight is 20/20.", "Typical sight is 20/20."),
    ("Is this math expression transcribed correctly? $\\frac{1}{\\sqrt{3.4}}$", "$\\frac{1}{\\sqrt{3.4}}$"),
    ("Is this formula transcribed correctly? Glucose = $C_{6}H_{12}O_{6}$", "Glucose = $C_{6}H_{12}O_{6}$"),
])
def test_yesno_print(prompt, want):
    from scraper.pages import _yesno_print
    assert _yesno_print(prompt) == want


def test_math_item_grade2_only():
    # 수식 항목은 grade 2로 통일(사용자 결정 2026-12-09): 규칙 grade 1 후보를 만들지 않는다
    rows = build_rows({**ITEM, "type": "lesson"}, "5+6", "⠼⠑⠐⠖⠼⠋", "UEB_Foundation")
    assert rows[0]["latex_status"] == "ok" and rows[0]["grade1"] == "" and rows[0]["grade1_status"] == "g1_unsupported"
    rows = build_rows({**ITEM, "type": "lesson"}, "floor 18", "⠋⠇⠕⠕⠗⠀⠼⠁⠓", "UEB_Foundation")
    assert rows[0]["latex_status"] == "no_math" and rows[0]["grade1_status"] == "candidate"


@pytest.mark.parametrize("marked, braille, latex", [
    # 2026-12-09 사용자 요청: 수식인데 LaTeX 표기가 없던 항목
    ("7∙8", "", r"$7\cdot8$"), ("√196", "", r"$\sqrt{196}$"), ("√", "", r"$\surd$"),
    ("10-2", "⠼⠁⠚⠐⠤⠼⠃", r"$10-2$"), ("100x52", "⠼⠁⠚⠚⠐⠦⠼⠑⠃", r"$100\times 52$"), ("=", "⠐⠶", r"$=$"),
    ("4-8 = -4", "", r"$4-8 = -4$"), ("45÷9 = ?", "", r"$45\div9 = ?$"),
])
def test_latex_added_20261209(marked, braille, latex):
    assert to_latex(marked, braille) == (latex, "ok")


@pytest.mark.parametrize("marked, latex, status", [
    # LaTeX 규격 검증(2026-12-09): $ 안에 유니코드 문자를 남기지 않고, 집합 중괄호는 \{ \}
    ("{x | x<5}", "", "latex_unsupported"),
    (r"$52\ ◯\ 7 \times 8$", r"$52\ \bigcirc\ 7 \times 8$", "ok"),
    ("$fʺ(x) = 3x - 4$", "$f''(x) = 3x - 4$", "ok"),
    ("$\\overset{⃑}{a}$", r"$\overset{\rightharpoonup}{a}$", "ok"),
    ("$ṃ$", "", "latex_unsupported"),
])
def test_latex_standard_only(marked, latex, status):
    assert to_latex(marked) == (latex, status)


@pytest.mark.parametrize("print_, braille, want", [
    # 곧은 큰따옴표 → 여는 “·닫는 ”(사용자 결정 2026-12-09, UEB 7.6.7 자리 기준)
    ('"Hey, that is not fair!" he yelled.', "⠦⠴", "“Hey, that is not fair!” he yelled."),
    ('"2, 4, 6, 8, 10"', "⠦⠴", "“2, 4, 6, 8, 10”"),
    ("I would like the 6\" sub please.", "⠶⠶", "I would like the 6\" sub please."),  # 인치 표시
    ('2. phone "', "⠐⠂", '2. phone "'),  # 반복 기호(ditto, UEB 3.12)
    ('He said, "Wait', "⠦", 'He said, "Wait'),  # 닫히지 않음
])
def test_directional_quotes(print_, braille, want):
    from scraper.write import directional_quotes
    assert directional_quotes(print_, braille) == want


@pytest.mark.parametrize("print_, braille, want", [
    # 곧은 작은따옴표 → 여는 ‘·닫는 ’(사용자 결정 2026-12-09, UEB 7.6). 점자 ⠠⠦·⠠⠴ 수와 맞아야 한다
    ("his team 'The Wiz Kids' was", "⠊⠎⠀⠞⠑⠁⠍⠀⠠⠦⠠⠮⠀⠠⠺⠊⠵⠀⠠⠅⠊⠙⠎⠠⠴⠀⠴", "his team ‘The Wiz Kids’ was"),
    ("Frost's poetry", "⠠⠋⠗⠕⠌⠄⠎⠀⠏⠕⠑⠞⠗⠽", "Frost's poetry"),        # 단어 안 아포스트로피
    ("in his parents' car", "⠔⠀⠦⠀⠏⠜⠢⠞⠎⠄⠀⠉⠜", "in his parents' car"),  # 복수 소유격
    ("say 'go' now", "⠎⠁⠽⠀⠛⠕⠀⠝⠪", "say 'go' now"),                  # 점자에 작은따옴표 없음
])
def test_directional_single_quotes(print_, braille, want):
    from scraper.write import directional_quotes, directional_single_quotes
    assert directional_single_quotes(directional_quotes(print_, braille), braille) == want
