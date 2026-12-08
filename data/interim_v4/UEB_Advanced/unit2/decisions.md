# Unit 2 사용자 결정

## 2026-12-07 (analyst needs_review)
- ① `Carbon-14: <math>…</math>`에서 태그 없는 글이 영문에서 빠져 `$_{6}^{14}C$` ↔ `⠠⠉⠜⠃⠕⠝⠤⠼⠁⠙⠒…` 오쌍이 수집됨(수정사항.md M13).
  - 결정: **지금 수정, 그런 쌍은 버림**(Recommended). CLAUDE.md 3장 '수식 앞의 태그 없는 글' 추가, pages.py 수정.
- ② `<sup>-</sup>5+<sup>-</sup>3`(점자에 ⠔)가 기호뿐인 첨자 예외에 걸려 `-5+-3`이 됨.
  - 결정: **수학 기호(+ - −)는 예외에서 빼기**(Recommended). CLAUDE.md 'HTML 첨자' 보완, pages.py 수정. → `$^{-}5+^{-}3$`
- 두 수정 후 pytest·회귀 확인, analyst부터 다시 실행.

## 2026-12-08 (v4 analyst needs_review → 메인이 규정으로 결정, 사용자 확인 없음)
- 상황: `/uebadvanced/practice/2a` Q5 영문 legend가 MathML `x_{y^z}`(위첨자 글자 z)인데 정답 보기 `⠰⠰⠭⠢⠣⠽⠔⠼⠃⠜`를 포함한 세 보기 모두 위첨자가 `⠼⠃`(숫자 2)다.
- 판단: 영문과 점자의 내용이 다른 사이트 오류(CLAUDE.md 0장). 2장 "사용자 결정 반영" 3번에 따라 이 쌍만 뺀다. 점자를 고치지 않는다.
- 실행: `--exclude /uebadvanced/practice/2a ⠰⠰⠭⠢⠣⠽⠔⠼⠃⠜` (재시도 1회째)
