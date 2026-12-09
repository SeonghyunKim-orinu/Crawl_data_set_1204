# Unit 5 사용자 결정

## 2026-12-04
- 상황: reading `/uebliterary/unit5reading`의 `…saw the recipe. P.S. He also sold…`가 한 줄로 남음. `sentences.py`의 한 단어 문장 처리(64행)가 `P.S.` 앞뒤 끊김을 둘 다 지움.
- 결정: **지금은 그대로 진행하고, 전체 수집이 끝난 뒤 규칙을 고쳐 해당 Unit을 다시 만든다.**
- 상황 2: practice/5b Q4 점자 `…⠑⠊⠀<br>⠼⠁⠒…`의 줄바꿈이 공백으로 접혀 `⠀⠀`(이중 점자 공백)이 됨.
- 결정 2: **지금은 그대로 진행하고, 끝난 뒤 P.S. 건과 함께 도구를 고쳐 해당 Unit을 다시 만든다.**

## 2026-12-08 객관식 범위 확대
- 영문→점자를 묻는 문구(문구에 braille, 점자→영문 방향 제외) + 영문 legend + 점자 보기인 객관식을 모두 대상으로 한다(사용자 결정). 이 Unit 연습 페이지에 새로 대상이 된 문항이 있어 보기별 화면을 다시 받는다.

## 2026-12-08 빠졌던 쌍 추가(사용자 결정: "세 건 모두 pages.py 고쳐서 넣고 Unit 4·5·8 다시 돌려줘")
- `/uebliterary/unit5a` `Bob makes a pass; we score.` ↔ `⠠⠃⠕⠃⠀⠍⠁⠅⠑⠎⠀⠁⠀⠏⠁⠎⠎⠆⠀⠺⠑⠀⠎⠉⠕⠗⠑⠲`: 한 `<p>` 안에 영문 줄과 점자 줄이 `<br>`로 나뉜 배치. 세미콜론 강조(brlemphasis)는 점자에 서체 기호가 없어 태그를 버린다.
- pages.py 수정(한 `<p>` 영문+점자 배치 `_split_print_braille`, 콜론 없는 Yes/No 문구 `_yesno_print`), CLAUDE.md 3장 반영, pytest 212 통과. Foundation 전체에서 바뀌는 쌍은 Unit 4·5·8의 이 세 건뿐이다. analyst부터 다시 실행(사용자 지시로 재시도 한도와 별개).

## 2026-12-09 따옴표·줄임표 기호 이름표 (사용자 결정)
- `/uebliterary/unit5a` 표의 `Opening/Closing Quotation Marks (")` ↔ `⠦`·`⠴`는 영문이 둘 다 `"`라 같은 문자-다른 점자로 버려졌고, `Ellipsis (3 periods)` ↔ `⠲⠲⠲`은 Ellipsis가 문자로 갈리는 이름이라 버려졌다.
- 사용자 요청으로 방향 있는 따옴표 `“` `”`(UEB 7.6), 사이트가 세 마침표라 밝힌 줄임표 `...`(UEB 7.3)로 적어 수집한다. 같은 규칙으로 `Opening/Closing Single Quotation Mark (')` ↔ `⠠⠦`·`⠠⠴`도 `‘` `’`로 수집한다(pages.PUNCT_NAMES).

## 2026-12-09 따옴표 방향·작은따옴표 grade
- 사용자 결정: 영문의 곧은 따옴표를 여는 “ ‘ · 닫는 ” ’로 구분해 적는다(UEB 7.6). 방향을 확정할 수 없는 항목은 원문 그대로.
- 사용자 결정: 기호표의 ‘ ↔ ⠠⠦(engine_g2)와 ’ ↔ ⠠⠴(engine_g1)가 grade 2·1로 갈린 것을 통일한다. 축약이 없으므로 grade 1(규칙 비축약 일치 rule_g1을 engine_g2보다 먼저 판별, UEB Section 10, 2.5.5).

## 2026-12-09 단어 표 추가 수집(--word-table)
- 사용자 요청: Foundation 5b First Two Letters 표가 수집되지 않았으니 추가하고, 같은 유형의 빠진 표도 확인해 수집한다.
- analyze 옵션 추가: `--word-table /uebliterary/unit5b#0` (기존 옵션 `--sentence-table`·`--exclude`·`--word-table`은 plan.json 그대로 유지)
- 근거: 표가 실제 단어와 사이트 점자를 직접 짝지어 보여 준다(0장). shortform UEB 10.9, 초성 축약 UEB 10.5, wordsign UEB 10.1~10.3.
