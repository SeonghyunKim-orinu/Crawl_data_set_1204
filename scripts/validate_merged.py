"""v4 병합 CSV 검증: 형식, 병합 정합성(Unit별 파일과 같은지), 출처 대조(data/raw_v4에 있는지), 규칙 준수.

uv run python scripts/validate_merged.py [--merged "outputs/4_th/데이터 병합_v4.csv"] [--src outputs/4_th]
종료 코드: 0=PASS, 1=FAIL, 2=검사 불가. FAIL 아닌 참고 사항은 NOTE로 출력한다.

행마다 표기(text·symbol·latex)와 grade·status는 Unit별 engine_check.jsonl의 line으로 정한다($ 유무로 정하지 않는다:
통화 $가 든 기호 표기 행이 있다. CLAUDE.md 1장 "LaTeX 표기"). 병합본이 Unit별 파일을 이은 것과 같을 때(B1)만
행과 기록을 맞출 수 있으므로, B1이 실패하면 C·D를 하지 않는다.
"""

import argparse
import csv
import html
import json
import re
import sys
from collections import Counter
from pathlib import Path

from bs4 import BeautifulSoup

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from scraper import paths  # noqa: E402  v4 경로(outputs/4_th, data/interim_v4, data/raw_v4)
from scraper.paths import ROOT  # noqa: E402
from scraper.merge import CELL_NL, decode_cell  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_csv import kept_ok  # noqa: E402  grade 1 선별 기준은 Unit 검증과 같은 함수로 본다
from scraper.pages import TYPEFORM_TAGS  # noqa: E402

HEADER = ["Section", "Print", "Braille", "Grade"]
BRAILLE_SPACE = "⠀"
# 1장 규칙상 남으면 안 되는 것
TEX_SYMBOL_CMDS = re.compile(r"\\(times|div|cdot|pm|mp|leq?|geq?|neq?|approx|infty|pi|angle|triangle|cup|cap|in|notin|"
                             r"subset|supset|perp|parallel|cong|rightarrow|leftarrow|circ|lbrack|rbrack)(?![A-Za-z])")
CONTRACTION_MARK = re.compile(r"[A-Za-z]*\([a-z]{1,3}\)[A-Za-z]*")  # (ch)ur(ch), p(ar)k(ed)
DICTATION_CUE = re.compile(r"\((comma|period|question mark|exclamation point|colon|semicolon)\)", re.I)
TYPEFORM_TAG = re.compile(r"</?([biu])>")
GRADE1_STATUS = {"kept", "kept_from_symbol", "site"}
SCRIPT_CHARS = "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁿⁱ₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎"


def read_rows(path: Path) -> list[list[str]]:
    with open(path, encoding="utf-8-sig", newline="") as f:
        if path.suffix == ".tsv":
            return [[decode_cell(v) for v in r] for r in csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)]
        return list(csv.reader(f))


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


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
    """과정별 (점자 대조 문자열, 영문 대조 문자열). 문제·채점·보기별 채점·펼친 화면(reveal_) HTML 전부(4장 캐시 규칙)."""
    out = {}
    for course, prefix in course_dirs.items():
        braille, text = [], []
        for p in sorted(paths.RAW.glob(f"*{prefix}_*.html")):
            if not p.name.startswith((prefix + "_", f"answers_{prefix}_", f"reveal_{prefix}_")):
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
    bad = [i for i, r in enumerate(data, 2) if len(r) != 4]
    add("A2 헤더 Section,Print,Braille,Grade / 열 4개", header != HEADER or bad, f"header={header} 행={bad[:5]}")
    data = [r for r in data if len(r) == 4]
    bad = [i for i, r in enumerate(data, 2) if not all(r) or r[3] not in ("1", "2")]
    add("A3 빈 셀 없음, Grade는 1·2", bad, f"행={bad[:5]}")
    bad = [i for i, r in enumerate(data, 2) if not all(0x2800 <= ord(c) <= 0x28FF or c == "\n" for c in r[2])]
    add("A4 Braille은 점자 문자만", bad, f"행={bad[:5]}")
    bad = [i for i, r in enumerate(data, 2) if any(v != v.strip() for v in r) or r[2] != r[2].strip(BRAILLE_SPACE)]
    add("A5 셀 앞뒤 공백 없음", bad, f"행={bad[:5]}")
    bad = [i for i, r in enumerate(data, 2) if r[1].count("\n") != r[2].count("\n")]
    add("A6 Print/Braille 줄 수 같음", bad, f"행={bad[:5]}")
    bad = [i for i, r in enumerate(data, 2) if CELL_NL.search(r[1]) or CELL_NL.search(r[2]) or "\r" in r[1] + r[2] or "\t" in r[1] + r[2]]
    add("A7 셀에 줄바꿈 표기 \\n(TeX 명령 \\neq 등 제외)·CR·탭 없음", bad, f"행={bad[:5]}")
    bad = [i for i, r in enumerate(data, 2) if re.search("[⠀-⣿]", r[1]) or re.search("[A-Za-z]", r[2])]
    add("A8 열이 바뀐 행 없음(Print에 점자, Braille에 영문)", bad, f"행={bad[:5]}")

    # B. 병합 정합성
    files = unit_files(src)
    expected, meta, no_record = [], [], []
    for course, unit, p in files:
        part = read_rows(p)[1:]
        expected += part
        ec = paths.unit_dir(course, unit) / "engine_check.jsonl"
        recs = {e["line"]: e for e in read_jsonl(ec) if e.get("line")} if ec.exists() else {}
        for k in range(1, len(part) + 1):
            if k not in recs:
                no_record.append(f"{course} {unit} {k}행")
            meta.append((course, recs.get(k, {})))
    add("B1 병합 = Unit별 파일을 targets.csv 순서로 이은 것", data != expected,
        f"병합 {len(data)}행 / Unit별 {len(expected)}행 / 첫 차이 행 "
        f"{next((i for i, (a, b) in enumerate(zip(data, expected), 2) if a != b), '길이')}")
    add("B2 모든 행에 Unit별 engine_check.jsonl 기록이 있음", no_record, f"{no_record[:5]} (총 {len(no_record)})")
    sections = {r[0] for r in data}
    notes.append(f"Unit 파일 {len(files)}개, 행 {len(data)}(grade 2 {sum(r[3] == '2' for r in data)} / "
                 f"grade 1 {sum(r[3] == '1' for r in data)}), Section {len(sections)}개")
    if data != expected:
        notes.append("B1이 실패해 행과 엔진 기록을 맞출 수 없으므로 C·D 검사를 하지 않았다")
        return results, notes
    notation = [m[1].get("notation") for m in meta]
    status = [m[1].get("status") for m in meta]

    # C. 출처 대조: 점자는 사이트 원본에 그대로 있어야 하고, 영문 글자는 원본 영문에 있어야 한다
    prefix = {"UEB_Foundation": "uebliterary", "UEB_Foundation_Assessments": "uebfa",
              "UEB_Advanced": "uebadvanced", "Nemeth": "nemeth"}
    sources = course_sources({c: prefix[c] for c in {c for c, _, _ in files}})
    miss_b, miss_p = [], []
    for i, (r, (course, _), nt, st) in enumerate(zip(data, meta, notation, status), 2):
        sb, sp = sources[course]
        # 규칙으로 만든 grade 1(kept·kept_from_symbol)은 사이트에 없다. 사이트 점자(status site)만 대조한다
        for line in (r[2].split("\n") if st == "site" else []):
            # 표 칸을 이어 붙인 문장(3장 "표")은 원본에 이어진 문자열이 없으므로 점자 단어마다 원본에 있는지 본다
            if squash(line) not in sb and not all(w in sb for w in line.split(BRAILLE_SPACE) if w):
                miss_b.append(i)
                break
        for line in (r[1].split("\n") if nt != "latex" else []):  # LaTeX 표기는 기호 표기 행으로 대조한다
            plain = TYPEFORM_TAG.sub("", line)
            if "\\" in plain or any(c in SCRIPT_CHARS for c in plain):
                continue  # TeX·첨자 문자로 바꾼 수식은 글자 대조를 하지 않는다
            if letters(plain) and letters(plain) not in sp:
                miss_p.append(i)
                break
    add("C1 사이트 점자(status site)가 사이트 원본(data/raw_v4)에 있음", miss_b, f"행={miss_b[:10]} (총 {len(miss_b)})")
    add("C2 Print 글자가 사이트 원본에 있음(LaTeX 표기·수식 줄 제외)", miss_p, f"행={miss_p[:10]} (총 {len(miss_p)})")

    # D. 규칙 준수(CLAUDE.md 1장)
    bad = [i for i, (r, nt) in enumerate(zip(data, notation), 2)
           if (nt != "latex" and re.search(r"\$(?![\d.,_])", r[1])) or (nt == "latex" and (r[1].count("$") % 2 or "$" not in r[1]))
           or "\\$" in r[1]]
    add("D1 기호 표기에 수식 구분자 $ 없음(통화 $숫자와 $____ 빈칸 허용), LaTeX 표기는 $…$ 짝이 맞음, 내부 표지 \\$ 없음", bad, f"행={bad[:5]}")
    bad = [i for i, r in enumerate(data, 2) if re.search("[\x00-\x08\x0b\x0c\x0e-\x1f︎️]", r[1])]
    add("D2 내부 표지·보이지 않는 문자 없음", bad, f"행={bad[:5]}")
    bad = [i for i, (r, nt) in enumerate(zip(data, notation), 2) if nt != "latex" and TEX_SYMBOL_CMDS.search(r[1])]
    add("D3 기호 표기의 기호 명령은 문자로(\\times \\cdot 등 없음)", bad, f"행={bad[:5]}")
    bad = [i for i, r in enumerate(data, 2) if re.search(r"&[A-Za-z]+;|&#\d+;", r[1])]
    add("D4 HTML 문자 이름 없음(&xutri; 등)", bad, f"행={bad[:5]}")
    bad = [i for i, r in enumerate(data, 2)
           if any(CONTRACTION_MARK.fullmatch(w.strip(".,!?;:\"'")) for w in r[1].split())
           and "⠐⠣" not in r[2] and "⠷" not in r[2]]  # 점자에 괄호(UEB ⠐⠣, Nemeth ⠷)가 있으면 실제 괄호
    add("D5 축약 위치 괄호 없음((ch)ur(ch))", bad, f"행={bad[:5]}")
    bad = [i for i, r in enumerate(data, 2) if DICTATION_CUE.search(r[1])]
    add("D6 받아쓰기 낭독 표시 없음((comma))", bad, f"행={bad[:5]}")
    # 영단어 하나 ↔ 점자 1칸은 단독 wordsign(UEB 10.1)이라 grade 2 행이어야 한다(사용자 결정 2026-12-09, 알파벳 글자는 예외)
    bad = [i for i, r in enumerate(data, 2)
           if re.fullmatch(r"[\"'“‘(]*[A-Za-z][A-Za-z'’-]+[.!?,:;\"'”’)]*", r[1].strip()) and len(squash(r[2])) <= 1
           and r[3] != "2"]
    add("D7 점자 1칸 단어는 grade 2 행(알파벳 글자는 예외)", bad, f"행={bad[:5]}")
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
    bad = [i for i, (r, (_, e)) in enumerate(zip(data, meta), 2)
           if (r[3] == "1" and (e.get("status") not in GRADE1_STATUS or (e.get("status") == "kept" and not kept_ok(e, r[2]))))
           or (r[3] == "2" and e.get("status") != "site") or str(e.get("grade")) != r[3] or e.get("braille") != r[2]]
    add("D9 grade 1 행은 kept(엔진 완전 일치)·kept_from_symbol·site만, grade 2 행은 사이트 점자(site)", bad, f"행={bad[:5]}")
    # 사용자 규칙(2026-12-09): grade 2는 축약을 쓰므로(UEB Section 10) 같은 항목의 grade 1보다 항상 짧다(칸 수, ⠀·줄바꿈 제외).
    # 같은 항목의 묶음은 grade 2 행 바로 다음 grade 1 행이다(1장 "행 순서")
    def n_cells(b):
        return len(b.replace(BRAILLE_SPACE, "").replace("\n", ""))
    bad = [i for i, (prev, r, (_, ep), (_, e)) in enumerate(zip(data, data[1:], meta, meta[1:]), 3)
           if prev[3] == "2" and r[3] == "1" and prev[1] == r[1] and ep.get("item") is not None and ep.get("item") == e.get("item")
           and n_cells(prev[2]) >= n_cells(r[2])]
    add("D10 grade 2 행은 같은 항목의 grade 1 행보다 짧음(축약, 사용자 규칙 2026-12-09)", bad, f"행={bad[:5]}")

    # E. 참고(FAIL 아님)
    dup = [k for k, n in Counter((r[1], r[2]) for r in data).items() if n > 1]
    if dup:
        notes.append(f"중복 쌍 {len(dup)}개(같은 영문·점자가 여러 번): 예 {dup[0][0][:40]!r}")
    for i, r in enumerate(data, 2):
        if r[3] != "2":
            continue
        for p, b in zip(r[1].split("\n"), r[2].split("\n")):
            plain = TYPEFORM_TAG.sub("", p)
            if re.search(r"[\d\\=+<>^_{}$]", plain) or any(c in SCRIPT_CHARS for c in plain):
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
    ap.add_argument("--merged", default="outputs/4_th/데이터 병합_v4.csv")
    ap.add_argument("--src", default="outputs/4_th")
    args = ap.parse_args()
    try:
        results, notes = check(ROOT / args.merged, ROOT / args.src)
    except (FileNotFoundError, IndexError, KeyError, json.JSONDecodeError) as e:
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
