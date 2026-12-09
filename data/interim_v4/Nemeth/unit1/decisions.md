# Unit 1 사용자 결정

## 2026-12-07
- 상황: Nemeth 점자는 하이픈과 빼기가 모두 `⠤`라 현재 규칙대로 범위가 수식으로 바뀜(`Pages 12-15` → `Pages $12-15$`, `1-100` → `$1-100$`).
- 결정: **끝난 뒤 U11 재수집 때 해결**(Recommended). 지금은 규칙대로 두고 Nemeth를 재작성 대상에 올린다.

## 2026-12-09 숫자 표 수집(--word-table)
- 사용자 요청: 로마 숫자 표와 Nemeth 숫자 표도 수집한다.
- analyze 옵션: `--word-table /nemeth/unit1a#1`

## 2026-12-09 Decimal Point 제외(⑥, 사용자 결정: "이상이 있으면 제외")
- /nemeth/unit1a 기호 표 `Decimal Point (.)` ↔ `⠨`: Nemeth에서 `⠨`는 숫자 안의 소수점일 때만 `.`이고, 따로 쓴 마침표는 `⠸⠲`다. 단독 `.`은 뜻이 하나로 정해지지 않으므로 `--exclude /nemeth/unit1a ⠨`로 뺀다.
