
## 2026-12-08 객관식 범위 확대
- 영문→점자를 묻는 문구(문구에 braille, 점자→영문 방향 제외) + 영문 legend + 점자 보기인 객관식을 모두 대상으로 한다(사용자 결정). 이 Unit 연습 페이지에 새로 대상이 된 문항이 있어 보기별 화면을 다시 받는다.

## 2026-12-08 지문 사이트 오류 문장 하나만 제외 (사용자 결정)
- /uebliterary/unit9reading 마지막 문장: 영문 `The flat roofs on the houses allowed people to sleep right outside during the hottest days.` ↔ 점자 `The houses had flat roofs so that people could sleep…`(⠠⠮⠀⠓⠳⠎⠑⠎⠀⠸⠓⠀⠋⠇⠁⠞⠀⠗⠕⠷⠎⠀⠎⠀⠞⠀⠏⠀⠉⠙⠀⠎⠇⠑⠑⠏⠀⠐⠗⠀⠳⠞⠎⠊⠙⠑⠀⠙⠥⠗⠬⠀⠮⠀⠓⠕⠞⠞⠑⠌⠀⠐⠙⠎⠲). 내용이 다른 사이트 오류(CLAUDE.md 0장). 이 문장만 뺀다: analyze `--exclude`가 지문 문장 점자를 받으면 plan `exclude_sentences`에 두고, writer가 문장 분리 뒤 그 행을 빼며 normalize_log에 `field: sentence`, `reason: user_excluded_sentence`로 남긴다(analyze·write·validate_csv 수정, 사용자 승인). analyst를 다시 실행(다시 실행 2회째, 기존 --sentence-table unit9a#1~#3 유지).

## 2026-12-09 단어 표 추가 수집(--word-table)
- 사용자 요청: Foundation 5b First Two Letters 표가 수집되지 않았으니 추가하고, 같은 유형의 빠진 표도 확인해 수집한다.
- analyze 옵션 추가: `--word-table /uebliterary/unit9a#0` (기존 옵션 `--sentence-table`·`--exclude`·`--word-table`은 plan.json 그대로 유지)
- 근거: 표가 실제 단어와 사이트 점자를 직접 짝지어 보여 준다(0장). shortform UEB 10.9, 초성 축약 UEB 10.5, wordsign UEB 10.1~10.3.
