"""v5 학습 데이터셋 정제: 병합본을 학습용 묵자-점자 병렬 코퍼스로 만든다(CLAUDE.md 6장).

uv run python -m scraper.clean [--merged "outputs/4_th/데이터 병합_v4.csv"] [--out outputs/5_th/braillebrain_clean_data.csv]

근거는 규정집이 아니라 피드백 문서 braillebrain_clean_changes.md다(사용자 결정 2026-12-14).
정제 전에 검증 수정(correct, 사용자 결정 2026-12-14)을 적용한다.
처리 순서(바꾸면 수치가 달라진다): block·code → 중복 삭제(원래 Grade 기준) → Grade NA → 점자 연속 공백 정리
→ notation → id. 입력 병합본은 고치지 않는다.
"""

import argparse
import csv
import re
import sys
from collections import Counter
from pathlib import Path

from scraper.paths import ROOT

HEADER = ["id", "block", "code", "Section", "Print", "Braille", "Grade", "notation"]
MERGED_HEADER = ["Section", "Print", "Braille", "Grade"]

# block은 원본 행 순서를 따라가며 아래 Section이 처음 나온 행부터다. "Unit 1" 같은 단원 번호가 여러 교재에
# 반복되므로 Section 이름만으로 정하지 않는다(6장 처리 순서 1).
BLOCK_STARTS = [
    ("UEB-Literary", "Unit 1 The Braille Alphabet and Numbers [UEB § 1.1]"),
    ("Reading", "Brain Boost Reading Workout 1"),
    ("UEB-Math", "Unit 1 UEB Mode Review"),
    ("Nemeth", "Unit 1 Intro to Nemeth Code"),
]
NEMETH_SWITCH = ("⠸⠩", "⠸⠱")  # Nemeth 2022 Rule 4: 시작·끝 전환 기호
BRAILLE_SPACE = "⠀"
RUN_OF_SPACES = re.compile(f"{BRAILLE_SPACE}{{2,}}")
TEX_COMMAND = re.compile(r"\\[A-Za-z]+")
WORD = re.compile(r"[A-Za-z]{2,}")
LATEX_SYNTAX = re.compile(r"\\[A-Za-z]|[\^_]\{")


def blocks(rows: list[list[str]]) -> list[str]:
    """원본 행마다 block. 첫 행이 첫 블록의 시작 Section이 아니거나 시작 Section이 빠지면 오류."""
    out, idx = [], -1
    for section, *_ in rows:
        if idx + 1 < len(BLOCK_STARTS) and section == BLOCK_STARTS[idx + 1][1]:
            idx += 1
        if idx < 0:
            raise ValueError(f"첫 행 Section이 '{BLOCK_STARTS[0][1]}'가 아님: {section}")
        out.append(BLOCK_STARTS[idx][0])
    if idx != len(BLOCK_STARTS) - 1:
        raise ValueError(f"블록 시작 Section을 찾지 못함: {BLOCK_STARTS[idx + 1][1]}")
    return out


def code_of(block: str, braille: str) -> str:
    if block != "Nemeth":
        return "UEB"
    return "UEB+Nemeth" if any(s in braille for s in NEMETH_SWITCH) else "Nemeth"


def has_word(print_: str) -> bool:
    """LaTeX 명령을 지운 뒤 영문자가 두 글자 이상 이어지는 곳이 있으면 단어가 있다(6장 처리 순서 3)."""
    return bool(WORD.search(TEX_COMMAND.sub("", print_)))


def grade_of(block: str, print_: str, grade: str) -> str:
    if block == "Nemeth" or (block == "UEB-Math" and not has_word(print_)):
        return "NA"
    return grade


def notation_of(print_: str) -> str:
    if print_.startswith("$") and print_.endswith("$") and print_.count("$") == 2 and len(print_) > 2:
        return "latex"
    if print_.count("$") >= 2:
        return "latex_inline"
    if LATEX_SYNTAX.search(print_):
        return "latex_bare"
    return "plain"


# ── 검증 수정(사용자 결정 2026-12-14) ─────────────────────────────────────────────
# v5 검증에서 찾은 영문↔점자 불일치를 정제 전에 고친다. 병합본은 그대로 두고 여기서만 고친다.
# 고칠 행은 Print·Grade로 정확히 가리키고, 가리킨 행이 병합본에 없으면 오류로 멈춘다(조용히 넘어가지 않는다).

# ① 점자에만 있는 출처 줄: 지문 첫 문장 점자 앞에 `Source: Wikipedia`가 붙어 있고 영문에는 없다.
SOURCE_PREFIX = "⠠⠎⠳⠗⠉⠑⠒⠀⠠⠺⠊⠅⠊⠏⠫⠊⠁⠀"

# ② 영문은 큰따옴표(사이트 원문 `&quot;`)인데 점자가 작은따옴표 `⠠⠦ … ⠠⠴`(UEB 7.6)인 행. 영문 기준으로
#    점자를 큰따옴표 `⠦ … ⠴`로 바꾼다(grade 2 사이트 점자, grade 1 행은 이미 `⠦ ⠴`).
QUOTE_FIX = [
    "Some slogans read “Oregon or Bust.”",
    "Every squeak seemed to say “Go home while you can!”",
    "The toy debuted in 1945, James called it the “slinky”.",
    "Cherry tree in Japanese is “sakura.”",
    "Mike's nickname was “the brain” because there wasn't anything that he didn't know.",
    "Nico and his team of three friends had 60 seconds to act out “The Three Little Pigs.”",
]

# ③ 사이트 원문 오류: 점자는 ∠CDE인데 영문이 CED(Foundation 16b). 같은 점자의 바른 예(Advanced 6
#    `Measure ∠CDE.`)를 그대로 따른다.
# ⑤ 고유명사가 아닌 오탈자(영문·사이트 점자 모두). (Print, Grade) → (새 Print, 새 Braille 또는 None=점자 그대로)
EXPLICIT_FIX = {
    ("Measure ∠CED.", "2"): ("Measure ∠CDE.", None),
    ("Measure $\\angle CED$.", "2"): ("Measure $\\angle CDE$.", None),
    ("The cell then divides incytokinesis, to produce two daughter cells.", "2"): (
        "The cell then divides in cytokinesis, to produce two daughter cells.",
        "⠠⠮⠀⠉⠑⠇⠇⠀⠮⠝⠀⠙⠊⠧⠊⠙⠑⠎⠀⠔⠀⠉⠽⠞⠕⠅⠔⠑⠎⠊⠎⠂⠀⠞⠕⠀⠏⠗⠕⠙⠥⠉⠑⠀⠞⠺⠕⠀⠙⠁⠥⠣⠞⠻⠀⠉⠑⠇⠇⠎⠲"),
    ("The cell then divides incytokinesis, to produce two daughter cells.", "1"): (
        "The cell then divides in cytokinesis, to produce two daughter cells.",
        "⠠⠞⠓⠑⠀⠉⠑⠇⠇⠀⠞⠓⠑⠝⠀⠙⠊⠧⠊⠙⠑⠎⠀⠊⠝⠀⠉⠽⠞⠕⠅⠊⠝⠑⠎⠊⠎⠂⠀⠞⠕⠀⠏⠗⠕⠙⠥⠉⠑⠀⠞⠺⠕⠀⠙⠁⠥⠛⠓⠞⠑⠗⠀⠉⠑⠇⠇⠎⠲"),
}
# ⑤ 단어 하나만 고치는 오탈자: (Print 안의 틀린 글, 바른 글, 점자 안의 틀린 글, 바른 글)
TYPO_FIX = [
    ("blood vesils under", "blood vessels under", "⠃⠇⠕⠕⠙⠀⠧⠑⠎⠊⠇⠎⠀", "⠃⠇⠕⠕⠙⠀⠧⠑⠎⠎⠑⠇⠎⠀"),
    ("“Great Pestilence”' or", "“Great Pestilence” or", "⠠⠏⠑⠌⠊⠇⠰⠑⠴⠄⠀", "⠠⠏⠑⠌⠊⠇⠰⠑⠴⠀"),
    ("India—\" the roof of the world,\" as", "India—“the roof of the world,” as", None, None),
]
ELLIPSIS = re.compile(r"\.(?: \.)+")  # ⑦ 띄어 쓴 줄임표 `. . .`(UEB 7.3은 `...` 한 덩어리)
G1_ELLIPSIS = re.compile("⠲(?:⠀⠲)+")


def _attach_spacing(rows: list[list[str]], blocks_: list[str]) -> dict[int, str]:
    """⑥ 같은 점자·code에 띄어쓰기만 다른 영문이 여럿이면 공백이 가장 적은(붙인) 영문으로 모은다.
    LaTeX 명령 뒤 공백(`\\pi r`)이 깨지지 않도록 공백을 지우지 않고 이미 있는 붙인 표기를 고른다."""
    groups: dict[tuple[str, str, str], dict[str, int]] = {}
    for (section, print_, braille, grade), block in zip(rows, blocks_):
        variants = groups.setdefault((braille, code_of(block, braille), print_.replace(" ", "")), {})
        variants.setdefault(print_, print_.count(" "))
    target = {}
    for variants in groups.values():
        if len(variants) > 1:
            best = min(variants, key=lambda p: (variants[p], p))
            target.update({p: best for p in variants if p != best})
    return target


def correct(rows: list[list[str]]) -> tuple[list[list[str]], list[tuple[int, str, str, str]]]:
    """검증 수정을 적용한 행과 기록 [(원본 행 번호, 사유, 바꾸기 전, 바꾼 뒤)]. 행 수와 순서는 그대로다."""
    blocks_ = blocks(rows)
    spacing = _attach_spacing(rows, blocks_)
    out, log = [], []
    used = Counter()
    for n, (section, print_, braille, grade) in enumerate(rows, 1):
        p, b = print_, braille
        if b.startswith(SOURCE_PREFIX) and not p.startswith("Source"):
            b = b[len(SOURCE_PREFIX):]
            used["source"] += 1
        if grade == "2" and p in QUOTE_FIX:
            if b.count("⠠⠦") != 1 or b.count("⠠⠴") != 1:
                raise ValueError(f"{n}행: 따옴표 수정 대상의 점자 작은따옴표가 한 쌍이 아님")
            b = b.replace("⠠⠦", "⠦").replace("⠠⠴", "⠴")
            used[f"quote:{p}"] += 1
        if (p, grade) in EXPLICIT_FIX:
            used[f"explicit:{p}:{grade}"] += 1
            p, new_b = EXPLICIT_FIX[(p, grade)]
            b = new_b or b
        for bad_p, good_p, bad_b, good_b in TYPO_FIX:
            if bad_p in p:
                p = p.replace(bad_p, good_p)
                if bad_b is not None:
                    if b.count(bad_b) != 1:
                        raise ValueError(f"{n}행: 오탈자 수정 대상 점자를 찾지 못함({bad_b})")
                    b = b.replace(bad_b, good_b)
                used[f"typo:{bad_p}"] += 1
        p = spacing.get(p, p)
        if ELLIPSIS.search(p):
            p = ELLIPSIS.sub(lambda m: m.group().replace(" ", ""), p)
            if grade == "1":  # 규칙 grade 1의 `⠲⠀⠲⠀⠲`도 같은 뜻으로 붙인다. grade 2는 사이트 점자 그대로
                b = G1_ELLIPSIS.sub(lambda m: m.group().replace("⠀", ""), b)
        if p != print_:
            log.append((n, "print", print_, p))
        if b != braille:
            log.append((n, "braille", braille, b))
        out.append([section, p, b, grade])
    missing = [f"quote:{p}" for p in QUOTE_FIX if not used[f"quote:{p}"]]
    missing += [f"explicit:{p}:{g}" for p, g in EXPLICIT_FIX if not used[f"explicit:{p}:{g}"]]
    missing += [f"typo:{t[0]}" for t in TYPO_FIX if not used[f"typo:{t[0]}"]]
    if missing:
        raise ValueError(f"검증 수정 대상이 병합본에 없음: {missing}")
    return out, log


def clean(rows: list[list[str]]) -> tuple[list[list[str]], list[int]]:
    """(정제 행, 정제 행마다 대응하는 원본 행 번호(1부터))."""
    out, origin, seen = [], [], set()
    for n, ((section, print_, braille, grade), block) in enumerate(zip(rows, blocks(rows)), 1):
        code = code_of(block, braille)
        key = (print_, braille, grade, code)  # 원래 Grade 기준. NA로 바꾼 뒤에 세면 수치가 달라진다
        if key in seen:
            continue
        seen.add(key)
        out.append([
            f"r{len(out) + 1:05d}", block, code, section, print_,
            RUN_OF_SPACES.sub(BRAILLE_SPACE, braille), grade_of(block, print_, grade), notation_of(print_),
        ])
        origin.append(n)
    return out, origin


def check(src: list[list[str]], out: list[list[str]], origin: list[int]) -> list[str]:
    """6장 "검증" 항목. 어긋난 것을 문장으로 돌려준다(빈 목록이면 통과)."""
    errors = []
    if any(b <= a for a, b in zip(origin, origin[1:])):
        errors.append("원본 행 번호가 증가하지 않음(원본의 부분열이 아님)")
    for row, n in zip(out, origin):
        section, print_, braille, _ = src[n - 1]
        if row[3] != section or row[4] != print_:
            errors.append(f"{row[0]}: Section·Print가 원본 {n}행과 다름")
        if row[5] != braille and RUN_OF_SPACES.sub(BRAILLE_SPACE, braille) != row[5]:
            errors.append(f"{row[0]}: Braille이 공백 길이 말고도 원본 {n}행과 다름")
        if not row[5] or any(not "\u2800" <= ch <= "\u28ff" for ch in row[5].replace("\n", "")):
            errors.append(f"{row[0]}: Braille에 점자가 아닌 문자가 있거나 비어 있음")
        if RUN_OF_SPACES.search(row[5]) or row[5].startswith(BRAILLE_SPACE) or row[5].endswith(BRAILLE_SPACE):
            errors.append(f"{row[0]}: Braille 연속 공백 또는 앞뒤 공백")
        if row[6] not in ("1", "2", "NA"):
            errors.append(f"{row[0]}: Grade가 1·2·NA가 아님({row[6]})")
    keys = Counter((r[4], r[5], src[n - 1][3], r[2]) for r, n in zip(out, origin))
    dups = sum(v - 1 for v in keys.values())
    if dups:
        errors.append(f"정제 후 중복 {dups}건(연속 공백 정리로 새로 생긴 것 포함)")
    return errors


def report(src: list[list[str]], out: list[list[str]], origin: list[int]) -> list[str]:
    kept = set(origin)
    src_blocks = blocks(src)
    deleted = [n for n in range(1, len(src) + 1) if n not in kept]
    first_of = {}
    for n, (b, (s, p, br, g)) in enumerate(zip(src_blocks, src), 1):
        first_of.setdefault((p, br, g, code_of(b, br)), n)
    same_section = sum(
        1 for n in deleted
        if src[first_of[(src[n - 1][1], src[n - 1][2], src[n - 1][3], code_of(src_blocks[n - 1], src[n - 1][2]))] - 1][0]
        == src[n - 1][0]
    )
    changed_grade = Counter((r[1], f"{src[n - 1][3]}→NA") for r, n in zip(out, origin) if r[6] != src[n - 1][3])
    spaces = [r[0] for r, n in zip(out, origin) if r[5] != src[n - 1][2]]

    def fmt(c: Counter) -> str:
        return " / ".join(f"{k} {v:,}" for k, v in c.items())

    return [
        f"행: {len(src):,} → {len(out):,} (−{len(deleted):,})",
        f"삭제 블록별: {fmt(Counter(src_blocks[n - 1] for n in deleted))}",
        f"삭제 위치: 같은 Section {same_section:,} / 다른 Section {len(deleted) - same_section:,}",
        f"Grade 변경: {fmt(Counter({f'{b} {c}': v for (b, c), v in changed_grade.items()}))}",
        f"Grade 분포: {fmt(Counter(r[6] for r in out))}",
        f"block: {fmt(Counter(r[1] for r in out))}",
        f"code: {fmt(Counter(r[2] for r in out))}",
        f"notation: {fmt(Counter(r[7] for r in out))}",
        f"공백 정리 {len(spaces)}행: {', '.join(spaces)}",
    ]


def read_merged(path: Path) -> list[list[str]]:
    with open(path, encoding="utf-8-sig", newline="") as f:
        header, *rows = list(csv.reader(f))
    if header != MERGED_HEADER:
        raise ValueError(f"{path}: 헤더가 {MERGED_HEADER}가 아님(v4 병합본만 정제한다)")
    bad = [i for i, r in enumerate(rows, 2) if len(r) != len(MERGED_HEADER)]
    if bad:
        raise ValueError(f"{path}: 열이 4개가 아닌 행 {bad[:5]}")
    return rows


def write(path: Path, rows: list[list[str]]) -> None:
    """utf-8-sig, CRLF(csv.writer 기본 줄끝), 필요한 셀만 따옴표."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(HEADER)
        writer.writerows(rows)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--merged", default="outputs/4_th/데이터 병합_v4.csv", help="입력 병합본(프로젝트 루트 기준)")
    ap.add_argument("--out", default="outputs/5_th/braillebrain_clean_data.csv", help="정제 파일(프로젝트 루트 기준)")
    ap.add_argument("--no-corrections", action="store_true", help="검증 수정 없이 피드백 규칙만 적용(data/answer 재현용)")
    args = ap.parse_args()
    try:
        merged = read_merged(ROOT / args.merged)
        src, log = (merged, []) if args.no_corrections else correct(merged)
        out, origin = clean(src)
    except (OSError, ValueError) as e:
        print(f"ERROR {e}")
        return 1
    errors = check(src, out, origin)
    if errors:
        for e in errors[:20]:
            print(f"FAIL {e}")
        print(f"FAIL {len(errors)}건, 파일을 쓰지 않음")
        return 1
    dest = ROOT / args.out
    write(dest, out)
    rows_fixed = sorted({n for n, *_ in log})
    print(f"검증 수정: 원본 {len(rows_fixed)}행(Print {sum(f == 'print' for _, f, *_ in log)}칸, "
          f"Braille {sum(f == 'braille' for _, f, *_ in log)}칸)")
    for line in report(src, out, origin):
        print(line)
    print(f"OK {len(out):,}행 -> {dest.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
