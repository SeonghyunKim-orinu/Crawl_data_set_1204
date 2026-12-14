"""사용자 결정 2026-12-09: 단어 표, 기호 이름표, 칸 이름 문장 설명 표, 점자→영문 객관식(v4 캐시, 네트워크 없음)."""

import pytest
from bs4 import BeautifulSoup

from scraper import pages, paths


def cached(url: str, kind: str = "page", k: int | None = None):
    try:
        return pages.content_of(paths.load(url, kind, k))
    except paths.CacheMissing:
        pytest.skip(f"v4 캐시 없음: {url}")


def table(html: str):
    return BeautifulSoup(html, "html.parser").find("table")


def test_header_word_table_pairs_word_with_braille():
    t = table('<table class="brailletable"><tr><td>Braille</td><td>Print</td><td>Word</td></tr>'
              '<tr><td><span class="braille">⠃</span></td><td>b</td><td>but</td></tr>'
              '<tr><td><span class="braille">⠽</span></td><td>y</td><td>you</td></tr></table>')
    assert pages._table_pairs(t) == [("but", "⠃"), ("you", "⠽")]  # Print 열(글자 이름)은 쓰지 않는다


def test_unit2_wordsign_table_is_collected_only_when_designated():
    c = cached("/uebliterary/unit2")
    t = c.select("table.brailletable")[0]
    assert len(pages._table_pairs(t)) == 23
    assert ("but", "⠃") not in pages.extract_lesson(c, (), tuple(range(1, 7)))
    rows = pages.extract_lesson(c, (0,), tuple(range(1, 7)))
    assert ("but", "⠃") in rows and ("as", "⠵") in rows
    assert pages.expected_count(c, "lesson", (0,), tuple(range(1, 7))) == len(rows)


@pytest.mark.parametrize("cell,expected", [
    ("Period (.)", "."), ("Question Mark", "?"), ("Exclamation point", "!"), ("Angle ∠", "∠"),
    ("Pi (π)", "π"), ("α", "α"), ("Dollar (\\$)", None), ("Dollar", None),("Not greater than≯", "≯"),
    ("Capital Letter", None), ("Capital Word", None), ("Numeric Indicator (#)", None), ("Multiplication (x)", "×"), ("Minus (-)", "−"),
    ("Tally Mark ( ||||| )", None), ("Termination Ind.", None), ("Dash (capital hyphen)", None), ("Ellipsis", None),
    ("Minus minus - -", None),
])
def test_symbol_name_to_character(cell, expected):
    assert pages._symbol_of(cell) == expected


def test_symbol_table_drops_same_character_with_different_braille():
    # 같은 문자가 다른 점자로 나오면 모두 버린다(Dot (.) ↔ ⠲, Decimal (.) ↔ ⠨)
    t = table('<table class="brailletable"><tr><td>Period (.)</td><td><span class="braille">⠲</span></td></tr>'
              '<tr><td>Decimal Point (.)</td><td><span class="braille">⠨</span></td></tr>'
              '<tr><td>Comma (,)</td><td><span class="braille">⠂</span></td></tr></table>')
    assert pages.symbol_name_pairs(t) == [(",", "⠂")]


def test_quotation_marks_and_ellipsis_20261209():
    # 여닫는 따옴표는 방향 있는 문자로(UEB 7.6), 줄임표는 사이트가 3 periods라 밝힌 것만 ...(UEB 7.3)
    rows = pages.extract_lesson(cached("/uebliterary/unit5a"))
    for pair in [("“", "⠦"), ("”", "⠴"), ("...", "⠲⠲⠲"), ("‘", "⠠⠦"), ("’", "⠠⠴")]:
        assert pair in rows
    assert pages._symbol_of("Ellipsis") is None


def test_unit3b_symbols_and_annotated_example():
    rows = pages.extract_lesson(cached("/uebliterary/unit3b"))
    assert rows.count((".", "⠲")) == 2  # 위쪽 표와 'Period: ⠲' 문단(Capital Letter·Capital Word는 문자로 적을 수 없어 뺀다)
    assert ("HEY! Can you wait?", "⠠⠠⠓⠑⠽⠖⠀⠠⠉⠀⠽⠀⠺⠁⠊⠞⠦") in rows
    assert ("My feet hurt.", "⠠⠍⠽⠀⠋⠑⠑⠞⠀⠓⠥⠗⠞⠲") in rows
    assert not [p for p, b in rows if b in ("⠠", "⠠⠠")]


def test_shortform_table_footnote_mark_is_not_a_symbol():
    c = cached("/uebliterary/unit5b")
    assert ("*", "⠇⠇") not in pages.extract_lesson(c)


def _graded(url, content):
    m = pages.max_choices(content)
    graded = {m - 1: cached(url, "answers")}
    for k in range(m - 1):
        graded[k] = cached(url, "choice", k)
    return graded


def test_print_choice_uses_confirmed_answer():
    url = "/uebliterary/practice/2"
    c = cached(url)
    rows = pages.extract_choices(c, _graded(url, c))
    assert ("Question2", "i am so very busy as you can see", "⠊⠀⠁⠍⠀⠎⠀⠧⠀⠃⠥⠎⠽⠀⠵⠀⠽⠀⠉⠀⠎⠑⠑") in rows


def test_print_choice_with_identical_choice_text_is_dropped():
    url = "/nemeth/practice/6"
    c = cached(url)
    assert [q for q in pages.choice_questions(c) if q["kind"] == "print_choice"]
    names = {q["name"] for q in pages.choice_questions(c) if q["kind"] == "print_choice"}
    assert not [r for r in pages.extract_choices(c, _graded(url, c)) if r[0] in names]


def test_knowledge_question_is_not_print_choice():
    c = cached("/uebadvanced/practice/2a")
    assert not [q for q in pages.choice_questions(c) if q["kind"] == "print_choice"]


def test_print_sentence_that_matches_braille_is_print_choice():
    url = "/uebliterary/practice/18"
    c = cached(url)
    rows = pages.extract_choices(c, _graded(url, c))
    assert ("Question10", "∠AXD ≅ ∠DXB", "⠸⠪⠠⠠⠁⠭⠙⠀⠐⠸⠔⠀⠸⠪⠠⠠⠙⠭⠃") in rows


def _first_table(url):
    return BeautifulSoup(paths.load(url), "lxml").select_one("#content").select("table.brailletable")[0]


def test_shortform_table_footnote_20261209():
    # Foundation 5b First Two Letters 표: Word ↔ Braille, `little *`의 *는 각주 표시(점자에 별표 ⠐⠔ 없음, UEB 3.3)
    cells = pages._table_pairs(_first_table("/uebliterary/unit5b"))
    assert ("about", "⠁⠃") in cells and ("little", "⠇⠇") in cells and len(cells) == 9


def test_dots_word_table_20261209():
    # Foundation 9a·12a·12b: 단어 | 점자 | (dots …) 설명. 셋째 칸은 쓰지 않는다
    cells = pages._table_pairs(_first_table("/uebliterary/unit12b"))
    assert cells[0] == ("cannot", "⠸⠉") and ("their", "⠸⠮") in cells and len(cells) == 6
    assert ("there", "⠐⠮") in pages._table_pairs(_first_table("/uebliterary/unit9a"))
    # 글자 묶음 표(17a ance ⠨⠑ (dots 4-6) e)도 형태는 같지만 --word-table로 지정하지 않으면 수집하지 않는다
    content = BeautifulSoup(paths.load("/uebliterary/unit17a"), "lxml").select_one("#content")
    assert not any(p == "ance" for p, _ in pages.extract_lesson(content))


def test_roman_and_digit_tables_20261209():
    # Foundation 19b #0 가로 `iv | ⠊⠧`, Nemeth 9a·1a 점자 행이 위인 2행 표(사용자 요청 2026-12-09)
    assert pages._table_pairs(_first_table("/uebliterary/unit19b")) == [("iv", "⠊⠧"), ("x", "⠰⠭")]
    ts = BeautifulSoup(paths.load("/nemeth/unit9a"), "lxml").select_one("#content").select("table.brailletable")
    assert pages._table_pairs(ts[2])[0] == ("II", "⠠⠠⠊⠊")
    ts = BeautifulSoup(paths.load("/nemeth/unit1a"), "lxml").select_one("#content").select("table.brailletable")
    assert pages._table_pairs(ts[1])[0] == ("1", "⠼⠂") and len(pages._table_pairs(ts[1])) == 10
    # 같은 모양의 기호 이름표(Numeric Indicator (#) | ⠼)는 로마 숫자 표로 읽지 않는다
    assert pages._roman_row_pairs([["Comma", "⠂"]]) is None


def test_abbreviation_line_with_page_shortform_20261209():
    # Foundation 6b: 실제 문장 → 약자 설명 줄 `xs`(its) → 점자. 같은 페이지 shortform 표의 `its | xs`로 확인한다(UEB 10.9)
    content = BeautifulSoup(paths.load("/uebliterary/unit6b"), "lxml").select_one("#content")
    assert pages.shortform_map(content).get("xs") == "its"
    assert ("The puppy wags its tail so much.", "⠠⠮⠀⠏⠥⠏⠏⠽⠀⠺⠁⠛⠎⠀⠭⠎⠀⠞⠁⠊⠇⠀⠎⠀⠍⠡⠲") in pages.extract_lesson(content)
    assert not pages.is_abbreviation_of("The puppy wags xs tail.", "The puppy wags its tail.")  # 표 없이는 확정 불가


def test_mathml_table_extension_20261209():
    # MathML 대응표 보강(사용자 결정 2026-12-09): mroot·mfenced·mover·lim·∑, 새 기호. 공간 배치는 계속 거부한다
    def tex(xml):
        return pages.mathml_to_tex(BeautifulSoup(f"<math>{xml}</math>", "lxml").math)
    assert tex("<mroot><mn>27</mn><mn>3</mn></mroot>") == r"$\sqrt[3]{27}$"
    assert tex('<mfenced open="|" close="|"><mi>x</mi></mfenced>') == r"$\left| x \right|$"
    assert tex('<mover accent="true"><mi>x</mi><mo>_</mo></mover>') == r"$\overline{x}$"
    assert tex("<mi>V</mi><mo>∝</mo><msup><mi>r</mi><mn>3</mn></msup>") == r"$V\propto r^{3}$"
    for layout in ('<munder accentunder="true"><mrow><mo>+</mo><mn>26</mn></mrow><mo>_</mo></munder>',
                   '<menclose notation="longdiv"><mn>25</mn></menclose>', "<mphantom><mn>0</mn></mphantom>"):
        try:
            tex(layout)
        except ValueError:
            continue
        raise AssertionError(layout)


def test_math_print_skips_word_count_20261209():
    # 숫자 없는 수식·비도 수식이라 단어 수를 검사하지 않는다(3장 "본문 쌍 규칙", 사용자 결정 2026-12-09)
    assert pages.same_word_count("B ∪ D = ∅", "⠠⠃⠨⠬⠠⠙⠀⠨⠅⠀⠸⠴")
    assert pages.same_word_count("Ratio 5:4", "⠠⠗⠁⠞⠊⠕⠀⠼⠢⠀⠐⠂⠀⠼⠲")
    assert not pages.same_word_count("Capital Letter", "⠠")


def test_grade1_indicator_items_have_no_rule_grade1_20261209():
    # 사이트가 grade 1 기호(UEB 5.2~5.5)로 글자를 표시한 항목은 규칙 grade 1을 만들지 않는다(사용자 결정 2026-12-09)
    from scraper import write
    assert write.grade1_indicators("⠁⠲⠀⠰⠃⠲⠀⠰⠉⠲") == 2
    assert write.grade1_indicators("⠠⠁⠀⠇⠰⠛⠀⠋⠰⠑⠀⠉⠰⠽⠲") == 0  # 단어 끝 groupsign(UEB 10.8)
    assert write.grade1_for("a. b. c.", "a. b. c.", "⠁⠲⠀⠰⠃⠲⠀⠰⠉⠲", "UEB_Foundation", 2) == ("", "g1_unsupported")
    assert write.grade1_for("Room 24a", "Room 24a", "⠠⠗⠕⠕⠍⠀⠼⠃⠙⠰⠁", "UEB_Advanced", 2)[1] == "candidate"  # UEB 6.5


def test_open_close_bracket_table_20261209():
    # Foundation 10b `이름 ( ) | 여는 점자 | 닫는 점자` 표(UEB 7.1, 사용자 요청 2026-12-09)
    content = BeautifulSoup(paths.load("/uebliterary/unit10b"), "lxml").select_one("#content")
    got = pages.extract_lesson(content)
    for pair in [("(", "⠐⠣"), (")", "⠐⠜"), ("[", "⠨⠣"), ("]", "⠨⠜"), ("{", "⠸⠣"), ("}", "⠸⠜"), ("<", "⠈⠣"), (">", "⠈⠜")]:
        assert pair in got


def _lesson(url):
    return pages.extract_lesson(BeautifulSoup(paths.load(url), "lxml").select_one("#content"))


def test_symbol_names_function_greek_shape_20261209():
    # ⑤ 기호 이름표: 함수 약어, 그리스 문자 이름, 도형 이름, 사이트가 보여 준 문자(사용자 결정 2026-12-09)
    got = _lesson("/uebadvanced/unit9")
    assert ("sin", "⠎⠔") in got and ("log", "⠇⠕⠛") in got
    got = _lesson("/nemeth/unit9b")
    assert ("λ", "⠨⠇") in got and ("ψ", "⠨⠽") in got
    got = _lesson("/nemeth/unit14a")
    assert ("◯", "⠫⠉") in got and ("∠", "⠫⠪") in got
    got = _lesson("/uebliterary/unit16a")
    assert ("△", "⠫⠼⠉") in got
    assert ("@", "⠈⠁") in _lesson("/nemeth/unit17a")


def test_symbol_headings_unit11_20261209():
    # Foundation 11a 기호 소제목(UEB 3.1~3.3, 7.2): 표에 없는 Dash·Bullet만 더한다(사용자 요청 2026-12-09)
    got = _lesson("/uebliterary/unit11a")
    assert ("–", "⠠⠤") in got and ("•", "⠸⠲") in got
    assert got.count(("¢", "⠈⠉")) == 1  # 표와 겹치는 소제목은 다시 넣지 않는다
    assert not any(p.startswith("$") for p, b in got if b == "⠈⠎")  # 통화 $ 제외(LaTeX 구분자와 충돌)


def test_html_superscript_keeps_space_20261209():
    # ③ HTML 첨자 낱말: 화면 띄어쓰기 그대로(`X<sup>2 </sup>+ Y`)
    got = _lesson("/nemeth/unit11a")
    assert any(p.startswith("$X^{2}$ + $Y^{2}$") for p, b in got)


def test_typeform_passage_split_from_author_20261209():
    # Foundation 13a: 서체 구절(⠨⠶ … ⠨⠄, UEB 9.4) 줄과 저자 줄을 따로 짝짓는다(사용자 결정 2026-12-09)
    got = _lesson("/uebliterary/unit13a")
    assert ("<i>Love the life you live. Live the life you love.</i>",
            "⠨⠶⠠⠇⠕⠧⠑⠀⠮⠀⠇⠊⠋⠑⠀⠽⠀⠇⠊⠧⠑⠲⠀⠠⠇⠊⠧⠑⠀⠮⠀⠇⠊⠋⠑⠀⠽⠀⠇⠕⠧⠑⠲⠨⠄") in got
    assert ("Bob Marley", "⠠⠃⠕⠃⠀⠍⠜⠇⠑⠽") in got  # 사이트 오류(UEB 8.3.1)라 plan의 --exclude로 뺀다


def test_angle_bracket_items_have_no_latex_20261209():
    # 괄호 표의 꺾쇠괄호 < >는 비교 기호가 아니므로 LaTeX `$<$` 행을 만들지 않는다(사용자 결정 2026-12-09)
    from scraper import write
    items = [{"print": p} for p in ["(", ")", "[", "]", "{", "}", "<", ">"]]
    assert write._angle_bracket_item(items, 6) and write._angle_bracket_item(items, 7)
    assert not write._angle_bracket_item([{"print": "<"}, {"print": ">"}], 0)  # Foundation 4 비교 기호


def test_unicode_as_is_symbols_20261209():
    # ⑦ 표준 LaTeX 명령이 없는 MathML 기호는 유니코드 문자 그대로 기호 표기 행만(사용자 결정 2026-12-09)
    from scraper import write
    got = _lesson("/nemeth/unit14a")
    assert ("$☆+☆$", "⠫⠎⠬⠫⠎") in got
    assert write.plain_math("$☆+☆$") == "☆+☆" and write.latex_lines("$☆+☆$", "")[1] == "latex_unsupported"
    assert write.latex_lines("$a ~ b$", "")[1] == "latex_unsupported"  # ~는 LaTeX에서 공백
    assert write.plain_math(r"$A\backslash B$") == "A\B"


def test_msup_single_char_base_no_braces_20261209():
    # 괄호 위첨자 (a+b)^{2}: 밑이 한 글자면 중괄호를 두지 않는다(사용자 지적 2026-12-09, Foundation practice/16b)
    from scraper import write
    p = BeautifulSoup('<math><mrow><mo>(</mo><mrow><mi>a</mi><mo>+</mo><mi>b</mi></mrow>'
                      '<msup><mo>)</mo><mn>2</mn></msup></mrow></math>', "html.parser").math
    assert pages.text(p) == "$(a+b)^{2}$"
    assert write.plain_math("$(a+b)^{2}$") == "(a+b)²"


def test_primes_unicode_20261209():
    # 프라임은 기호 표기에서 ′ ″, LaTeX 표기는 표준 꼴 A'(사용자 결정 2026-12-09, UEB 3.15 ⠶ / Nemeth ⠄)
    from scraper import write
    assert write.primes("B^{'}≅B^{''}", "⠠⠃⠰⠶⠀⠐⠸⠔⠀⠠⠃⠰⠶⠶") == "B′≅B″"
    assert write.primes("fʺ(x) = 3x - 4", "⠰⠰⠋⠶⠶") == "f″(x) = 3x - 4"
    assert write.primes("a' ∥ b", "⠁⠄⠀⠫⠇⠀⠃") == "a′ ∥ b"
    assert write.primes("5' 6\"", "⠼⠑⠶⠀⠼⠋⠶⠶") == "5' 6\""  # 숫자 뒤 피트 표시는 그대로
    assert write.latex_primes("$B^{'}\cong B^{''}$") == "$B'\cong B''$"


def test_latex_space_tidy():
    r"""LaTeX 표기도 공백 명령 묶음은 공백 하나, \left( … \right) 안쪽 공백은 지운다(사용자 요청 2026-12-09, UEB 11.2.2)."""
    from scraper.write import tidy_latex_space
    assert tidy_latex_space(r"A\ = \ \ \frac{1}{2}bh") == r"A = \frac{1}{2}bh"
    assert tidy_latex_space(r"\left( \frac{a}{b} \right)\left| x \right|") == r"\left(\frac{a}{b}\right)\left|x\right|"
    # 글자 사이·빈 집합의 공백 명령은 보이는 띄어쓰기라 남긴다
    assert tidy_latex_space(r"Set\ A = \{ 1,\ 2\}") == r"Set\ A = \{1, 2\}"
    assert tidy_latex_space(r"B \cup D = \{\ \}") == r"B \cup D = \{\ \}"
    assert tidy_latex_space(r"a^{2}\ = {\ c}^{2}") == r"a^{2} = {c}^{2}"


def test_symbol_set_braces():
    """기호 표기: 다른 TeX 구조가 없으면 집합 중괄호 \\{ \\}는 글자 { }로 쓴다."""
    from scraper.write import plain_math
    assert plain_math(r"$Set\ A = \{ 1,\ 2,\ 3,\ 4\}$") == "Set A = {1, 2, 3, 4}"
    assert plain_math(r"$B \cup D = \{\ \}$") == "B ∪ D = { }"
    assert plain_math(r"$F = \{ y^{2}:1\ \leq y\ \geq 10\}$") == "F = {y²:1 ≤ y ≥ 10}"
    # 얇은 공백 \, 은 띄어쓰기, 첨자 앞 묶음 중괄호는 지우고 명령 인자는 둔다
    assert plain_math(r"$\theta\, = \, 30^\circ\,\therefore\,\sin\theta$") == "θ = 30° ∴ sinθ"
    assert plain_math(r"${\log }_{a}B$") == "log_{a}B"
    assert plain_math(r"$\frac{a}{b}^{2}$") == r"\frac{a}{b}²"
    assert plain_math(r"${(a^{n})}^{m}$") == "(aⁿ)^{m}"


def test_braille_dash_is_not_sentence_start():
    """점자 ⠠⠤(dash, UEB 7.2)로 시작하는 단어는 새 문장이 아니다(영문 `boy. – she`와 같게)."""
    from scraper.sentences import BRAILLE_START
    assert not BRAILLE_START.match("⠠⠤")
    assert BRAILLE_START.match("⠠⠞⠕") and BRAILLE_START.match("⠦⠠⠊⠋") and BRAILLE_START.match("⠼⠁")


def test_braille_sentence_end_fixes():
    """점자 문장 끝: 'Twas(⠄⠠) 시작, 더하기 ⠐⠖는 느낌표 아님, ⠠⠦(His)는 물음표 아님, 쌍점으로 끝나는 마지막 조각도 나눈다."""
    from scraper.sentences import split_lines, _braille_end
    assert _braille_end("⠇⠊⠣⠞⠲", "⠄⠠⠞⠺⠁⠎") == "."
    assert _braille_end("⠠⠠⠉⠙⠼⠙⠐⠖", "⠰⠠⠞") is None
    assert _braille_end("⠠⠦", "⠠⠝⠁⠊⠁⠙") is None
    got = split_lines("They use it in a recipe. To make it follow these:", "⠠⠮⠽⠀⠥⠎⠑⠀⠭⠀⠔⠀⠁⠀⠗⠑⠉⠊⠏⠑⠲⠀⠠⠞⠕⠀⠍⠁⠅⠑⠀⠭⠀⠋⠕⠇⠇⠪⠀⠘⠮⠎⠒")
    assert got[0] == ["They use it in a recipe.", "To make it follow these:"]


def test_requote_after_excluded_sentence():
    """사이트 오류 문장을 뺀 뒤 남은 문장들로 큰따옴표 여닫음을 다시 정한다(사용자 결정 2026-12-09, Foundation 11)."""
    from scraper.write import requote
    rows = [{"print": '"Look, here is a bill," they said.', "braille": "", "print_latex": ""},
            {"print": 'He said, "Thank you."', "braille": "", "print_latex": ""}]
    assert requote(rows)
    assert [r["print"] for r in rows] == ["“Look, here is a bill,” they said.", "He said, “Thank you.”"]
    bad = [{"print": '"Open only.', "braille": "", "print_latex": ""}]
    assert not requote(bad) and bad[0]["print"] == '"Open only.'


def test_hyphen_line_break_is_joined_without_space():
    """줄 끝 붙임표로 나뉜 단어는 공백 없이 잇는다(사용자 결정 2026-12-14, Assessments 7 To Build a Fire)."""
    assert pages._join_hyphen_lines(["⠮⠀⠑⠜⠹⠤⠀", "⠃⠁⠝⠅⠂⠀⠐⠱"]) == ["⠮⠀⠑⠜⠹⠤⠃⠁⠝⠅⠂⠀⠐⠱"]
    # 대시(⠠⠤)·빼기(⠐⠤)로 끝난 줄은 잇지 않는다
    assert pages._join_hyphen_lines(["⠁⠠⠤", "⠃"]) == ["⠁⠠⠤", "⠃"]
    assert pages._join_hyphen_lines(["⠼⠁⠐⠤", "⠼⠃"]) == ["⠼⠁⠐⠤", "⠼⠃"]
    c = cached("/uebfa/practice/07_lp_assessment_c_to_build_a_fire", "reveal")
    pairs = pages._passage_pairs(c)
    assert pairs and any("⠑⠜⠹⠤⠃⠁⠝⠅" in b for _, b in pairs)
    assert not any("⠑⠜⠹⠤⠀⠃" in b for _, b in pairs)
