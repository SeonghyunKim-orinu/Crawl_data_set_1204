# Unit 4 사용자 결정

## 2026-12-04
- 상황 1: 수집 도중(18:36:59) 다른 세션(1204-38)이 `src/scraper/pages.py`를 고쳐, lesson `/uebliterary/unit4`의 기대 항목 수가 10 → 11로 바뀜(`9=5+4` ↔ `⠼⠊⠀⠐⠶⠀⠼⠑⠐⠖⠼⠙` 추가).
- 결정 1: 사용자가 의도된 수정(약자 판정 버그 수정)임을 확인. Unit 4를 analyst부터 다시 실행해 11쌍으로 만든다.
- 상황 2: 집계 표시 쌍 `|||| |||| ||` ↔ `⠸⠸⠸⠸⠒⠀⠸⠸⠸⠸⠒⠀⠸⠸`의 Print가 영단어가 아닌 기호임.
- 결정 2: **수집한다**. 인쇄 기호가 점자에도 그대로 있으므로 내용으로 본다(1장 "영문은 실제 영어만"의 판단 기준).

## 2026-12-07 (Nemeth 5 결정에 따른 변경)
- 집계 표시 쌍 `|||| |||| ||` ↔ `⠸⠸⠸⠸⠒⠀⠸⠸⠸⠸⠒⠀⠸⠸`은 HTML의 `<del>`(취소선)이 영문에서 빠져 뜻이 달라지므로 **제외**한다(사용자 결정, 결정 2를 바꿈). 재수집·재작성 때 반영.

## 2026-12-08 객관식 문구 "transcribed correctly" 포함
- "Which sentence/phrase/word is transcribed correctly for:", "Is this math problem/sentence transcribed correctly?"(Yes/No)도 영문→점자 객관식 대상(사용자 결정). 방향은 구조 검사로 보장, 정답 확인 기준은 그대로.

## 2026-12-08 validate_csv.py B11 예외 (사용자 승인)
- 수식 항목(규칙 grade 1 후보 없음, g1_unsupported)도 사이트 점자가 엔진 grade 1과 같으면(engine_g1) 사이트 점자 grade 1 행만 둔다(CLAUDE.md 1장 "Grade 행 규칙"). validate_csv.py B11이 이 행을 오류로 보던 것을 사용자 승인으로 고쳤다(그 행의 근거는 B11-4가 확인). 데이터는 바꾸지 않았고 다시 실행 횟수에 넣지 않는다.

## 2026-12-08 연산 기호가 다른 grade 1 후보 제외 (사용자 결정)
- `10-2`(사이트 ⠐⠤ 빼기 → 규칙 ⠤ 붙임표), `100x52`(사이트 ⠐⠦ 곱하기 → 규칙 글자 x ⠭)의 규칙 grade 1은 엔진과 같아도 사이트가 확인한 뜻과 어긋난다. 사이트 점자와 후보의 연산·비교 기호(UEB 3.17: ⠐⠖ ⠐⠤ ⠐⠦ ⠐⠌ ⠐⠶ ⠈⠣ ⠈⠜) 수가 다르면 grade 1을 만들지 않는다(g1_unsupported). write.py에 반영, 사이트 grade 2 행은 그대로. Foundation 1~21에서 이 두 항목만 해당. Unit 4 writer를 다시 실행(다시 실행 1회째).

## 2026-12-08 빠졌던 쌍 추가(사용자 결정: "세 건 모두 pages.py 고쳐서 넣고 Unit 4·5·8 다시 돌려줘")
- `/uebliterary/unit4` `|||||   |||` ↔ `⠸⠸⠸⠸⠸⠀⠸⠸⠸`: 한 `<p>` 안에 영문 줄과 점자 줄이 `<br>`로 나뉜 배치. tally 기호 `|`가 점자 `⠸`에도 있어 내용이다(2026-12-04 Unit 4 결정 2). 취소선이 없는 쌍이라 M31(`<del>`) 제외에 해당하지 않는다.
- pages.py 수정(한 `<p>` 영문+점자 배치 `_split_print_braille`, 콜론 없는 Yes/No 문구 `_yesno_print`), CLAUDE.md 3장 반영, pytest 212 통과. Foundation 전체에서 바뀌는 쌍은 Unit 4·5·8의 이 세 건뿐이다. analyst부터 다시 실행(사용자 지시로 재시도 한도와 별개).

## 2026-12-09 연산 기호 이름표 Minus·Multiplication (사용자 결정)
- 표 `Minus (-)` ↔ `⠐⠤`은 영문 `-`가 붙임표로 읽혀(엔진 grade 1·2 모두 `⠤`) grade 판별이 undetermined → grade 2였고, `Multiplication (x)` ↔ `⠐⠦`은 `x`가 글자라 수집하지 않았다.
- UEB 3.17에 따라 `⠐⠤`는 minus sign, `⠐⠦`는 multiplication sign이므로 이름이 가리키는 기호 문자 `−`(U+2212)·`×`로 적는다(pages.OPERATION_NAMES). 두 행 모두 엔진 grade 1과 같아(engine_g1) grade 1 행이 된다.
- 본문 수식 `10-2`, `100x52`는 사이트 원문 글자 그대로 두므로 grade 2 그대로다(원문을 고치지 않는다).
