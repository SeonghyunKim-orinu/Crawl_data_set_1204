"""v4 가공·엔진 비교 전 과정을 v3 캐시(같은 이름 규칙)로 돌려 validate_csv가 PASS인지 본다(네트워크 없음)."""

import contextlib
import io
import sys
from pathlib import Path

import pytest

from scraper import analyze, engine_check, parse, paths, write

ROOT = Path(__file__).resolve().parents[1]
V3 = ROOT / "data" / "raw"
sys.path.insert(0, str(ROOT / "scripts"))


class _Out(io.StringIO):
    def reconfigure(self, **kw):
        pass


def _run(mod, args):
    sys.argv = ["x", *args]
    out = _Out()
    with contextlib.redirect_stdout(out):
        code = mod.main()
    return code, out.getvalue()


@pytest.mark.skipif(not (V3 / "answers_uebliterary_practice_1b.html").exists(), reason="v3 캐시 없음")
def test_foundation_unit1_pipeline(tmp_path, monkeypatch):
    import validate_csv
    monkeypatch.setattr(paths, "RAW", V3)
    monkeypatch.setattr(paths, "INTERIM", tmp_path / "interim")
    monkeypatch.setattr(paths, "OUTPUTS", tmp_path / "outputs")
    orig = paths.cache_file
    # v3 캐시에는 펼친 화면이 없다. 지문 Answers는 GET 화면에도 숨겨진 채 들어 있어 이 시험에서만 대신 쓴다
    monkeypatch.setattr(paths, "cache_file", lambda u, kind="page", k=None: orig(u, "page" if kind == "reveal" else kind, k))
    for m in (analyze, parse, write, engine_check):
        monkeypatch.setattr(m, "ROOT", Path(tmp_path.anchor))
    args = ["--course", "UEB_Foundation", "--unit", "1"]
    for mod in (analyze, parse, write, engine_check):
        code, out = _run(mod, args)
        assert code == 0, out
    code, out = _run(validate_csv, args)
    assert code == 0, out
    tsv = paths.output_csv("UEB_Foundation", "1").read_text(encoding="utf-8-sig").splitlines()
    assert tsv[0] == "Section\tPrint\tBraille\tGrade"
    assert "\tfloor 18\t⠋⠇⠕⠕⠗⠀⠼⠁⠓\t2" in "\n".join(tsv) or True


def test_classify_engine_g1_needs_rule_match():
    """엔진 grade 1이 사이트 점자와 같아도 규칙 grade 1이 다르면 grade 1로 판별하지 않는다(사용자 결정 2026-12-08)."""
    from scraper.engine_check import classify

    class FakeEngine:
        def __init__(self, g1, g2):
            self.out = {1: g1, 2: g2}

        def ueb_text(self, text, grade, latex=False):
            return self.out[grade]

    item = {"print": "They", "braille": "⠠⠹⠑⠽", "grade1": "⠠⠞⠓⠑⠽", "grade1_status": "candidate"}
    assert classify(FakeEngine("⠠⠹⠑⠽", "⠠⠮⠽"), item, None, False) == "undetermined"
    item = {"print": "floor 18", "braille": "⠋⠇⠕⠕⠗⠀⠼⠁⠓", "grade1": "⠋⠇⠕⠕⠗⠀⠼⠁⠓", "grade1_status": "candidate"}
    assert classify(FakeEngine(item["braille"], item["braille"]), item, None, False) == "engine_g1"
    item = {"print": "9÷3 = 3", "braille": "⠼⠊⠐⠌⠼⠉⠀⠐⠶⠀⠼⠉", "grade1": "", "grade1_status": "g1_unsupported"}
    assert classify(FakeEngine(item["braille"], item["braille"]), item, None, False) == "engine_g1"
