# Unit 4 사용자 결정

## 2026-12-07 (analyst needs_review)
- 상황: Dict_04_A 5번 Text Version `When old gold coins are found, (comma) they look as good as the day they were made.`의 `(comma)`는 받아쓰기 낭독용 표시로 보임.
- 결정: **점자에 없으면 지우는 규칙 추가**(Recommended, 선택지 1 새 규칙). CLAUDE.md 1장 "영문은 실제 영어만"에 '받아쓰기 낭독 표시를 지운다'를 추가하고, writer 도구(write.py)에 `dictation_cue_removed`를 구현(pytest 통과)한 뒤 analyst부터 다시 실행한다.
