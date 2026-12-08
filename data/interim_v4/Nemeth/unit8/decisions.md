# Unit 8 결정 기록

## 2026-12-08 (v4 analyst, Nemeth Unit 10 상시 결정 적용)
- `/nemeth/unit8a` Print `Carbon-14 is written C-14` ↔ Braille `⠠⠉⠜⠃⠕⠝⠤⠼⠁⠙⠀⠊⠎⠀⠺⠗⠊⠞⠞⠢⠀⠸⠩⠀⠰⠠⠉⠤⠼⠂⠲⠀⠸⠱⠲`.
  - 점자에만 마침표(`⠸⠱⠲`, Nemeth 2022 4.6.5)가 있고 캐시 원문(data/raw_v4/nemeth_unit8a.html)에는 없다. 문장부호가 한쪽에만 있는 사이트 오류(CLAUDE.md 0장).
  - 결정: `--exclude /nemeth/unit8a ⠠⠉⠜⠃⠕⠝⠤⠼⠁⠙⠀⠊⠎⠀⠺⠗⠊⠞⠞⠢⠀⠸⠩⠀⠰⠠⠉⠤⠼⠂⠲⠀⠸⠱⠲` (expected_count 20 → 19).
