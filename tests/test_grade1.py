"""grade 1 고정 대응표·규칙 (CLAUDE.md 1장 "grade 1 생성 규칙", 조항별)."""

import pytest

from scraper.grade1 import nemeth_to_grade1, split_nemeth, to_grade1


@pytest.mark.parametrize("src, expected", [
    ("welcome", "⠺⠑⠇⠉⠕⠍⠑"),                        # 글자 대응: Foundation Unit 1, UEB 4.1
    ("floor 18", "⠋⠇⠕⠕⠗⠀⠼⠁⠓"),                     # 숫자 기호: UEB 6.1, 단어 사이 ⠀
    ("f", "⠋"),                                      # 단독 글자 앞 ⠰ 없음: UEB 2.5.5(결정 2026-12-08)
    ("the letters l m n o p", "⠞⠓⠑⠀⠇⠑⠞⠞⠑⠗⠎⠀⠇⠀⠍⠀⠝⠀⠕⠀⠏"),
    ("3a", "⠼⠉⠰⠁"),                                  # 숫자 뒤 a~j 앞 ⠰: UEB 6.5
    ("4th", "⠼⠙⠞⠓"),                                 # 숫자 뒤 k~z는 ⠰ 없음: UEB 6.5
    ("1,000.5", "⠼⠁⠂⠚⠚⠚⠲⠑"),                        # 숫자 안 쉼표·소수점: UEB 6.2.1
    ("9-10", "⠼⠊⠤⠼⠁⠚"),                             # 하이픈이 숫자 모드를 끝낸다: UEB 6.3.1
    ("Can you call me?\nI will wait for you.",       # 셀 안 줄바꿈은 줄마다, 축약 없음
     "⠠⠉⠁⠝⠀⠽⠕⠥⠀⠉⠁⠇⠇⠀⠍⠑⠦\n⠠⠊⠀⠺⠊⠇⠇⠀⠺⠁⠊⠞⠀⠋⠕⠗⠀⠽⠕⠥⠲"),
    ("NASA is big.", "⠠⠠⠝⠁⠎⠁⠀⠊⠎⠀⠃⠊⠛⠲"),            # 대문자 단어: UEB 8.3
    ('"Hey," he said.', "⠦⠠⠓⠑⠽⠂⠴⠀⠓⠑⠀⠎⠁⠊⠙⠲"),         # 따옴표·쉼표: UEB 7.1, 7.6
    ("it's", "⠊⠞⠄⠎"),                                # 아포스트로피: UEB 7.6
])
def test_to_grade1(src, expected):
    assert to_grade1(src) == expected


@pytest.mark.parametrize("src", [
    "<b>W</b>ee",          # 서체 태그는 대응표에 없다
    r"\frac{1}{2}",        # TeX
    "ABCs",                # 대문자 종료 기호 위치(UEB 8.6.3)는 만들지 않는다
    "I WILL NOT GO",       # 대문자 구절(UEB 8.5)은 만들지 않는다
    "café",                # 대응표에 없는 글자
    "'tis",                # 단어 앞 '는 작은따옴표인지 확정할 수 없다
    "9÷3 = 3",
])
def test_to_grade1_unsupported(src):
    assert to_grade1(src) is None


def test_nemeth_split_text_and_math():
    # ⠸⠩ … ⠸⠱ 사이가 수식, 바깥이 문장(Nemeth 2022 Rule 4). 문장 부분만 규칙으로, 수식 부분은 사이트 점자 그대로
    braille = "⠠⠋⠊⠝⠙⠀⠸⠩⠀⠭⠬⠒⠀⠸⠱⠲"
    parts = split_nemeth("Find $x+3$.", braille)
    assert [k for k, _, _ in parts] == ["text", "math", "text"]
    g, status = nemeth_to_grade1("Find $x+3$.", braille)
    assert status == "candidate" and g == braille


@pytest.mark.parametrize("marked, braille", [
    ("find x", "⠸⠩⠀⠋⠊⠝⠙⠀⠰⠭⠀⠸⠱"),          # 영문에 수식 표지가 없다
    ("$x+3$", "⠭⠬⠒"),                        # 전환 기호 없는 순수 수식
    ("$x$ and $y$", "⠸⠩⠀⠭⠀⠸⠱⠀⠯⠀⠽"),          # 표지 수와 전환 구간 수가 다르다
])
def test_nemeth_unsplittable(marked, braille):
    assert nemeth_to_grade1(marked, braille) == (None, "g1_unsplittable")


def test_single_quotes_20261209():
    # 여는 ‘ ⠠⠦, 닫는 ’ ⠠⠴(UEB 7.6). 단어 안 ’는 아포스트로피 ⠄
    assert to_grade1("‘") == "⠠⠦"
    assert to_grade1("’") == "⠠⠴"
    assert to_grade1("‘go,’") == "⠠⠦⠛⠕⠂⠠⠴"
    assert to_grade1("don’t") == "⠙⠕⠝⠄⠞"
