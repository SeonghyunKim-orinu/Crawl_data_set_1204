"""병합 CSV 검증: 형식, 병합 정합성(Unit별 파일과 같은지), 출처 대조(data/raw에 있는지), 규칙 준수.

uv run python scripts/validate_merged.py [--merged "outputs/3_rd/데이터 병합_v3.csv"] [--src outputs/3_rd]
종료 코드: 0=PASS, 1=FAIL, 2=검사 불가. FAIL 아닌 참고 사항은 NOTE로 출력한다.
"""

import argparse
import csv
import html
import re
import sys
from collections import Counter
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from scraper import paths  # noqa: E402
from scraper.pages import TYPEFORM_TAGS  # noqa: E402

HEADER = ["Section", "Print", "Braille"]
BRAILLE_SPACE = "⠀"
LIT_NL = "\\n"
# 1장 규칙상 남으면 안 되는 것
TEX_SYMBOL_CMDS = re.compile(r"\\(times|div|cdot|pm|mp|leq?|geq?|neq?|approx|infty|pi|angle|triangle|cup|cap|in|notin|"
                             r"subset|supset|perp|parallel|cong|rightarrow|leftarrow|circ|lbrack|rbrack)(?![A-Za-z])")
CONTRACTION_MARK = re.compile(r"[A-Za-z]*\([a-z]{1,3}\)[A-Za-z]*")  # (ch)ur(ch), p(ar)k(ed)
DICTATION_CUE = re.compile(r"\((comma|period|question mark|exclamation point|colon|semicolon)\)", re.I)
TYPEFORM_TAG = re.compile(r"</?([biu])>")
SCRIPT_CHARS = "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁿⁱ₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎"


def read_rows(path: Path) -> list[list[str]]:
    with open(path, encoding="utf-8-sig", newline="") as f:
        if path.suffix == ".tsv":
            return [[v.replace(LIT_NL, "\n") for v in r] for r in csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)]
        return list(csv.reader(f))


def unit_files(src: Path) -> list[tuple[str, str, Path]]:
    with open(paths.TARGETS, encoding="utf-8", newline="") as f:
        courses = list(dict.fromkeys(r["course"] for r in csv.DictReader(f)))
    out = []
    for course in courses:
        for unit in paths.units(course):
            for ext in (".tsv", ".csv"):
                p = src / course / f"Unit_{unit}" / f"Chapter{unit}{ext}"
                if p.exists():
                    out.append((course, unit, p))
                    break
    return out


def squash(s: str) -> str:
    """대조용: 공백과 점자 공백을 모두 뺀다."""
    return re.sub(r"[\s⠀]", "", s)


def letters(s: str) -> str:
    """대조용: 영문 글자·숫자만 소문자로."""
    return re.sub(r"[^a-z0-9]", "", s.lower())


def course_sources(course_dirs: dict[str, str]) -> dict[str, tuple[str, str]]:
    """과정별 (점자 대조 문자열, 영문 대조 문자열). 문제·채점·보기별 채점 페이지 HTML 전부."""
    out = {}
    raw = ROOT / "data" / "raw"
    for course, prefix in course_dirs.items():
        braille, text = [], []
        for p in sorted(raw.glob(f"*{prefix}_*.html")):
            if not (p.name.startswith(prefix + "_") or p.name.startswith(f"answers_{prefix}_")):
                continue
            # 본문 글자뿐 아니라 버튼·속성에 든 글(받아쓰기 Text Version 등)까지 보도록 페이지 소스 전체를 쓴다
            page = p.read_text(encoding="utf-8")
            t = html.unescape(BeautifulSoup(page, "lxml").get_text(" ") + " " + page)
            braille.append(squash(t))
            text.append(letters(t) + letters(DICTATION_CUE.sub("", t)))  # 낭독 표시 (comma)를 지운 영문도 대조
        out[course] = ("".join(braille), "".join(text))
    return out


def check(merged: Path, src: Path) -> tuple[list[tuple[str, bool, str]], list[str]]:
    results, notes = [], []

    def add(name, bad, detail=""):
        results.append((name, not bad, detail if bad else ""))

    raw = merged.read_bytes()
    rows = read_rows(merged)
    header, data = rows[0], rows[1:]

    # A. 형식
    add("A1 BOM", not raw.startswith(b"\xef\xbb\xbf"))
    bad = [i for i, r in enumerate(data, 2) if len(r) != 3]
    add("A2 헤더 Section,Print,Braille / 열 3개", header != HEADER or bad, f"header={header} 행={bad[:5]}")
    data = [r for r in data if len(r) == 3]
    bad = [i for i, r in enumerate(data, 2) if not all(r)]
    add("A3 빈 셀 없음", bad, f"행={bad[:5]}")
    bad = [i for i, r in enumerate(data, 2) if not all(0x2800 <= ord(c) <= 0x28FF or c == "\n" for c in r[2])]
    add("A4 Braille은 점자 문자만", bad, f"행={bad[:5]}")
    bad = [i for i, r in enumerate(data, 2) if any(v != v.strip() for v in r) or r[2] != r[2].strip(BRAILLE_SPACE)]
    add("A5 셀 앞뒤 공백 없음", bad, f"행={bad[:5]}")
    bad = [i for i, r in enumerate(data, 2) if r[1].count("\n") != r[2].count("\n")]
    add("A6 Print/Braille 줄 수 같음", bad, f"행={bad[:5]}")
    bad = [i for i, r in enumerate(data, 2) if LIT_NL in r[1] or LIT_NL in r[2] or "\r" in r[1] + r[2] or "\t" in r[1] + r[2]]
    add("A7 셀에 \\n 글자·CR·탭 없음", bad, f"행={bad[:5]}")
    bad = [i for i, r in enumerate(data, 2) if re.search("[⠀-⣿]", r[1]) or re.search("[A-Za-z]", r[2])]
    add("A8 열이 바뀐 행 없음(Print에 점자, Braille에 영문)", bad, f"행={bad[:5]}")

    # B. 병합 정합성
    files = unit_files(src)
    expected = []
    for _, _, p in files:
        part = read_rows(p)
        expected += part[1:]
    add("B1 병합 = Unit별 파일을 targets.csv 순서로 이은 것", data != expected,
        f"병합 {len(data)}행 / Unit별 {len(expected)}행 / 첫 차이 행 "
        f"{next((i for i, (a, b) in enumerate(zip(data, expected), 2) if a != b), '길이')}")
    sections = {r[0] for r in data}
    notes.append(f"Unit 파일 {len(files)}개, 행 {len(data)}, Section {len(sections)}개")

    # C. 출처 대조: 점자는 사이트 원본에 그대로 있어야 하고, 영문 글자는 원본 영문에 있어야 한다
    prefix = {"UEB_Foundation": "uebliterary", "UEB_Foundation_Assessments": "uebfa",
              "UEB_Advanced": "uebadvanced", "Nemeth": "nemeth"}
    course_of = {}
    for course, unit, p in files:
        for r in read_rows(p)[1:]:
            course_of.setdefault((r[0], r[1], r[2]), course)
    sources = course_sources({c: prefix[c] for c in {c for c, _, _ in files}})
    miss_b, miss_p = [], []
    for i, r in enumerate(data, 2):
        course = course_of.get(tuple(r))
        if course is None:
            continue
        sb, sp = sources[course]
        for line in r[2].split("\n"):
            # 표 칸을 이어 붙인 문장(3장 "표")은 원본에 이어진 문자열이 없으므로 점자 단어마다 원본에 있는지 본다
            if squash(line) not in sb and not all(w in sb for w in line.split(BRAILLE_SPACE) if w):
                miss_b.append(i)
                break
        for line in r[1].split("\n"):
            plain = TYPEFORM_TAG.sub("", line)
            if "\\" in plain or any(c in SCRIPT_CHARS for c in plain):
                continue  # TeX·첨자 문자로 바꾼 수식은 글자 대조를 하지 않는다
            if letters(plain) and letters(plain) not in sp:
                miss_p.append(i)
                break
    add("C1 Braille이 사이트 원본(data/raw)에 있음", miss_b, f"행={miss_b[:10]} (총 {len(miss_b)})")
    add("C2 Print 글자가 사이트 원본에 있음(수식 줄 제외)", miss_p, f"행={miss_p[:10]} (총 {len(miss_p)})")

    # D. 규칙 준수(CLAUDE.md 1장)
    bad = [i for i, r in enumerate(data, 2) if re.search(r"\$(?![\d.,])", r[1])]
    add("D1 수식 구분자 $ 없음(통화 $숫자는 허용)", bad, f"행={bad[:5]}")
    bad = [i for i, r in enumerate(data, 2) if re.search("[\x00-\x08\x0b\x0c\x0e-\x1f︎️]", r[1])]
    add("D2 내부 표지·보이지 않는 문자 없음", bad, f"행={bad[:5]}")
    bad = [i for i, r in enumerate(data, 2) if TEX_SYMBOL_CMDS.search(r[1])]
    add("D3 기호 명령은 문자로(\\times \\cdot 등 없음)", bad, f"행={bad[:5]}")
    bad = [i for i, r in enumerate(data, 2) if re.search(r"&[A-Za-z]+;|&#\d+;", r[1])]
    add("D4 HTML 문자 이름 없음(&xutri; 등)", bad, f"행={bad[:5]}")
    bad = [i for i, r in enumerate(data, 2)
           if any(CONTRACTION_MARK.fullmatch(w.strip(".,!?;:\"'")) for w in r[1].split())
           and "⠐⠣" not in r[2] and "⠷" not in r[2]]  # 점자에 괄호(UEB ⠐⠣, Nemeth ⠷)가 있으면 실제 괄호
    add("D5 축약 위치 괄호 없음((ch)ur(ch))", bad, f"행={bad[:5]}")
    bad = [i for i, r in enumerate(data, 2) if DICTATION_CUE.search(r[1])]
    add("D6 받아쓰기 낭독 표시 없음((comma))", bad, f"행={bad[:5]}")
    bad = [i for i, r in enumerate(data, 2)
           if re.fullmatch(r"[\"'“‘(]*[A-Za-z][A-Za-z'’-]+[.!?,:;\"'”’)]*", r[1].strip()) and len(squash(r[2])) <= 1]
    add("D7 점자 1칸 단어 없음(알파벳 글자는 예외)", bad, f"행={bad[:5]}")
    bad = []
    for i, r in enumerate(data, 2):
        tags = TYPEFORM_TAG.findall(r[1])
        opens = Counter(m.group(1) for m in re.finditer(r"<([biu])>", r[1]))
        closes = Counter(m.group(1) for m in re.finditer(r"</([biu])>", r[1]))
        if tags and opens != closes:
            bad.append(i)
        for t in opens:
            # 서체 기호는 추출 코드와 같은 표를 쓴다(UEB ⠘⠨⠸ + ⠆⠂⠶, Nemeth ⠸⠰ ⠸⠼ ⠨⠰ ⠨⠼)
            cells = {"b": TYPEFORM_TAGS["b"][1], "i": TYPEFORM_TAGS["i"][1], "u": TYPEFORM_TAGS["u"][1]}[t]
            if not re.search(cells, r[2]):
                bad.append(i)
    add("D8 서체 태그 짝이 맞고 점자에 서체 기호가 있음", bad, f"행={sorted(set(bad))[:5]}")

    # E. 참고(FAIL 아님)
    dup = [k for k, n in Counter((r[1], r[2]) for r in data).items() if n > 1]
    if dup:
        notes.append(f"중복 쌍 {len(dup)}개(같은 영문·점자가 여러 번): 예 {dup[0][0][:40]!r}")
    for i, r in enumerate(data, 2):
        for p, b in zip(r[1].split("\n"), r[2].split("\n")):
            plain = TYPEFORM_TAG.sub("", p)
            if re.search(r"[\d\\=+<>^_{}]", plain) or any(c in SCRIPT_CHARS for c in plain):
                continue  # 수식은 띄어쓰기 규칙이 달라 세지 않는다
            pw = [w for w in plain.split() if any(c.isalnum() for c in w)]
            bw = [w for w in b.split(BRAILLE_SPACE) if w]
            if len(bw) < len(pw):
                notes.append(f"점자 단어가 영문보다 {len(pw) - len(bw)}개 적음(사이트 불일치 의심) 행 {i}: {p[:60]!r}")
    if "(code switch)" in "".join(r[1] for r in data):
        notes.append("영문에 '(code switch)' 설명 표시가 있음: "
                     + ", ".join(str(i) for i, r in enumerate(data, 2) if "(code switch)" in r[1]) + "행")
    return results, notes


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--merged", default="outputs/3_rd/데이터 병합_v3.csv")
    ap.add_argument("--src", default="outputs/3_rd")
    args = ap.parse_args()
    try:
        results, notes = check(ROOT / args.merged, ROOT / args.src)
    except (FileNotFoundError, IndexError) as e:
        print(f"ERROR 검사를 할 수 없음: {type(e).__name__}: {e}")
        return 2
    for name, ok, detail in results:
        print(f"{'PASS' if ok else 'FAIL'} {name}" + ("" if ok else f"  {detail}"))
    for n in notes:
        print(f"NOTE {n}")
    passed = all(ok for _, ok, _ in results)
    print("RESULT", "PASS" if passed else "FAIL")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
