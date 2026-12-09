
## 2026-12-08 객관식 문구 "transcribed correctly" 포함
- "Which sentence/phrase/word is transcribed correctly for:", "Is this math problem/sentence transcribed correctly?"(Yes/No)도 영문→점자 객관식 대상(사용자 결정). 방향은 구조 검사로 보장, 정답 확인 기준은 그대로.

## 2026-12-09 단어 표 추가 수집(--word-table)
- 사용자 요청: Foundation 5b First Two Letters 표가 수집되지 않았으니 추가하고, 같은 유형의 빠진 표도 확인해 수집한다.
- analyze 옵션 추가: `--word-table /uebliterary/unit6a#3 /uebliterary/unit6b#0` (기존 옵션 `--sentence-table`·`--exclude`·`--word-table`은 plan.json 그대로 유지)
- 근거: 표가 실제 단어와 사이트 점자를 직접 짝지어 보여 준다(0장). shortform UEB 10.9, 초성 축약 UEB 10.5, wordsign UEB 10.1~10.3.

## 2026-12-09 축약 위치 괄호 단어 표 추가(--word-table)
- 사용자 요청: v1에 있던 `(ch)ur(ch)` → church 같은 단어가 v4에 없으니 추가 수집.
- analyze 옵션 추가: `--word-table /uebliterary/unit6a#2`. 점자에 괄호 기호 ⠐⠣가 없어 writer가 괄호를 지운다(CLAUDE.md 1장 "축약 위치 괄호만 지운다").

## 2026-12-09 약자 설명 줄 확인
- 사용자 요청: `The puppy wags its tail so much.`가 수집되지 않은 이유 확인·수집.
- 이유: 약자 설명 줄 `The puppy wags xs tail so m(ch).`의 `xs`가 `its`의 글자 순서와 달라 확정 불가로 버렸다.
- 조치: 같은 페이지 shortform 표가 `its | xs | ⠭⠎`를 보여 주므로(UEB 10.9) 그 짝으로 약자 설명 줄을 확인하게 했다. analyze 옵션 변화 없음.
