"""docs/Rule/ 규정집 PDF에서 검색어가 나오는 곳과 가장 가까운 조항 번호를 보여 준다(CLAUDE.md 0장).

표준 라이브러리만 쓴다. PDF 본문 스트림(FlateDecode)의 Tj/TJ 문자열을 이어 텍스트로 만든다.
그림·표 안의 글자나 특수 글꼴(점자 글꼴)은 깨질 수 있으므로, 결과는 근거를 찾는 데 쓰고
조항 문구를 인용할 때는 PDF 원문을 함께 확인한다. Nemeth 규정집의 점자는 ASCII 점자 표기다(`_%` = ⠸⠩).

사용: uv run python scripts/rule_text.py --book ueb --grep "standing alone" [--context 400] [--max 10]
"""
import argparse
import re
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOKS = {
    "ueb": "Rules-of-Unified-English-Braille-2024.pdf",
    "tech": "UEB_guidelines_for_technical_material_2014.pdf",
    "tech2023": "UEB-TECHNICAL-2023-Update.pdf",
    "nemeth": "Nemeth_2022.pdf",
}
BS = "\\"
ESCAPES = {"n": "\n", "r": "", "t": " ", "b": "", "f": "", "(": "(", ")": ")", BS: BS}
STRING = re.compile(rb"\((?:[^()\\]|\\.)*\)", re.S)
STREAM = re.compile(rb"stream\r?\n(.*?)\r?\nendstream", re.S)
TEXT_BLOCK = re.compile(rb"BT(.*?)ET", re.S)
CLAUSE = re.compile(r"(?<![\d.])(\d{1,2}\.\d{1,2}(?:\.\d{1,2})?)\s+[A-Z]")


def unescape(raw: bytes) -> str:
    """PDF 문자열 리터럴의 이스케이프를 푼다."""
    s, out, i = raw.decode("latin-1"), [], 0
    while i < len(s):
        if s[i] == BS and i + 1 < len(s):
            nxt = s[i + 1]
            if nxt in ESCAPES:
                out.append(ESCAPES[nxt])
                i += 2
                continue
            octal = re.match(r"[0-7]{1,3}", s[i + 1:])
            if octal:
                out.append(chr(int(octal.group(), 8)))
                i += 1 + len(octal.group())
                continue
            i += 1
            continue
        out.append(s[i])
        i += 1
    return "".join(out)


def pdf_text(path: Path) -> str:
    """페이지 순서대로 본문 글자를 이어 붙인다."""
    parts = []
    for stream in STREAM.findall(path.read_bytes()):
        try:
            content = zlib.decompress(stream)
        except zlib.error:
            continue
        for block in TEXT_BLOCK.findall(content):
            parts.append("".join(unescape(m[1:-1]) for m in STRING.findall(block)))
    text = "".join(parts)
    text = "".join(ch for ch in text if ch >= " " or ch == "\n")
    return re.sub(r"[ \t]+", " ", text)


def nearest_clause(text: str, pos: int) -> str:
    """pos 앞에서 가장 가까운 조항 번호(예: 2.5.5)."""
    found = CLAUSE.findall(text[max(0, pos - 4000):pos])
    return found[-1] if found else "?"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--book", choices=BOOKS, required=True)
    ap.add_argument("--grep", required=True, help="검색어(정규식, 대소문자 무시)")
    ap.add_argument("--context", type=int, default=400, help="앞뒤로 보여 줄 글자 수")
    ap.add_argument("--max", type=int, default=10, help="보여 줄 최대 결과 수")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    path = ROOT / "docs" / "Rule" / BOOKS[args.book]
    if not path.exists():
        print(f"규정집 없음: {path}", file=sys.stderr)
        return 2
    text = pdf_text(path)
    hits = list(re.finditer(args.grep, text, re.I))
    print(f"{BOOKS[args.book]}: '{args.grep}' {len(hits)}건")
    for m in hits[: args.max]:
        start, end = max(0, m.start() - args.context), m.end() + args.context
        print(f"\n--- 조항 {nearest_clause(text, m.start())} ---")
        print(text[start:end].replace("\n", " "))
    return 0 if hits else 1


if __name__ == "__main__":
    sys.exit(main())
