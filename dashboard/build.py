"""병합본 CSV로 영문·점자 비교 대시보드(index.html)를 만든다.

실행: uv run python dashboard/build.py [--csv "outputs/4_th/데이터 병합_v4.csv"] [--out dashboard/index.html]

- 데이터는 index.html 안에 JSON으로 넣는다(브라우저에서 파일을 바로 열어도 동작한다).
- 같은 Section에서 연달아 나오는 같은 영문 행은 한 묶음이다. grade 2와 grade 1 행이 둘 다 있으면 한 화면에 함께 보인다.
- CSV 값은 고치지 않는다. 셀 안 줄바꿈 표기(두 글자 \\n)만 merge.decode_cell로 줄바꿈으로 읽는다(CLAUDE.md 1장).
"""
import argparse
import csv
import json
from pathlib import Path

from scraper.merge import decode_cell

ROOT = Path(__file__).resolve().parent.parent
HERE = Path(__file__).resolve().parent


def load_groups(csv_path: Path) -> list[dict]:
    with open(csv_path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    header, data = rows[0], rows[1:]
    if header != ["Section", "Print", "Braille", "Grade"]:
        raise SystemExit(f"헤더가 v4 규격이 아님: {header}")
    groups: list[dict] = []
    for line, (section, print_, braille, grade) in enumerate(data, 2):  # line = CSV 파일의 줄 번호(헤더가 1)
        print_, braille = decode_cell(print_), decode_cell(braille)
        last = groups[-1] if groups else None
        if last and last["s"] == section and last["p"] == print_:
            last["r"].append({"b": braille, "g": grade, "l": line})
        else:
            groups.append({"s": section, "p": print_, "r": [{"b": braille, "g": grade, "l": line}]})
    return groups


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default=str(ROOT / "outputs/4_th/데이터 병합_v4.csv"))
    ap.add_argument("--out", default=str(HERE / "index.html"))
    args = ap.parse_args()
    csv_path = Path(args.csv)
    groups = load_groups(csv_path)
    payload = json.dumps({"source": csv_path.name, "groups": groups}, ensure_ascii=False, separators=(",", ":"))
    payload = payload.replace("</", "<\\/")  # <script> 안에 넣으므로 닫는 태그를 피한다
    html = (HERE / "template.html").read_text(encoding="utf-8").replace("/*__DATA__*/null", payload)
    Path(args.out).write_text(html, encoding="utf-8")
    rows = sum(len(g["r"]) for g in groups)
    both = sum({r["g"] for r in g["r"]} >= {"1", "2"} for g in groups)
    print(f"OK {args.out}: 행 {rows}, 묶음 {len(groups)}(grade 1·2 모두 있는 묶음 {both})")


if __name__ == "__main__":
    main()
