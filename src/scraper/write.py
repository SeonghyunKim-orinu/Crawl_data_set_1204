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
_DEGREE = re.compile(r"\^\{?\\circ\}?|\^\{\^\\circ\}")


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
    """(print, braille, 바꾼 이유들). 문장 분리를 할 수 없으면 None."""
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
    split = split_sentences(p, b)
    if split is None:
        return None
    if split != (p, b):
        reasons.append("sentence_split")
    p, b = split
    # 문장 분리(단어 위치 맞춤)를 먼저 하고, 수식 표지 $…$를 없앤다(평문 수식은 사이트 글자 그대로)
    plain = plain_math(p)
    if plain != p:
        reasons.append("math_marks_removed")
    return plain, b, reasons


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # 윈도우 콘솔(cp949)에서도 한글·점자 출력이 깨지지 않게
    ap = argparse.ArgumentParser()
    ap.add_argument("--course", required=True)
    ap.add_argument("--unit", required=True)
    args = ap.parse_args()

    unit_dir = paths.unit_dir(args.course, args.unit)
    src, log_path = unit_dir / "parsed.jsonl", unit_dir / "normalize_log.jsonl"
    out = paths.output_csv(args.course, args.unit)
    if not src.exists():
        print(f"FAIL parsed.jsonl 없음: {src.relative_to(ROOT)}")
        return 1
    if src.stat().st_size == 0:  # 모든 페이지가 skip인 Unit(예: 공간 배치·점자 서식만 있는 단원)
        print("OK in=0 수집할 항목이 없어 CSV를 만들지 않음")
        return 0
    items = [json.loads(line) for line in src.read_text(encoding="utf-8").splitlines() if line]

    rows, log, unsplittable = [], [], []
    for line_no, item in enumerate(items, 1):
        # 영단어 하나가 점자 1칸이면(you ↔ ⠽) 글자와 축약을 구분할 수 없어 수집하지 않는다. 2칸 이상이면 수집한다.
        # 알파벳 글자 하나(a ↔ ⠁)는 예외로 수집한다(사용자 결정 2026-12-07)
        cells = len(re.sub(r"[\s⠀]", "", item["braille"]))
        if (is_single_word(item["print"]) and cells <= 1
                and not re.fullmatch(r"[A-Za-z]", item["print"].strip())):
            log.append({"line": line_no, "field": "row", "before": item["print"], "after": "",
                        "reason": "excluded_single_cell_word"})
            continue
        result = normalize(item, nemeth=args.course == "Nemeth")
        if result is None:
            unsplittable.append(f"line {line_no}: {item['print']!r}")
            continue
        p, b, reasons = result
        for field, before, after in (("print", item["print"], p), ("braille", item["braille"], b)):
            if before != after:
                log.append({"line": line_no, "field": field, "before": before, "after": after, "reason": ",".join(reasons)})
        rows.append([item["section"], p, b])

    if unsplittable:
        for u in unsplittable:
            print(f"NEEDS_USER 문장 분리 위치를 점자와 맞출 수 없음 - {u}")
        return 2

    with open(log_path, "w", encoding="utf-8") as f:
        for entry in log:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    out.parent.mkdir(parents=True, exist_ok=True)
    # 탭 구분, 따옴표 처리 없음. 셀 안 문장 줄바꿈은 두 글자 \n으로 적어 한 행이 한 줄이 되게 한다(사용자 결정 2026-12-07)
    for r in rows:
        for v in r:
            if "\t" in v or re.search(r"\\n", v):
                print(f"FAIL 셀에 탭이나 \\n 글자가 있어 TSV로 쓸 수 없음 - {v[:80]!r}")
                return 1
    with open(out, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f, delimiter="\t", quoting=csv.QUOTE_NONE, quotechar=None, escapechar=None)
        writer.writerow(["Section", "Print", "Braille"])
        writer.writerows([v.replace("\n", r"\n") for v in r] for r in rows)

    by_reason = {}
    for entry in log:
        for r in entry["reason"].split(","):
            by_reason[r] = by_reason.get(r, 0) + 1
    print(f"OK in={len(items)} out={len(rows)} changed_cells={len(log)} {by_reason} -> {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
