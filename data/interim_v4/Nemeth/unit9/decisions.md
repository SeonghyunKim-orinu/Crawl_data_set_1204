# Unit 9 사용자 결정

## 2026-12-07 (analyst needs_review)
- ① `/nemeth/unit9b` 6번째 쌍 Print `$\frac{a}{b} = \varphi$` ↔ Braille `⠠⠮⠀⠠⠛⠕⠇⠙⠢⠀⠠⠗⠁⠞⠊⠕⠀⠊⠎⠀⠸⠩⠀⠹⠁⠌⠃⠼⠀⠨⠅⠀⠨⠋⠀⠸⠱⠲`(점자에만 "The Golden Ratio is").
  - 결정: **이 쌍만 --exclude**(Recommended). analyst를 `--exclude /nemeth/unit9b 점자`로 다시 실행.
- ② `/nemeth/unit9a` 로마 숫자 표 3개(점자 행이 영문 행 위, 24쌍)는 추출 규칙 밖.
  - 결정: **수집하지 않음**(Recommended). notes에만 남긴다.

## 2026-12-09 로마 숫자 표 수집(--word-table)
- 사용자 요청: 로마 숫자 표와 Nemeth 숫자 표도 수집한다. 2026-12-07 결정 ②(로마 숫자 표 수집하지 않음)를 바꾼다.
- analyze 옵션: `--word-table /nemeth/unit9a#0 /nemeth/unit9a#1 /nemeth/unit9a#2`
