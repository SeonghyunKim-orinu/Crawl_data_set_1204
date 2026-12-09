"""v4 3단계: 엔진 비교, grade 1 선별, TSV 기록 (CLAUDE.md 1장 "Grade 행 규칙", 4장 "엔진", 5장).

uv run python -m scraper.engine_check --course C --unit N
종료 코드: 0=성공(항목 0개 포함), 1=입력 없음·엔진 없음·TSV로 쓸 수 없는 셀

- 엔진 출력은 비교에만 쓴다. TSV에는 사이트 점자(grade 2, site)와 엔진과 완전히 같은 규칙 grade 1만 쓴다.
- grade 2 행은 엔진과 달라도 그대로 둔다(수치만 기록).
"""

import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict

from scraper import grade1, paths, sentences, write
from scraper.paths import ROOT

ENGINE_VERSION = "5.10.1-beta"
BSP = "⠀"
HEADER = ["Section", "Print", "Braille", "Grade"]
READING = {"reading", "assessment"}


class Engine:
    def __init__(self):
        import ueb_braille
        from ueb_braille import NemethConverter, UEBConverter
        self.version = ueb_braille.__version__
        self.ueb, self.nemeth = UEBConverter(), NemethConverter()

    @staticmethod
    def norm(s: str) -> str:
        return s.replace(" ", BSP)  # 엔진은 단어 사이를 일반 공백으로 낸다(4장)

    def ueb_text(self, text: str, grade: int, latex: bool = False) -> str:
        kw = {"math_mode": "ueb_technical"} if latex else {}  # 없으면 $를 통화 기호로 바꾼다(1장 "LaTeX 표기")
        return "\n".join(self.norm(self.ueb.text_to_braille(l, grade=grade, **kw)) for l in text.split("\n"))

    def nemeth_tex(self, tex: str, switch: bool) -> str:
        return self.norm(self.nemeth.convert(tex, with_switch=switch))


def cells(s: str) -> int:
    return len(re.sub(f"[{BSP}\n]", "", s or ""))


def bwords(s: str) -> int:
    return len([w for w in re.split(f"[{BSP}\n]+", s or "") if w])


def similarity(a: str, b: str) -> float:
    """1 − (칸 단위 편집 거리 ÷ 긴 쪽 칸 수)."""
    if not a and not b:
        return 1.0
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return round(1 - prev[-1] / max(len(a), len(b)), 4)


def metrics(braille: str, engine: str | None) -> dict:
    if engine is None:
        return {"engine": None, "exact": None, "similarity": None, "len_braille": cells(braille) if braille else None,
                "len_engine": None, "words_match": None}
    return {"engine": engine, "exact": engine == braille, "similarity": similarity(braille, engine),
            "len_braille": cells(braille), "len_engine": cells(engine), "words_match": bwords(braille) == bwords(engine)}


def nemeth_parts(marked: str, braille: str) -> list[tuple[str, str, str]]:
    """[(kind, print 또는 TeX, 사이트 점자)]. ⠸⠩ … ⠸⠱ 사이가 수식(Nemeth 2022 Rule 4). 나눌 수 없으면 전체가 수식 하나(5장)."""
    parts = grade1.split_nemeth(marked, braille)
    if parts is not None:
        return parts
    tex = re.sub(r"(?<!\\)\$", "", marked).replace(r"\$", "$")
    return [("math", tex, braille)]


def compare_nemeth(eng: Engine, parts, grade: int) -> tuple[str, list[dict]]:
    """Nemeth 항목: 문장 부분은 UEBConverter, 수식 부분은 NemethConverter. (이어 붙인 엔진 결과, parts 기록).
    grade 1은 문장 부분만 규칙으로 만들고 수식 부분은 사이트 점자를 잇는다(1장). 그래서 grade 1의 이어 붙인 결과는
    수식 부분에 사이트 점자를 두고, 수식 부분의 Nemeth 엔진 결과는 parts에만 기록한다(선별은 문장 부분으로만)."""
    out, recs = [], []
    for kind, p, b in parts:
        if kind == "text":
            core = b.strip(BSP)
            if grade == 1:  # grade 1 기록은 규칙으로 만든 값과 엔진을 비교한다(사이트 점자는 grade 2)
                core = grade1.to_grade1(p.strip().replace(r"\$", "$")) or ""
            e = eng.ueb_text(p.strip().replace(r"\$", "$"), grade)
            lead, trail = b[:len(b) - len(b.lstrip(BSP))], b[len(b.rstrip(BSP)):]
            out.append(lead + e + trail)
            recs.append({"kind": "text", "braille": core, "engine": e, "exact": e == core, "similarity": similarity(core, e)})
        else:
            e = eng.nemeth_tex(p, switch=b.startswith("⠸⠩"))
            out.append(b if grade == 1 else e)
            recs.append({"kind": "math", "braille": b, "engine": e, "exact": e == b, "similarity": similarity(b, e)})
    return "".join(out), recs


def classify(eng: "Engine", item: dict, parts, nemeth: bool) -> str:
    """사이트 점자의 grade를 판별한다(사용자 결정 2026-12-08). 축약이 있으면 grade 2다(UEB Section 10).
    - site_page: 페이지가 비축약으로 표시됨(plan site_grade 1)
    - engine_g1: 사이트 점자 = 엔진 grade 1 → grade 1만
    - engine_g2: 사이트 점자 = 엔진 grade 2 → grade 2 + 규칙 grade 1
    - rule_g1: 엔진 grade 1과는 다르지만 규칙 비축약 점자와 같음. 엔진 grade 2와 같아도 축약이 없으므로 grade 1이다
      (사용자 결정 2026-12-09, 예: ‘ ↔ ⠠⠦, 엔진 grade 1은 ⠰⠠⠦)(예: 단독 b ↔ ⠃. grade 2라면 ⠰가 필요하다
      UEB 5.7.1, 비축약은 없어도 된다 UEB 2.5.5) → grade 1만
    - undetermined: 어느 쪽과도 다름 → 사이트 점자를 grade 2로 둔다(기존 결정 유지, 기록만)
    Nemeth는 문장 부분(⠸⠩ … ⠸⠱ 바깥)만으로 판별하고, 문장 부분이 없으면 undetermined.
    engine_g1 보강(사용자 결정 2026-12-08): 규칙 grade 1을 만들 수 있으면 규칙 결과도 사이트 점자와 같아야 한다.
    엔진 grade 1에는 축약 오류가 있어(They → ⠠⠹⠑⠽) 축약이 든 점자를 grade 1로 잘못 판별하지 않게 한다(UEB Section 10)."""
    b = item["braille"]
    if item["grade1_status"] == "site":
        return "site_page"
    if write.is_math_item(item.get("latex_status", "no_math"), b):
        return "math_g2"  # 수식 항목은 grade 2로 통일(사용자 결정 2026-12-09)
    try:
        if nemeth:
            texts = [(p.strip().replace(r"\$", "$"), bb.strip(BSP)) for kind, p, bb in parts if kind == "text"]
            if not texts:
                return "undetermined"
            sites = [bb for _, bb in texts]
            rules = [grade1.to_grade1(p) for p, _ in texts]
            if [eng.ueb_text(p, 1) for p, _ in texts] == sites and all(r is None or r == bb for r, bb in zip(rules, sites)):
                return "engine_g1"
            if rules == sites:
                return "rule_g1"
            if [eng.ueb_text(p, 2) for p, _ in texts] == sites:
                return "engine_g2"
            return "undetermined"
        rule_ok = item["grade1_status"] != "candidate" or item["grade1"] == b
        # 비축약 규칙이 넣지 않는 grade 1 기호(UEB 5.2~5.5)가 사이트 점자에 있으면 축약 점자 안에서 글자를 표시한 것이다
        # (UEB 5.1.1·5.7.1: 축약으로 잘못 읽히지 않게 한다). grade 1로 판별하지 않는다(사용자 결정 2026-12-09, m-CPBA ↔ ⠰⠍⠤…)
        if write.grade1_indicators(b) > write.grade1_indicators(grade1.to_grade1(item["print"]) or ""):
            rule_ok = False
        if eng.ueb_text(item["print"], 1) == b and rule_ok:
            return "engine_g1"
        if item["grade1_status"] == "candidate" and item["grade1"] == b:
            return "rule_g1"  # 규칙 비축약과 같으면 축약이 없다 → engine_g2보다 먼저 본다(사용자 결정 2026-12-09)
        if eng.ueb_text(item["print"], 2) == b:
            return "engine_g2"
    except Exception:
        pass
    if not nemeth and item["grade1_status"] == "candidate" and item["grade1"] == b:
        return "rule_g1"
    return "undetermined"


GRADE1_BASES = {"site_page", "engine_g1", "rule_g1"}


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--course", required=True)
    ap.add_argument("--unit", required=True)
    args = ap.parse_args()
    nemeth = args.course == "Nemeth"

    udir = paths.unit_dir(args.course, args.unit)
    tsv_path = paths.output_csv(args.course, args.unit)
    ec_path, sc_path = udir / "engine_check.jsonl", udir / "sentence_check.jsonl"
    for p in (tsv_path, ec_path, sc_path):
        p.unlink(missing_ok=True)  # 처음부터 다시 쓴다
    parsed_path, proc_path = udir / "parsed.jsonl", udir / "processed.jsonl"
    if not parsed_path.exists():
        print(f"FAIL parsed.jsonl 없음: {parsed_path.relative_to(ROOT)}")
        return 1
    parsed = [json.loads(l) for l in parsed_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    if not parsed:
        print("OK 항목 0개(parsed 0행): TSV를 만들지 않음")
        return 0
    if not proc_path.exists():
        print(f"FAIL processed.jsonl 없음: {proc_path.relative_to(ROOT)}")
        return 1
    processed = [json.loads(l) for l in proc_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    if not processed:
        print("OK 항목 0개(processed 0행, 모두 정책 제외): TSV를 만들지 않음")
        return 0
    try:
        eng = Engine()
    except Exception as e:
        print(f"FAIL 엔진을 불러올 수 없음: {type(e).__name__}: {e}")
        return 1
    if eng.version != ENGINE_VERSION:
        print(f"FAIL 엔진 버전이 다름: {eng.version} (기대 {ENGINE_VERSION})")
        return 1

    tsv, records, sentence_rows = [], [], []

    def safe(fn):
        try:
            return fn(), False
        except Exception:
            return None, True

    for n, item in enumerate(processed, 1):
        sec, b = item["section"], item["braille"]
        sym_notation = "text" if item["latex_status"] == "no_math" else "symbol"
        marked, parts = None, None
        if nemeth:
            cleaned = write.clean(parsed[item["split_from"] - 1], nemeth=True)
            marked = cleaned[0] if cleaned and item.get("split") != "split" else item["print"]
            if cleaned and item.get("split") == "split" and item.get("type") not in READING:
                # 문장마다 나눈 행(사용자 결정 2026-12-09)은 같은 분리를 다시 해 그 문장의 수식 표지를 찾는다
                lines = write.split_sentences(cleaned[0], cleaned[1])
                for m, bl in (zip(lines[0].split("\n"), lines[1].split("\n")) if lines else []):
                    if bl == b and write.plain_math(m) == item["print"]:
                        marked = m
                        break
            parts = nemeth_parts(marked, b)
        basis = classify(eng, item, parts, nemeth)
        site = basis in GRADE1_BASES  # 사이트 점자가 grade 1이면 grade 2 행 없이 grade 1 행만 둔다

        def compare(print_text, braille, grade, latex=False):
            """(엔진 결과, parts, 예외 여부)."""
            if nemeth:
                res, err = safe(lambda: compare_nemeth(eng, parts, grade))
                return (res[0], res[1], False) if res else (None, None, True)
            res, err = safe(lambda: eng.ueb_text(print_text, grade, latex))
            return res, None, err

        def add(print_text, braille, grade, notation, status, latex=False, line=True):
            engine_out, parts_rec, err = compare(print_text, braille, grade, latex)
            rec = {"line": None, "item": n, "section": sec, "print": print_text, "notation": notation, "grade": grade,
                   "braille": braille, **metrics(braille, engine_out), "status": status, "parts": parts_rec,
                   "grade_basis": basis, "engine_version": eng.version}
            if err:
                rec["engine_error"] = True
            if line:
                tsv.append([sec, print_text, braille, str(grade)])
                rec["line"] = len(tsv)
            records.append(rec)
            return rec

        # 기호 표기 grade 2 (사이트 점자)
        g2 = None
        if not site:
            g2 = add(item["print"], b, 2, sym_notation, "site")
        # 기호 표기 grade 1: 사이트 점자가 grade 1이면 그 점자 그대로, 아니면 후보가 엔진과 완전히 같을 때만(1장 "선별 기준")
        sym_g1 = False
        g1_braille = b if site else item["grade1"]
        if site:
            g2 = add(item["print"], b, 1, sym_notation, "site")  # 지문 보고서 2에는 이 행을 쓴다
            sym_g1 = True
        elif item["grade1_status"] == "candidate":
            cand = item["grade1"]
            if nemeth:
                # 문장 부분마다 엔진 grade 1과 같아야 한다(수식 부분은 사이트 점자라 기록만)
                text_parts = [(p, bb) for kind, p, bb in parts if kind == "text"]
                ok = bool(text_parts)
                for p, _ in text_parts:
                    rule, (eng_out, err) = grade1.to_grade1(p.strip().replace(r"\$", "$")), safe(
                        lambda p=p: eng.ueb_text(p.strip().replace(r"\$", "$"), 1))
                    ok = ok and not err and rule is not None and rule == eng_out
                engine_out, parts_rec, err = compare(item["print"], cand, 1)
            else:
                engine_out, parts_rec, err = compare(item["print"], cand, 1)
                ok = not err and engine_out == cand
            if ok:
                add(item["print"], cand, 1, sym_notation, "kept")
                sym_g1 = True
            else:
                rec = {"line": None, "item": n, "section": sec, "print": item["print"], "notation": sym_notation,
                       "grade": 1, "braille": cand, **metrics(cand, engine_out), "status": "g1_engine_mismatch",
                       "parts": parts_rec, "grade_basis": basis, "engine_version": eng.version}
                if err:
                    rec["engine_error"] = True
                records.append(rec)
        else:  # g1_unsupported, g1_unsplittable: 후보가 없다(수치 null)
            records.append({"line": None, "item": n, "section": sec, "print": item["print"], "notation": sym_notation,
                            "grade": 1, "braille": "", **metrics("", None), "status": item["grade1_status"],
                            "parts": None, "grade_basis": basis, "engine_version": eng.version})
        # LaTeX 표기 grade 2 → grade 1(기호 표기 grade 1이 있을 때만 같은 점자, kept_from_symbol)
        if item.get("print_latex"):
            if not site:
                add(item["print_latex"], b, 2, "latex", "site", latex=True)
            if sym_g1:
                add(item["print_latex"], g1_braille, 1, "latex", "kept_from_symbol", latex=True)

        if item.get("type") in READING and g2 is not None:
            sentence_rows.append((n, item, g2))

    # 보고서 2: 지문 기호 표기 grade 2 행 (문단별 문장 수 포함)
    by_para = defaultdict(list)
    for n, item, rec in sentence_rows:
        by_para[item["split_from"]].append((n, item, rec))
    sc = []
    for n, item, rec in sentence_rows:
        members = by_para[item["split_from"]]
        para_print = " ".join(m[1]["print"] for m in members)
        para_braille = BSP.join(m[1]["braille"] for m in members)
        engines = [m[2]["engine"] for m in members]
        para_engine = BSP.join(e for e in engines if e) if all(e is not None for e in engines) else None
        idx = [m[0] for m in members].index(n) + 1
        le, lb = rec["len_engine"], rec["len_braille"]
        sc.append({"line": rec["line"], "section": item["section"], "paragraph": item["split_from"], "sentence_index": idx,
                   "split": item.get("split") or None, "print": item["print"], "braille": item["braille"],
                   "engine": rec["engine"], "similarity": rec["similarity"], "len_braille": lb, "len_engine": le,
                   "len_ratio": round(lb / le, 4) if le else None, "words_match": rec["words_match"],
                   "en_sentences": sentences.print_sentence_count(para_print),
                   "br_sentences": sentences.braille_sentence_count(para_braille),
                   "engine_sentences": sentences.braille_sentence_count(para_engine) if para_engine is not None else None,
                   "engine_version": eng.version})

    # TSV: 셀 안 줄바꿈은 두 글자 \n. 탭이나, 뒤에 소문자가 오지 않는 \n 두 글자가 원래 값에 있으면 줄바꿈과 헷갈린다(1장)
    for r in tsv:
        for v in r:
            if "\t" in v or re.search(r"\\n(?![a-z])", v):
                print(f"FAIL 셀에 탭이나 줄바꿈과 헷갈리는 \\n 글자가 있어 TSV로 쓸 수 없음 - {v[:80]!r}")
                return 1
    tsv_path.parent.mkdir(parents=True, exist_ok=True)
    with open(tsv_path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter="\t", quoting=csv.QUOTE_NONE, quotechar=None, escapechar=None, lineterminator="\r\n")
        w.writerow(HEADER)
        w.writerows([v.replace("\n", r"\n") for v in r] for r in tsv)
    with open(ec_path, "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    if sc:
        with open(sc_path, "w", encoding="utf-8") as f:
            for r in sc:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")

    # 요약
    g = Counter(r[3] for r in tsv)
    print(f"OK engine={eng.version} tsv_rows={len(tsv)} grade2={g['2']} grade1={g['1']} -> {tsv_path.relative_to(ROOT)}")
    for key in sorted({(r["grade"], r["notation"]) for r in records if r["line"]}):
        rs = [r for r in records if r["line"] and (r["grade"], r["notation"]) == key and r["exact"] is not None]
        if rs:
            ex = sum(r["exact"] for r in rs) / len(rs)
            sim = sum(r["similarity"] for r in rs) / len(rs)
            print(f"  grade {key[0]} {key[1]:<6} rows={len(rs)} exact={ex:.1%} mean_sim={sim:.3f}")
    print(f"  grade basis: {dict(Counter(r['grade_basis'] for r in records if r['line'] and r['notation'] != 'latex' and (r['grade'] == 2 or r['status'] == 'site')))}")
    print(f"  grade1 selection: {dict(Counter(r['status'] for r in records if r['grade'] == 1 and r['notation'] != 'latex'))}")
    if sc:
        print(f"  sentences: rows={len(sc)} split={dict(Counter(s['split'] for s in sc))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
