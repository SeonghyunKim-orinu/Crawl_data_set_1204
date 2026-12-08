# Unit 7 사용자 결정

## 2026-12-07 (analyst needs_review)
- 상황: `/nemeth/unit7a` 수집 예정 #24 Print `$\frac{1}{x} = \frac{1}{y} + \frac{1}{z}$` ↔ Braille `⠠⠎⠕⠇⠧⠑⠀⠹⠂⠌⠭⠼⠀⠨⠅⠀⠹⠂⠌⠽⠼⠬⠹⠂⠌⠵⠼⠀⠋⠕⠗⠀⠰⠵`(점자에만 "Solve … for z"). 페이지를 빼면 정상 32쌍도 잃음.
- 결정: **항목 단위 제외 장치 추가**(Recommended, M18 해결). CLAUDE.md 2장에 '이 항목만 제외'(`--exclude URL 점자`) 추가, analyze.py·parse.py 수정 후 analyst를 `--exclude`로 다시 실행해 #24만 뺀다.
