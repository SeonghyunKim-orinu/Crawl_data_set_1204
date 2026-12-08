"""v4 4단계 보고서: 엔진 변환 정확도(보고서 1)와 지문 문장 분리 정확도(보고서 2) (CLAUDE.md 5장).

uv run python scripts/plot_accuracy.py --interim data/interim_v4 --out outputs/4_th/reports
Unit별로 3단계에서 쌓인 engine_check.jsonl·sentence_check.jsonl만 읽는다(엔진을 다시 돌리지 않는다).
출력: {out}/engine_accuracy/*.png + summary.md, {out}/sentence_split/*.png + summary.md
"""

import argparse
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
import seaborn as sns  # noqa: E402

TYPEFORM = ("<b>", "<i>", "<u>")


def load(interim: Path, name: str) -> pd.DataFrame:
    rows = []
    for f in sorted(interim.glob(f"*/unit*/{name}")):
        course, unit = f.parent.parent.name, f.parent.name.removeprefix("unit")
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rows.append({"course": course, "unit": unit, **json.loads(line)})
    return pd.DataFrame(rows)


def pct(x) -> str:
    return f"{x:.1%}" if pd.notna(x) else "-"


def table(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    out = ["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
    out += ["| " + " | ".join(str(v) for v in r) + " |" for r in df.itertuples(index=False)]
    return "\n".join(out)


def save(fig, path: Path):
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def engine_report(df: pd.DataFrame, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    lines = ["# 보고서 1: 엔진 변환 정확도", "", f"엔진: {', '.join(sorted(df['engine_version'].dropna().unique()))}", ""]
    rows = df[df["line"].notna()].copy()  # TSV 행
    rows["typeform"] = rows["print"].str.contains("|".join(TYPEFORM), regex=True)
    rows["group"] = "g" + rows["grade"].astype(str) + "/" + rows["notation"]
    scored = rows[rows["exact"].notna()].copy()
    scored["exact"] = scored["exact"].astype(bool)

    # 과정·grade·표기별 완전 일치율
    summ = (scored.groupby(["course", "grade", "notation"])
            .agg(rows=("exact", "size"), exact=("exact", "mean"), mean_sim=("similarity", "mean"),
                 median_sim=("similarity", "median")).reset_index())
    lines += ["## 과정·grade·표기별", "",
              table(summ.assign(exact=summ["exact"].map(pct), mean_sim=summ["mean_sim"].round(3),
                                median_sim=summ["median_sim"].round(3))), ""]
    unit = scored.groupby(["course", "unit", "grade"]).agg(rows=("exact", "size"), exact=("exact", "mean")).reset_index()
    fig, ax = plt.subplots(figsize=(max(8, len(unit) * 0.25), 4.5))
    sns.barplot(data=unit.assign(cu=unit["course"].str.replace("UEB_Foundation_Assessments", "FA") + " " + unit["unit"]),
                x="cu", y="exact", hue="grade", ax=ax)
    ax.set(xlabel="course unit", ylabel="exact match rate", ylim=(0, 1))
    ax.tick_params(axis="x", rotation=90, labelsize=7)
    save(fig, out / "exact_by_unit.png")

    fig, ax = plt.subplots(figsize=(8, 4.5))
    sns.boxplot(data=scored, x="group", y="similarity", hue="typeform", ax=ax)
    ax.set(xlabel="grade / notation", ylabel="similarity", title="similarity (typeform tags grouped)")
    save(fig, out / "similarity_box.png")

    fig, ax = plt.subplots(figsize=(8, 4.5))
    sns.histplot(data=scored, x="similarity", hue="group", bins=40, element="step", ax=ax)
    save(fig, out / "similarity_hist.png")

    fig, ax = plt.subplots(figsize=(6, 6))
    sns.scatterplot(data=scored, x="len_braille", y="len_engine", hue="group", s=10, alpha=0.5, ax=ax)
    m = max(scored["len_braille"].max(), scored["len_engine"].max()) if len(scored) else 1
    ax.plot([0, m], [0, m], color="gray", lw=0.8)
    save(fig, out / "cells_scatter.png")

    g1 = df[(df["grade"].astype(str) == "1") & (df["notation"] != "latex")]
    sel = g1.groupby(["course", "status"]).size().unstack(fill_value=0)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    sel.plot(kind="bar", stacked=True, ax=ax)
    ax.set(ylabel="items", title="grade 1 selection")
    save(fig, out / "grade1_selection.png")
    lines += ["## grade 1 선별(기호 표기, 항목 수)", "", table(sel.reset_index()), "",
              "## 서체 태그 행", "",
              f"서체 태그가 든 TSV 행 {int(rows['typeform'].sum())}개(엔진이 태그를 글자로 옮겨 일치율이 낮다. 그림에서 따로 묶었다).", ""]
    errors = int(df.get("engine_error", pd.Series(dtype=bool)).fillna(False).astype(bool).sum())
    lines += [f"엔진 예외(engine_error) {errors}건.", ""]
    (out / "summary.md").write_text("\n".join(lines), encoding="utf-8")


def sentence_report(df: pd.DataFrame, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    lines = ["# 보고서 2: 지문 문장 분리 정확도", ""]
    if df.empty:
        lines.append("지문 행이 없다.")
        (out / "summary.md").write_text("\n".join(lines), encoding="utf-8")
        return
    paras = df.groupby(["course", "unit", "paragraph"]).first().reset_index()
    paras["count_match"] = (paras["en_sentences"] == paras["br_sentences"]) & (paras["br_sentences"] == paras["engine_sentences"])
    summ = df.groupby(["course"]).agg(rows=("line", "size"), mean_sim=("similarity", "mean"),
                                      mean_len_ratio=("len_ratio", "mean")).reset_index()
    split = df.groupby(["course", "split"]).size().unstack(fill_value=0).reset_index()
    lines += ["## 과정별", "", table(summ.round(3)), "", "## split 값별 행 수", "", table(split), "",
              f"문단 {len(paras)}개 중 영문·점자·엔진 문장 수가 모두 같은 문단 {int(paras['count_match'].sum())}개 "
              f"({pct(paras['count_match'].mean())}).", "", "## 유사도 하위 10문장", ""]
    low = df.sort_values("similarity").head(10)[["course", "unit", "line", "similarity", "print"]]
    lines += [table(low.assign(print=low["print"].str.slice(0, 60))), ""]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    sns.histplot(data=df, x="similarity", hue="split", bins=40, element="step", ax=ax)
    save(fig, out / "similarity_hist.png")
    fig, ax = plt.subplots(figsize=(8, 4.5))
    sns.histplot(data=df, x="len_ratio", hue="course", bins=40, element="step", ax=ax)
    ax.set(xlabel="len_braille / len_engine")
    save(fig, out / "len_ratio_hist.png")
    rate = paras.groupby(["course", "unit"])["count_match"].mean().reset_index()
    fig, ax = plt.subplots(figsize=(max(8, len(rate) * 0.25), 4.5))
    sns.barplot(data=rate, x="unit", y="count_match", hue="course", ax=ax)
    ax.set(ylabel="sentence count match rate", ylim=(0, 1))
    save(fig, out / "sentence_count_match.png")
    (out / "summary.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--interim", default="data/interim_v4")
    ap.add_argument("--out", default="outputs/4_th/reports")
    args = ap.parse_args()
    interim, out = Path(args.interim), Path(args.out)
    ec = load(interim, "engine_check.jsonl")
    if ec.empty:
        print(f"ERROR engine_check.jsonl이 없음: {interim}")
        return 1
    engine_report(ec, out / "engine_accuracy")
    sentence_report(load(interim, "sentence_check.jsonl"), out / "sentence_split")
    print(f"OK -> {out / 'engine_accuracy'}, {out / 'sentence_split'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
