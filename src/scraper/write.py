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
    s = re.sub(r"(?<!\\)\$(.+?)(?<!\\)\$", lambda m: scripts_to_chars(m.group(1)), s)
    return s.replace(r"\$", "$")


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
    return re.sub(r"\{([^{}\\]+)\}(?=[⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁿⁱ₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎°])", r"\1", out)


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
}
FRACTION_CHARS = {"¼": r"\frac{1}{4}", "½": r"\frac{1}{2}", "¾": r"\frac{3}{4}"}
SUP_REV = {v: k for k, v in SUP.items() if k != "−"}
SUB_REV = {v: k for k, v in SUB.items() if k != "−"}
MATH_CHARS = set(LATEX_REV) | set(FRACTION_CHARS) | set(SUP_REV) | set(SUB_REV)
# 수식 기호인데 역대응표에 없는 것: 있으면 LaTeX 행을 만들지 않는다(latex_unsupported). [ ] …는 평문에서도 쓰므로 뺀다
UNSUPPORTED_MATH = (set(TEX_CHARS.values()) - MATH_CHARS - {"[", "]", "…"}) | {"∙", "√", "⟂", "¢"}
OPERATORS = set("+-=<>") | {"−", "×", "÷", "·", "±", "≤", "≥", "≠", "≈", "→", "∪", "∩"}
TRAIL = ".,?!;:"
_MARK = re.compile(r"(?<!\\)\$(.+?)(?<!\\)\$")


# 서체 태그(1장 "서체는 태그로 표시한다")는 수식이 아니다. 낱말을 판정할 때 떼고 본다(<i>Love의 i>L은 비교식이 아니다)
TYPEFORM_TAG = re.compile(r"</?[biu]>")


def _bare(tok: str) -> str:
    return TYPEFORM_TAG.sub("", tok).rstrip(TRAIL)


def _is_op(tok: str) -> bool:
    return tok in OPERATORS


_PART = r"(?:\d[\d.,]*|[A-Za-z])"
# 숫자·변수 하나, 또는 연산자(- + − × ÷ ·, 숫자 사이의 x)로 이은 숫자·변수(27-15, 8x4). CLAUDE.md 1장 "수식 부분의 범위":
# 수식 기호가 든 낱말과 "그 사이를 잇는 숫자·변수·연산자 낱말"을 묶는다. 이 낱말만으로는 수식이 아니다(Pages 12-15, 100x52).
_OPERAND = re.compile(rf"\(?{_PART}(?:(?:[-+−×÷·]|(?<=\d)x(?=\d)){_PART})*\)?")


def _is_operand(tok: str) -> bool:
    return bool(_OPERAND.fullmatch(_bare(tok)))


def _is_mathy(tok: str) -> bool:
    """수식 기호(역대응표 기호·첨자·분수 문자, 숫자·글자 사이의 + = < >)가 든 낱말."""
    t = _bare(tok)
    return any(c in MATH_CHARS or c in UNSUPPORTED_MATH for c in t) or bool(
        re.search(r"[0-9A-Za-z)][+=<>][0-9A-Za-z(]", t))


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
            if (_is_op(nxt) and b + 2 < n and (_is_operand(tokens[b + 2]) or _is_mathy(tokens[b + 2]))) or ((_is_op(cur) or cur[-1:] in OPERATORS) and (_is_operand(nxt) or _is_mathy(nxt))):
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
        cmd = LATEX_REV.get(c) or FRACTION_CHARS.get(c)
        if cmd is None:
            out.append(c)
        else:
            nxt = math[i + 1] if i + 1 < len(math) else ""
            out.append(cmd + (" " if re.search(r"\\[A-Za-z]+$", cmd) and nxt.isalpha() else ""))
        i += 1
    return "".join(out)


def to_latex(marked: str) -> tuple[str, str]:
    """(LaTeX 표기, latex_status). 내부 표지가 든 정제된 print 한 줄을 받는다.
    상태: ok / no_math / latex_unsupported / latex_currency_conflict."""
    pieces = _MARK.split(marked)  # 짝수: 평문, 홀수: MathML·HTML 첨자의 원저자 TeX
    has_marker = len(pieces) > 1
    plain_tokens = " ".join(pieces[0::2]).split()
    if r"\$" in marked and (has_marker or any(_is_mathy(t) or _is_op(t) for t in plain_tokens)):
        return "", "latex_currency_conflict"  # 통화 $와 수식 구분자 $가 헷갈린다(수식이 함께 있을 때만)
    out, has_math = [], has_marker
    for k, piece in enumerate(pieces):
        if k % 2:
            out.append("$" + re.sub(r"\s+", " ", piece).strip() + "$")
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
            core = text.rstrip(TRAIL)
            tail = text[len(core):]
            if core.count("(") != core.count(")") or re.match(r"[\"'“‘]", core):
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


def latex_lines(marked: str) -> tuple[str, str]:
    """셀 안 줄바꿈이 있으면 줄마다 바꾼다. 수식이 한 줄에도 없으면 no_math."""
    results = [to_latex(l) for l in marked.split("\n")]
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
    return (g, "candidate") if g is not None else ("", "g1_unsupported")


# UEB 3.17 연산·비교 기호: + − × ÷ = < >, UEB 3.12 반복 기호(ditto) ⠐⠂
OPERATION_SIGNS = ("⠐⠖", "⠐⠤", "⠐⠦", "⠐⠌", "⠐⠶", "⠈⠣", "⠈⠜", "⠐⠂")


def build_rows(item: dict, marked: str, braille: str, course: str) -> list[dict]:
    """항목 하나의 processed 행들(지문이 나뉘면 여러 개). 반환 행에는 아직 split_from이 없다."""
    def row(m, b, split):
        symbol = plain_math(m)
        latex, lstatus = latex_lines(m)
        g1, gstatus = grade1_for(m, symbol, b, course, item.get("site_grade", 2))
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
    return [row(split[0], split[1], "")]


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
        # 영단어 하나가 점자 1칸이면(you ↔ ⠽) 글자와 축약을 구분할 수 없어 수집하지 않는다(1장). 알파벳 글자 하나는 예외
        cells = len(re.sub(r"[\s⠀]", "", item["braille"]))
        if (is_single_word(item["print"]) and cells <= 1
                and not re.fullmatch(r"[A-Za-z]", item["print"].strip())):
            log.append({"line": line_no, "field": "row", "before": item["print"], "after": "",
                        "reason": "excluded_single_cell_word"})
            continue
        cleaned = clean(item, nemeth=args.course == "Nemeth")
        if cleaned is None:
            needs_user.append(f"parsed {line_no}: 받아쓰기 괄호(실제 괄호와 낭독 표시)를 구분할 수 없음 - {item['print']!r} / {item['braille']}")
            continue
        marked, braille, reasons = cleaned
        new = build_rows(item, marked, braille, args.course)
        if new is None:
            needs_user.append(f"parsed {line_no}: 문장 분리 위치를 점자와 맞출 수 없음 - {item['print']!r} / {item['braille']}")
            continue
        drop = ex_sentences.get(item.get("source_url"), set())
        if drop and new[0]["split"] == "split":
            kept = []
            for k, r in enumerate(new):
                if r["braille"] in drop:
                    ex_used.add((item.get("source_url"), r["braille"]))
                    log.append({"line": line_no, "field": "sentence", "index": k, "before": r["print"],
                                "after": "", "braille": r["braille"], "reason": "user_excluded_sentence"})
                else:
                    kept.append(r)
            new = kept
            if not new:
                continue
        first = len(rows) + 1
        for r in new:
            r["split_from"] = line_no
        rows += new
        if new[0]["split"] == "split":
            paragraph = plain_math(marked)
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
