"""영문 표기 규칙: 평문 수식은 사이트 글자 그대로, MathML·HTML 첨자만 TeX 본문(기호·첨자는 문자) (CLAUDE.md 1장 "수식 표기")."""

import pytest
from bs4 import BeautifulSoup

from scraper.pages import _paragraph_pairs, text
from scraper.write import plain_math


def p_of(html: str):
    return BeautifulSoup(html, "lxml").p


def content_of(html: str):
    return BeautifulSoup(f"<div id='content'>{html}</div>", "lxml").select_one("#content")


@pytest.mark.parametrize("src", [
    # 사이트에 일반 문자로 적힌 수식은 바꾸지 않는다(사용자 결정 2026-12-07)
    "3+3+3 < 10", "9÷3 = 3", "C = 2πr", "1. 12+2 = 14", "1¼ cups", "It is 90° outside.", "100x52", "7∙8",
    "Look at pages 5-7.", "Pages 12-15", "Because of the 3/4 meter", "A ∪ B = {1, 2}", "x = ±8", "√196",
    "room 34 or 35", "We will visit at 1:00 or 2:00.", "Follow the ☼",
])
def test_plain_math_unchanged(src):
    assert plain_math(src) == src


@pytest.mark.parametrize("mathml, expected", [
    # 사이트에 실제로 있는 TeX 주석 없는 MathML (Foundation 8b, 10a, 16a)
    ("<mstyle displaystyle='true'><mfrac><mn>1</mn><mn>2</mn></mfrac></mstyle><mspace width='thickmathspace'/>"
     "<mtext>sandwich and a cup of soup</mtext>", r"$\frac{1}{2}$ sandwich and a cup of soup"),
    ("<mn>5</mn><mo>=</mo><mstyle><mfrac><mi>X</mi><mn>2</mn></mfrac></mstyle>", r"$5=\frac{X}{2}$"),
    ("<msqrt><mn>16</mn></msqrt>", r"$\sqrt{16}$"),
    ("<mo>⨀</mo><mo>=</mo><msup><mn>360</mn><mo>°</mo></msup>", r"$\bigodot ={360}^\circ$"),
    ("<mrow><mn>4</mn><mo>+</mo><mn>4</mn><mo>=</mo><mrow><mo>◻</mo></mrow></mrow>", r"$4+4=\square$"),
])
def test_mathml_to_tex(mathml, expected):
    from scraper.pages import mathml_to_tex
    assert mathml_to_tex(BeautifulSoup(f"<math>{mathml}</math>", "lxml").find("math")) == expected


@pytest.mark.parametrize("mathml", ["<mtable><mtr><mtd><mn>1231</mn></mtd></mtr></mtable>", "<mrow><mo>&amp;xutri;</mo></mrow>"])
def test_mathml_to_tex_rejects_unknown(mathml):
    # 세로셈 표나 모르는 기호는 추측하지 않고 거부한다(그 쌍은 수집하지 않는다)
    from scraper.pages import mathml_to_tex
    with pytest.raises(ValueError):
        mathml_to_tex(BeautifulSoup(f"<math>{mathml}</math>", "lxml").find("math"))


def test_html5_entity_names_are_decoded():
    # lxml이 풀지 못하는 HTML5 문자 이름(&xutri; &bigcirc;)을 파싱 전에 푼다(M15, Foundation 16a)
    from scraper.pages import content_of as parse
    c = parse("<div id='content'><p><math><mo>&xutri;</mo><mi>X</mi></math> &amp; &lt;b&gt;</p></div>")
    assert "△" in c.get_text() and "&" in c.get_text() and "<b>" in c.get_text()


@pytest.mark.parametrize("src, expected", [
    # MathML 원저자 TeX: 기호 명령은 문자로, 구조는 TeX 그대로, $ 표지는 없앤다(U6·U11)
    (r"$\angle Q\neq \angle R$", "∠Q≠∠R"),
    (r"$x\ = \ \frac{- b \pm \sqrt{b^{2} - 4ac}}{2a}$", r"x = \frac{- b ± \sqrt{b² - 4ac}}{2a}"),
    (r"$\left(x\right) \infty$", r"(x) ∞"),
    # 2026-12-09 기호 표기에서 보이지 않는 TeX 표시를 걷어 낸다(공백 명령, \left \right, \mathrm, 함수 이름)
    (r"${\log }_{2}16$", "log₂16"), (r"$a^{2} + b^{2}\ = {\ c}^{2}$", "a² + b² = c²"),
    (r"$m\ = \ \ \frac{\mathrm{Δ}y}{\mathrm{Δ}x}$", r"m = \frac{Δy}{Δx}"), (r"$[5,\ \infty)$", "[5, ∞)"),
    (r"${\sin }^{2}90^\circ$", "sin²90°"), (r"${\left( ab \right)}^{n}=a^{n}b^{n}$", "(ab)ⁿ=aⁿbⁿ"),
    (r"$\Rightarrow a=c$", "⇒a=c"),
    (r"$\pi r^{2}$", "πr²"),
    (r"${360}^{\circ}$", "360°"),
    (r"$\frac{1}{2}$ sandwich", r"\frac{1}{2} sandwich"),
    # 위·아래 첨자는 유니코드 첨자 문자로(U14). 바꿀 수 없으면 TeX 그대로
    (r"$9^{2}$", "9²"), (r"$H_{2}O$", "H₂O"), (r"$Fe^{2+}+e^{1-}$", "Fe²⁺+e¹⁻"), (r"$C_{6}H_{12}O_{6}$", "C₆H₁₂O₆"),
    (r"$x^{2+y}z$", r"x^{2+y}z"), (r"$x_{y_{z}}$", r"x_{y_{z}}"),
    # 원문의 달러 기호(\$)는 $ 그대로
    (r"Five #10 bags = \$25.", "Five #10 bags = $25."),
    # 보이지 않는 표시 선택 문자 U+FE0E는 지운다(M10, Nemeth 15 s ↔︎ t)
    ("s ↔︎ t", "s ↔ t"),
])
def test_plain_math_from_tex(src, expected):
    assert plain_math(src) == expected


@pytest.mark.parametrize("html, expected", [
    # HTML 위·아래 첨자는 첨자가 붙은 단어 하나를 표지로 감싼다. 서수와 상표 기호는 첨자가 아니다
    ("<p>9<sup>2</sup></p>", "$9^{2}$"),
    ("<p>H<sub>2</sub>O</p>", "$H_{2}O$"),
    ("<p>niacin is vitamin B<sub>3</sub></p>", "niacin is vitamin $B_{3}$"),
    ("<p>Is it 9<sup>2</sup>?</p>", "Is it $9^{2}$?"),
    ("<p>Fe<sup>2+</sup></p>", "$Fe^{2+}$"),
    ("<p>1<sup>st</sup>, 2<sup>nd</sup></p>", "1st, 2nd"),
    ("<p>Registered Trademark (<sup>®</sup>)</p>", "Registered Trademark (®)"),
    ("<p>Five #10 bags = $25.</p>", r"Five #10 bags = \$25."),
])
def test_html_scripts(html, expected):
    assert text(p_of(html)) == expected


def test_html_script_rejects_other_chars():
    # 첨자 단어 안에 글자·숫자·π·첨자 말고 다른 것이 있으면 그 쌍은 쓰지 않는다(CLAUDE.md 3장 "HTML 첨자")
    # 괄호·연산 기호가 든 화학식·식은 받는다(③ A안, 사용자 결정 2026-12-09): Al(OH)₃
    assert text(p_of("<p>Al(OH)<sub>3</sub></p>")) == "$Al(OH)_{3}$"
    for html in ("<p>a/b<sup>2</sup></p>", "<p>x%y<sup>2</sup></p>"):
        with pytest.raises(ValueError):
            text(p_of(html))


@pytest.mark.parametrize("src, expected", [
    ("(ch)ur(ch)", "church"),
    ("p(ar)k(ed)", "parked"),
    ("(sh)(ou)t", "shout"),
    ("God, my God. (ASV)", "God, my God. (ASV)"),  # 일반 괄호는 그대로
])
def test_strip_contraction_marks(src, expected):
    from scraper.write import strip_contraction_marks
    assert strip_contraction_marks(src) == expected


@pytest.mark.parametrize("line, before, expected", [
    # 약자 단원: 실제 문장 → 약자 설명 줄 → 점자 (사이트 Foundation 6b의 실제 문장)
    ("The fst grade chn wrote lrs to hm.", "The first grade children wrote letters to him.", True),
    ("Mr. Gdman pd yr bill.", "Mr. Goodman paid your bill.", True),
    ("I like dogs.", "I like cats.", False),
    ("The dog ran.", "The dog ran.", False),
    ("9=5+4", "Examples:", False),  # 글자 없는 수식 줄은 약자가 아니다
])
def test_is_abbreviation_of(line, before, expected):
    from scraper.pages import is_abbreviation_of
    assert is_abbreviation_of(line, before) is expected


def test_one_word_sentence_attaches_to_next():
    # P.S.는 뒤 문장에 붙는다 (Foundation 5 reading)
    from scraper.sentences import drop_one_word_cuts
    assert drop_one_word_cuts([3, 4], 8) == [3]
    assert drop_one_word_cuts([1], 6) == []          # Hey! The score is a tie!


def test_clean_tex_trailing_space_command():
    # annotation 끝의 공백 명령이 닫는 $와 붙지 않게 한다 (Advanced 10)
    from scraper.pages import clean_tex
    assert clean_tex("( - \\infty,\\ a\\rbrack\\ ") == "( - \\infty,\\ a\\rbrack"
    assert clean_tex("5 = \\ \\frac{2}{x}") == "5 = \\ \\frac{2}{x}"


def test_dictation_cue_removed():
    # 받아쓰기 Text Version의 낭독 표시는 점자에 괄호가 없으면 지운다(Assessments 4 Dict_04_A 5번)
    from scraper.write import normalize
    item = {"print": "When old gold coins are found, (comma) they look good.", "braille": "⠠⠺⠢⠀⠕⠇⠙⠀⠛⠕⠇⠙⠀⠉⠕⠔⠎⠀⠜⠑⠀⠋⠨⠙⠂⠀⠮⠽⠀⠇⠕⠕⠅⠀⠛⠙⠲",
            "section": "s", "source_url": "/uebfa/audio/Dict_04_A"}
    p, b, reasons = normalize(item)
    assert p == "When old gold coins are found, they look good." and "dictation_cue_removed" in reasons
    # 영문 괄호(2)가 점자 괄호(1)보다 많으면 실제 괄호와 낭독 표시가 섞였는지 알 수 없어 확인한다
    assert normalize({**item, "print": "See (APH) now, (comma) then go.", "braille": "⠐⠣⠠⠠⠁⠏⠓⠐⠜"}) is None


def test_dictation_real_parens_kept():
    # 점자에도 괄호가 있고 수가 같으면 실제 괄호다(Assessments 11 받아쓰기 "(APH)")
    from scraper.write import normalize
    item = {"print": "The Blind (APH) offers help.", "braille": "⠠⠮⠀⠠⠃⠇⠔⠙⠀⠐⠣⠠⠠⠁⠏⠓⠐⠜⠀⠊⠋⠋⠻⠎⠀⠓⠑⠇⠏⠲",
            "section": "s", "source_url": "/uebfa/audio/Dict_11_A"}
    p, b, reasons = normalize(item)
    assert p == "The Blind (APH) offers help." and "dictation_cue_removed" not in reasons


# ---- 본문 쌍 규칙 (사이트의 실제 HTML 배치) ----

def pairs(html: str) -> list[tuple[str, str]]:
    return list(_paragraph_pairs(content_of(html)).values())


def test_block_pairs():
    # 영문 N개 다음 점자 N개는 순서대로 짝짓는다(M32, Foundation 19a)
    html = ("<p>1. electric company</p><p>2. phone <strong>\"</strong></p><p>3. water <strong>\"</strong></p>"
            "<p><span class='braille'>⠼⠁⠲⠀⠑⠇⠑⠉⠞⠗⠊⠉⠀⠉⠕⠍⠏⠁⠝⠽</span></p>"
            "<p><span class='braille'>⠼⠃⠲⠀⠏⠓⠐⠕⠀⠀⠀⠀⠀⠐⠂</span></p>"
            "<p><span class='braille'>⠼⠉⠲⠀⠺⠁⠞⠻⠀⠀⠀⠀⠀⠐⠂</span></p>")
    assert [p for p, _ in pairs(html)] == ["1. electric company", '2. phone "', '3. water "']


def test_conjunction_between_examples_is_not_a_pair():
    # 두 점자 예시 사이의 접속어 or는 뒤 점자의 영문이 아니다(M24, Advanced 3)
    html = ("<p><span class='braille'>⠰⠷⠀⠁⠐⠖⠃⠨⠌⠉⠀⠰⠾</span></p><p>or</p>"
            "<p><span class='braille'>⠰⠰⠷⠁⠐⠖⠃⠨⠌⠉⠾</span></p>")
    assert pairs(html) == []


def test_label_before_math_is_not_a_pair():
    # 수식 앞에 태그 없는 이름표 글(<br> 포함)이 있으면 버린다(M13·M26, Advanced 2·7)
    html = ("<p>Plus/minus<span><br/></span><math><annotation encoding='application/x-tex'>a\\pm b</annotation></math></p>"
            "<p><span class='braille'>⠁⠸⠖⠃</span></p>")
    assert pairs(html) == []


def test_single_math_with_sentence_braille_is_not_a_pair():
    # 영문은 수식 하나인데 점자가 문장이면 버린다(M27, Advanced 8 x̄ is the mean of x)
    html = ("<p><math><annotation encoding='application/x-tex'>\\overline{x}</annotation></math></p>"
            "<p><span class='braille'>⠭⠰⠱⠀⠊⠎⠀⠮⠀⠍⠂⠝⠀⠷⠀⠰⠭</span></p>")
    assert pairs(html) == []


def test_strikethrough_is_not_a_pair():
    # 취소선(tally mark)은 영문 글자로 나타낼 수 없다(M31, Nemeth 5b)
    html = "<p><del>||||</del> <del>||||</del> ||</p><p><span class='braille'>⠸⠸⠸⠸⠸⠀⠸⠸⠸⠸⠸⠀⠸⠸</span></p>"
    assert pairs(html) == []


def test_nemeth_switch_with_punctuation():
    # 닫는 전환 기호 뒤 문장부호(⠸⠱⠦)도 전환 기호로 센다(M30, Nemeth 4a)
    from scraper.pages import same_word_count
    assert same_word_count("What is 75% of 30?", "⠠⠱⠁⠞⠀⠊⠎⠀⠸⠩⠀⠼⠶⠢⠈⠴⠀⠷⠀⠼⠒⠴⠀⠸⠱⠦")


def test_typeform_tags_kept_when_braille_has_indicator():
    # 점자에 서체 기호가 있으면 영문에 <b>·<i>·<u>로 남긴다(U13, Foundation 13a)
    html = ("<p><strong>W</strong>ee <strong>W</strong>illy</p>"
            "<p><span class='braille'>⠘⠆⠠⠺⠑⠑⠀⠘⠆⠠⠺⠊⠇⠇⠽</span></p>"
            "<p>Mom's cookies are the <u>best!</u></p>"
            "<p><span class='braille'>⠠⠍⠕⠍⠄⠎⠀⠉⠕⠕⠅⠊⠑⠎⠀⠜⠑⠀⠮⠀⠸⠂⠃⠑⠌⠖</span></p>"
            "<p>A = <strong>π</strong>r</p><p><span class='braille'>⠠⠁⠀⠐⠶⠀⠨⠏⠗</span></p>")
    assert [p for p, _ in pairs(html)] == ["<b>W</b>ee <b>W</b>illy", "Mom's cookies are the <u>best!</u>", "A = πr"]


# ---- v3 수정(수정사항.md M33·M34·M35·M36, 사이트의 실제 HTML 배치) ----

def test_capital_inside_math_is_not_extra_word():
    # 수식 안 대문자(H, Set)도 영문 대문자로 센다. 빼고 보면 정상 쌍을 버린다(M35, Nemeth 11·Advanced 10)
    html = ("<p><math><annotation encoding='application/x-tex'>H_{2}O</annotation></math> = water.</p>"
            "<p><span class='braille'>⠸⠩⠀⠠⠓⠆⠠⠕⠀⠨⠅⠀⠸⠱⠀⠺⠁⠞⠻⠲</span></p>")
    assert len(pairs(html)) == 1


def test_underline_without_braille_indicator_is_dropped():
    # 밑줄 위치가 뜻인데 점자에 UEB 밑줄 기호가 없으면 영문에 나타낼 수 없어 버린다(M33, Nemeth 15)
    html = "<p>5<u>89</u></p><p><span class='braille'>⠼⠢⠐⠦⠔⠩⠱⠻</span></p>"
    assert pairs(html) == []


def test_stacked_numbers_before_element_are_prescripts():
    # 선 없이 쌓은 수 + 원소 기호는 분수가 아니라 질량수·원자번호다(M34, Nemeth 20)
    from scraper.pages import mathml_to_tex
    m = BeautifulSoup("<math><mstyle><mfrac linethickness='0'><mn>14</mn><mn>6</mn></mfrac></mstyle>"
                      "<mi>C</mi></math>", "lxml").find("math")
    assert mathml_to_tex(m) == "$^{14}_{6}C$" and plain_math(mathml_to_tex(m)) == "¹⁴₆C"
    bare = BeautifulSoup("<math><mfrac linethickness='0'><mn>1</mn><mn>2</mn></mfrac></math>", "lxml").find("math")
    with pytest.raises(ValueError):
        mathml_to_tex(bare)


def test_nemeth_typeform_tags():
    # Nemeth 굵게 ⠸⠼·⠸⠰, 기울임 ⠨⠼·⠨⠰를 <b>·<i>로 남기고, 태그로 다 나타낼 수 없으면 버린다(M36, Nemeth 10)
    html = ("<p>1<strong>7</strong>8</p><p><span class='braille'>⠼⠂⠸⠼⠶⠼⠦</span></p>"
            "<p>5<strong>6</strong><span class='brlemphasis'>78</span></p><p><span class='braille'>⠼⠢⠸⠼⠖⠨⠼⠶⠦</span></p>"
            "<p>x#y</p><p><span class='braille'>⠭⠨⠼⠽</span></p>")
    assert [p for p, _ in pairs(html)] == ["1<b>7</b>8", "x#y"]


def test_code_switch_note_removed():
    # 점자 전환 기호를 설명한 (code switch)는 영문에 쓰지 않는다(M33, Nemeth 20)
    from scraper.write import normalize
    item = {"print": "Two hydrogens make (code switch) $H_{2}O$ (code switch).",
            "braille": "⠠⠞⠺⠕⠀⠓⠽⠙⠗⠕⠛⠢⠎⠀⠍⠁⠅⠑⠀⠸⠩⠀⠠⠓⠆⠠⠕⠀⠸⠱⠲", "section": "s", "source_url": "/nemeth/unit20a"}
    p, _, reasons = normalize(item, nemeth=True)
    assert p == "Two hydrogens make H₂O." and "code_switch_note_removed" in reasons
