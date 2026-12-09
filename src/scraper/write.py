"""parsed.jsonl을 정제해 outputs/2_nd/{course}/Unit_{N}/Chapter{N}.tsv로 쓴다 (CLAUDE.md 1장).

uv run python -m scraper.write --course C --unit N
"""

import argparse
import csv
import json
import re
import sys

from scraper import paths, sentences
from scraper.fetch import ROOT

BRAILLE_SPACE = "⠀"
ABBREVIATIONS = {"mr.", "mrs.", "ms.", "dr.", "st.", "jr.", "sr.", "prof.", "vs.", "etc.", "e.g.", "i.e.", "no."}
PRINT_END = re.compile(r"[.!?][\"'”’)]*$")
BRAILLE_END = "⠲⠖⠦"           # 마침표, 느낌표, 물음표
BRAILLE_CLOSERS = "⠠⠰⠄⠴"      # 문장부호 뒤에 붙을 수 있는 종료 기호·닫는 따옴표


def _ends_sentence(word: str, next_word: str) -> bool:
    bare = word.lstrip("\"'“‘(").lower()
    if bare in ABBREVIATIONS or re.fullmatch(r"[a-z]\.", bare):
        return False
    return bool(PRINT_END.search(word)) and bool(re.match(r"[\"'“‘(]*[A-Z0-9]", next_word))


def split_sentences(print_text: str, braille: str) -> tuple[str, str] | None:
    """두 문장 이상이면 문장마다 줄을 나눈다. 점자는 영문과 같은 단어 위치에서 나눈다.

    문장이 하나면 그대로 돌려주고, 점자와 위치를 맞출 수 없으면 None(사용자 확인 필요).
    """
    pw = print_text.split()
    cuts = [i + 1 for i in range(len(pw) - 1) if _ends_sentence(pw[i], pw[i + 1])]
    # 문장부호로 끝나지 않는 마지막 조각은 앞 문장에 붙인다(예: "Refer to doc. A §2")
    if cuts and not PRINT_END.search(pw[-1]):
        cuts.pop()
    # 한 단어짜리 문장(Hey!, P.S.)은 떼지 않고 뒤 문장(마지막이면 앞 문장)에 붙인다
    cuts = sentences.drop_one_word_cuts(cuts, len(pw))
    if not cuts:
        return print_text, braille

    # 1순위: 양쪽 문장 끝(영문 . ! ? ↔ 점자 ⠲ ⠖ ⠦)의 개수·종류가 모두 같으면 문장 끝 위치로 나눈다
    lines = sentences.split_lines(print_text, braille)
    if lines and len(lines[0]) > 1:
        return "\n".join(lines[0]), "\n".join(lines[1])

    # 2순위: 영문과 점자의 단어 수가 같으면 같은 단어 위치에서 나눈다
    bw = [w for w in braille.split(BRAILLE_SPACE) if w]
    if len(pw) != len(bw):
        return None
    if not all(bw[c - 1].rstrip(BRAILLE_CLOSERS)[-1:] in BRAILLE_END for c in cuts):
        return None
    bounds = [0, *cuts, len(pw)]
    spans = list(zip(bounds, bounds[1:]))
    return (
        "\n".join(" ".join(pw[a:b]) for a, b in spans),
        "\n".join(BRAILLE_SPACE.join(bw[a:b]) for a, b in spans),
    )


# ---- 수식 → LaTeX (CLAUDE.md 1장 "수식 표기"). 고정 대응표로 기호만 바꾸고 $…$로 감싼다 ----
# 수식 속 기호 명령 → 문자 (사용자 결정 2026-12-07: `$7\cdot 8$`가 아니라 `$7·8$`)
TEX_CHARS = {
    r"\times": "×", r"\div": "÷", r"\cdotp": "·", r"\cdot": "·", r"\pm": "±", r"\mp": "∓",
    r"\leq": "≤", r"\le": "≤", r"\geq": "≥", r"\ge": "≥", r"\neq": "≠", r"\ne": "≠", r"\approx": "≈",
    r"\ngtr": "≯", r"\nless": "≮", r"\infty": "∞", r"\ast": "∗",
    r"\angle": "∠", r"\triangle": "△", r"\bigtriangleup": "△", r"\blacktriangle": "▲", r"\square": "□",
    r"\blacksquare": "■", r"\bigcirc": "◯", r"\bigodot": "⨀", r"\perp": "⊥", r"\parallel": "∥",
    r"\nparallel": "∦", r"\cong": "≅", r"\ncong": "≇", r"\cup": "∪", r"\cap": "∩", r"\in": "∈",
    r"\notin": "∉", r"\subseteq": "⊆", r"\subset": "⊂", r"\supseteq": "⊇", r"\supset": "⊃",
    r"\emptyset": "∅", r"\varnothing": "∅", r"\therefore": "∴", r"\because": "∵", r"\circ": "∘",
    r"\lbrack": "[", r"\rbrack": "]", r"\ldots": "…", r"\nrightarrow": "↛",
    r"\rightarrow": "→", r"\to": "→", r"\leftarrow": "←", r"\leftrightarrow": "↔",
    r"\Longrightarrow": "⟹", r"\longrightarrow": "⟶", r"\dashrightarrow": "⇢",
    r"\alpha": "α", r"\beta": "β", r"\gamma": "γ", r"\delta": "δ", r"\theta": "θ", r"\lambda": "λ",
    r"\mu": "μ", r"\pi": "π", r"\sigma": "σ", r"\phi": "φ", r"\omega": "ω", r"\Delta": "Δ", r"\Sigma": "Σ",
    # 2026-12-09 그리스 문자 보강(Nemeth 9b 그리스 문자 표). ε(\epsilon ϵ·\varepsilon ε)·ο(명령 없음)는 하나로 정해지지 않아 넣지 않는다
    r"\zeta": "ζ", r"\eta": "η", r"\iota": "ι", r"\kappa": "κ", r"\nu": "ν", r"\xi": "ξ", r"\tau": "τ", r"\upsilon": "υ", r"\chi": "χ", r"\psi": "ψ",
    # 2026-12-09 추가(MathML 대응표 보강과 짝, pages.MO_TEX)
    r"\measuredangle": "∡", r"\propto": "∝", r"\equiv": "≡", r"\forall": "∀", r"\exists": "∃",
    r"\longleftrightarrow": "⟷", r"\rho": "ρ", r"\vartriangle": "▵", r"\rightharpoonup": "⇀", r"\surd": "√", r"\sim": "∼", r"\backslash": "\\",
    r"\Rightarrow": "⇒",  # 2026-12-09 기호 표기 정리(pages.MO_TEX와 짝)
}
_TEX_CMD = re.compile(r"\\not\\subset(?![A-Za-z]) ?|(\\[A-Za-z]+)(?![A-Za-z]) ?")
# {^\circ}를 먼저 본다. 뒤의 ^{?\circ}?가 {^\circ}의 닫는 }까지 지우면 중괄호가 깨진다(M38: 30{^\circ} → 30{°)
_DEGREE = re.compile(r"\{\^\\circ\}|\^\{\^\\circ\}|\^\{\\circ\}|\^\\circ")


def tex_symbols_to_chars(s: str) -> str:
    r"""$…$ 안의 기호 명령을 문자로 바꾼다. 명령 뒤에 붙은 구분용 공백 하나도 함께 지운다(`7\cdot 8` → `7·8`)."""
    def one(m: re.Match) -> str:
        body = _DEGREE.sub("°", m.group()[1:-1])
        def cmd(c: re.Match) -> str:
            ch = "⊄" if c.group(1) is None else TEX_CHARS.get(c.group(1))
            if ch is None:
                return c.group()
            # 명령 뒤 공백은 구분용이라 지우되, 앞에도 공백이 있던 자리(A \cup B)는 띄어쓰기를 살린다
            before = body[:c.start()]  # 앞 공백이 앞 명령의 구분용 공백(\neq \angle)이면 띄어쓰기가 아니다
            spaced = c.group().endswith(" ") and before.endswith(" ") and not re.search(r"\\[A-Za-z]+ $", before)
            return ch + (" " if spaced else "")
        body = _TEX_CMD.sub(cmd, body)
        return "$" + body + "$"
    return re.sub(r"(?<!\\)\$.+?(?<!\\)\$", one, s)


def plain_math(print_text: str) -> str:
    r"""수식 표지 $…$를 없앤다(사용자 결정 2026-12-07). 평문 수식은 사이트 글자 그대로 두고(1¼, 9÷3, 2πr),
    MathML·HTML 첨자에서 온 수식(pages.text가 $…$로 표시)은 기호를 문자로 바꾼 TeX 본문만 남긴다(\frac{1}{2}, 9^{2}).
    원문의 달러 기호(pages.text가 \$로 표시)는 $로 되돌린다."""
    s = tex_symbols_to_chars(print_text.replace("︎", "").replace("️", ""))  # 보이지 않는 표시 선택 문자(M10)
    s = re.sub(r"(?<!\\)\$(.+?)(?<!\\)\$", lambda m: scripts_to_chars(tidy_symbol_tex(m.group(1))), s)
    return s.replace(r"\$", "$")


# 기호 표기에서 화면에 보이지 않는 TeX 표시를 걷어 낸다(사용자 요청 2026-12-09 "영문에서 부자연스러운 문장").
# 렌더링 결과와 뜻이 같은 것만 바꾼다: 공백 명령 `\ `은 공백, `\left( … \right)`는 괄호, `\mathrm{Δ}`는 글자,
# 함수 이름 명령 `\log` `\sin`은 화면에 보이는 이름 그대로. 분수·근호 같은 구조(`\frac` `\sqrt`)는 그대로 둔다.
_FUNC_NAMES = ("log", "ln", "sin", "cos", "tan", "sec", "csc", "cot", "lim", "max", "min", "exp")


def tidy_symbol_tex(tex: str) -> str:
    s = re.sub(r"\\left\s*([(\[|])\s*", r"\1", tex)
    s = re.sub(r"\s*\\right\s*([)\]|])", r"\1", s)
    s = re.sub(r"\\mathrm\{([^{}\\]*)\}", r"\1", s)
    s = re.sub(r"\\(" + "|".join(_FUNC_NAMES) + r")(?![A-Za-z])", r"\1", s)
    s = re.sub(r"\\[ ,;:]|\\quad(?![A-Za-z])", " ", s)  # 공백 명령(\ , 얇은 공백 \, 등)은 띄어쓰기
    s = re.sub(r" {2,}", " ", s).strip()
    if not re.search(r"\\[A-Za-z]{2,}", s):  # 다른 TeX 구조(\frac \sqrt …)가 없으면(차집합 기호 `A\B`의 \는 글자다) 집합 중괄호 \{ \}는 글자 { }로(`{1, 2, 3, 4}`, 빈 집합 `{ }`)
        s = re.sub(r"\\\{ *(.*?) *\\\}", lambda m: "{" + (m.group(1) or " ") + "}", s)
    return s


# 유니코드 첨자 문자가 있는 글자(U14). 하나라도 없으면 그 첨자는 TeX 그대로 둔다(x^{2+y}의 y)
SUP = dict(zip("0123456789+-−=()ni", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁻⁼⁽⁾ⁿⁱ"))
SUB = dict(zip("0123456789+-−=()", "₀₁₂₃₄₅₆₇₈₉₊₋₋₌₍₎"))
_SCRIPT = re.compile(r"([\^_])(?:\{([^{}]*)\}|([0-9A-Za-z]))")


def scripts_to_chars(tex: str) -> str:
    r"""위·아래 첨자를 유니코드 첨자 문자로 쓴다(사용자 결정 2026-12-07): 9^{2} → 9², H_{2}O → H₂O, Fe^{2+} → Fe²⁺.
    밑글자를 감싼 중괄호도 벗긴다({x}^{2} → x²). 바꿀 수 없는 첨자(x^{2+y}, 중첩)는 TeX 그대로 둔다."""
    def one(m: re.Match) -> str:
        body = m.group(2) if m.group(2) is not None else m.group(3)
        table = SUP if m.group(1) == "^" else SUB
        body = body.replace(" ", "")
        return "".join(table[c] for c in body) if body and all(c in table for c in body) else m.group()
    out = _SCRIPT.sub(one, tex)
    def group(m: re.Match) -> str:
        # 첨자 앞 묶음 중괄호(`{log }₂`, `{(aⁿ)}^{m}`)는 보이지 않는다. 명령·첨자의 인자(`\frac{a}{b}²`, `^{2}`)는 그대로 둔다
        before = m.string[:m.start()]
        return m.group() if re.search(r"(\\[A-Za-z]+|[}^_])$", before) else m.group(1)
    return re.sub(r"\{\s*([^{}\\]+?)\s*\}(?=[\^_⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁿⁱ₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎°])", group, out)


SINGLE_WORD = re.compile(r"[\"'“‘(]*[A-Za-z(][A-Za-z()'’-]*[.!?,:;\"'”’)]*")


def is_single_word(print_text: str) -> bool:
    """영단어 하나뿐인 영문인지(숫자·수식은 아니다). 예: you, people, (ch)ur(ch), Hey!"""
    return bool(SINGLE_WORD.fullmatch(print_text.strip()))


CONTRACTION_MARKED = re.compile(r"^(?:[A-Za-z]+|\([A-Za-z]+\))+$")


def strip_contraction_marks(print_text: str) -> str:
    """점자 축약 위치를 보여 주려고 단어 안에 넣은 괄호를 없앤다: (ch)ur(ch) → church, p(ar)k(ed) → parked.

    괄호 밖에 글자가 있거나 괄호가 둘 이상인 단어만 바꾼다. (ASV) 같은 일반 괄호는 그대로 둔다.
    """
    def fix(word):
        if "(" not in word or not CONTRACTION_MARKED.match(word):
            return word
        groups = re.findall(r"\([A-Za-z]+\)", word)
        outside = re.sub(r"\([A-Za-z]+\)", "", word)
        return word.replace("(", "").replace(")", "") if outside or len(groups) > 1 else word

    return " ".join(fix(w) for w in print_text.split(" "))


def normalize(item: dict, nemeth: bool = False) -> tuple[str, str, list[str]] | None:
    """(print, braille, 바꾼 이유들). v3 방식(셀 안 문장 분리 + 기호 표기). 문장 분리를 할 수 없으면 None."""
    cleaned = clean(item, nemeth)
    if cleaned is None:
        return None
    p, b, reasons = cleaned
    split = split_sentences(p, b)
    if split is None:
        return None
    if split != (p, b):
        reasons.append("sentence_split")
    p, b = split
    plain = plain_math(p)
    if plain != p:
        reasons.append("math_marks_removed")
    return plain, b, reasons


_OPEN_BEFORE = set(" ([{—–-‘'/")       # 여는 따옴표 앞에 올 수 있는 것(줄 처음 포함)
_CLOSE_AFTER = set(" .,;:!?)]}—–-’'/")  # 닫는 따옴표 뒤에 올 수 있는 것(줄 끝 포함)


def requote(rows: list[dict]) -> bool:
    """사이트 오류 문장을 뺀 지문 문단의 남은 문장들로 큰따옴표 여닫음을 다시 정한다(사용자 결정 2026-12-09).
    뺀 문장 때문에 문단 전체의 짝이 안 맞아 곧은 " 그대로였던 경우다. 남은 문장을 이어 짝이 모두 맞을 때만 바꾸고,
    글자 수는 그대로라 행마다 같은 자리로 나눠 돌려준다. 점자는 바꾸지 않는다."""
    if not any('"' in r["print"] for r in rows) or any(r.get("print_latex") for r in rows):
        return False
    joined = " ".join(r["print"] for r in rows)
    fixed = directional_quotes(joined, "⠀".join(r["braille"] for r in rows))
    if fixed == joined:
        return False
    pos = 0
    for r in rows:
        r["print"] = fixed[pos:pos + len(r["print"])]
        pos += len(r["print"]) + 1
    return True


def directional_quotes(p: str, braille: str) -> str:
    """사이트의 곧은 큰따옴표 "를 여는 “(U+201C)·닫는 ”(U+201D)로 바꾼다(사용자 결정 2026-12-09).
    방향은 UEB 7.6.7처럼 자리로 정한다: 단어 처음이면 여는, 단어 끝이면 닫는 따옴표. 점자도 여는 ⠦·닫는 ⠴로 구분한다.
    바꾸지 않는 경우(원문 " 그대로): 숫자 뒤 인치 표시(5' 6"), 점자에 반복 기호 ⠐⠂(UEB 3.12)나 방향 없는
    따옴표 ⠠⠶가 있는 항목, 자리로 방향을 정할 수 없거나 여닫음이 번갈아 나오지 않는 항목."""
    if '"' not in p or "⠐⠂" in braille or "⠠⠶" in braille:
        return p
    out, expect_open = [], True
    for i, c in enumerate(p):
        if c != '"':
            out.append(c)
            continue
        prev, nxt = p[i - 1] if i else " ", p[i + 1] if i + 1 < len(p) else " "
        if prev.isdigit() and expect_open:
            return p  # 열린 따옴표 없이 숫자 뒤에 온 "는 인치 표시다(6" sub). 이런 항목은 바꾸지 않는다
        opening = prev in _OPEN_BEFORE and nxt not in " "
        closing = nxt in _CLOSE_AFTER and prev not in " "
        if opening == closing or opening != expect_open:
            return p  # 방향을 정할 수 없거나 여닫음 순서가 맞지 않는다
        out.append("“" if opening else "”")
        expect_open = not expect_open
    return "".join(out) if expect_open else p  # 여는 따옴표가 닫히지 않으면 바꾸지 않는다


_SQ_OPEN_BEFORE = set(" ([{—–-“\"/")
_SQ_CLOSE_AFTER = set(" .,;:!?)]}—–-”\"/")
# 점자의 작은따옴표(UEB 7.6): 여는 ⠠⠦는 뒤에 같은 단어가 이어지고, 닫는 ⠠⠴는 앞에 같은 단어가 있다.
# 혼자 쓴 ⠠⠦(His)·⠠⠴(Was)와 구분한다. 문장부호가 붙은 His, ⠠⠦⠂ 같은 것은 여는 따옴표로 세지 않는다
_BR_SQ_OPEN = re.compile("⠠⠦(?=[^⠀\n⠂⠲⠖⠒⠆⠴])")
_BR_SQ_CLOSE = re.compile("(?<=[^⠀\n⠦⠣])⠠⠴")


def directional_single_quotes(p: str, braille: str) -> str:
    """사이트의 곧은 작은따옴표 '를 여는 ‘(U+2018)·닫는 ’(U+2019)로 바꾼다(사용자 결정 2026-12-09, UEB 7.6).
    단어 안의 '(Frost's, don't)는 아포스트로피라 그대로 둔다. 단어 앞뒤의 '는 자리로 방향을 정하고, 여닫음이
    번갈아 짝이 모두 맞고 그 수가 점자의 여는 ⠠⠦·닫는 ⠠⠴ 수와 같을 때만 바꾼다. 그 밖(복수 소유격 parents',
    생략 'em, 피트 표시 5' 6")은 원문 ' 그대로 둔다."""
    if "'" not in p:
        return p
    marks = []
    for i, c in enumerate(p):
        if c != "'":
            continue
        prev, nxt = p[i - 1] if i else " ", p[i + 1] if i + 1 < len(p) else " "
        if prev.isalnum() and nxt.isalnum():
            continue  # 단어 안의 아포스트로피(UEB 7.6 apostrophe ⠄)
        if prev.isdigit():
            return p  # 피트 표시(5' 6")
        opening = prev in _SQ_OPEN_BEFORE and nxt != " "
        closing = nxt in _SQ_CLOSE_AFTER and prev != " "
        if opening == closing:
            return p
        marks.append((i, opening))
    if not marks or [o for _, o in marks] != [k % 2 == 0 for k in range(len(marks))] or len(marks) % 2:
        return p  # 여닫음이 번갈아 짝이 맞지 않는다(복수 소유격 parents', 생략 'em 등)
    pairs = len(marks) // 2
    if len(_BR_SQ_OPEN.findall(braille)) != pairs or len(_BR_SQ_CLOSE.findall(braille)) != pairs:
        return p  # 점자의 작은따옴표 수와 다르다
    out = list(p)
    for i, opening in marks:
        out[i] = "‘" if opening else "’"
    return "".join(out)


def clean(item: dict, nemeth: bool = False) -> tuple[str, str, list[str]] | None:
    """정제(1장 "데이터 정제 규칙", "영문은 실제 영어만")만 한 (내부 수식 표지가 남은 print, braille, 이유들).
    문장 분리와 수식 표기는 하지 않는다. 받아쓰기 괄호를 판단할 수 없으면 None(사용자 확인)."""
    reasons = []
    p, b = item["print"].strip(), item["braille"].strip()
    if p != item["print"] or b != item["braille"]:
        reasons.append("strip")
    # 영문의 괄호가 점자에도 있으면(UEB 괄호 ⠐⠣ ⠐⠜) 실제 내용이다: 2(2+6), book(s). 점자에 없을 때만
    # 축약 위치를 보여 주는 학습용 표시로 보고 지운다: (ch)ur(ch) ↔ ⠡⠥⠗⠡. Nemeth는 괄호 기호가 달라 지우지 않는다.
    has_braille_paren = "⠐⠣" in b or "⠐⠜" in b
    if "/audio/" in item.get("source_url", "") and "(" in p:
        # 받아쓰기 Text Version의 낭독 표시(found, (comma) they …)는 점자에 괄호가 없으면 지운다(사용자 결정 2026-12-07).
        # 영문 괄호 수와 점자 괄호(⠐⠣) 수가 같으면 모두 실제 괄호다(the Blind (APH) offers …). 영문 쪽이 더 많을 때만 섞였을 수 있어 확인한다
        if not has_braille_paren:
            p = re.sub(r" ?\([^()]*\)", "", p)
            reasons.append("dictation_cue_removed")
        elif p.count("(") != b.count("⠐⠣"):
            return None  # 실제 괄호와 낭독 표시가 섞였는지 알 수 없다 → 사용자 확인
    if "(code switch)" in p and "⠸⠩" in b:
        # 점자의 Nemeth 전환 기호를 설명한 학습용 표시는 영문에 쓰지 않는다(M33, Nemeth 20)
        p = re.sub(r" ?\(code switch\)", "", p)
        reasons.append("code_switch_note_removed")
    unmarked = p if (nemeth or has_braille_paren) else strip_contraction_marks(p)
    if unmarked != p:  # 영문은 실제 영단어만 남긴다(사용자 결정 2026-12-04)
        p = unmarked
        reasons.append("contraction_marks_removed")
    directed = directional_single_quotes(directional_quotes(p, b), b)
    if directed != p:
        p = directed
        reasons.append("directional_quotes")
    if "\t" in b or " " in b:
        # 점자 공백 바로 옆의 일반 공백은 HTML 줄바꿈이 접힌 것이라 지운다(⠀ + 줄바꿈 → ⠀⠀ 방지). 나머지는 ⠀로 바꾼다
        b = re.sub(r"[ \t]+(?=\u2800)|(?<=\u2800)[ \t]+", "", b)
        b = re.sub(r"[ \t]", BRAILLE_SPACE, b)
        reasons.append("ascii_space_to_braille_space")
    if b != b.strip(BRAILLE_SPACE):  # 문단 들여쓰기 같은 배치용 점자 공백. 영문 쪽에는 없다
        b = b.strip(BRAILLE_SPACE)
        reasons.append("edge_braille_space")
    return p, b, reasons


# ---- LaTeX 표기 (CLAUDE.md 1장 "LaTeX 표기", 사용자 결정 2026-12-07) ----
# 평문 수식용 역대응표: 기호 하나에 명령 하나만 둔다(TEX_CHARS는 여러 명령이 한 기호로 모여 뒤집을 수 없다)
LATEX_REV = {
    "÷": r"\div", "×": r"\times", "·": r"\cdot", "±": r"\pm", "≤": r"\leq", "≥": r"\geq", "≠": r"\neq",
    "≈": r"\approx", "∞": r"\infty", "π": r"\pi", "°": r"^\circ", "∠": r"\angle", "△": r"\triangle",
    "◯": r"\bigcirc", "∪": r"\cup", "∩": r"\cap", "→": r"\rightarrow", "−": "-",
    # 2026-12-09 추가(사용자 요청: 수식인데 LaTeX 표기가 없던 항목). 기호 하나에 표준 LaTeX 명령 하나
    "∙": r"\cdot", "∓": r"\mp", "≯": r"\ngtr", "≮": r"\nless", "∗": r"\ast", "≅": r"\cong", "≇": r"\ncong",
    "⊥": r"\perp", "⟂": r"\perp", "∥": r"\parallel", "∦": r"\nparallel", "∈": r"\in", "∉": r"\notin",
    "⊂": r"\subset", "⊃": r"\supset", "⊆": r"\subseteq", "⊇": r"\supseteq", "∅": r"\emptyset",
    "∴": r"\therefore", "∵": r"\because", "←": r"\leftarrow", "↔": r"\leftrightarrow", "↛": r"\nrightarrow",
    "⟹": r"\Longrightarrow", "⟶": r"\longrightarrow", "⇢": r"\dashrightarrow", "⇠": r"\dashleftarrow",
    "□": r"\square", "■": r"\blacksquare", "▲": r"\blacktriangle", "⨀": r"\bigodot",
    "α": r"\alpha", "β": r"\beta", "γ": r"\gamma", "δ": r"\delta", "θ": r"\theta", "λ": r"\lambda",
    "μ": r"\mu", "σ": r"\sigma", "φ": r"\phi", "ω": r"\omega", "Δ": r"\Delta", "Σ": r"\Sigma",
    "ζ": r"\zeta", "η": r"\eta", "ι": r"\iota", "κ": r"\kappa", "ν": r"\nu", "ξ": r"\xi", "τ": r"\tau", "υ": r"\upsilon", "χ": r"\chi", "ψ": r"\psi",
    # 2026-12-09 추가(MathML 대응표 보강과 짝, TEX_CHARS)
    "∡": r"\measuredangle", "∝": r"\propto", "≡": r"\equiv", "∀": r"\forall", "∃": r"\exists",
    "⟷": r"\longleftrightarrow", "ρ": r"\rho", "▵": r"\vartriangle", "⇀": r"\rightharpoonup", "∼": r"\sim",
}
FRACTION_CHARS = {"¼": r"\frac{1}{4}", "½": r"\frac{1}{2}", "¾": r"\frac{3}{4}"}
SUP_REV = {v: k for k, v in SUP.items() if k != "−"}
SUB_REV = {v: k for k, v in SUB.items() if k != "−"}
MATH_CHARS = set(LATEX_REV) | set(FRACTION_CHARS) | set(SUP_REV) | set(SUB_REV) | {"√"}
# 수식 기호인데 역대응표에 없는 것: 있으면 LaTeX 행을 만들지 않는다(latex_unsupported). [ ] …는 평문에서도 쓰므로 뺀다.
# ¢는 통화 기호라 수식이 아니다(2026-12-09)
UNSUPPORTED_MATH = set(TEX_CHARS.values()) - MATH_CHARS - {"[", "]", "…", chr(92)}  # 백슬래시는 통화 표지 \$의 일부이기도 하다
OPERATORS = set("+-=<>") | {"−", "×", "÷", "·", "±", "≤", "≥", "≠", "≈", "→", "∪", "∩",
                             # 2026-12-09: 관계·집합 기호도 양쪽 피연산자를 한 수식으로 잇는다(∠L ≅ ∠M, Q ⊥ R)
                             "∙", "∓", "∗", "≯", "≮", "≅", "≇", "⊥", "⟂", "∥", "∦", "∈", "∉", "⊂", "⊃", "⊆", "⊇",
                             "∴", "←", "↔", "⟹", "⟶"}
TRAIL = ".,?!;:"
# 뒤 낱말 하나에 붙는 기호(∠ M = angle M, △ ABC). 띄어 썼어도 뒤 피연산자까지 수식 부분이다
PREFIX_SIGNS = {"∠", "△", "▲", "◯", "√"}
_MARK = re.compile(r"(?<!\\)\$(.+?)(?<!\\)\$")


# 서체 태그(1장 "서체는 태그로 표시한다")는 수식이 아니다. 낱말을 판정할 때 떼고 본다(<i>Love의 i>L은 비교식이 아니다)
TYPEFORM_TAG = re.compile(r"</?[biu]>")


def _bare(tok: str) -> str:
    t = TYPEFORM_TAG.sub("", tok)
    return t if t == "?" else t.rstrip(TRAIL)  # ? 하나뿐인 낱말은 빈칸 자리(45÷9 = ?)라 문장부호가 아니다


def _is_op(tok: str) -> bool:
    return tok in OPERATORS


_PART = r"(?:\d[\d.,]*…?|[A-Z]{2,3}|[A-Za-z])"  # 3.14… 처럼 숫자 뒤 줄임표, 선분·점 이름(EF, GH)
# 숫자·변수 하나, 또는 연산자(- + − × ÷ ·, 숫자 사이의 x)로 이은 숫자·변수(27-15, 8x4). CLAUDE.md 1장 "수식 부분의 범위":
# 수식 기호가 든 낱말과 "그 사이를 잇는 숫자·변수·연산자 낱말"을 묶는다. 이 낱말만으로는 수식이 아니다(Pages 12-15, 100x52).
_OPERAND = re.compile(rf"\(?[-−]?{_PART}(?:(?:[-+−×÷·∙]|(?<=\d)x(?=\d)){_PART})*\)?|\?|_+")
# 앞에 붙은 음수 기호(-4), 빈칸 자리(? ____)도 피연산자다(4-8 = -4, 45÷9 = ?).
# 사이트 점자가 확인한 연산 기호(UEB 3.17): 점자에 ⠐⠤(minus)가 있으면 숫자 사이 -를, ⠐⠦(multiplication)가 있으면
# 숫자 사이 x를 연산 기호로 본다(10-2, 100x52). 점자가 확인하지 않으면 붙임표·글자다(Pages 12-15). to_latex가 정한다
_CONFIRMED = {"-": False, "x": False}


def _is_operand(tok: str) -> bool:
    return bool(_OPERAND.fullmatch(_bare(tok)))


def _is_mathy(tok: str) -> bool:
    """수식 기호(역대응표 기호·첨자·분수 문자, 숫자·글자 사이의 + = < >)가 든 낱말."""
    t = _bare(tok)
    return any(c in MATH_CHARS or c in UNSUPPORTED_MATH for c in t) or bool(
        re.search(r"[0-9A-Za-z)_][+=<>][0-9A-Za-z(_?]", t)) or (
        _CONFIRMED["-"] and bool(re.search(r"[0-9)]-[0-9(]", t))) or (
        _CONFIRMED["x"] and bool(re.search(r"\dx\d", t)))


def _plain_ranges(tokens: list[str]) -> list[tuple[int, int]]:
    """평문 낱말 목록에서 수식 부분의 [시작, 끝] 낱말 범위들."""
    n = len(tokens)
    seeds = [i for i, t in enumerate(tokens) if _is_mathy(t) or (
        _is_op(t) and 0 < i < n - 1 and _is_operand(tokens[i - 1]) and (_is_operand(tokens[i + 1]) or _is_mathy(tokens[i + 1])))]
    ranges = []
    for i in seeds:
        a = b = i
        while b + 1 < n and _bare(tokens[b]) == tokens[b]:
            cur, nxt = tokens[b], tokens[b + 1]
            if (_is_op(nxt) and b + 2 < n and (_is_operand(tokens[b + 2]) or _is_mathy(tokens[b + 2]))) or ((_is_op(cur) or cur[-1:] in OPERATORS or cur in PREFIX_SIGNS) and (_is_operand(nxt) or _is_mathy(nxt))):
                b += 1
            else:
                break
        while a > 0 and _bare(tokens[a - 1]) == tokens[a - 1]:
            prv, cur = tokens[a - 1], tokens[a]
            if (_is_op(prv) and a >= 2 and (_is_operand(tokens[a - 2]) or _is_mathy(tokens[a - 2]))) or ((_is_op(cur) or cur[:1] in OPERATORS) and (_is_operand(prv) or _is_mathy(prv))):
                a -= 1
            else:
                break
        ranges.append((a, b))
    # 겹치는 범위는 합친다
    merged = []
    for r in sorted(ranges):
        if merged and r[0] <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(r[1], merged[-1][1]))
        else:
            merged.append(r)
    return merged


def plain_to_latex(math: str) -> str | None:
    """평문 수식 부분 하나를 역대응표로 LaTeX 명령으로. 원문 띄어쓰기를 따르고(UEB 11.2.2), 명령 뒤에 글자가 오면
    TeX 문법 공백 하나만 둔다(2\\pi r). 바꿀 수 없는 기호가 있으면 None."""
    out, i = [], 0
    while i < len(math):
        c = math[i]
        if c in UNSUPPORTED_MATH:
            return None
        if c in SUP_REV or c in SUB_REV:
            table, mark = (SUP_REV, "^") if c in SUP_REV else (SUB_REV, "_")
            j = i
            while j < len(math) and math[j] in table:
                j += 1
            out.append(mark + "{" + "".join(table[x] for x in math[i:j]) + "}")
            i = j
            continue
        if c == "√":
            # 근호: 바로 뒤의 숫자·글자 묶음이 근호 안이다(√144 → \sqrt{144}). 뒤에 없으면 기호 자체(\surd)
            m = re.match(r"[0-9A-Za-z.]+", math[i + 1:])
            out.append(r"\sqrt{" + m.group() + "}" if m else r"\surd")
            i += 1 + (len(m.group()) if m else 0)
            continue
        if c == "x" and _CONFIRMED["x"] and 0 < i < len(math) - 1 and math[i - 1].isdigit() and math[i + 1].isdigit():
            out.append(r"\times ")  # 사이트 점자가 곱하기(⠐⠦)로 확인한 x(UEB 3.17)
            i += 1
            continue
        if c in "{}":
            out.append("\\" + c)  # 평문의 중괄호는 집합 기호다. LaTeX에서 { }는 묶음이라 \{ \}로 적는다
            i += 1
            continue
        if c in "︎️":
            i += 1  # 글꼴 모양 선택 문자(↔︎ 뒤 U+FE0E). 보이지 않고 뜻이 없어 LaTeX 명령에 붙이지 않는다
            continue
        if c == "…":
            out.append(r"\ldots")  # 수식 안의 줄임표(π = 3.14…)
            i += 1
            continue
        if c == "_":
            out.append(r"\_")  # 빈칸 자리. 수식 안의 _는 아래첨자 명령이라 글자로 적는다
            i += 1
            continue
        cmd = LATEX_REV.get(c) or FRACTION_CHARS.get(c)
        if cmd is None and ord(c) > 127:
            return None  # 표준 LaTeX 명령을 정할 수 없는 문자는 $ 안에 넣지 않는다(검증 2026-12-09)
        if cmd is None:
            out.append(c)
        else:
            nxt = math[i + 1] if i + 1 < len(math) else ""
            out.append(cmd + (" " if re.search(r"\\[A-Za-z]+$", cmd) and nxt.isalpha() else ""))
        i += 1
    return "".join(out)


# 원저자 TeX 안에 남은 유니코드 문자 → 표준 LaTeX(검증 2026-12-09). 역대응표 기호 외에 이 셋만 더한다
AUTHOR_TEX_EXTRA = {"ʺ": "''", "″": "''", "′": "'", "⃑": r"\rightharpoonup"}


def tidy_latex_space(tex: str) -> str:
    r"""LaTeX 표기의 띄어쓰기를 원문 띄어쓰기로 맞춘다(사용자 요청 2026-12-09, UEB 11.2.2). 원저자가 넣은 공백 명령 묶음
    `\ \ `은 공백 하나로, `\left( x \right)`의 괄호 안쪽 공백(수식 모드에서 보이지 않는다)은 지운다. 기호 표기와 같은 띄어쓰기다."""
    def space(m: re.Match) -> str:
        # 글자·숫자 사이(Set\ A)의 공백 명령은 수식 모드에서도 보이는 띄어쓰기라 하나 남긴다. 관계·연산 기호 옆은 TeX가 띄운다
        a, b = m.string[:m.start()].rstrip()[-1:], m.string[m.end():].lstrip()[:1]
        empty_set = m.string[:m.start()].rstrip().endswith("\\{") and m.string[m.end():].lstrip().startswith("\\}")
        return "\\ " if (a.isalnum() and b.isalnum()) or empty_set else " "  # 빈 집합 { }의 보이는 공백도 둔다
    s = re.sub(r"(?<!\\)(?:\\ +)+", space, tex)
    s = re.sub(r"(\\left\s*[(\[|])\s+", r"\1", s)
    s = re.sub(r"\s+(\\right\s*[)\]|])", r"\1", s)
    s = re.sub(r"(?<!\\)\{ +", "{", s)  # 묶음 중괄호 안쪽 공백(`{ c}^{2}`)은 보이지 않는다
    s = re.sub(r" +\}", "}", s)
    s = re.sub(r"\\\{ +", r"\\{", s)
    return re.sub(r"\s+", " ", s).strip()


def author_tex_ascii(tex: str) -> str | None:
    """원저자 TeX(MathML 주석)에 든 유니코드 기호를 LaTeX 명령으로 바꾼다(◯ → \\bigcirc, fʺ → f'').
    바꿀 표준 명령이 없는 문자가 있으면 None."""
    if "~" in tex:
        return None  # ASCII ~는 LaTeX에서 공백이다. 사이트 기호 ~는 LaTeX 행을 만들지 않는다(⑦, 사용자 결정 2026-12-09)
    out = []
    for i, c in enumerate(tex):
        if ord(c) < 128:
            out.append(c)
            continue
        cmd = LATEX_REV.get(c) or AUTHOR_TEX_EXTRA.get(c)
        if cmd is None:
            return None
        nxt = tex[i + 1] if i + 1 < len(tex) else ""
        out.append(cmd + (" " if re.search(r"\\[A-Za-z]+$", cmd) and nxt.isalpha() else ""))
    return "".join(out)


def to_latex(marked: str, braille: str = "") -> tuple[str, str]:
    """(LaTeX 표기, latex_status). 내부 표지가 든 정제된 print 한 줄과 그 사이트 점자를 받는다.
    상태: ok / no_math / latex_unsupported / latex_currency_conflict."""
    _CONFIRMED["-"], _CONFIRMED["x"] = "⠐⠤" in braille, "⠐⠦" in braille
    one = marked.strip()
    if len(one) == 1 and (one in "=<>" or one in LATEX_REV or one == "√"):
        return f"${plain_to_latex(one)}$", "ok"  # 기호 하나뿐인 항목(기호 이름표: =, ∥, ≅, α …)
    pieces = _MARK.split(marked)  # 짝수: 평문, 홀수: MathML·HTML 첨자의 원저자 TeX
    has_marker = len(pieces) > 1
    plain_tokens = " ".join(pieces[0::2]).split()
    if r"\$" in marked and (has_marker or any(_is_mathy(t) or _is_op(t) for t in plain_tokens)):
        return "", "latex_currency_conflict"  # 통화 $와 수식 구분자 $가 헷갈린다(수식이 함께 있을 때만)
    out, has_math = [], has_marker
    for k, piece in enumerate(pieces):
        if k % 2:
            tex = author_tex_ascii(tidy_latex_space(piece))
            if tex is None:
                return "", "latex_unsupported"  # 표준 LaTeX 명령이 없는 문자(ṃ)
            out.append("$" + tex + "$")
            continue
        tokens = piece.split(" ")
        ranges = _plain_ranges([t for t in tokens]) if piece.strip() else []
        if any(TYPEFORM_TAG.search(t) for a_, b_ in ranges for t in tokens[a_:b_ + 1]):
            return "", "latex_unsupported"  # 서체 태그가 걸친 수식은 $ 범위를 확실히 정할 수 없다
        if ranges:
            has_math = True
        built, pos = [], 0
        for a, b in ranges:
            # 범위 끝에 연산자가 걸리거나, 범위 바로 앞뒤에 피연산자가 남아 있으면 범위를 확실히 정할 수 없다
            # (CLAUDE.md 1장 "LaTeX 행이 없는 항목: 범위를 확실히 정할 수 없는 항목")
            if (_is_op(_bare(tokens[a])) or _is_op(_bare(tokens[b])) or
                    (a > 0 and _is_op(tokens[a - 1])) or (b + 1 < len(tokens) and _is_op(_bare(tokens[b + 1]))) or
                    (a > 0 and _is_operand(tokens[a - 1])) or (b + 1 < len(tokens) and _is_operand(tokens[b + 1]))):
                return "", "latex_unsupported"
            built += tokens[pos:a]
            text = " ".join(tokens[a:b + 1])
            core = text if _bare(tokens[b]) == "?" else text.rstrip(TRAIL)  # 끝의 빈칸 자리 ?는 수식 안이다
            tail = text[len(core):]
            if (core.count("(") != core.count(")") or core.count("{") != core.count("}")
                    or re.match(r"[\"'“‘]", core)):
                return "", "latex_unsupported"  # 범위를 확실히 정할 수 없다
            latex = plain_to_latex(core)
            if latex is None:
                return "", "latex_unsupported"
            built.append(f"${latex}${tail}")
            pos = b + 1
        built += tokens[pos:]
        out.append(" ".join(built))
    if not has_math:
        return "", "no_math"
    if r"\$" in marked:
        return "", "latex_currency_conflict"  # 통화 $와 수식 구분자 $가 헷갈린다
    if any(c in UNSUPPORTED_MATH for c in "".join(pieces[0::2])):
        return "", "latex_unsupported"
    return "".join(out), "ok"


def latex_lines(marked: str, braille: str = "") -> tuple[str, str]:
    """셀 안 줄바꿈이 있으면 줄마다 바꾼다. 수식이 한 줄에도 없으면 no_math."""
    results = [to_latex(l, braille) for l in marked.split("\n")]
    statuses = {s for _, s in results}
    for bad in ("latex_currency_conflict", "latex_unsupported"):
        if bad in statuses:
            return "", bad
    if statuses == {"no_math"}:
        return "", "no_math"
    lines = [lx if s == "ok" else plain_math(l) for (lx, s), l in zip(results, marked.split("\n"))]
    return "\n".join(lines), "ok"


# ---- v4 처리 (CLAUDE.md 1장, 2장 writer) ----
READING = {"reading", "assessment"}


def grade1_for(marked: str, symbol: str, braille: str, course: str, site_grade) -> tuple[str, str]:
    from scraper import grade1
    if str(site_grade) == "1":
        return braille, "site"  # 사이트 점자가 처음부터 비축약인 페이지(1장 "Grade 행 규칙")
    if course == "Nemeth":
        g, status = grade1.nemeth_to_grade1(marked, braille)
        return g or "", status
    g = grade1.to_grade1(symbol)
    if g is not None and any(braille.count(s) != g.count(s) for s in OPERATION_SIGNS):
        # 사이트 점자의 연산·비교 기호(UEB 3.17)와 다르게 옮긴 후보(10-2의 빼기 ⠐⠤ → 붙임표 ⠤, 100x52의 곱하기 ⠐⠦ → 글자 x)는
        # 사이트가 확인한 뜻과 어긋나므로 만들지 않는다(사용자 결정 2026-12-08)
        # 반복 기호 ⠐⠂(UEB 3.12)도 같다: 사이트가 `"`를 반복 기호로 적었는데 후보가 따옴표 ⠦로 옮기면 뜻이 다르다
        g = None
    if g is not None and grade1_indicators(braille) != grade1_indicators(g):
        # 사이트가 grade 1 기호(UEB 5.2 글자·5.3 단어·5.4 구절, 5.5 종료)로 글자·글자열을 글자로 읽으라고 표시한 항목
        # (a. b. c. ↔ ⠁⠲⠀⠰⠃⠲⠀⠰⠉⠲, I spell it C-h-a-r-l-i-e ↔ ⠰⠰⠠⠉⠤…, X marks the spot. ↔ ⠰⠠⠭…, UEB 5.7.1·5.7.2)은
        # 그 표시가 항목의 뜻이다. 비축약 후보는 기호를 쓰지 않아(UEB 2.5.5) 표시가 사라지므로 만들지 않는다(사용자 결정 2026-12-09).
        # 숫자 뒤 a~j 앞의 ⠰(UEB 6.5)는 후보에도 있으므로 개수가 같다(Room 24a)
        g = None
    return (g, "candidate") if g is not None else ("", "g1_unsupported")


def is_math_item(latex_status: str, braille: str) -> bool:
    """수식 항목: 수식 표기가 있는 항목(latex_status가 no_math가 아님)이거나 Nemeth 전환(⠸⠩)이 든 항목.
    수식 항목은 grade 2로 통일한다(사용자 결정 2026-12-09)."""
    return latex_status != "no_math" or "⠸⠩" in braille


# UEB 3.17 연산·비교 기호: + − × ÷ = < >, UEB 3.12 반복 기호(ditto) ⠐⠂
OPERATION_SIGNS = ("⠐⠖", "⠐⠤", "⠐⠦", "⠐⠌", "⠐⠶", "⠈⠣", "⠈⠜", "⠐⠂")

# 단어 끝 groupsign(UEB 10.8: ⠰⠑ ence, ⠰⠛ ong, ⠰⠇ ful, ⠰⠝ tion, ⠰⠎ ness, ⠰⠞ ment, ⠰⠽ ity)의 둘째 칸
_FINAL_GROUPSIGN = set("⠑⠛⠇⠝⠎⠞⠽")
_NUMERIC = set("⠁⠃⠉⠙⠑⠋⠛⠓⠊⠚⠂⠲⠐")


def grade1_indicators(braille: str) -> int:
    """점자에 든 grade 1 기호 수(UEB 5.2 글자 ⠰, 5.3 단어 ⠰⠰, 5.4 구절 ⠰⠰⠰, 5.5 종료 ⠰⠄. 이어진 ⠰는 하나로 센다).
    단어 안에서 글자 뒤에 온 ⠰⠑ ⠰⠛ 등은 단어 끝 groupsign(UEB 10.8)이라 세지 않는다. 숫자 바로 뒤의 ⠰(UEB 6.5)는 센다."""
    n, i, numeric = 0, 0, False
    while i < len(braille):
        c = braille[i]
        if c == "⠼":
            numeric = True
        elif c != "⠰":
            numeric = numeric and c in _NUMERIC
        if c != "⠰":
            i += 1
            continue
        j = i
        while j < len(braille) and braille[j] == "⠰":
            j += 1
        nxt = braille[j] if j < len(braille) else ""
        prev = braille[i - 1] if i else ""
        word_start = prev in ("", "⠀", "⠤", "⠦", "\n") or braille[max(0, i - 2):i] == "⠐⠣"
        if j - i > 1 or nxt == "⠄" or numeric or word_start or nxt not in _FINAL_GROUPSIGN:
            n += 1
        numeric = False
        i = j
    return n


def _angle_bracket_item(items: list[dict], i: int) -> bool:
    """items[i]가 괄호 표(Foundation 10b `( ) [ ] { } < >`)의 꺾쇠괄호 `<`·`>`인지: 바로 앞에 `{ }`, 짝 꺾쇠가 붙어 있다.
    같은 점자 ⠈⠣·⠈⠜가 비교 기호(less than·greater than, UEB 3.17·기술 지침 2.10)이기도 해서 차례로만 구분한다."""
    prints = [it.get("print") for it in items]
    for start in (i - 2, i - 3):
        if start >= 0 and prints[start:start + 4] == ["{", "}", "<", ">"]:
            return True
    return False


PRIME_CHARS = {1: "′", 2: "″", 3: "‴"}


def primes(symbol: str, braille: str) -> str:
    """수식 항목의 기호 표기에서 프라임을 유니코드 ′ ″ ‴로 쓴다(사용자 결정 2026-12-09).
    MathML의 `A^{'}`·`B^{''}`, 원저자 TeX의 `fʺ`, 그리고 글자 바로 뒤의 ASCII `'`(`a' ∥ b`)가 대상이다.
    ASCII `'`는 점자에 프라임(UEB ⠶, UEB 3.15 / Nemeth ⠄)이 있을 때만 바꾼다. 소유격·피트 표시(`5' 6"`)는 수식 항목이 아니거나
    숫자 뒤라 바뀌지 않는다."""
    s = re.sub(r"\^\{('{1,3})\}", lambda m: PRIME_CHARS[len(m.group(1))], symbol)
    s = s.replace("ʺ", "″")
    if "⠶" in braille or "⠄" in braille:
        s = re.sub(r"(?<=[A-Za-z])('{1,3})(?=[\s(=,)]|$)", lambda m: PRIME_CHARS[len(m.group(1))], s)
    return s


def latex_primes(latex: str) -> str:
    """LaTeX 표기의 `A^{'}`는 위첨자 안에 또 위첨자가 생기므로 표준 꼴 `A'`로 쓴다(사용자 결정 2026-12-09)."""
    return re.sub(r"\^\{('{1,3})\}", r"\1", latex)


def build_rows(item: dict, marked: str, braille: str, course: str) -> list[dict]:
    """항목 하나의 processed 행들(지문이 나뉘면 여러 개). 반환 행에는 아직 split_from이 없다."""
    def row(m, b, split):
        symbol = plain_math(m)
        latex, lstatus = latex_lines(m, b)
        g1, gstatus = grade1_for(m, symbol, b, course, item.get("site_grade", 2))
        if is_math_item(lstatus, b):
            symbol, latex = primes(symbol, b), latex_primes(latex)
        if is_math_item(lstatus, b) and gstatus != "site":
            # 수식 항목은 grade 2로 통일한다(사용자 결정 2026-12-09): 사이트 점자 grade 2 행만 두고 규칙 grade 1은 만들지 않는다
            g1, gstatus = "", "g1_unsupported"
        return {"section": item["section"], "print": symbol, "print_latex": latex, "latex_status": lstatus,
                "braille": b, "grade1": g1, "grade1_status": gstatus, "source_url": item.get("source_url", ""),
                "type": item.get("type", ""), "site_grade": item.get("site_grade", 2), "split": split}

    if item.get("type") in READING:
        # 지문은 문장 하나 한 행(1순위: 문장 끝 개수·종류가 순서대로 같을 때만). 안 되면 문단 전체 한 행(unsplit)
        lines = sentences.split_lines(marked, braille)
        if lines is None:
            return [row(marked, braille, "unsplit")]
        if len(lines[0]) == 1:
            return [row(marked, braille, "single")]
        return [row(m, b, "split") for m, b in zip(*lines)]
    split = split_sentences(marked, braille)
    if split is None:
        return None
    if "\n" not in split[0]:
        return [row(split[0], split[1], "")]
    # 문장이 둘 이상이면 셀 안 \n 대신 문장마다 행을 나눈다(사용자 결정 2026-12-09). 나누는 위치는 셀 안 분리와 같다
    # (1순위 문장 끝 UEB Section 7, 2순위 단어 위치). 점자는 사이트 점자를 그 자리에서 자르기만 한다
    return [row(m, b, "split") for m, b in zip(split[0].split("\n"), split[1].split("\n"))]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # 윈도우 콘솔(cp949)에서도 한글·점자 출력이 깨지지 않게
    ap = argparse.ArgumentParser()
    ap.add_argument("--course", required=True)
    ap.add_argument("--unit", required=True)
    args = ap.parse_args()

    unit_dir = paths.unit_dir(args.course, args.unit)
    src, out, log_path = unit_dir / "parsed.jsonl", unit_dir / "processed.jsonl", unit_dir / "normalize_log.jsonl"
    out.unlink(missing_ok=True)  # 실패해도 이전 결과가 남지 않게 먼저 지운다
    log_path.unlink(missing_ok=True)
    if not src.exists():
        print(f"FAIL parsed.jsonl 없음: {src.relative_to(ROOT)}")
        return 1
    items = [json.loads(line) for line in src.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not items:
        print("OK in=0 수집할 항목이 없어 processed.jsonl을 만들지 않음")
        return 0

    # 지문 문장 하나만 사이트 오류로 뺀 결정(plan의 exclude_sentences, 사용자 결정 2026-12-08)
    plan_path = unit_dir / "plan.json"
    plan_pages = json.loads(plan_path.read_text(encoding="utf-8"))["pages"] if plan_path.exists() else []
    ex_sentences = {p["url"]: set(p.get("exclude_sentences", [])) for p in plan_pages}
    ex_used = set()
    rows, log, needs_user = [], [], []
    for line_no, item in enumerate(items, 1):
        # 영단어 하나 ↔ 점자 1칸(you ↔ ⠽, 단어 표 but ↔ ⠃)도 수집한다(사용자 결정 2026-12-09). 사이트가 짝지어 보여 준 쌍이고,
        # 단독 wordsign(UEB 10.1)이므로 grade 2 행이 된다(engine_check.classify가 판별)
        cleaned = clean(item, nemeth=args.course == "Nemeth")
        if cleaned is None:
            needs_user.append(f"parsed {line_no}: 받아쓰기 괄호(실제 괄호와 낭독 표시)를 구분할 수 없음 - {item['print']!r} / {item['braille']}")
            continue
        marked, braille, reasons = cleaned
        new = build_rows(item, marked, braille, args.course)
        if new and _angle_bracket_item(items, line_no - 1):
            # 괄호 표의 꺾쇠괄호 < >(UEB 7.1)는 비교 기호가 아니다. `$<$`는 '작다'라서 LaTeX 행을 만들지 않는다(사용자 결정 2026-12-09)
            new[0]["print_latex"], new[0]["latex_status"] = "", "no_math"
        if new is None:
            needs_user.append(f"parsed {line_no}: 문장 분리 위치를 점자와 맞출 수 없음 - {item['print']!r} / {item['braille']}")
            continue
        drop = ex_sentences.get(item.get("source_url"), set())
        requoted = None
        if drop and new[0]["split"] == "split":
            kept = []
            for k, r in enumerate(new):
                if r["braille"] in drop:
                    ex_used.add((item.get("source_url"), r["braille"]))
                    log.append({"line": line_no, "field": "sentence", "index": k, "before": r["print"],
                                "after": "", "braille": r["braille"], "reason": "user_excluded_sentence"})
                else:
                    kept.append(r)
            if len(kept) < len(new) and requote(kept):
                requoted = " ".join(r["print"] for r in new)  # 뺀 문장을 제자리에 둔 문단(로그의 원래 문단)
            new = kept
            if not new:
                continue
        first = len(rows) + 1
        for r in new:
            r["split_from"] = line_no
        rows += new
        if new[0]["split"] == "split":
            paragraph = requoted or plain_math(marked)
            if requoted:
                reasons = reasons + ["directional_quotes"]
            for field, before, after in (("print", item["print"], paragraph), ("braille", item["braille"], braille)):
                if before != after:
                    log.append({"line": first, "field": field, "before": before, "after": after, "reason": ",".join(reasons + (["math_marks_removed"] if field == "print" and paragraph != marked else []))})
            for k, r in enumerate(new):
                log.append({"line": first + k, "field": "print", "before": paragraph, "after": r["print"],
                            "reason": "sentence_row_split"})
        else:
            r = new[0]
            extra = []
            if "\n" in r["print"]:
                extra.append("sentence_split")
            if r["print"].replace("\n", " ") != marked.replace("\n", " ") and plain_math(marked) != marked:
                extra.append("math_marks_removed")
            for field, before, after in (("print", item["print"], r["print"]), ("braille", item["braille"], r["braille"])):
                if before != after:
                    log.append({"line": first, "field": field, "before": before, "after": after, "reason": ",".join(reasons + extra) or "normalized"})

    unused = [(u, b) for u, bs in ex_sentences.items() for b in bs if (u, b) not in ex_used]
    if unused:
        # 문단이 문장으로 나뉘지 않아 뺄 문장을 찾지 못했다(점자를 고쳐 맞추지 않는다)
        for u, b in unused:
            print(f"FAIL 제외할 지문 문장을 나눈 행에서 찾지 못함: {u} {b}")
        return 1
    if needs_user:
        for u in needs_user:
            print(f"NEEDS_USER {u}")
        return 2

    keys = ["section", "print", "print_latex", "latex_status", "braille", "grade1", "grade1_status",
            "source_url", "type", "site_grade", "split_from", "split"]
    with open(out, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps({k: r[k] for k in keys}, ensure_ascii=False) + "\n")
    with open(log_path, "w", encoding="utf-8") as f:
        for entry in log:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    from collections import Counter
    g1 = Counter(r["grade1_status"] for r in rows)
    lx = Counter(r["latex_status"] for r in rows)
    sp = Counter(r["split"] for r in rows if r["split"])
    excluded = sum(1 for e in log if e["field"] == "row")
    print(f"OK in={len(items)} excluded={excluded} out={len(rows)} grade1={dict(g1)} latex={dict(lx)} "
          f"split={dict(sp)} log={len(log)} -> {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
