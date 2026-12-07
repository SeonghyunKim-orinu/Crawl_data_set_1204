# Unit 2 사용자 결정

## 2026-12-07 (analyst needs_review)
- ① `Carbon-14: <math>…</math>`에서 태그 없는 글이 영문에서 빠져 `$_{6}^{14}C$` ↔ `⠠⠉⠜⠃⠕⠝⠤⠼⠁⠙⠒…` 오쌍이 수집됨(수정사항.md M13).
  - 결정: **지금 수정, 그런 쌍은 버림**(Recommended). CLAUDE.md 3장 '수식 앞의 태그 없는 글' 추가, pages.py 수정.
- ② `<sup>-</sup>5+<sup>-</sup>3`(점자에 ⠔)가 기호뿐인 첨자 예외에 걸려 `-5+-3`이 됨.
  - 결정: **수학 기호(+ - −)는 예외에서 빼기**(Recommended). CLAUDE.md 'HTML 첨자' 보완, pages.py 수정. → `$^{-}5+^{-}3$`
- 두 수정 후 pytest·회귀 확인, analyst부터 다시 실행.
