
## 2026-12-08 객관식 범위 확대
- 영문→점자를 묻는 문구(문구에 braille, 점자→영문 방향 제외) + 영문 legend + 점자 보기인 객관식을 모두 대상으로 한다(사용자 결정). 이 Unit 연습 페이지에 새로 대상이 된 문항이 있어 보기별 화면을 다시 받는다.

## 2026-12-08 객관식 문구 "transcribed correctly" 포함
- "Which sentence/phrase/word is transcribed correctly for:", "Is this math problem/sentence transcribed correctly?"(Yes/No)도 영문→점자 객관식 대상(사용자 결정). 방향은 구조 검사로 보장, 정답 확인 기준은 그대로.

## 2026-12-08 사이트 오류 2쌍 제외(--exclude), 재시도 한도 초과 1회 추가 허용(사용자 결정)
- `/uebliterary/unit14b` `Sandra was behind on the paper that was due today.` ↔ `⠠⠁⠯⠗⠁…`: 점자가 "Aandra"로 영문과 내용이 다르다(0장 사이트 오류).
- `/uebliterary/unit14b` `Aren't below and beneath the same thing?` ↔ `⠠⠜⠑⠝⠄⠞…`: "en" 글자열에 groupsign ⠢를 써야 하는데(UEB 10.6.8, 예 "haven't") 풀어 썼다. 사이트 점자를 고치지 않고 제외한다(0장).

## 2026-12-09 단어 표 추가 수집(--word-table)
- 사용자 요청: Foundation 5b First Two Letters 표가 수집되지 않았으니 추가하고, 같은 유형의 빠진 표도 확인해 수집한다.
- analyze 옵션 추가: `--word-table /uebliterary/unit14a#0 /uebliterary/unit14b#0` (기존 옵션 `--sentence-table`·`--exclude`·`--word-table`은 plan.json 그대로 유지)
- 근거: 표가 실제 단어와 사이트 점자를 직접 짝지어 보여 준다(0장). shortform UEB 10.9, 초성 축약 UEB 10.5, wordsign UEB 10.1~10.3.
