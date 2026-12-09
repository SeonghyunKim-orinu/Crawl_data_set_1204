"""영문과 점자의 문장 끝 맞춤 (CLAUDE.md 1장 "문장 단위 줄바꿈", 3장 "지문 맞춤 규칙").

문장 끝은 양쪽에서 같은 방식으로 찾는다.
- 영문: 단어가 . ! ?(뒤에 닫는 따옴표·괄호 허용)로 끝나고, 다음 단어가 대문자나 숫자로 시작한다.
- 점자: 단어가 ⠲(.) ⠖(!) ⠦(?)(뒤에 종료 기호·닫는 따옴표 허용)로 끝나고, 다음 단어가 대문자 기호 ⠠나 숫자 기호 ⠼로 시작한다.
양쪽 문장 끝의 개수와 종류가 순서대로 모두 같을 때만 문장끼리 짝을 짓는다. 하나라도 다르면 None이다.
"""

import re

BRAILLE_SPACE = "⠀"
ABBREVIATIONS = {"mr.", "mrs.", "ms.", "dr.", "st.", "jr.", "sr.", "prof.", "vs.", "etc.", "e.g.", "i.e.", "no."}
PRINT_END = re.compile(r"[.!?][\"'”’)]*$")
BRAILLE_END = {"⠲": ".", "⠖": "!", "⠦": "?"}
BRAILLE_CLOSERS = "⠠⠰⠄⠴"  # 문장부호 뒤에 붙을 수 있는 종료 기호·닫는 따옴표
# 여는 따옴표·괄호 뒤 대문자 또는 숫자. ⠠⠤(dash, UEB 7.2)의 ⠠는 대문자 기호가 아니다(2026-12-09, Assessments 9 `boy. – she`)
# 아포스트로피 ⠄로 시작하는 단어('Twas ⠄⠠⠞⠺⠁⠎, UEB 7.5)도 영문처럼 새 문장이다(2026-12-09)
BRAILLE_START = re.compile(r"^(?:⠦|⠘⠦|⠐⠣|⠨⠣|⠸⠣|⠰|⠄)*(?:⠠(?!⠤)|⠼)")


def print_words(s: str) -> list[str]:
    return s.split()


def braille_words(s: str) -> list[str]:
    return [w for w in re.split(r"[\s⠀]+", s) if w]


def _print_end(word: str, nxt: str) -> str | None:
    m = re.search(r"([.!?])[\"'”’)]*$", word)
    return m.group(1) if m and re.match(r"[\"'“‘(]*[A-Z0-9]", nxt) else None


def _braille_end(word: str, nxt: str) -> str | None:
    core = word.rstrip(BRAILLE_CLOSERS)
    if len(core.lstrip("⠠⠰")) < 2 and core != "⠲":  # 혼자 떨어진 ⠦는 물음표가 아니라 여는 따옴표, ⠠⠦는 wordsign His(UEB 10.1)
        return None
    if core[-2:] in ("⠐⠖", "⠐⠦"):  # 더하기·곱하기 기호(UEB 3.17, CD4+ ⠼⠙⠐⠖)는 느낌표·물음표가 아니다
        return None
    return BRAILLE_END.get(core[-1:]) if core and BRAILLE_START.match(nxt) else None


def sentence_bounds(pw: list[str], bw: list[str]) -> list[tuple[int, int]] | None:
    """양쪽 문장 끝(마지막 단어의 위치) 짝 목록. 개수나 종류가 다르면 None."""
    pe = [(i, t) for i in range(len(pw) - 1) if (t := _print_end(pw[i], pw[i + 1]))]
    be = [(i, t) for i in range(len(bw) - 1) if (t := _braille_end(bw[i], bw[i + 1]))]
    if len(pe) != len(be) or any(a[1] != b[1] for a, b in zip(pe, be)):
        return None
    return [(a[0], b[0]) for a, b in zip(pe, be)]


def is_abbreviation(word: str) -> bool:
    bare = word.lstrip("\"'“‘(").lower()
    return bare in ABBREVIATIONS or bool(re.fullmatch(r"[a-z]\.", bare))


def drop_one_word_cuts(cuts: list, n: int, key=lambda c: c) -> list:
    """한 단어짜리 문장(Hey!, P.S.)은 따로 떼지 않는다. 뒤 문장에 붙이고, 마지막 조각이면 앞 문장에 붙인다.

    예: "Hey! The score is a tie!" → 한 줄, "…the recipe. P.S. He also sold…" → "…the recipe." / "P.S. He also sold…"
    """
    cuts = list(cuts)
    while True:
        pos = [0] + [key(c) for c in cuts] + [n]
        one = next((i for i in range(len(pos) - 1) if pos[i + 1] - pos[i] == 1), None)
        if one is None or not cuts:
            return cuts
        cuts.pop(one if one < len(cuts) else one - 1)


def split_lines(print_text: str, braille: str) -> tuple[list[str], list[str]] | None:
    """문장마다 나눈 (영문 줄, 점자 줄). 약어 뒤, 한 단어짜리 감탄사, 문장부호 없는 마지막 조각은 나누지 않는다."""
    pw, bw = print_words(print_text), braille_words(braille)
    bounds = sentence_bounds(pw, bw)
    if bounds is None:
        return None
    cuts = [(p + 1, b + 1) for p, b in bounds if not is_abbreviation(pw[p])]
    if cuts and not PRINT_END.search(pw[-1]) and not re.search(r"[:;,—–-]$", pw[-1]):
        cuts.pop()  # 예: "Refer to doc. A §2". 쌍점·쉼표·대시로 끝나 다음 줄로 이어지는 조각(…directions:)은 그대로 나눈다(2026-12-09)
    cuts = drop_one_word_cuts(cuts, len(pw), key=lambda c: c[0])
    pb = [(0, 0), *cuts, (len(pw), len(bw))]
    return ([" ".join(pw[a[0]:b[0]]) for a, b in zip(pb, pb[1:])],
            [BRAILLE_SPACE.join(bw[a[1]:b[1]]) for a, b in zip(pb, pb[1:])])


def align_paragraphs(paragraphs: list[str], braille: str) -> list[tuple[str, str]] | None:
    """여러 영문 문단과 그 점자 전체를 문장 끝으로 맞춰 문단별 (영문, 점자) 쌍을 만든다.

    문단 경계는 반드시 문장 끝이어야 한다. 맞출 수 없으면 None.
    """
    if any(not PRINT_END.search(p) for p in paragraphs):
        return None
    pw, bw = [], braille_words(braille)
    para_last = []
    for p in paragraphs:
        pw += print_words(p)
        para_last.append(len(pw) - 1)
    bounds = sentence_bounds(pw, bw)
    if bounds is None:
        return None
    to_braille = dict(bounds)
    pairs, ps, bs = [], 0, 0
    for k, last in enumerate(para_last):
        if k == len(para_last) - 1:
            b_last = len(bw) - 1
        elif last in to_braille:
            b_last = to_braille[last]
        else:
            return None  # 문단 경계가 점자 쪽 문장 끝과 맞지 않는다
        pairs.append((paragraphs[k], BRAILLE_SPACE.join(bw[bs:b_last + 1])))
        ps, bs = last + 1, b_last + 1
    return pairs


def print_sentence_count(text: str) -> int:
    """영문 문장 수(문장 끝 개수 + 1, 약어 제외). 보고서 2의 en_sentences(CLAUDE.md 5장)."""
    pw = print_words(text.replace("\n", " "))
    if not pw:
        return 0
    return 1 + sum(1 for i in range(len(pw) - 1) if _print_end(pw[i], pw[i + 1]) and not is_abbreviation(pw[i]))


def braille_sentence_count(braille: str) -> int:
    """점자 문장 수(점자 문장 끝 ⠲ ⠖ ⠦ 개수 + 1, UEB Section 7). 보고서 2의 br_sentences·engine_sentences."""
    bw = braille_words(braille.replace("\n", BRAILLE_SPACE))
    if not bw:
        return 0
    return 1 + sum(1 for i in range(len(bw) - 1) if _braille_end(bw[i], bw[i + 1]))
