"""v4 Unit 검증(scripts/validate_csv.py)을 작은 가짜 Unit으로 확인한다. 네트워크·엔진 없음."""

import csv
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import validate_csv  # noqa: E402
from scraper import paths  # noqa: E402

SEC = "Unit 4 Practice"
FLOOR = "⠋⠇⠕⠕⠗⠀⠼⠁⠓"
DIV = "⠼⠊⠐⠌⠼⠉⠀⠐⠶⠀⠼⠉"
RAN, SAT = "⠠⠊⠀⠗⠁⠝⠲", "⠠⠓⠑⠀⠎⠁⠞⠲"
HEY = "⠦⠠⠓⠑⠽⠂⠴⠀⠓⠑⠀⠎⠁⠊⠙⠲"


def item(print_, braille, **kw):
    base = {"section": SEC, "print": print_, "print_latex": "", "latex_status": "no_math", "braille": braille,
            "grade1": braille, "grade1_status": "candidate", "source_url": "/a", "type": "lesson",
            "site_grade": 2, "split_from": None, "split": ""}
    return base | kw


def build(tmp_path, monkeypatch, latex="$9\\div3 = 3$", div_site_g1=False):
    monkeypatch.setattr(paths, "OUTPUTS", tmp_path / "out")
    monkeypatch.setattr(paths, "INTERIM", tmp_path / "interim")
    udir = paths.unit_dir("C", "1")
    udir.mkdir(parents=True)
    parsed = [{"section": SEC, "print": p, "braille": b, "source_url": "/a", "type": t, "site_grade": 2}
              for p, b, t in [("floor 18", FLOOR, "lesson"), ("9÷3 = 3", DIV, "lesson"),
                              ("I ran. He sat.", RAN + "⠀" + SAT, "reading"), ("you", "⠽", "lesson"),
                              ('"Hey," he said.', HEY, "lesson")]]
    processed = [
        item("floor 18", FLOOR, split_from=1),
        item("9÷3 = 3", DIV, print_latex=latex, latex_status="ok", split_from=2,
             **({"grade1": "", "grade1_status": "g1_unsupported"} if div_site_g1 else {})),
        item("I ran.", RAN, type="reading", split_from=3, split="split"),
        item("He sat.", SAT, type="reading", split_from=3, split="split"),
        item('"Hey," he said.', HEY, split_from=5),
    ]
    log = [{"line": 4, "field": "row", "before": "you", "after": "", "reason": "excluded_single_cell_word"},
           {"line": 3, "field": "print", "before": "I ran. He sat.", "after": "I ran.", "reason": "sentence_row_split"},
           {"line": 4, "field": "print", "before": "I ran. He sat.", "after": "He sat.", "reason": "sentence_row_split"}]
    # (Print, Braille, Grade, notation, status)
    rows = [("floor 18", FLOOR, "2", "text", "site"), ("floor 18", FLOOR, "1", "text", "kept"),
            *([("9÷3 = 3", DIV, "1", "symbol", "site"), (latex, DIV, "1", "latex", "kept_from_symbol")] if div_site_g1 else
              [("9÷3 = 3", DIV, "2", "symbol", "site"), ("9÷3 = 3", DIV, "1", "symbol", "kept"),
               (latex, DIV, "2", "latex", "site"), (latex, DIV, "1", "latex", "kept_from_symbol")]),
            ("I ran.", RAN, "2", "text", "site"), ("I ran.", RAN, "1", "text", "kept"),
            ("He sat.", SAT, "2", "text", "site"), ("He sat.", SAT, "1", "text", "kept"),
            ('"Hey," he said.', HEY, "2", "text", "site")]
    engine = [{"line": i, "section": SEC, "print": p, "notation": nt, "grade": int(g), "braille": b, "engine": b,
               "exact": True, "similarity": 1.0, "status": st,
               **({"grade_basis": "engine_g1", "item": 2} if div_site_g1 and p in ("9÷3 = 3", latex) else {})}
              for i, (p, b, g, nt, st) in enumerate(rows, 1)]
    engine.append({"line": None, "section": SEC, "print": '"Hey," he said.', "notation": "text", "grade": 1,
                   "braille": HEY, "engine": "⠦⠠⠓⠑⠽⠂⠴", "exact": False, "similarity": 0.5, "status": "g1_engine_mismatch"})
    s0 = 5 if div_site_g1 else 7  # 9÷3 행이 4개에서 2개로 줄면 지문 행 번호가 2씩 당겨진다
    sentences = [{"line": s0, "split": "split", "print": "I ran.", "similarity": 1.0},
                 {"line": s0 + 2, "split": "split", "print": "He sat.", "similarity": 1.0}]
    plan = {"status": "ready", "pages": [{"url": "/a", "expected_count": 5}]}

    def dump(name, recs):
        (udir / name).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs), encoding="utf-8")

    dump("parsed.jsonl", parsed)
    dump("processed.jsonl", processed)
    dump("normalize_log.jsonl", log)
    dump("engine_check.jsonl", engine)
    dump("sentence_check.jsonl", sentences)
    (udir / "plan.json").write_text(json.dumps(plan), encoding="utf-8")
    tsv = paths.output_csv("C", "1")
    tsv.parent.mkdir(parents=True)
    with open(tsv, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter="\t", quoting=csv.QUOTE_NONE, quotechar=None, escapechar=None, lineterminator="\r\n")
        w.writerows([["Section", "Print", "Braille", "Grade"], *[[SEC, p, b, g] for p, b, g, _, _ in rows]])
    return udir, tsv


def failed(results):
    return [name for name, ok, _ in results if not ok]


def test_valid_unit_passes(tmp_path, monkeypatch):
    build(tmp_path, monkeypatch)
    results, notes = validate_csv.check("C", "1")
    assert failed(results) == []
    assert any(n.startswith("COUNT TSV grade2 6 / grade1 5") for n in notes)


def test_engine_g1_math_item_without_candidate_passes(tmp_path, monkeypatch):
    # 수식 항목은 규칙 후보를 못 만들어도(g1_unsupported) 사이트 점자가 엔진 grade 1과 같으면
    # 사이트 점자 grade 1 행만 둔다(CLAUDE.md 1장 "Grade 행 규칙", 사용자 결정 2026-12-08)
    build(tmp_path, monkeypatch, div_site_g1=True)
    assert failed(validate_csv.check("C", "1")[0]) == []


def test_unkept_grade1_row_fails(tmp_path, monkeypatch):
    udir, _ = build(tmp_path, monkeypatch)
    recs = [json.loads(l) for l in (udir / "engine_check.jsonl").read_text(encoding="utf-8").splitlines()]
    recs[1]["status"], recs[1]["exact"] = "g1_engine_mismatch", False  # TSV 2행(grade 1)이 선별되지 않은 후보
    (udir / "engine_check.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs), encoding="utf-8")
    bad = failed(validate_csv.check("C", "1")[0])
    assert any(n.startswith("B11 ") for n in bad) and any(n.startswith("B12-1") for n in bad)


def test_latex_extra_space_fails(tmp_path, monkeypatch):
    build(tmp_path, monkeypatch, latex="$9 \\div 3 = 3$")  # 원문 9÷3에 없는 공백(UEB 11.2.2)
    assert any(n.startswith("B11-2") for n in failed(validate_csv.check("C", "1")[0]))


def test_missing_engine_record_fails(tmp_path, monkeypatch):
    udir, _ = build(tmp_path, monkeypatch)
    lines = (udir / "engine_check.jsonl").read_text(encoding="utf-8").splitlines()
    (udir / "engine_check.jsonl").write_text("\n".join(lines[1:]) + "\n", encoding="utf-8")
    assert any(n.startswith("B12-1") for n in failed(validate_csv.check("C", "1")[0]))


def test_tsv_row_order_fails(tmp_path, monkeypatch):
    _, tsv = build(tmp_path, monkeypatch)
    lines = tsv.read_bytes().split(b"\r\n")
    lines[1], lines[2] = lines[2], lines[1]  # grade 1 행이 grade 2 행보다 앞
    tsv.write_bytes(b"\r\n".join(lines))
    assert any(n.startswith("B8 ") for n in failed(validate_csv.check("C", "1")[0]))


def test_empty_unit_passes(tmp_path, monkeypatch):
    monkeypatch.setattr(paths, "OUTPUTS", tmp_path / "out")
    monkeypatch.setattr(paths, "INTERIM", tmp_path / "interim")
    udir = paths.unit_dir("C", "2")
    udir.mkdir(parents=True)
    (udir / "parsed.jsonl").write_text("", encoding="utf-8")
    assert failed(validate_csv.check("C", "2")[0]) == []


@pytest.mark.parametrize("latex,symbol,ok", [
    ("$9\\div3 = 3$", "9÷3 = 3", True),
    ("It is $90^\\circ$ outside.", "It is 90° outside.", True),
    ("It is $90^\\circ$ outside!", "It is 90° outside.", False),
])
def test_latex_outside_matches(latex, symbol, ok):
    assert (validate_csv.latex_outside_matches(latex, symbol) is not None) == ok


def merged_setup(tmp_path, monkeypatch):
    """가짜 Unit을 UEB_Foundation 1로 보고 병합본과 사이트 원본(data/raw_v4 대신 tmp)을 만든다."""
    import validate_merged

    udir, tsv = build(tmp_path, monkeypatch)
    monkeypatch.setattr(paths, "RAW", tmp_path / "raw")
    paths.RAW.mkdir()
    page = '<div id="content">floor 18 9÷3 = 3 I ran. He sat. "Hey," he said.</div>' + FLOOR + DIV + RAN + "⠀" + SAT + HEY
    (paths.RAW / "uebliterary_a.html").write_text(page, encoding="utf-8")
    monkeypatch.setattr(validate_merged, "unit_files", lambda src: [("UEB_Foundation", "1", tsv)])
    monkeypatch.setattr(paths, "unit_dir", lambda course, unit: udir)
    merged = tmp_path / "merged.csv"
    with open(merged, "w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows(validate_merged.read_rows(tsv))
    return validate_merged, merged


def test_merged_valid_passes(tmp_path, monkeypatch):
    vm, merged = merged_setup(tmp_path, monkeypatch)
    results, _ = vm.check(merged, tmp_path)
    assert [n for n, ok, _ in results if not ok] == []


def test_merged_changed_row_stops_at_b1(tmp_path, monkeypatch):
    vm, merged = merged_setup(tmp_path, monkeypatch)
    rows = vm.read_rows(merged)
    rows[1][1] = "$floor$ 18"
    with open(merged, "w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows(rows)
    results, notes = vm.check(merged, tmp_path)
    assert any(n.startswith("B1 ") for n, ok, _ in results if not ok)
    assert any("C·D 검사를 하지 않았다" in n for n in notes)  # 행과 엔진 기록을 맞출 수 없다


def test_merged_unselected_grade1_fails(tmp_path, monkeypatch):
    vm, merged = merged_setup(tmp_path, monkeypatch)
    ec = tmp_path / "interim" / "C" / "unit1" / "engine_check.jsonl"
    recs = [json.loads(l) for l in ec.read_text(encoding="utf-8").splitlines()]
    recs[1]["status"] = "g1_engine_mismatch"  # 병합본 grade 1 행이 선별되지 않은 후보
    ec.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs), encoding="utf-8")
    results, _ = vm.check(merged, tmp_path)
    assert [n[:2] for n, ok, _ in results if not ok] == ["D9"]


def test_tex_command_is_not_line_break():
    from scraper.merge import decode_cell
    assert decode_cell(r"$x \neq 3$") == r"$x \neq 3$"
    assert decode_cell(r"Can you call me?\nI will wait.") == "Can you call me?\nI will wait."
    assert decode_cell("⠠⠉⠀⠽⠦\n⠠⠊") == "⠠⠉⠀⠽⠦\n⠠⠊"


def test_all_excluded_unit_passes(tmp_path, monkeypatch):
    monkeypatch.setattr(paths, "OUTPUTS", tmp_path / "out")
    monkeypatch.setattr(paths, "INTERIM", tmp_path / "interim")
    udir = paths.unit_dir("C", "3")
    udir.mkdir(parents=True)
    (udir / "parsed.jsonl").write_text(json.dumps({"section": SEC, "print": "you", "braille": "⠽"}) + "\n", encoding="utf-8")
    (udir / "processed.jsonl").write_text("", encoding="utf-8")
    (udir / "normalize_log.jsonl").write_text(json.dumps({"line": 1, "field": "row", "before": "you", "after": "",
                                                          "reason": "excluded_single_cell_word"}) + "\n", encoding="utf-8")
    assert failed(validate_csv.check("C", "3")[0]) == []


def test_nemeth_kept_needs_text_parts_exact():
    """Nemeth grade 1은 문장 부분만 엔진과 같으면 된다(수식 부분은 사이트 점자, Nemeth 2022 Rule 4)."""
    rec = {"exact": False, "engine": "x", "parts": [{"kind": "text", "exact": True}, {"kind": "math", "exact": False}]}
    assert validate_csv.kept_ok(rec, "y")
    rec["parts"][0]["exact"] = False
    assert not validate_csv.kept_ok(rec, "y")
    assert validate_csv.kept_ok({"exact": True, "engine": "⠁", "parts": None}, "⠁")


def _rewrite(path, keep, add=()):
    recs = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines()]
    recs = [r for r in recs if keep(r)] + list(add)
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs), encoding="utf-8")


def test_user_excluded_sentence_passes(tmp_path, monkeypatch):
    # 지문 문장 하나만 사이트 오류로 뺀 경우(사용자 결정 2026-12-08): 로그의 sentence 항목을 제자리에 넣어 문단을 잇는다
    udir, tsv = build(tmp_path, monkeypatch)
    _rewrite(udir / "processed.jsonl", lambda r: r["print"] != "He sat.")
    _rewrite(udir / "normalize_log.jsonl", lambda r: r.get("after") != "He sat.",
             [{"line": 3, "field": "sentence", "index": 1, "before": "He sat.", "after": "", "braille": SAT,
               "reason": "user_excluded_sentence"}])
    _rewrite(udir / "engine_check.jsonl", lambda r: r["print"] != "He sat.")
    recs = [json.loads(l) for l in (udir / "engine_check.jsonl").read_text(encoding="utf-8").splitlines()]
    for r in recs:
        if r["line"] and r["line"] > 10:
            r["line"] -= 2
    (udir / "engine_check.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs), encoding="utf-8")
    _rewrite(udir / "sentence_check.jsonl", lambda r: r["print"] != "He sat.")
    lines = tsv.read_bytes().split(b"\r\n")
    tsv.write_bytes(b"\r\n".join(l for l in lines if "He sat.".encode() not in l))
    assert failed(validate_csv.check("C", "1")[0]) == []


def test_user_excluded_sentence_quotes_counted(tmp_path, monkeypatch):
    # 뺀 문장에만 따옴표가 있어도 B10은 그 따옴표를 원래 문단 몫으로 센다(사용자 승인 2026-12-08, Unit 21)
    udir, tsv = build(tmp_path, monkeypatch)
    para = 'I ran. "He sat."'
    recs = [json.loads(l) for l in (udir / "parsed.jsonl").read_text(encoding="utf-8").splitlines()]
    recs[2]["print"] = para
    (udir / "parsed.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs), encoding="utf-8")
    _rewrite(udir / "processed.jsonl", lambda r: r["print"] != "He sat.")
    _rewrite(udir / "normalize_log.jsonl", lambda r: r.get("after") not in ("He sat.", "I ran."),
             [{"line": 3, "field": "print", "before": para, "after": "I ran.", "reason": "sentence_row_split"},
              {"line": 3, "field": "sentence", "index": 1, "before": '"He sat."', "after": "", "braille": SAT,
               "reason": "user_excluded_sentence"}])
    _rewrite(udir / "engine_check.jsonl", lambda r: r["print"] != "He sat.")
    recs = [json.loads(l) for l in (udir / "engine_check.jsonl").read_text(encoding="utf-8").splitlines()]
    for r in recs:
        if r["line"] and r["line"] > 10:
            r["line"] -= 2
    (udir / "engine_check.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs), encoding="utf-8")
    _rewrite(udir / "sentence_check.jsonl", lambda r: r["print"] != "He sat.")
    lines = tsv.read_bytes().split(b"\r\n")
    tsv.write_bytes(b"\r\n".join(l for l in lines if "He sat.".encode() not in l))
    assert failed(validate_csv.check("C", "1")[0]) == []


def test_merged_grade2_not_shorter_fails(tmp_path, monkeypatch):
    # 사용자 규칙(2026-12-09): grade 2는 축약을 쓰므로 같은 항목의 grade 1보다 짧아야 한다(D10)
    vm, merged = merged_setup(tmp_path, monkeypatch)
    ec = tmp_path / "interim" / "C" / "unit1" / "engine_check.jsonl"
    recs = [json.loads(l) for l in ec.read_text(encoding="utf-8").splitlines()]
    for r in recs[:2]:
        r["item"] = 1  # floor 18: grade 2와 grade 1 점자가 같다
    ec.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs), encoding="utf-8")
    results, _ = vm.check(merged, tmp_path)
    assert [n[:3] for n, ok, _ in results if not ok] == ["D10"]
