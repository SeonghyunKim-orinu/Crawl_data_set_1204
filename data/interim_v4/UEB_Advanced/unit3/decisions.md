# Unit 3 사용자 결정

## 2026-12-07 (analyst needs_review)
- 상황: `/uebadvanced/unit3`에서 두 점자 전사 사이의 접속어 문단 `or`가 두 번째 분수 점자 `⠰⠰⠷⠁⠐⠖⠃⠨⠌⠉⠾`와 쌍이 됨(단어 수 1=1).
- 결정: **접속어 한 단어 문단은 쌍에서 제외**(Recommended). CLAUDE.md 3장 '접속어 한 단어 문단' 추가, pages.py 수정 후 analyst부터 다시 실행.

## 2026-12-07 (validator FAIL 1행)
- 상황: TeX 원문 `…{y}\  = \ \ 22`의 연속 공백이 추출 규칙으로 하나로 접힘(렌더링 동일).
- 결정: **허용(PASS), 규칙에 명시**(Recommended). CLAUDE.md 1장에 'TeX 안 연속 공백도 하나로 접는다' 추가.
