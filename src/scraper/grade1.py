"""grade 1(비축약) 점자 후보를 고정 대응표로 만든다 (CLAUDE.md 1장 "grade 1 생성 규칙", 0장 유일한 예외).

- 대응표의 출처는 사이트 데이터(Foundation Unit 1 알파벳·숫자 표, Unit 4·5 문장부호 단원)와
  docs/Rule/Rules-of-Unified-English-Braille-2024.pdf 조항뿐이다. 글자마다 출처를 주석으로 단다.
- 축약은 쓰지 않는다. 대응표에 없는 글자나 규칙으로 확정할 수 없는 배치가 하나라도 있으면 None(g1_unsupported).
- 엔진과 비교·선별은 engine_check.py가 한다(여기서는 엔진을 부르지 않는다).
"""

import re

BSP = "⠀"

# 알파벳 a~z: Foundation Unit 1 표(사이트 쌍 a↔⠁ … z↔⠵), UEB 4.1
LETTERS = dict(zip("abcdefghijklmnopqrstuvwxyz",
                   "⠁⠃⠉⠙⠑⠋⠛⠓⠊⠚⠅⠇⠍⠝⠕⠏⠟⠗⠎⠞⠥⠧⠺⠭⠽⠵"))
# 숫자 1~0: Foundation Unit 1 숫자 표(1↔⠼⠁ … 0↔⠼⠚), UEB 6.1 (숫자 기호 ⠼ 뒤 a~j 칸)
DIGITS = dict(zip("1234567890", "⠁⠃⠉⠙⠑⠋⠛⠓⠊⠚"))
NUMERIC = "⠼"        # 숫자 기호: UEB 6.1, 5.2(grade 1 모드 시작)
GRADE1 = "⠰"         # grade 1 기호: 숫자 뒤 a~j 글자 앞에만, UEB 6.5. 단독 글자 앞에는 쓰지 않는다(UEB 2.5.5, 결정 2026-12-08)
CAP = "⠠"            # 대문자 글자 기호: UEB 8.2
CAP_WORD = "⠠⠠"      # 대문자 단어 기호: UEB 8.3
NUM_COMMA, NUM_POINT = "⠂", "⠲"  # 숫자 안의 쉼표·소수점(숫자 모드를 잇는 기호): UEB 6.2.1, 6.4

# 문장부호와 일반 기호: UEB Section 7(문장부호), Section 3(일반 기호). 사이트 Foundation Unit 4·5 쌍과 같다
PUNCT = {
    ",": "⠂",    # comma, UEB 7.1
    ";": "⠆",    # semicolon, UEB 7.1
    ":": "⠒",    # colon, UEB 7.1
    ".": "⠲",    # full stop, UEB 7.1
    "!": "⠖",    # exclamation mark, UEB 7.1
    "?": "⠦",    # question mark, UEB 7.5
    "-": "⠤",    # hyphen, UEB 7.2
    "–": "⠠⠤",   # dash, UEB 7.2
    "—": "⠠⠤",   # dash, UEB 7.2
    "…": "⠲⠲⠲",  # ellipsis, UEB 7.3
    "/": "⠸⠌",   # solidus, UEB 7.4 (숫자 사이에서도 숫자 모드를 끝낸다, UEB 6.3.1 "1/4 cup")
    "(": "⠐⠣",   # opening parenthesis, UEB 7.1 (사이트 ⠐⠣)
    ")": "⠐⠜",   # closing parenthesis, UEB 7.1
    "[": "⠨⠣",   # opening square bracket, UEB 7.1
    "]": "⠨⠜",   # closing square bracket, UEB 7.1
    "“": "⠦",    # opening double quotation mark, UEB 7.6
    "”": "⠴",    # closing double quotation mark, UEB 7.6
    "&": "⠈⠯",   # ampersand, UEB 3.1
    "$": "⠈⠎",   # dollar sign, UEB 3.10 Currency signs
    "%": "⠨⠴",   # percent sign, UEB 3.21
}
APOSTROPHE = "⠄"  # apostrophe, UEB 7.6
DQ_OPEN, DQ_CLOSE = "⠦", "⠴"  # 곧은 큰따옴표 "는 단어 앞이면 여는, 뒤면 닫는 따옴표로 쓴다(UEB 7.6)
SQ_OPEN, SQ_CLOSE = "⠠⠦", "⠠⠴"  # 여는 ‘·닫는 ’ 작은따옴표, UEB 7.6 (사이트 Foundation 5 기호표)


def _word(word: str) -> str | None:
    """공백 없는 한 덩어리(symbols-sequence)를 비축약 점자로. 확정할 수 없으면 None."""
    letters = [c for c in word if c.isalpha()]
    upper = [c for c in letters if c.isupper()]
    caps_word = len(letters) >= 2 and len(upper) == len(letters)
    if caps_word:
        core = word.strip("\"“”'‘’()[].,;:!?")
        if not core.isalpha():
            return None  # IT'S, ROCK-AND-ROLL: 대문자 모드가 이어지는 범위(UEB 8.4)를 확정하지 않는다
    elif re.search(r"[A-Z]{2,}", word):
        return None  # ABCs, m-CPBA: 대문자 단어 모드 범위·종료 기호 ⠠⠄ 위치(UEB 8.3, 8.6.3)는 만들지 않는다
    out, numeric, cap_done = [], False, False
    for i, c in enumerate(word):
        prev, nxt = word[i - 1] if i else "", word[i + 1] if i + 1 < len(word) else ""
        if c.isdigit():
            if c not in DIGITS:
                return None
            if not numeric:
                out.append(NUMERIC)
                numeric = True
            out.append(DIGITS[c])
            continue
        if c in ",." and numeric and nxt.isdigit():
            out.append(NUM_COMMA if c == "," else NUM_POINT)  # 숫자 안의 쉼표·소수점은 숫자 모드를 잇는다
            continue
        if c == "." and nxt.isdigit() and not numeric:
            out.append(NUMERIC + NUM_POINT)  # .5 같은 소수(UEB 6.4)
            numeric = True
            continue
        if c.isalpha():
            low = c.lower()
            if low not in LETTERS:
                return None  # é 등 대응표에 없는 글자
            if numeric and low in "abcdefghij" and not c.isupper():
                out.append(GRADE1)  # 숫자 뒤 a~j는 숫자로 읽히지 않게 ⠰ (UEB 6.5)
            numeric = False
            if c.isupper():
                if caps_word:
                    if not cap_done:
                        out.append(CAP_WORD)
                        cap_done = True
                else:
                    out.append(CAP)
            out.append(LETTERS[low])
            continue
        numeric = False  # 6.2.1에 없는 기호는 숫자 모드를 끝낸다(UEB 6.3.1, 예: 9-10, 7:30, 1/4)
        if c in ("'", "’"):
            if prev.isalpha() and nxt.isalpha():
                out.append(APOSTROPHE)
                continue
            if c == "’" and all(not ch.isalnum() for ch in word[i + 1:]):
                out.append(SQ_CLOSE)  # 닫는 작은따옴표(writer가 자리로 확정한 것, UEB 7.6)
                continue
            return None  # 단어 앞뒤의 곧은 '는 작은따옴표인지 아포스트로피인지 확정할 수 없다
        if c == "‘":
            if all(not ch.isalnum() for ch in word[:i]):
                out.append(SQ_OPEN)  # 여는 작은따옴표, UEB 7.6
                continue
            return None
        if c == '"':
            if i == 0 or all(not ch.isalnum() for ch in word[:i]):
                out.append(DQ_OPEN)
            elif all(not ch.isalnum() for ch in word[i + 1:]):
                out.append(DQ_CLOSE)
            else:
                return None
            continue
        if c in PUNCT:
            out.append(PUNCT[c])
            continue
        return None  # 대응표에 없는 글자(TeX, 서체 태그 <b>, 특수 기호 등)
    return "".join(out)


def _caps_passage(words: list[str]) -> bool:
    """대문자로만 된 단어가 셋 이상 이어지면 대문자 구절(UEB 8.5)이다. 구절 기호·종료 기호의 위치는 만들지 않는다."""
    run = 0
    for w in words:
        letters = [c for c in w if c.isalpha()]
        run = run + 1 if letters and all(c.isupper() for c in letters) else 0
        if run >= 3:
            return True
    return False


def line_to_grade1(line: str) -> str | None:
    words = line.split(" ")
    if any(w == "" for w in words) or _caps_passage(words):
        return None
    out = [_word(w) for w in words]
    return None if any(o is None for o in out) else BSP.join(out)


def to_grade1(print_text: str) -> str | None:
    """Print(기호 표기) → grade 1 점자. 셀 안 줄바꿈은 줄마다 따로 바꾸고 같은 자리에 둔다. 못 만들면 None."""
    if not print_text or "\t" in print_text:
        return None
    lines = [line_to_grade1(l) for l in print_text.split("\n")]
    return None if any(l is None for l in lines) else "\n".join(lines)


# ---- Nemeth: ⠸⠩ … ⠸⠱ 사이가 수식, 바깥이 문장 (Nemeth 2022 Rule 4, UEB Section 14) ----
NEMETH_SEGMENT = re.compile("⠸⠩.*?⠸⠱")
MARKED_MATH = re.compile(r"(?<!\\)\$.+?(?<!\\)\$")


def split_nemeth(marked_print: str, braille: str):
    """[(kind, print, braille)]. 영문은 내부 수식 표지 $…$, 점자는 ⠸⠩ … ⠸⠱ 구간으로 나눈다.
    수식 수와 전환 구간 수가 다르거나, 한 단어 전환(⠠⠄)이 있거나, 문장 부분이 한쪽에만 있으면 None(g1_unsplittable)."""
    if "⠠⠄" in braille or "⠸⠩" not in braille or "\n" in braille:
        return None
    p_math = MARKED_MATH.findall(marked_print)
    b_math = NEMETH_SEGMENT.findall(braille)
    if not p_math or len(p_math) != len(b_math):
        return None
    p_text = MARKED_MATH.split(marked_print)
    b_text = NEMETH_SEGMENT.split(braille)
    parts = []
    for i, (pt, bt) in enumerate(zip(p_text, b_text)):
        if bool(pt.strip()) != bool(bt.strip(BSP)):
            return None
        if pt.strip():
            parts.append(("text", pt, bt))
        if i < len(p_math):
            parts.append(("math", p_math[i][1:-1], b_math[i]))
    return parts


def nemeth_to_grade1(marked_print: str, braille: str) -> tuple[str | None, str]:
    """(grade 1 점자, 상태). 문장 부분만 규칙으로 바꾸고 수식 부분은 사이트 점자를 그대로 잇는다.
    상태: candidate / g1_unsupported / g1_unsplittable."""
    parts = split_nemeth(marked_print, braille)
    if parts is None:
        return None, "g1_unsplittable"
    out = []
    for kind, p, b in parts:
        if kind == "math":
            out.append(b)
            continue
        g = to_grade1(p.strip().replace(r"\$", "$"))
        if g is None:
            return None, "g1_unsupported"
        lead = b[:len(b) - len(b.lstrip(BSP))]
        trail = b[len(b.rstrip(BSP)):]
        out.append(lead + g + trail)
    return "".join(out), "candidate"
