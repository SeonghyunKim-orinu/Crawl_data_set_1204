"""v4 산출물 검사 A(형식)·B(정합성)와 참고 NOTE. braille-validator가 실행한다(CLAUDE.md 1·2·5장).

uv run python scripts/validate_csv.py --course C --unit N
종료 코드: 0=PASS, 1=FAIL, 2=검사 불가(입력 파일 없음·형식 깨짐).

검사 방법: processed.jsonl 항목마다 TSV에 나와야 할 행 묶음을 1장 "행 순서"대로 다시 만들고
(기호 grade 2 → 기호 grade 1 → LaTeX grade 2 → LaTeX grade 1), 실제 TSV와 차례로 맞춘다.
grade 1 행이 있는지는 TSV를 보고 정하고, 그 행이 engine_check.jsonl에서 선별 기준(kept·exact)을 지켰는지 본다.
C(출처 대조·누락)는 표본을 골라 사람이 판단하는 검사라 validator가 직접 한다.
"""

import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from scraper import paths  # noqa: E402  경로는 paths.py 한곳에서 정한다(v4)
from scraper.merge import decode_cell  # noqa: E402  셀 안 줄바꿈 읽기 규칙은 merge.py 한곳에서

HEADER = ["Section", "Print", "Braille", "Grade"]
BSP = "⠀"
QUOTES = "\"“”"
READING = {"reading", "assessment"}
G1_DROPPED = {"g1_engine_mismatch", "g1_unsupported", "g1_unsplittable"}
CURRENCY = re.compile(r"\$(?=[\d.,])")  # 통화 $5.00
TEX_CMD_SPACE = re.compile(r"\\[A-Za-z]+ ")  # 명령 뒤 TeX 문법 공백(\pi r)은 출력되지 않는다


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def read_tsv(path: Path) -> list[list[str]]:
    # 탭 구분·따옴표 처리 없음. 셀 안 줄바꿈은 두 글자 \n으로 적혀 있다(CLAUDE.md 1장 "파일 형식")
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [[decode_cell(v) for v in r] for r in csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)]


def squash(s: str) -> str:
    return re.sub(r"[\s⠀]", "", s)


def strip_brace_spaces(s: str) -> str:
    """TeX 중괄호 안의 공백을 제거한다. 중첩 중괄호도 처리한다.
    예: '{3 +}' -> '{3+}', '{- n}' -> '{-n}'. 렌더링에 영향을 주지 않는 공백이다."""
    result, depth = [], 0
    for c in s:
        if c == "{":
            depth += 1
            result.append(c)
        elif c == "}":
            depth = max(0, depth - 1)
            result.append(c)
        elif c == " " and depth > 0:
            pass  # 중괄호 안 공백 무시
        else:
            result.append(c)
    return "".join(result)


def kept_ok(e: dict, braille: str) -> bool:
    """선별된 grade 1(kept)이 기준을 지켰는지(CLAUDE.md 1장 "선별 기준").
    UEB: 엔진 grade 1 결과와 행 전체가 완전히 같다. Nemeth(parts 있음): 문장 부분이 모두 엔진과 같다
    (수식 부분은 사이트 점자를 그대로 이은 것이라 엔진 일치를 요구하지 않는다, Nemeth 2022 Rule 4)."""
    if e.get("exact") is True and e.get("engine") == braille:
        return True  # engine_check.py는 Nemeth grade 1의 수식 부분에 사이트 점자를 이으므로 보통 여기서 통과한다
    text = [p for p in (e.get("parts") or []) if p.get("kind") == "text"]
    return bool(text) and all(p.get("exact") is True for p in text)


def latex_outside_matches(latex: str, symbol: str) -> list[tuple[str, str]] | None:
    """LaTeX 행의 $ 밖 문장 부분이 기호 표기와 같으면 [(LaTeX 수식, 기호 수식), ...], 다르면 None(1장 "LaTeX 표기")."""
    parts = re.split(r"\$([^$]*)\$", latex)
    outside, maths = parts[0::2], parts[1::2]
    pattern = "(.+?)".join(re.escape(o) for o in outside)
    m = re.fullmatch(pattern, symbol, re.S)
    if not m or len(m.groups()) != len(maths):
        return None
    return list(zip(maths, m.groups()))


def expected_rows(item: dict, tsv: list[list[str]], pos: int, site_g1: bool = False) -> list[tuple[list[str], str, str, str]]:
    """항목 하나가 TSV의 pos 자리부터 차지해야 할 행: [(행, notation, grade, status)].
    grade 1 행은 TSV에 실제로 있을 때만 넣는다(선별 여부는 B11에서 engine_check로 확인).
    site_g1: engine-checker가 사이트 점자를 grade 1로 판별한 항목(사용자 결정 2026-12-08). grade 2 행 없이
    사이트 점자를 grade 1 행으로 쓴다(판별 근거는 B11-4에서 확인)."""
    sec, site = item["section"], item.get("grade1_status") == "site" or site_g1
    g1_site = item["braille"]
    sym_notation = "text" if item.get("latex_status", "no_math") == "no_math" else "symbol"
    rows = []

    def at(k):
        return tsv[k] if k < len(tsv) else None

    def block(print_, notation, g1_status):
        if not site:
            rows.append(([sec, print_, item["braille"], "2"], notation, "2", "site"))
        g1 = [sec, print_, g1_site if site else item.get("grade1", ""), "1"]
        if site or (item.get("grade1") and at(pos + len(rows)) == g1):
            rows.append((g1, notation, "1", g1_status))

    block(item["print"], sym_notation, "site" if site else "kept")
    if item.get("print_latex"):
        has_sym_g1 = any(g == "1" for _, _, g, _ in rows)
        if not site:
            rows.append(([sec, item["print_latex"], item["braille"], "2"], "latex", "2", "site"))
        if has_sym_g1:
            rows.append(([sec, item["print_latex"], g1_site if site else item["grade1"], "1"], "latex", "1", "kept_from_symbol"))
    return rows


def check(course: str, unit: str) -> tuple[list[tuple[str, bool, str]], list[str]]:
    tsv_path = paths.output_csv(course, unit)
    udir = paths.unit_dir(course, unit)
    results, notes = [], []

    def add(name, ok, detail=""):
        results.append((name, bool(ok), detail))

    parsed = read_jsonl(udir / "parsed.jsonl")
    proc_path = udir / "processed.jsonl"
    if not parsed or (proc_path.exists() and not read_jsonl(proc_path)):
        # 항목 0개 Unit: parsed가 비었거나(processed 없음), 모든 항목이 정책 제외되어 processed가 0행이다(CLAUDE.md 2장 관문 ④·⑤)
        log = read_jsonl(udir / "normalize_log.jsonl") if (udir / "normalize_log.jsonl").exists() else []
        excluded = {e["line"] for e in log if e.get("field") == "row"}
        leftovers = [p.name for p in (tsv_path, udir / "engine_check.jsonl") + (() if parsed else (proc_path,)) if p.exists()]
        add("빈 Unit: 항목이 0개라 TSV·엔진 기록이 없음(parsed 0행이거나 전부 정책 제외)",
            not leftovers and len(excluded) == len(parsed), f"남은 파일 {leftovers} / parsed {len(parsed)} / 제외 {len(excluded)}")
        return results, notes

    raw = tsv_path.read_bytes()
    rows = read_tsv(tsv_path)
    header, data = rows[0], rows[1:]
    processed = read_jsonl(udir / "processed.jsonl")
    engine = read_jsonl(udir / "engine_check.jsonl")
    sentence_path = udir / "sentence_check.jsonl"
    sentences = read_jsonl(sentence_path) if sentence_path.exists() else []
    log = read_jsonl(udir / "normalize_log.jsonl") if (udir / "normalize_log.jsonl").exists() else []
    plan = json.loads((udir / "plan.json").read_text(encoding="utf-8"))
    by_line = defaultdict(list)
    for e in engine:
        by_line[e.get("line")].append(e)

    # A. 형식
    add("A1 BOM", raw.startswith(b"\xef\xbb\xbf"))
    bad = [i for i, r in enumerate(data, 1) if len(r) != 4]
    add("A2 헤더 Section\\tPrint\\tBraille\\tGrade / 열 4개", header == HEADER and not bad, f"header={header} 행={bad[:5]}")
    if bad or header != HEADER:
        return results, notes  # 열이 틀리면 나머지 검사는 의미가 없다
    bad = [i for i, r in enumerate(data, 1) if not all(r) or r[3] not in ("1", "2")]
    add("A3 빈 셀 없음, Grade는 1·2", not bad, f"행={bad[:5]}")
    bad = [i for i, r in enumerate(data, 1) if not all(0x2800 <= ord(c) <= 0x28FF or c == "\n" for c in r[2])]
    add("A4 Braille은 점자 문자만", not bad, f"행={bad[:5]}")
    bad = [i for i, r in enumerate(data, 1) if any(v != v.strip() or "\r" in v for v in r) or r[2] != r[2].strip(BSP)]
    add("A5 셀 앞뒤 공백·\\r 없음, Braille 앞뒤 점자 공백 없음", not bad, f"행={bad[:5]}")
    bad = [i for i, r in enumerate(data, 1) if r[1].count("\n") != r[2].count("\n")]
    add("A6 Print/Braille 줄 수 같음", not bad, f"행={bad[:5]}")
    body = raw.split(b"\n")[:-1]
    add("A6-1 행 끝 CRLF", body and all(l.endswith(b"\r") for l in body) and raw.endswith(b"\r\n"))
    extra = sorted(p.name for p in tsv_path.parent.iterdir() if p.name != tsv_path.name)
    add("A6-2 Unit 폴더에 Chapter{N}.tsv 말고 다른 파일 없음", not extra, f"{extra}")

    # B. 행 재구성: processed 항목 → TSV 행 묶음
    # 사이트 점자를 grade 1로 판별한 항목: engine_check의 기호 표기 grade 1 site 행(TSV에 있는 것)
    site_g1_items = {e.get("item") for e in engine if e.get("line") is not None and str(e.get("grade")) == "1"
                     and e.get("notation") != "latex" and e.get("status") == "site"}
    built, pos, mismatch = [], 0, None  # built[i] = (item 번호, notation, grade, status), TSV 데이터 행 i+1
    for n, item in enumerate(processed, 1):
        want = expected_rows(item, data, pos, n in site_g1_items)
        got = data[pos:pos + len(want)]
        if [w[0] for w in want] != got and mismatch is None:
            k = next((j for j, (w, g) in enumerate(zip(want, got)) if w[0] != g), len(got))
            mismatch = f"processed {n}번 항목 / TSV {pos + k + 1}행: 기대 {want[k][0] if k < len(want) else None} / 실제 {got[k] if k < len(got) else None}"
        built += [(n, nt, g, st) for _, nt, g, st in want]
        pos += len(want)
    if pos != len(data) and mismatch is None:
        mismatch = f"TSV {len(data)}행 / processed로 만든 {pos}행"
    add("B8 TSV = processed 항목을 1장 행 순서(기호 g2→g1→LaTeX g2→g1)로 쓴 것", mismatch is None, mismatch or "")

    # A6-3~6-5: 표기별 Print 표지 (행의 표기는 $ 유무가 아니라 재구성한 notation으로 정한다)
    ok_map = mismatch is None
    if ok_map:
        a63, a64, a65 = [], [], []
        for i, (r, (n, nt, _, _)) in enumerate(zip(data, built), 1):
            item = processed[n - 1]
            if r"\$" in r[1] or re.search("[\x01-\x08\x10\x11]", r[1]):
                a63.append(i)
            elif nt != "latex" and re.search(r"\$(?![\d.,_])", r[1]):
                a63.append(i)  # 기호 표기에는 수식 구분자 $가 없다(통화 $숫자와 $____ 빈칸만 허용)
            if item.get("type") in READING and "\n" in r[1]:
                a64.append(i)
            if nt == "latex" and (r[1].count("$") % 2 or "$" not in r[1] or CURRENCY.search(item["print"])):
                a65.append(i)
        add("A6-3 Print에 내부 표지(\\$, 기호 표기의 $…$, 제어 문자)가 없음", not a63, f"행={a63[:5]}")
        add("A6-4 지문(reading·assessment) 행에 셀 안 \\n 없음", not a64, f"행={a64[:5]}")
        add("A6-5 LaTeX 행의 $ 짝이 맞고, 통화 $ 항목에는 LaTeX 행이 없음", not a65, f"행={a65[:5]}")

    # B7. 행 수(관문 ④·⑤)
    excluded = {e["line"] for e in log if e.get("field") == "row"}
    split_log = [e for e in log if e.get("reason") == "sentence_row_split"]
    split_paras = {p.get("split_from") for p in processed if p.get("split") == "split"}
    want_proc = len(parsed) - len(excluded) + len(split_log) - len(split_paras)
    add("B7-1 processed 행 수 = parsed − 제외 + 문장 분리 로그 − 나뉜 문단",
        len(processed) == want_proc,
        f"processed {len(processed)} / parsed {len(parsed)} − 제외 {len(excluded)} + 로그 {len(split_log)} − 문단 {len(split_paras)} = {want_proc}")
    non_site = [p for n, p in enumerate(processed, 1) if p.get("grade1_status") != "site" and n not in site_g1_items]
    kept_g1 = sum(1 for e in engine if e.get("grade") in (1, "1") and e.get("notation") in ("text", "symbol") and e.get("status") == "kept")
    n_site = len(processed) - len(non_site)
    sym_g1_items = {n for n, _, g, st in built if g == "1" and st in ("kept", "site")} if ok_map else set()
    counts = Counter((nt == "latex", g) for _, nt, g, _ in built) if ok_map else Counter()
    formulas = [
        ("기호 g2", counts[(False, "2")], len(non_site)),
        ("기호 g1", counts[(False, "1")], n_site + kept_g1),
        ("LaTeX g2", counts[(True, "2")], sum(1 for p in non_site if p.get("print_latex"))),
        ("LaTeX g1", counts[(True, "1")], sum(1 for n in sym_g1_items if processed[n - 1].get("print_latex"))),
    ]
    add("B7-2 TSV 행 수 = 관문 ⑤ 네 공식", ok_map and all(a == b for _, a, b in formulas),
        " / ".join(f"{k} TSV {a}·공식 {b}" for k, a, b in formulas))
    notes.append(f"COUNT TSV grade2 {sum(1 for r in data if r[3] == '2')} / grade1 {sum(1 for r in data if r[3] == '1')} / "
                 f"processed {len(processed)} / parsed {len(parsed)} / 제외 {len(excluded)} / "
                 f"문장 분리 +{len(split_log) - len(split_paras)} / plan 기대 {sum(p.get('expected_count') or 0 for p in plan['pages'])}")

    # B8-2. processed = parsed + 정제 로그(지문 문장 행은 문단 단위로 본다)
    cell_log = {(e["line"], e["field"]): e for e in log if e.get("field") in ("print", "braille") and e.get("reason") != "sentence_row_split"}
    split_after = {e["line"]: e for e in split_log}
    bad = []
    groups = defaultdict(list)
    for L, p in enumerate(processed, 1):
        src = p.get("split_from")
        if not isinstance(src, int) or not 1 <= src <= len(parsed) or src in excluded:
            bad.append(L)
            continue
        if p.get("split") == "split":
            groups[src].append((L, p))
            continue
        orig = parsed[src - 1]
        for field in ("print", "braille"):
            want = cell_log[(L, field)]["after"] if (L, field) in cell_log else orig[field]
            if p[field] != want:
                bad.append(L)
                break
    # 사용자 결정으로 뺀 지문 문장(field sentence, 사용자 결정 2026-12-08): 문단을 다시 이을 때 제자리(index)에 넣는다
    dropped = defaultdict(list)
    for e in log:
        if e.get("field") == "sentence" and e.get("reason") == "user_excluded_sentence":
            dropped[e["line"]].append(e)
    for src, members in groups.items():
        # 나눈 문장을 이으면 원래 문단(공백 차이만 허용), 새 행마다 로그의 after = 그 행 Print
        seq = [(p["print"], p["braille"]) for _, p in members]
        for e in sorted(dropped.get(src, []), key=lambda e: e["index"]):
            seq.insert(e["index"], (e["before"], e["braille"]))
        if (squash("".join(b for _, b in seq)) != squash(parsed[src - 1]["braille"])
                or any(split_after.get(L, {}).get("after") != p["print"] for L, p in members)
                or squash("".join(t for t, _ in seq)) != squash(split_after.get(members[0][0], {}).get("before", ""))):
            bad.append(members[0][0])
    add("B8-2 processed = parsed + normalize_log(지문 문장 행은 이으면 원래 문단)", not bad, f"processed 줄={bad[:5]}")

    # B9. 페이지별 항목 수·순서 = plan
    want = [(p["url"], p["expected_count"]) for p in plan["pages"] if p["expected_count"]]
    got_counts = Counter(i["source_url"] for i in parsed)
    got = [(u, got_counts[u]) for u in dict.fromkeys(i["source_url"] for i in parsed)]
    add("B9 페이지별 항목 수·순서 = plan", want == got, f"plan {want} / parsed {got}")

    # B10. 따옴표 수: parsed 줄마다 그 줄에서 나온 기호 표기 행들의 합
    if ok_map:
        q = Counter()
        for r, (n, nt, g, _) in zip(data, built):
            if nt != "latex" and g == built_first_grade(built, n):
                q[processed[n - 1].get("split_from")] += sum(r[1].count(c) for c in QUOTES)
        # 사용자 결정으로 뺀 지문 문장의 따옴표도 원래 문단 몫으로 센다(B8-2와 같다, 사용자 승인 2026-12-08)
        for src, es in dropped.items():
            q[src] += sum(e["before"].count(c) for e in es for c in QUOTES)
        bad = [s for s in {p.get("split_from") for p in processed}
               if not (isinstance(s, int) and 1 <= s <= len(parsed))
               or q[s] != sum(parsed[s - 1]["print"].count(c) for c in QUOTES)]
        add("B10 영문 따옴표 수 = 사이트 원문(parsed 줄 단위)", not bad, f"parsed 줄={sorted(bad)[:5]}")

    # B11. grade 1 선별과 LaTeX 표기
    if ok_map:
        b11, b112 = [], []
        for i, (r, (n, nt, g, st)) in enumerate(zip(data, built), 1):
            recs = by_line.get(i, [])
            e = recs[0] if len(recs) == 1 else {}
            if g == "1" and st == "kept" and not (e.get("status") == "kept" and kept_ok(e, r[2])):
                b11.append(i)
            if g == "1" and st in ("site", "kept_from_symbol") and e.get("status") != st:
                b11.append(i)
            if nt == "latex":
                pairs = latex_outside_matches(r[1], processed[n - 1]["print"])
                if pairs is None or any(
                        len(TEX_CMD_SPACE.sub(lambda m: m.group(0)[:-1], strip_brace_spaces(lx))) - len(lx.replace(" ", "")) > sym.count(" ")
                        for lx, sym in pairs):
                    b112.append(i)
        for n, item in enumerate(processed, 1):
            if item.get("grade1_status") == "candidate" and not any(b[0] == n and b[2] == "1" for b in built):
                if not any(e.get("line") is None and e.get("print") == item["print"] and e.get("status") == "g1_engine_mismatch" for e in engine):
                    b11.append(f"항목{n}")
            # 후보를 못 만드는 항목(수식 등)도 사이트 점자가 엔진 grade 1과 같으면(engine_g1) 사이트 점자 grade 1 행만 둔다
            # (CLAUDE.md 1장 "Grade 행 규칙", 사용자 결정 2026-12-08). 그 행의 근거는 B11-4가 확인한다
            if item.get("grade1_status") in ("g1_unsupported", "g1_unsplittable") and any(
                    b[0] == n and b[2] == "1" and b[3] not in ("site", "kept_from_symbol") for b in built):
                b11.append(f"항목{n}")
        add("B11 grade 1 행은 kept(엔진 완전 일치)·kept_from_symbol·site만, 못 넣은 후보는 사유가 기록됨", not b11, f"행={b11[:5]}")
        add("B11-2 LaTeX 행의 $ 밖 문장 = 기호 표기, 수식에 원문보다 많은 공백 없음(UEB 11.2.2)", not b112, f"행={b112[:5]}")
        # B11-4: 사이트 점자 grade 판별 근거(사용자 결정 2026-12-08). grade 1로 둔 사이트 점자는
        # 비축약 페이지(site_page)이거나, 엔진 grade 1과 같거나(engine_g1, exact), 규칙 비축약 점자와 같아야 한다(rule_g1).
        b114 = []
        for i, (r, (n, nt, g, st)) in enumerate(zip(data, built), 1):
            if g != "1" or st != "site" or nt == "latex":
                continue
            item, recs = processed[n - 1], by_line.get(i, [])
            e = recs[0] if len(recs) == 1 else {}
            basis = e.get("grade_basis")
            ok = (item.get("grade1_status") == "site" if basis == "site_page"
                  else e.get("exact") is True and (item.get("grade1_status") != "candidate"
                                                   or item.get("grade1") == item["braille"]) if basis == "engine_g1"
                  else item.get("grade1_status") == "candidate" and item.get("grade1") == item["braille"] if basis == "rule_g1"
                  else False)
            if not ok or (basis != "site_page" and item.get("grade1_status") == "site"):
                b114.append(i)
        add("B11-4 사이트 점자를 grade 1로 둔 행은 판별 근거(site_page·engine_g1·rule_g1)가 맞음", not b114, f"행={b114[:5]}")
        bad = [n for n, p in enumerate(processed, 1)
               if bool(p.get("print_latex")) != (p.get("latex_status") == "ok")]
        add("B11-3 print_latex는 latex_status가 ok일 때만 있음", not bad, f"processed 줄={bad[:5]}")

    # B12. 엔진 기록 빠짐 없음
    if ok_map:
        bad = []
        for i, (r, (n, nt, g, st)) in enumerate(zip(data, built), 1):
            recs = by_line.get(i, [])
            if len(recs) != 1:
                bad.append(i)
                continue
            e = recs[0]
            if (e.get("print") != r[1] or e.get("braille") != r[2] or str(e.get("grade")) != g
                    or e.get("notation") != nt or e.get("status") != st):
                bad.append(i)
        extra_lines = [k for k in by_line if k is not None and not (isinstance(k, int) and 1 <= k <= len(data))]
        dropped = by_line.get(None, [])
        want_dropped = sum(1 for n, p in enumerate(processed, 1)
                           if p.get("grade1_status") in ("candidate", "g1_unsupported", "g1_unsplittable")
                           and not any(b[0] == n and b[2] == "1" for b in built))
        bad_status = [e.get("print", "")[:30] for e in dropped if e.get("status") not in G1_DROPPED]
        add("B12-1 engine_check = TSV 모든 행(표기·grade·status 일치) + 넣지 않은 grade 1 후보",
            not bad and not extra_lines and len(dropped) == want_dropped and not bad_status,
            f"어긋난 TSV 행={bad[:5]} / 범위 밖 line={extra_lines[:5]} / 후보 기록 {len(dropped)}·기대 {want_dropped} / 사유 이상 {bad_status[:3]}")
        want_lines = [i for i, (n, nt, g, _) in enumerate(built, 1)
                      if processed[n - 1].get("type") in READING and nt != "latex"
                      and g == built_first_grade(built, n)]  # 기호 표기 첫 행(grade 2, 사이트 grade 1 항목은 grade 1)
        got_lines = [s.get("line") for s in sentences]
        bad = [s.get("line") for s in sentences
               if isinstance(s.get("line"), int) and 1 <= s["line"] <= len(built)
               and s.get("split") != (processed[built[s["line"] - 1][0] - 1].get("split") or None)]
        add("B12-2 sentence_check = 지문 기호 표기 사이트 점자 행 전부(split 값 일치)", got_lines == want_lines and not bad,
            f"기록 {len(got_lines)}행·기대 {len(want_lines)}행 / split 불일치 행={bad[:5]}")

    # D. 참고(FAIL 아님)
    unsplit = sum(1 for p in processed if p.get("split") == "unsplit")
    if unsplit:
        notes.append(f"나누지 못한 지문 문단(unsplit) {unsplit}개")
    low = sorted((e for e in engine if e.get("line") and str(e.get("grade")) == "2" and e.get("notation") != "latex"
                  and isinstance(e.get("similarity"), (int, float))), key=lambda e: e["similarity"])[:5]
    for e in low:
        notes.append(f"grade 2 엔진 유사도 하위 행 {e['line']} ({e['similarity']:.2f}): {e['print'][:50]!r}")
    for s in sorted((s for s in sentences if isinstance(s.get("similarity"), (int, float))), key=lambda s: s["similarity"])[:5]:
        notes.append(f"지문 문장 유사도 하위 행 {s['line']} ({s['similarity']:.2f}): {s['print'][:50]!r}")
    errors = [e.get("line") for e in engine if e.get("engine_error")]
    if errors:
        notes.append(f"엔진 예외(engine_error) {len(errors)}건: line {errors[:5]}")
    dup = [k for k, c in Counter((r[1], r[2], r[3]) for r in data).items() if c > 1]
    if dup:
        notes.append(f"중복 행 {len(dup)}개(보고만 한다): 예 {dup[0][0][:40]!r}")
    notes += suspects(data)
    return results, notes


def built_first_grade(built: list, n: int) -> str:
    """항목 n의 첫 행 grade(기호 표기 grade 2, site 항목은 grade 1). 따옴표는 첫 행만 센다."""
    return next(g for m, _, g, _ in built if m == n)


def suspects(data: list[list[str]]) -> list[str]:
    """사이트 불일치 의심 줄(FAIL 아님): grade 2 행에서 점자 단어 수가 영문 단어 수보다 적은 줄(M22).
    숫자·수식이 든 줄과 문장부호만 있는 영문 토큰(. . . —)은 세지 않는다."""
    out = []
    for i, r in enumerate(data, 1):
        if r[3] != "2":
            continue
        for p, b in zip(r[1].split("\n"), r[2].split("\n")):
            if re.search(r"[\d$\\]", p):
                continue
            pw = [w for w in p.split() if any(c.isalnum() for c in w)]
            bw = [w for w in b.split(BSP) if w]
            if len(bw) < len(pw):
                out.append(f"점자 단어가 영문보다 {len(pw) - len(bw)}개 적음(사이트 불일치 의심) 행 {i}: {p[:60]!r}")
    return out


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # 윈도우 콘솔(cp949)에서도 한글·점자 출력이 깨지지 않게
    ap = argparse.ArgumentParser()
    ap.add_argument("--course", required=True)
    ap.add_argument("--unit", required=True)
    args = ap.parse_args()
    try:
        results, notes = check(args.course, args.unit)
    except (FileNotFoundError, KeyError, json.JSONDecodeError, IndexError, StopIteration) as e:
        print(f"ERROR 검사를 할 수 없음: {type(e).__name__}: {e}")
        return 2
    for name, ok, detail in results:
        print(f"{'PASS' if ok else 'FAIL'} {name}" + ("" if ok else f"  {detail}"))
    for note in notes:
        print(f"NOTE {note}")
    passed = all(ok for _, ok, _ in results)
    print("RESULT", "PASS" if passed else "FAIL")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
