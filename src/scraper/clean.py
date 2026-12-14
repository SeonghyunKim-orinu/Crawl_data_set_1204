"""v5 학습 데이터셋 정제: 병합본을 학습용 묵자-점자 병렬 코퍼스로 만든다(CLAUDE.md 6장).

uv run python -m scraper.clean [--merged "outputs/4_th/데이터 병합_v4.csv"] [--out outputs/5_th/braillebrain_clean_data.csv]

근거는 규정집이 아니라 피드백 문서 braillebrain_clean_changes.md다(사용자 결정 2026-12-14).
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
    args = ap.parse_args()
    try:
        src = read_merged(ROOT / args.merged)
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
    for line in report(src, out, origin):
        print(line)
    print(f"OK {len(out):,}행 -> {dest.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
