"""v5 학습 데이터셋 정제(scraper.clean, CLAUDE.md 6장). 네트워크 없음."""

import pytest

from scraper import clean as C
from scraper.paths import ROOT

LIT, READ, MATH, NEM = (s for _, s in C.BLOCK_STARTS)


def rows(*extra):
    """네 블록의 시작 Section이 모두 있는 작은 병합본."""
    return [
        [LIT, "a", "⠁", "1"],
        [READ, "Hi.", "⠠⠓⠊⠲", "2"],
        [MATH, "7·8", "⠼⠛⠐⠄⠼⠓", "2"],
        [NEM, "7", "⠼⠶", "2"],
        *extra,
    ]


def test_blocks_follow_row_order_not_section_name():
    # 'Brain Boost Reading Workout'이 Foundation 끝에 있어도 Reading 블록이고, 뒤에 다시 나온 이름은 블록을 되돌리지 않는다
    src = rows([LIT, "b", "⠃", "1"])
    assert C.blocks(src) == ["UEB-Literary", "Reading", "UEB-Math", "Nemeth", "Nemeth"]


def test_blocks_require_all_starts():
    with pytest.raises(ValueError):
        C.blocks([[LIT, "a", "⠁", "1"]])


def test_code_marks_nemeth_switch():
    assert C.code_of("Nemeth", "⠠⠋⠔⠙⠀⠸⠩⠀⠼⠢⠀⠸⠱⠲") == "UEB+Nemeth"
    assert C.code_of("Nemeth", "⠼⠶") == "Nemeth"
    assert C.code_of("UEB-Math", "⠸⠩") == "UEB"


def test_dedup_uses_original_grade_and_code_keeps_first():
    # 아래 행은 모두 Nemeth 블록(code Nemeth)이다
    src = rows(
        ["Unit 2", "a", "⠁", "1"],          # 1행(UEB)과 Print·Braille·Grade가 같지만 code가 다름 → 남김
        ["Unit 2", "a", "⠁", "1"],          # 바로 위 행과 네 값이 모두 같음 → 삭제
        ["Unit 2", "a", "⠁", "2"],          # Grade가 다름 → 남김
        ["Unit 2 Nemeth", "7", "⠼⠶", "2"],  # 4행과 네 값이 같음 → 삭제
    )
    out, origin = C.clean(src)
    assert origin == [1, 2, 3, 4, 5, 7]
    assert [r[0] for r in out] == [f"r{i:05d}" for i in range(1, 7)]


def test_dedup_before_na():
    # 순수 수식 UEB-Math 행의 Grade 1·2는 원래 Grade가 달라 둘 다 남고, 그 뒤 둘 다 NA가 된다
    src = rows()
    src.insert(3, [MATH, "7·8", "⠼⠛⠐⠄⠼⠓", "1"])
    out, _ = C.clean(src)
    assert [r[6] for r in out if r[1] == "UEB-Math"] == ["NA", "NA"]


def test_grade_na_rules():
    assert C.grade_of("Nemeth", "Find the sum.", "2") == "NA"
    assert C.grade_of("UEB-Math", r"$\frac{1}{2}$", "2") == "NA"  # 명령 이름은 단어가 아니다
    assert C.grade_of("UEB-Math", "x = 5", "1") == "NA"            # 한 글자는 단어가 아니다
    assert C.grade_of("UEB-Math", r"$\frac{distance}{rate} = time$", "2") == "2"
    assert C.grade_of("Reading", "7", "2") == "2"


def test_notation():
    assert C.notation_of("$9\\div3 = 3$") == "latex"
    assert C.notation_of("It is $90^\\circ$ outside.") == "latex_inline"
    assert C.notation_of("$x \\leq 15$ or $x \\geq 20$") == "latex_inline"
    assert C.notation_of("x = \\frac{1}{2}") == "latex_bare"
    assert C.notation_of("H_{2}O") == "latex_bare"
    assert C.notation_of("$5.00") == "plain"
    assert C.notation_of("9÷3 = 3") == "plain"


def test_braille_space_runs_collapse_and_check_passes():
    src = rows([READ, "into small", "⠔⠞⠕⠀⠀⠎⠍⠁⠇⠇", "2"])
    out, origin = C.clean(src)
    assert out[-1][5] == "⠔⠞⠕⠀⠎⠍⠁⠇⠇"
    assert out[-1][4] == "into small"
    assert C.check(src, out, origin) == []


def test_check_catches_changed_print():
    src = rows()
    out, origin = C.clean(src)
    out[0][4] = "A"
    assert any("Print" in e for e in C.check(src, out, origin))


ANSWER = ROOT / "data" / "answer" / "braillebrain_clean_data.csv"
MERGED_V4 = ROOT / "outputs" / "4_th" / "데이터 병합_v4.csv"


@pytest.mark.skipif(not (ANSWER.exists() and MERGED_V4.exists()), reason="정답 파일 또는 v4 병합본 없음")
def test_v4_merged_reproduces_feedback_answer_bytes(tmp_path):
    """검증 수정 없이 정제하면 피드백 최종 데이터셋(data/answer)과 바이트 단위로 같다(사용자 결정 2026-12-14).

    예외는 하나다: 줄 끝 붙임표 잇기(pages._join_hyphen_lines, 사용자 결정 2026-12-14)로 병합본이 바뀐
    To Build a Fire 문장(r04645)의 점자 `⠑⠜⠹⠤⠀⠃⠁⠝⠅` → `⠑⠜⠹⠤⠃⠁⠝⠅` 한 곳."""
    src = C.read_merged(MERGED_V4)
    out, origin = C.clean(src)
    assert C.check(src, out, origin) == []
    dest = tmp_path / "clean.csv"
    C.write(dest, out)
    got = dest.read_bytes().decode("utf-8-sig")
    want = ANSWER.read_bytes().decode("utf-8-sig")
    assert got.replace("⠑⠜⠹⠤⠃⠁⠝⠅", "⠑⠜⠹⠤⠀⠃⠁⠝⠅") == want
    assert got.count("⠑⠜⠹⠤⠃⠁⠝⠅") == 1


@pytest.mark.skipif(not MERGED_V4.exists(), reason="v4 병합본 없음")
def test_corrected_v5_rows_and_counts():
    """검증 수정을 거친 v5(outputs/5_th)와 같은 결과를 만든다."""
    fixed, log = C.correct(C.read_merged(MERGED_V4))
    out, origin = C.clean(fixed)
    assert C.check(fixed, out, origin) == []
    assert len({n for n, *_ in log}) == 85 and len(out) == 9144


# ── 검증 수정(사용자 결정 2026-12-14) ──
def all_targets():
    """correct()는 지정한 수정 대상이 모두 있어야 동작한다."""
    extra = [[READ, p, "⠠⠦⠁⠠⠴", "2"] for p in C.QUOTE_FIX]
    extra += [[MATH, p, "⠁", g] for (p, g) in C.EXPLICIT_FIX]
    extra += [[READ, "blood vesils under x", "⠃⠇⠕⠕⠙⠀⠧⠑⠎⠊⠇⠎⠀⠭", "2"],
              [READ, "the “Great Pestilence”' or", "⠠⠏⠑⠌⠊⠇⠰⠑⠴⠄⠀⠕⠗", "2"],
              [READ, "India—\" the roof of the world,\" as", "⠁", "2"]]
    return extra


def test_correct_source_prefix_quotes_and_typos():
    src = rows(*all_targets(), [READ, "The dog.", C.SOURCE_PREFIX + "⠠⠮⠀⠙⠕⠛⠲", "2"],
               [READ, "Source: Wikipedia", C.SOURCE_PREFIX.rstrip("⠀"), "2"])
    fixed, log = C.correct(src)
    assert fixed[-2][2] == "⠠⠮⠀⠙⠕⠛⠲"                     # 영문에 없는 출처 줄을 뗀다
    assert fixed[-1][2] == C.SOURCE_PREFIX.rstrip("⠀")    # 영문에도 있으면 그대로
    assert fixed[4][2] == "⠦⠁⠴"                            # 작은따옴표 → 큰따옴표(영문 기준)
    got = {r[1]: r[2] for r in fixed}
    assert got["blood vessels under x"] == "⠃⠇⠕⠕⠙⠀⠧⠑⠎⠎⠑⠇⠎⠀⠭"
    assert got["the “Great Pestilence” or"] == "⠠⠏⠑⠌⠊⠇⠰⠑⠴⠀⠕⠗"
    assert "India—“the roof of the world,” as" in got
    assert "Measure ∠CDE." in got and log


def test_correct_missing_target_is_error():
    with pytest.raises(ValueError):
        C.correct(rows())


def test_correct_attaches_spacing_and_ellipsis():
    src = rows(*all_targets(),
               [MATH, "A = πr²", "⠠⠁⠀⠐⠶⠀⠨⠏⠗⠰⠔⠼⠃", "2"], [MATH, "A=πr²", "⠠⠁⠀⠐⠶⠀⠨⠏⠗⠰⠔⠼⠃", "2"],
               [MATH, "$A = \\pi r^{2}$", "⠠⠁⠀⠐⠶⠀⠨⠏⠗⠰⠔⠼⠃", "2"], [MATH, "$A=\\pi r^{2}$", "⠠⠁⠀⠐⠶⠀⠨⠏⠗⠰⠔⠼⠃", "2"],
               [READ, "North and South. . .", "⠠⠝⠕⠗⠹⠀⠯⠀⠠⠎⠳⠹⠀⠲⠲⠲", "2"],
               [READ, "North and South. . .", "⠠⠝⠕⠗⠞⠓⠀⠁⠝⠙⠀⠠⠎⠕⠥⠞⠓⠲⠀⠲⠀⠲", "1"])
    fixed, _ = C.correct(src)
    assert [r[1] for r in fixed[-6:-2]] == ["A=πr²", "A=πr²", "$A=\\pi r^{2}$", "$A=\\pi r^{2}$"]  # \pi r는 그대로
    assert fixed[-2][1:3] == ["North and South...", "⠠⠝⠕⠗⠹⠀⠯⠀⠠⠎⠳⠹⠀⠲⠲⠲"]       # grade 2 사이트 점자 그대로
    assert fixed[-1][1:3] == ["North and South...", "⠠⠝⠕⠗⠞⠓⠀⠁⠝⠙⠀⠠⠎⠕⠥⠞⠓⠲⠲⠲"]
