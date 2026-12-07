"""Unit별 산출물 병합(scraper.merge): CSV와 TSV를 같은 규칙으로 읽는다. 네트워크 없음."""

import csv

import pytest

from scraper.merge import read_unit


def test_read_csv_and_tsv_same_rows(tmp_path):
    rows = [["Unit 3 Practice", "Can you call me?\nI will wait for you.", "⠠⠉⠀⠽⠀⠉⠁⠇⠇⠀⠍⠑⠦\n⠠⠊⠀⠺⠀⠺⠁⠊⠞⠀⠿⠀⠽⠲"],
            ["Unit 5", '"Hey, that is not fair!" he yelled.', "⠦⠠⠓⠑⠽⠂⠀⠞⠀⠊⠎⠀⠝⠀⠋⠁⠊⠗⠖⠴⠀⠓⠑⠀⠽⠑⠇⠇⠫⠲"]]
    c = tmp_path / "Chapter1.csv"
    with open(c, "w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows([["Section", "Print", "Braille"], *rows])
    t = tmp_path / "Chapter1.tsv"
    with open(t, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter="\t", quoting=csv.QUOTE_NONE, quotechar=None, escapechar=None)
        w.writerows([["Section", "Print", "Braille"], *[[v.replace("\n", "\\n") for v in r] for r in rows]])
    assert read_unit(c) == rows == read_unit(t)


def test_read_rejects_wrong_header(tmp_path):
    p = tmp_path / "Chapter1.csv"
    p.write_text("A,B,C\nx,y,z\n", encoding="utf-8-sig")
    with pytest.raises(ValueError):
        read_unit(p)
