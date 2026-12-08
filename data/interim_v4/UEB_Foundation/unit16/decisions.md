# Unit 16 사용자 결정

## 2026-12-07 (analyst needs_review)
- ① 16b `<sub>`·`<sup>`가 평문으로 합쳐져 뜻이 사라짐(`9²`→`92`, `H₂O`→`H2O`, `πr²`→`πr2`, `2₃`→`23`, `B₃`→`B3`).
  - 결정: **지금 LaTeX 첨자 규칙 추가**(선택지 1, 새 규칙). CLAUDE.md 3장 "수식 관련 추가 규칙"에 'HTML 첨자' 항목을 추가하고, parser가 pages.py에 코드를 추가(pytest 통과)한 뒤 analyst부터 다시 실행한다.
- ② 16a 표 `Square`↔`⠼⠙`, `Circle`↔`⠿`, `Triangle`↔`⠼⠉`(도형 이름표).
  - 결정: **끝난 뒤 재수집 때 제거**(수정사항.md M11과 같이 처리).
- ③ 16a MathML 기호 `&xutri;`(△), `&bigcirc;`(◯), `▲`를 몰라 4쌍 제외.
  - 결정: **끝난 뒤 기호표 확장 때 함께**(수정사항.md M9·M10). 지금은 제외된 채 진행.

## 2026-12-08 객관식 범위 확대
- 영문→점자를 묻는 문구(문구에 braille, 점자→영문 방향 제외) + 영문 legend + 점자 보기인 객관식을 모두 대상으로 한다(사용자 결정). 이 Unit 연습 페이지에 새로 대상이 된 문항이 있어 보기별 화면을 다시 받는다.

## 2026-12-08 사이트 오류 1쌍 제외(--exclude, 규정 근거로 결정, 재시도 1회째)
- `/uebliterary/unit16b` `niacin is vitamin B₃` ↔ `⠝⠊⠁⠉⠊⠝⠀⠊⠎⠀⠧⠊⠞⠁⠍⠔⠀⠠⠃⠰⠢⠼⠉`: "niacin"의 "in"에 lower groupsign ⠔를 써야 하는데(UEB 10.6.8 "wherever the letters it represents occur unless other rules limit its use", 제한 조항 해당 없음) 풀어 썼다. 같은 행 "vitamin"은 ⠔를 썼다. 사이트 점자를 고치지 않고 제외한다(0장). Unit 14 `Aren't`(UEB 10.6.8) 결정과 같은 처리.
- 그대로 두는 것(규정상 오류 아님): `4+4=□` 등 등호 앞뒤 띄어쓰기(UEB 11.2.2 Note, 비교 기호는 띄움), `5' 6"` 프라임 ⠶·⠶⠶(UEB 3.15), `2x_ = 4`의 곱셈 기호 ⠐⠦(`100x52` 선례), `beaded`류.
