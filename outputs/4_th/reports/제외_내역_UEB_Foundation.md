# UEB_Foundation(v4) 수집 제외 내역

작성 2026-12-08. 대상: `docs/targets.csv`의 UEB_Foundation Unit 1~21(페이지 90개). 사이트에 있지만 최종 TSV(`outputs/4_th/UEB_Foundation/Unit_{N}/Chapter{N}.tsv`)에 들어가지 않은 것을 항목마다 이유와 함께 적는다. 근거는 각 Unit의 `plan.json`·`parsed.jsonl`·`processed.jsonl`·`normalize_log.jsonl`·`engine_check.jsonl`·`decisions.md`와 캐시 `data/raw_v4/`를 `pages.py` 판정 함수로 다시 확인한 결과다(데이터·코드는 바꾸지 않았다).

> **2026-12-09 갱신**: 사용자 결정(2026-12-09)으로 Unit 2·3 단어 표, 기호 이름표 일부, 점자→영문 3지선다, 점자 1칸 단어를 새로 수집했다. 아래 Unit별 표와 목록은 2026-12-08 기준이므로, 현재 아직 수집하지 않은 데이터는 문서 끝 "2026-12-09 갱신: 아직 수집하지 않은 데이터" 절(네 과정 전체)을 본다.

세는 기준
- 페이지 제외: plan `type: skip`인 페이지 수.
- 본문·표 미수집: lesson 페이지에서 수집하지 않은 점자 문단(줄이 나뉜 블록은 1개), 표(표 1개를 1개로), 설명문 안 인라인 점자(문단 1개를 1개로). 사이트 오류로 뺀 쌍은 "사이트 오류 제외"에만 센다.
- 연습 문항 미수집: practice 페이지의 문항(번호) 중 행이 되지 않은 것.
- 지문: reading 페이지에서 점자와 짝짓지 못한 영문 문단 수(문장 단위 제외는 "사이트 오류 제외").
- 정책 제외: writer가 정책으로 뺀 행(normalize_log `field: row`).
- 사이트 오류 제외: 사용자 결정 `--exclude`로 뺀 쌍·지문 문장.
- grade 1 미생성: `engine_check.jsonl`에서 `line: null`인 grade 1 후보(항목 수). 사이트 점자가 grade 1로 판별되어 grade 2 행이 없는 항목은 규칙에 따른 것이라 누락으로 세지 않고 Unit마다 참고로 적는다.
- LaTeX 미생성: `latex_status`가 `latex_unsupported`·`latex_currency_conflict`인 항목. `no_math`(수식 없음)는 세지 않는다.

| Unit | 페이지 제외 | 본문·표 미수집 | 연습 문항 미수집 | 지문 | 정책 제외 | 사이트 오류 제외 | grade 1 미생성 | LaTeX 미생성 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0 | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2 | 0 | 1 | 2 | 0 | 0 | 0 | 0 | 0 |
| 3 | 1 | 8 | 3 | 0 | 0 | 0 | 1 | 0 |
| 4 | 0 | 5 | 7 | 0 | 0 | 0 | 8 | 2 |
| 5 | 1 | 4 | 6 | 0 | 0 | 0 | 3 | 0 |
| 6 | 1 | 5 | 9 | 0 | 0 | 0 | 9 | 0 |
| 7 | 1 | 3 | 4 | 0 | 0 | 0 | 5 | 0 |
| 8 | 0 | 8 | 8 | 0 | 0 | 1 | 4 | 0 |
| 9 | 1 | 1 | 4 | 0 | 0 | 1 | 5 | 0 |
| 10 | 0 | 6 | 4 | 0 | 0 | 0 | 18 | 1 |
| 11 | 1 | 10 | 4 | 0 | 0 | 1 | 11 | 5 |
| 12 | 1 | 3 | 4 | 0 | 0 | 0 | 9 | 0 |
| 13 | 0 | 9 | 4 | 0 | 0 | 1 | 20 | 0 |
| 14 | 1 | 3 | 3 | 0 | 0 | 2 | 5 | 0 |
| 15 | 1 | 5 | 3 | 0 | 0 | 0 | 6 | 0 |
| 16 | 0 | 7 | 13 | 0 | 0 | 1 | 21 | 4 |
| 17 | 1 | 2 | 4 | 0 | 0 | 0 | 5 | 0 |
| 18 | 1 | 2 | 5 | 0 | 0 | 2 | 5 | 5 |
| 19 | 0 | 5 | 2 | 0 | 0 | 0 | 12 | 0 |
| 20 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 21 | 1 | 0 | 0 | 0 | 0 | 4 | 2 | 0 |
| 합계 | **14** | **90** | **89** | **0** | **0** | **13** | **149** | **17** |

참고: 사이트 점자가 grade 1로 판별되어 grade 2 행 없이 grade 1 행만 둔 항목은 모두 135개다(engine_g1 112, rule_g1 23; CLAUDE.md 1장 "Grade 행 규칙"). 누락이 아니다.

한눈에 보는 주요 사유
- 페이지: 쓰기 연습(writing) 페이지는 사이트에 점자 정답이 없고, `unit18b`(공간 배치 수식)·`unit20a`(점자 고유 서식)·`practice/20`(점자 보기만 있는 객관식)은 1:1 쌍이 없다.
- 본문·표: 대부분 기호 이름표, 축약어 목록 표, 설명문 안 인라인 점자다. 문장 쌍으로 빠진 것은 `<del>` 집계 표시, 약자 설명 줄 확정 불가, 단어 수 불일치 2건뿐이다.
- 연습: 짝짓기, 참/거짓, 점자→영문 방향, 빈칸 채우기, 정답이 No인 Yes/No가 대부분이다.
- grade 1: 엔진 grade 1이 `th` `wh` `sh` `st` `ch` `ing` 같은 축약을 써서 규칙 결과와 달라진 경우(g1_engine_mismatch)와, 대응표에 없는 글자(서체 태그, TeX, `¼` `¢` `©` `™` `é` `△` `=` `>` 등)가 든 경우(g1_unsupported)다.


## Unit 1

최종 TSV `outputs/4_th/UEB_Foundation/Unit_1/Chapter1.tsv`: 70행(grade 2 0 / grade 1 70).

### 페이지 제외

없음.

### 본문·표 미수집 (lesson)

- `/uebliterary/unit1`
  - 인라인 점자 <p> `A braille character is made by raising a pattern of dots in the cell. The letter "a" is made by raising dot 1 …` — 점자 `⠁` — 설명문 안에 끼운 인라인 점자(기호·글자·단어 예시). 영문이 설명문이라 1:1 쌍이 아니다 — CLAUDE.md 3장 lesson 정의(점자 `<p>`·표만 대상), 3장 "본문 쌍 규칙"
  - 인라인 점자 <h2> `The Braille Numeric Indicator: ⠼` — 점자 `⠼` — 제목 안의 기호 점자(기호 이름 + 점자). 설명용 기호 표시이며 전사 쌍이 아니다 — CLAUDE.md 3장 lesson 정의(점자 `<p>`·표만 대상)
  - 인라인 점자 <p> `Braille numbers are made by placing the numeric indicator before the braille letters a through j. The number 1…` — 점자 `⠼⠁` — 설명문 안에 끼운 인라인 점자(기호·글자·단어 예시). 영문이 설명문이라 1:1 쌍이 아니다 — CLAUDE.md 3장 lesson 정의(점자 `<p>`·표만 대상), 3장 "본문 쌍 규칙"

### 연습 문항 미수집 (practice)

- `/uebliterary/practice/1a`: 문항 10개 중 수집 10, 미수집 0
- `/uebliterary/practice/1b`: 문항 10개 중 수집 10, 미수집 0

### 지문

- `/uebliterary/unit1reading`: 영문 문단 전부가 점자와 짝지어짐(빠진 문단 0). 문장 단위 제외는 아래 "사이트 오류 제외".

### 정책 제외 (writer)

없음(normalize_log에 `field: row` 없음).

### 사이트 오류 제외 (사용자 결정 `--exclude`)

없음.

### grade 1 미생성

참고(누락 아님): 사이트 점자가 grade 1로 판별되어 grade 2 행 없이 grade 1 행만 둔 항목 70개(engine_g1 47, rule_g1 23). CLAUDE.md 1장 "Grade 행 규칙"에 따른 것이다.

없음.

### LaTeX 미생성

없음.


## Unit 2

최종 TSV `outputs/4_th/UEB_Foundation/Unit_2/Chapter2.tsv`: 47행(grade 2 23 / grade 1 24).

### 페이지 제외

없음.

### 본문·표 미수집 (lesson)

- `/uebliterary/unit2`
  - 표 #0(점자 칸 23개): 영문 칸 `Braille, Print, Word, b, but, c, can, d, do, e, every, f, from, g, go, h, have, j, just, k, knowledge, l, like…` / 점자 `⠃ ⠉ ⠙ ⠑ ⠋ ⠛ ⠓ ⠚ ⠅ ⠇ ⠍ ⠝ ⠏ ⠟ ⠗ …` — 알파벳 낱말약자 목록 표(점자 | 글자 | 단어 가로 배치, `⠃ b but` …). 축약어 자체 나열 — CLAUDE.md 3장 "표"(수집하지 않는 표). 1칸 점자라 1장 "단어 하나짜리 항목"에도 걸린다

### 연습 문항 미수집 (practice)

- `/uebliterary/practice/2`: 문항 10개 중 수집 8, 미수집 2
  - Q2: 문구 `What does the following phrase say?`, 제시 `⠊⠀⠁⠍⠀⠎⠀⠧⠀⠃⠥⠎⠽⠀⠵⠀⠽⠀⠉⠀⠎⠑⠑`, 보기 `['i am very busy as you will see', 'i am not very busy like you can see', 'i am so very bu…` — 점자→영문 방향(점자를 보고 영문 보기를 고름) — CLAUDE.md 3장 "객관식"(영문→점자만 대상)
  - Q8: 문구 `What does the following sentence say?`, 제시 `⠊⠀⠺⠀⠙⠀⠭⠀⠎⠀⠞⠀⠽⠀⠙⠀⠝⠀⠓⠀⠞⠕`, 보기 `['i will do it so that you do not have to', 'i can do it so that you will not have to', 'i…` — 점자→영문 방향(점자를 보고 영문 보기를 고름) — CLAUDE.md 3장 "객관식"(영문→점자만 대상)

### 지문

- `/uebliterary/unit2reading`: 영문 문단 전부가 점자와 짝지어짐(빠진 문단 0). 문장 단위 제외는 아래 "사이트 오류 제외".

### 정책 제외 (writer)

없음(normalize_log에 `field: row` 없음).

### 사이트 오류 제외 (사용자 결정 `--exclude`)

없음.

### grade 1 미생성

참고(누락 아님): 사이트 점자가 grade 1로 판별되어 grade 2 행 없이 grade 1 행만 둔 항목 1개(engine_g1 1). CLAUDE.md 1장 "Grade 행 규칙"에 따른 것이다.

없음.

### LaTeX 미생성

없음.


## Unit 3

최종 TSV `outputs/4_th/UEB_Foundation/Unit_3/Chapter3.tsv`: 77행(grade 2 38 / grade 1 39).

### 페이지 제외

- `/uebliterary/unit3writing` — Section `Unit 3 Writing Workout`: 쓰기 연습(writing) 페이지: 영문 지문만 있고 점자는 사용자가 입력한다. 사이트에 점자 정답이 없다 — CLAUDE.md 3장 `writing`(항상 skip), 사용자 결정 2026-12-04

### 본문·표 미수집 (lesson)

- `/uebliterary/unit3a`
  - 표 #0(점자 칸 5개): 영문 칸 `and, for, of, the, with` / 점자 `⠯ ⠿ ⠷ ⠮ ⠾` — 축약어 자체를 나열한 표(and, for, of, the, with) — CLAUDE.md 3장 "표"(수집하지 않는 표)
- `/uebliterary/unit3b`
  - 표 #0(점자 칸 5개): 영문 칸 `Capital Letter, Capital Word, Period, Question Mark, Exclamation Point` / 점자 `⠠ ⠠⠠ ⠲ ⠦ ⠖` — 기호 이름표(Capital Letter, Capital Word, Period, Question Mark, Exclamation Point). 칸별 단어 수가 맞지 않아 이름표로 판정 — CLAUDE.md 3장 "표"
  - 표 #1(점자 칸 13개): 영문 칸 `cap. word, hey, excl. pt., cap., can, you, wait, ?, cap., my, feet, hurt, .` / 점자 `⠠⠠ ⠓⠑⠽ ⠖ ⠠ ⠉ ⠽ ⠺⠁⠊⠞ ⠦ ⠠ ⠍⠽ ⠋⠑⠑…` — 문장 표지만 영문 칸에 기호 설명(`cap. word`, `excl. pt.`, `cap.`)이 있어 칸별 단어 수가 맞지 않는다(이름표로 판정) — CLAUDE.md 3장 "표"
  - 인라인 점자 <p> `Capital letter indicator: ⠠` — 점자 `⠠` — 설명문 안에 끼운 인라인 점자(기호·글자·단어 예시). 영문이 설명문이라 1:1 쌍이 아니다 — CLAUDE.md 3장 lesson 정의(점자 `<p>`·표만 대상), 3장 "본문 쌍 규칙"
  - 인라인 점자 <p> `Capital word indicator: ⠠⠠` — 점자 `⠠⠠` — 설명문 안에 끼운 인라인 점자(기호·글자·단어 예시). 영문이 설명문이라 1:1 쌍이 아니다 — CLAUDE.md 3장 lesson 정의(점자 `<p>`·표만 대상), 3장 "본문 쌍 규칙"
  - 인라인 점자 <p> `Period: ⠲` — 점자 `⠲` — 설명문 안에 끼운 인라인 점자(기호·글자·단어 예시). 영문이 설명문이라 1:1 쌍이 아니다 — CLAUDE.md 3장 lesson 정의(점자 `<p>`·표만 대상), 3장 "본문 쌍 규칙"
  - 인라인 점자 <p> `Question mark: ⠦` — 점자 `⠦` — 설명문 안에 끼운 인라인 점자(기호·글자·단어 예시). 영문이 설명문이라 1:1 쌍이 아니다 — CLAUDE.md 3장 lesson 정의(점자 `<p>`·표만 대상), 3장 "본문 쌍 규칙"
  - 인라인 점자 <p> `Exclamation point: ⠖` — 점자 `⠖` — 설명문 안에 끼운 인라인 점자(기호·글자·단어 예시). 영문이 설명문이라 1:1 쌍이 아니다 — CLAUDE.md 3장 lesson 정의(점자 `<p>`·표만 대상), 3장 "본문 쌍 규칙"

### 연습 문항 미수집 (practice)

- `/uebliterary/practice/3`: 문항 10개 중 수집 7, 미수집 3
  - Q1: 문구 `What does this phrase say?`, 제시 `⠛⠗⠯⠀⠏⠯⠁⠀⠿⠞`, 보기 `['grand panda fort', 'grand profit withheld', 'dandy candy theme', 'perform for them']` — 점자→영문 방향(점자를 보고 영문 보기를 고름) — CLAUDE.md 3장 "객관식"(영문→점자만 대상)
  - Q2: 문구 `Match the word to the braille contraction.`, 표 `1. and a. ⠿2. for b. ⠯3. of c. ⠮4. with d. ⠾5. the e. ⠷` — 짝짓기 문항(기호·축약어 대응 표). 영문↔점자 문장 쌍이 아니다 — CLAUDE.md 3장 "객관식"(짝짓기는 대상 아님), 3장 "표"(축약어 자체)
  - Q9: 문구 `What does this phrase say?`, 제시 `⠿⠛⠑⠞⠀⠮⠀⠉⠯⠽`, 보기 `['forget the candy', 'withhold for candles', 'forge the dandy', 'sugar and coffee']` — 점자→영문 방향(점자를 보고 영문 보기를 고름) — CLAUDE.md 3장 "객관식"(영문→점자만 대상)

### 지문

- `/uebliterary/unit3reading`: 영문 문단 전부가 점자와 짝지어짐(빠진 문단 0). 문장 단위 제외는 아래 "사이트 오류 제외".

### 정책 제외 (writer)

없음(normalize_log에 `field: row` 없음).

### 사이트 오류 제외 (사용자 결정 `--exclude`)

없음.

### grade 1 미생성

참고(누락 아님): 사이트 점자가 grade 1로 판별되어 grade 2 행 없이 grade 1 행만 둔 항목 2개(engine_g1 2). CLAUDE.md 1장 "Grade 행 규칙"에 따른 것이다.

- #31 `They just go off with no respect for others.` (`/uebliterary/unit3reading`) — g1_engine_mismatch: 엔진 grade 1과 다름: `They` 규칙 ⠠⠞⠓⠑⠽ / 엔진 ⠠⠹⠑⠽ (엔진 grade 1이 축약 ⠹을 씀(엔진 오류))

### LaTeX 미생성

없음.


## Unit 4

최종 TSV `outputs/4_th/UEB_Foundation/Unit_4/Chapter4.tsv`: 32행(grade 2 13 / grade 1 19).

### 페이지 제외

없음.

### 본문·표 미수집 (lesson)

- `/uebliterary/unit4`
  - 영문 `|||| |||| ||` / 점자 `⠸⠸⠸⠸⠒⠀⠸⠸⠸⠸⠒⠀⠸⠸` — 영문에 취소선 `<del>`(집계 표시의 다섯째 막대)이 있어 영문 글자로 나타낼 수 없다 — CLAUDE.md 3장 "본문 쌍 규칙"(버리는 쌍), Unit 4 decisions.md 2026-12-07
  - 표 #0(점자 칸 5개): 영문 칸 `Plus (+), Minus (-), Multiplication (x), Multiplication dot (∙), Divided by (÷)` / 점자 `⠐⠖ ⠐⠤ ⠐⠦ ⠐⠲ ⠐⠌` — 기호 이름표(`이름 | 점자` 가로 배치). 왼쪽이 영문 원문이 아니라 기호 이름이다 — CLAUDE.md 3장 "표"(기호·서체·도형 이름표는 수집하지 않음)
  - 표 #1(점자 칸 3개): 영문 칸 `Equals (=), Less than (<), Greater than (>)` / 점자 `⠐⠶ ⠈⠣ ⠈⠜` — 기호 이름표(`이름 | 점자` 가로 배치). 왼쪽이 영문 원문이 아니라 기호 이름이다 — CLAUDE.md 3장 "표"(기호·서체·도형 이름표는 수집하지 않음)
  - 표 #2(점자 칸 2개): 영문 칸 `Tally Mark ( ||||| ), Strikethrough` / 점자 `⠸ ⠒` — 기호 이름표(`이름 | 점자` 가로 배치). 왼쪽이 영문 원문이 아니라 기호 이름이다 — CLAUDE.md 3장 "표"(기호·서체·도형 이름표는 수집하지 않음)
  - 인라인 점자 <p> `||||| ||| ⠸⠸⠸⠸⠸⠀⠸⠸⠸` — 점자 `⠸⠸⠸⠸⠸⠀⠸⠸⠸` — 영문(`||||| |||`)과 점자가 한 `<p>` 안에 `<br>`로 붙어 있는 배치. lesson 유형은 점자만 든 `<p>`와 표만 읽는다(CLAUDE.md 3장 lesson 정의, "여기에 없는 유형은 추측해서 파싱하지 않는다"). 같은 단원의 `<del>` 집계 표시와 같은 기호 예시다

### 연습 문항 미수집 (practice)

- `/uebliterary/practice/4`: 문항 15개 중 수집 8, 미수집 7
  - Q1: 문구 `Is this math problem transcribed correctly? 32 > 22`, 제시 `⠼⠉⠃⠀⠈⠣⠀⠼⠃⠃`, 보기 `['Yes', 'No']` — Yes/No 문항인데 정답이 No(일부러 틀리게 쓴 점자) — CLAUDE.md 3장 "객관식"(정답 Yes일 때만)
  - Q7: 문구 `What does this math problem say?`, 제시 `⠸⠸⠸⠸⠒⠀⠸⠸⠸⠸⠒⠀⠸⠸⠸⠸⠒⠀⠸`, 보기 `['|||| |||| |||| |', '||||- ||||- ||||- |', '|||| |||| |||| |']` — 점자→영문 방향(점자를 보고 영문 보기를 고름) — CLAUDE.md 3장 "객관식"(영문→점자만 대상)
  - Q8: 문구 `Match the print symbol to the braille symbol.`, 표 `1. + a. ⠐⠤2. - b. ⠐⠖3. x c. ⠐⠲4. ÷ d. ⠐⠌5. ∙ (times dot) e. ⠐⠦` — 짝짓기 문항(기호·축약어 대응 표). 영문↔점자 문장 쌍이 아니다 — CLAUDE.md 3장 "객관식"(짝짓기는 대상 아님), 3장 "표"(축약어 자체)
  - Q9: 문구 `True or False: No space is left before and after a sign of operation.`, 보기 `['True', 'False']` — 참/거짓 지식 문항(점자 없음) — CLAUDE.md 3장 "객관식"(대상 아님)
  - Q10: 문구 `Match the braille symbol to the print symbol.`, 표 `1. ⠐⠶ a. <2. ⠈⠣ b. =3. ⠈⠜ c. >` — 짝짓기 문항(기호·축약어 대응 표). 영문↔점자 문장 쌍이 아니다 — CLAUDE.md 3장 "객관식"(짝짓기는 대상 아님), 3장 "표"(축약어 자체)
  - Q13: 문구 `Is this math problem transcribed correctly? 10 < 12`, 제시 `⠼⠁⠚⠈⠣⠼⠁⠃`, 보기 `['Yes', 'No']` — Yes/No 문항인데 정답이 No(일부러 틀리게 쓴 점자) — CLAUDE.md 3장 "객관식"(정답 Yes일 때만)
  - Q14: 문구 `True or False: A space is left before and after a sign of comparison.`, 보기 `['True', 'False']` — 참/거짓 지식 문항(점자 없음) — CLAUDE.md 3장 "객관식"(대상 아님)

### 정책 제외 (writer)

없음(normalize_log에 `field: row` 없음).

### 사이트 오류 제외 (사용자 결정 `--exclude`)

없음.

### grade 1 미생성

참고(누락 아님): 사이트 점자가 grade 1로 판별되어 grade 2 행 없이 grade 1 행만 둔 항목 10개(engine_g1 10). CLAUDE.md 1장 "Grade 행 규칙"에 따른 것이다.

- #2 `10-2` (`/uebliterary/unit4`) — g1_unsupported: 사이트의 빼기 기호 ⠐⠤(UEB 3.17)를 규칙 후보는 붙임표 ⠤로 옮겨 뜻이 다르다 — Unit 4 decisions.md 2026-12-08, write.py `OPERATION_SIGNS`
- #3 `100x52` (`/uebliterary/unit4`) — g1_unsupported: 사이트의 곱하기 기호 ⠐⠦(UEB 3.17)를 규칙 후보는 글자 x ⠭로 옮겨 뜻이 다르다 — Unit 4 decisions.md 2026-12-08, write.py `OPERATION_SIGNS`
- #7 `24∙8=` (`/uebliterary/unit4`) — g1_unsupported: 대응표에 없는 기호 `∙`, `=`(낱말 `24∙8=`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #9 `true or false 6x6<38` (`/uebliterary/unit4`) — g1_unsupported: 대응표에 없는 기호 `<`(낱말 `6x6<38`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #12 `27-15 > 10` (`/uebliterary/practice/4`) — g1_unsupported: 대응표에 없는 기호 `>`(낱말 `>`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #14 `6x4 > 20` (`/uebliterary/practice/4`) — g1_unsupported: 대응표에 없는 기호 `>`(낱말 `>`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #15 `8x4 = 32` (`/uebliterary/practice/4`) — g1_unsupported: 대응표에 없는 기호 `=`(낱말 `=`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #18 `7 = 11-4` (`/uebliterary/practice/4`) — g1_unsupported: 대응표에 없는 기호 `=`(낱말 `=`) — CLAUDE.md 1장 "grade 1 생성 규칙"

### LaTeX 미생성

- #4 `7∙8` (`/uebliterary/unit4`) — latex_unsupported: 역대응표에 없는 수식 기호 `∙` — CLAUDE.md 1장 "LaTeX 표기"(latex_unsupported)
- #7 `24∙8=` (`/uebliterary/unit4`) — latex_unsupported: 역대응표에 없는 수식 기호 `∙` — CLAUDE.md 1장 "LaTeX 표기"(latex_unsupported)


## Unit 5

최종 TSV `outputs/4_th/UEB_Foundation/Unit_5/Chapter5.tsv`: 65행(grade 2 32 / grade 1 33).

### 페이지 제외

- `/uebliterary/unit5writing` — Section `Unit 5 Writing Workout`: 쓰기 연습(writing) 페이지: 영문 지문만 있고 점자는 사용자가 입력한다. 사이트에 점자 정답이 없다 — CLAUDE.md 3장 `writing`(항상 skip), 사용자 결정 2026-12-04

### 본문·표 미수집 (lesson)

- `/uebliterary/unit5a`
  - 표 #0(점자 칸 8개): 영문 칸 `Comma (,), Apostrophe ('), Opening Quotation Marks ("), Closing Quotation Marks ("), Semicolon (;), Colon (:),…` / 점자 `⠂ ⠄ ⠦ ⠴ ⠆ ⠒ ⠤ ⠲⠲⠲` — 기호 이름표(`이름 | 점자` 가로 배치). 왼쪽이 영문 원문이 아니라 기호 이름이다 — CLAUDE.md 3장 "표"(기호·서체·도형 이름표는 수집하지 않음)
  - 표 #1(점자 칸 2개): 영문 칸 `Opening Single Quotation Mark ('), Closing Single Quotation Mark (')` / 점자 `⠠⠦ ⠠⠴` — 기호 이름표(`이름 | 점자` 가로 배치). 왼쪽이 영문 원문이 아니라 기호 이름이다 — CLAUDE.md 3장 "표"(기호·서체·도형 이름표는 수집하지 않음)
  - 인라인 점자 <p> `Bob makes a pass; we score. ⠠⠃⠕⠃⠀⠍⠁⠅⠑⠎⠀⠁⠀⠏⠁⠎⠎⠆⠀⠺⠑⠀⠎⠉⠕⠗⠑⠲` — 점자 `⠠⠃⠕⠃⠀⠍⠁⠅⠑⠎⠀⠁⠀⠏⠁⠎⠎`, `⠆`, `⠺⠑⠀⠎⠉⠕⠗⠑⠲` — 영문과 점자가 한 `<p>` 안에 `<br>`로 붙어 있고, 세미콜론이 학습용 강조(`span.brlemphasis`)로 표시된 배치. lesson 유형은 점자만 든 `<p>`와 표만 읽는다(CLAUDE.md 3장 lesson 정의, "여기에 없는 유형은 추측해서 파싱하지 않는다")
- `/uebliterary/unit5b`
  - 표 #0(점자 칸 9개): 영문 칸 `Word, Shortform, Braille, Word, Shortform, Braille, about, ab, blind, bl, according, ac, either, ei, after, af…` / 점자 `⠁⠃ ⠃⠇ ⠁⠉ ⠑⠊ ⠁⠋ ⠋⠗ ⠁⠛ ⠇⠇ ⠁⠇` — 축약형(shortform) 목록 표(단어 | 약자 | 점자 가로 배치). 축약어 자체를 나열한 표이고, 도구는 영문 행 아래 점자 행이 있는 세로 배치 표만 읽는다 — CLAUDE.md 3장 "표"(수집하지 않는 표)

### 연습 문항 미수집 (practice)

- `/uebliterary/practice/5a`: 문항 10개 중 수집 8, 미수집 2
  - Q1: 문구 `Match the print punctuation symbol to the braille punctuation symbol.`, 표 `1. capital indicator a. ⠄2. ‘ b. ⠠3. - c. ⠆4. : d. ⠒5. ; e. ⠤` — 짝짓기 문항(기호·축약어 대응 표). 영문↔점자 문장 쌍이 아니다 — CLAUDE.md 3장 "객관식"(짝짓기는 대상 아님), 3장 "표"(축약어 자체)
  - Q9: 문구 `Match the print punctuation symbol to the braille punctuation symbol.`, 표 `1. . a. ⠦2. ? b. ⠖3. ! c. ⠂4. , d. ⠦ or ⠴5. " e. ⠲` — 짝짓기 문항(기호·축약어 대응 표). 영문↔점자 문장 쌍이 아니다 — CLAUDE.md 3장 "객관식"(짝짓기는 대상 아님), 3장 "표"(축약어 자체)
- `/uebliterary/practice/5b`: 문항 9개 중 수집 5, 미수집 4
  - Q1: 문구 `Choose the correct short form words to complete the sentence.`, 제시 `A person who is _____ should use a long white cane for safet…`, 보기 `['⠃⠇⠀⠀⠁⠉', '⠁⠋⠀⠀⠁⠛', '⠑⠊⠀⠀⠁⠃', '⠋⠗⠀⠀⠁⠉']` — 빈칸 채우기·기호 고르기(보기가 점자 조각이고 영문 문장 전체의 점자가 아님) — CLAUDE.md 3장 "객관식"(대상 아님)
  - Q2: 문구 `Match the print word to the braille shortform word.`, 표 `1. about a. ⠋⠗2. friend b. ⠁⠃3. little c. ⠁⠉4. again d. ⠁⠛5. according e. ⠇⠇` — 짝짓기 문항(기호·축약어 대응 표). 영문↔점자 문장 쌍이 아니다 — CLAUDE.md 3장 "객관식"(짝짓기는 대상 아님), 3장 "표"(축약어 자체)
  - Q6: 문구 `Choose the correct shortform words to complete the sentence.`, 제시 `A ____ bit ____ 5:30, the sun came up.`, 보기 `['⠁⠇⠀⠀⠁⠉', '⠋⠗⠀⠀⠁⠃', '⠇⠇⠀⠀⠁⠋', '⠇⠇⠀⠀⠃⠇']` — 빈칸 채우기·기호 고르기(보기가 점자 조각이고 영문 문장 전체의 점자가 아님) — CLAUDE.md 3장 "객관식"(대상 아님)
  - Q8: 문구 `Choose the correct shortform words to complete the sentence.`, 제시 `I ____ like ____ cookies.`, 보기 `['⠁⠛⠀⠀⠃⠇', '⠑⠊⠀⠀⠁⠃', '⠁⠉⠀⠀⠋⠗', '⠁⠇⠀⠀⠇⠇']` — 빈칸 채우기·기호 고르기(보기가 점자 조각이고 영문 문장 전체의 점자가 아님) — CLAUDE.md 3장 "객관식"(대상 아님)

### 지문

- `/uebliterary/unit5reading`: 영문 문단 전부가 점자와 짝지어짐(빠진 문단 0). 문장 단위 제외는 아래 "사이트 오류 제외".

### 정책 제외 (writer)

없음(normalize_log에 `field: row` 없음).

### 사이트 오류 제외 (사용자 결정 `--exclude`)

없음.

### grade 1 미생성

참고(누락 아님): 사이트 점자가 grade 1로 판별되어 grade 2 행 없이 grade 1 행만 둔 항목 4개(engine_g1 4). CLAUDE.md 1장 "Grade 행 규칙"에 따른 것이다.

- #11 `That'll do it!` (`/uebliterary/unit5a`) — g1_engine_mismatch: 엔진 grade 1과 다름: `That'll` 규칙 ⠠⠞⠓⠁⠞⠄⠇⠇ / 엔진 ⠠⠹⠁⠞⠄⠇⠇ (엔진 grade 1이 축약 ⠹을 씀(엔진 오류))
- #12 `"If I say 'go,' we run for it!"` (`/uebliterary/unit5a`) — g1_unsupported: 낱말 앞뒤의 `'`(`'go,'`)가 작은따옴표인지 아포스트로피인지 확정할 수 없다 — grade1.py
- #36 `P.S. He also sold licorice nubs, fudge bricks, cotton candy, and lollipops.` (`/uebliterary/unit5reading`) — g1_unsupported: 대문자 낱말 `P.S.` 안에 마침표가 있어 대문자 모드가 이어지는 범위(UEB 8.4)를 확정하지 않는다 — grade1.py

### LaTeX 미생성

없음.


## Unit 6

최종 TSV `outputs/4_th/UEB_Foundation/Unit_6/Chapter6.tsv`: 67행(grade 2 38 / grade 1 29).

### 페이지 제외

- `/uebliterary/unit6writing` — Section `Unit 6 Writing Workout`: 쓰기 연습(writing) 페이지: 영문 지문만 있고 점자는 사용자가 입력한다. 사이트에 점자 정답이 없다 — CLAUDE.md 3장 `writing`(항상 skip), 사용자 결정 2026-12-04

### 본문·표 미수집 (lesson)

- `/uebliterary/unit6a`
  - 표 #0(점자 칸 6개): 영문 칸 `ch, sh, th, wh, ou, st` / 점자 `⠡ ⠩ ⠹ ⠱ ⠳ ⠌` — 낱말약자 이름표(점자가 모두 1칸: ch, sh, th, wh, ou, st). 축약어 자체 나열 — CLAUDE.md 3장 "표", 1장 "단어 하나짜리 항목"
  - 표 #2(점자 칸 6개): 영문 칸 `(ch)ur(ch), (sh)(ou)t, (th)ra(sh), (wh)ite, (ou)(ch), (wh)i(st)le` / 점자 `⠡⠥⠗⠡ ⠩⠳⠞ ⠹⠗⠁⠩ ⠱⠊⠞⠑ ⠳⠡ ⠱⠊⠌⠇⠑` — 축약 위치 괄호 표(괄호로 축약 자리를 표시한 학습용 표기) — CLAUDE.md 3장 "표"(수집하지 않는 표), 1장 "축약 위치 괄호"
  - 표 #3(점자 칸 6개): 영문 칸 `child, shall, this, which, out, still` / 점자 `⠡ ⠩ ⠹ ⠱ ⠳ ⠌` — 낱말약자 이름표(점자가 모두 1칸: child, shall, this, which, out, still). 축약어 자체 나열 — CLAUDE.md 3장 "표", 1장 "단어 하나짜리 항목"
- `/uebliterary/unit6b`
  - 영문 `The puppy wags xs tail so m(ch). (앞 문장: The puppy wags its tail so much.)` / 점자 `⠠⠮⠀⠏⠥⠏⠏⠽⠀⠺⠁⠛⠎⠀⠭⠎⠀⠞⠁⠊⠇⠀⠎⠀⠍⠡⠲` — 앞 줄이 실제 문장의 약자 설명 줄인지 확정할 수 없다(`xs` ↔ `its`) — CLAUDE.md 1장 "약자 설명 줄은 영문으로 쓰지 않는다"
  - 표 #0(점자 칸 16개): 영문 칸 `Word, Short Form, Braille, Word, Short Form, Braille, children, (ch)n, could, cd, first, f(st), would, wd, goo…` / 점자 `⠡⠝ ⠉⠙ ⠋⠌ ⠺⠙ ⠛⠙ ⠩⠙ ⠇⠗ ⠭⠎ ⠍⠌ ⠽⠗ …` — 축약형(shortform) 목록 표(단어 | 약자 | 점자 가로 배치). 축약어 자체를 나열한 표이고, 도구는 영문 행 아래 점자 행이 있는 세로 배치 표만 읽는다 — CLAUDE.md 3장 "표"(수집하지 않는 표)

### 연습 문항 미수집 (practice)

- `/uebliterary/practice/6a`: 문항 13개 중 수집 6, 미수집 7
  - Q2: 문구 `Identify the following word.`, 제시 `⠌⠁⠉⠅`, 보기 `['shack', 'whack', 'stack']` — 점자→영문 방향(점자를 보고 영문 보기를 고름) — CLAUDE.md 3장 "객관식"(영문→점자만 대상)
  - Q4: 문구 `Identify the following word.`, 제시 `⠌⠥⠉⠅`, 보기 `['stuck', 'shuck', 'chuck']` — 점자→영문 방향(점자를 보고 영문 보기를 고름) — CLAUDE.md 3장 "객관식"(영문→점자만 대상)
  - Q5: 문구 `Identify the following word.`, 제시 `⠹⠊⠉⠅`, 보기 `['thick', 'chick', 'stick']` — 점자→영문 방향(점자를 보고 영문 보기를 고름) — CLAUDE.md 3장 "객관식"(영문→점자만 대상)
  - Q6: 문구 `Match the print word to the braille word.`, 표 `1. child a. ⠹2. shall b. ⠡3. this c. ⠱4. which d. ⠌5. out e. ⠳6. still f. ⠩` — 짝짓기 문항(기호·축약어 대응 표). 영문↔점자 문장 쌍이 아니다 — CLAUDE.md 3장 "객관식"(짝짓기는 대상 아님), 3장 "표"(축약어 자체)
  - Q8: 문구 `Identify the following word.`, 제시 `⠺⠊⠩`, 보기 `['wish', 'wist', 'with']` — 점자→영문 방향(점자를 보고 영문 보기를 고름) — CLAUDE.md 3장 "객관식"(영문→점자만 대상)
  - Q10: 문구 `Identify the following word.`, 제시 `⠩⠳⠞`, 보기 `['shoot', 'thou', 'shout']` — 점자→영문 방향(점자를 보고 영문 보기를 고름) — CLAUDE.md 3장 "객관식"(영문→점자만 대상)
  - Q13: 문구 `Identify the following word.`, 제시 `⠱⠊⠏`, 보기 `['chip', 'whip', 'ship']` — 점자→영문 방향(점자를 보고 영문 보기를 고름) — CLAUDE.md 3장 "객관식"(영문→점자만 대상)
- `/uebliterary/practice/6b`: 문항 10개 중 수집 8, 미수집 2
  - Q1: 문구 `Match the print word to the braille short form word.`, 표 `1. could a. ⠎⠡2. would b. ⠭⠎3. should c. ⠩⠙4. its d. ⠉⠙5. your e. ⠽⠗6. him f. ⠓⠍7. much g.…` — 짝짓기 문항(기호·축약어 대응 표). 영문↔점자 문장 쌍이 아니다 — CLAUDE.md 3장 "객관식"(짝짓기는 대상 아님), 3장 "표"(축약어 자체)
  - Q9: 문구 `Match the print word to the braille short form word.`, 표 `1. children a. ⠟⠅2. first b. ⠇⠗3. good c. ⠋⠌4. letter d. ⠛⠙5. must e. ⠡⠝6. quick f. ⠎⠙7. p…` — 짝짓기 문항(기호·축약어 대응 표). 영문↔점자 문장 쌍이 아니다 — CLAUDE.md 3장 "객관식"(짝짓기는 대상 아님), 3장 "표"(축약어 자체)

### 지문

- `/uebliterary/unit6reading`: 영문 문단 전부가 점자와 짝지어짐(빠진 문단 0). 문장 단위 제외는 아래 "사이트 오류 제외".

### 정책 제외 (writer)

없음(normalize_log에 `field: row` 없음).

### 사이트 오류 제외 (사용자 결정 `--exclude`)

없음.

### grade 1 미생성

- #7 `This child still wants to go out.` (`/uebliterary/unit6a`) — g1_engine_mismatch: 엔진 grade 1과 다름: `This` 규칙 ⠠⠞⠓⠊⠎ / 엔진 ⠠⠹⠊⠎ (엔진 grade 1이 축약 ⠹을 씀(엔진 오류))
- #8 `Which color shall I pick?` (`/uebliterary/unit6a`) — g1_engine_mismatch: 엔진 grade 1과 다름: `Which` 규칙 ⠠⠺⠓⠊⠉⠓ / 엔진 ⠠⠱⠊⠉⠓ (엔진 grade 1이 축약 ⠱을 씀(엔진 오류))
- #12 `Stand still!` (`/uebliterary/practice/6a`) — g1_engine_mismatch: 엔진 grade 1과 다름: `Stand` 규칙 ⠠⠎⠞⠁⠝⠙ / 엔진 ⠠⠌⠁⠝⠙ (엔진 grade 1이 축약 ⠌을 씀(엔진 오류))
- #13 `Which bus did you take?` (`/uebliterary/practice/6a`) — g1_engine_mismatch: 엔진 grade 1과 다름: `Which` 규칙 ⠠⠺⠓⠊⠉⠓ / 엔진 ⠠⠱⠊⠉⠓ (엔진 grade 1이 축약 ⠱을 씀(엔진 오류))
- #14 `Shall I cut out this picture?` (`/uebliterary/practice/6a`) — g1_engine_mismatch: 엔진 grade 1과 다름: `Shall` 규칙 ⠠⠎⠓⠁⠇⠇ / 엔진 ⠠⠩⠁⠇⠇ (엔진 grade 1이 축약 ⠩을 씀(엔진 오류))
- #29 `This animal can change its form rather quickly.` (`/uebliterary/unit6reading`) — g1_engine_mismatch: 엔진 grade 1과 다름: `This` 규칙 ⠠⠞⠓⠊⠎ / 엔진 ⠠⠹⠊⠎ (엔진 grade 1이 축약 ⠹을 씀(엔진 오류))
- #36 `Stripes or colors can make moths look like other toxic bugs, which tells birds or other animals to stay away.` (`/uebliterary/unit6reading`) — g1_engine_mismatch: 엔진 grade 1과 다름: `Stripes` 규칙 ⠠⠎⠞⠗⠊⠏⠑⠎ / 엔진 ⠠⠌⠗⠊⠏⠑⠎ (엔진 grade 1이 축약 ⠌을 씀(엔진 오류))
- #37 `Children who want to study them should just step outside and keep still.` (`/uebliterary/unit6reading`) — g1_engine_mismatch: 엔진 grade 1과 다름: `Children` 규칙 ⠠⠉⠓⠊⠇⠙⠗⠑⠝ / 엔진 ⠠⠡⠊⠇⠙⠗⠑⠝ (엔진 grade 1이 축약 ⠡을 씀(엔진 오류))
- #38 `This is a good way to gain knowledge about wildlife, but watch out, moths can also eat your clothes.` (`/uebliterary/unit6reading`) — g1_engine_mismatch: 엔진 grade 1과 다름: `This` 규칙 ⠠⠞⠓⠊⠎ / 엔진 ⠠⠹⠊⠎ (엔진 grade 1이 축약 ⠹을 씀(엔진 오류))

### LaTeX 미생성

없음.


## Unit 7

최종 TSV `outputs/4_th/UEB_Foundation/Unit_7/Chapter7.tsv`: 73행(grade 2 39 / grade 1 34).

### 페이지 제외

- `/uebliterary/unit7writing` — Section `Unit 7 Writing Workout`: 쓰기 연습(writing) 페이지: 영문 지문만 있고 점자는 사용자가 입력한다. 사이트에 점자 정답이 없다 — CLAUDE.md 3장 `writing`(항상 skip), 사용자 결정 2026-12-04

### 본문·표 미수집 (lesson)

- `/uebliterary/unit7a`
  - 표 #0(점자 칸 6개): 영문 칸 `ar, ed, er, gh, ow, ing` / 점자 `⠜ ⠫ ⠻ ⠣ ⠪ ⠬` — 축약어 자체를 나열한 표(ar, ed, er, gh, ow, ing) — CLAUDE.md 3장 "표"(수집하지 않는 표)
  - 표 #2(점자 칸 5개): 영문 칸 `p(ar)k(ed), m(ow)(ed), c(ar)v(er), hi(gh)(er), sn(ow)(ing)` / 점자 `⠏⠜⠅⠫ ⠍⠪⠫ ⠉⠜⠧⠻ ⠓⠊⠣⠻ ⠎⠝⠪⠬` — 축약 위치 괄호 표(괄호로 축약 자리를 표시한 학습용 표기) — CLAUDE.md 3장 "표"(수집하지 않는 표), 1장 "축약 위치 괄호"
- `/uebliterary/unit7b`
  - 표 #0(점자 칸 17개): 영문 칸 `Word, Short Form, Braille, Word, Short Form, Braille, above, abv, always, alw, across, acr, braille, brl, afte…` / 점자 `⠁⠃⠧ ⠁⠇⠺ ⠁⠉⠗ ⠃⠗⠇ ⠁⠋⠝ ⠛⠗⠞ ⠁⠋⠺ ⠝⠑…` — 축약형(shortform) 목록 표(단어 | 약자 | 점자 가로 배치). 축약어 자체를 나열한 표이고, 도구는 영문 행 아래 점자 행이 있는 세로 배치 표만 읽는다 — CLAUDE.md 3장 "표"(수집하지 않는 표)

### 연습 문항 미수집 (practice)

- `/uebliterary/practice/7a`: 문항 11개 중 수집 7, 미수집 4
  - Q3: 문구 `Match the braille contraction to the print letters.`, 표 `1. ⠜ a. er2. ⠫ b. ar3. ⠻ c. gh4. ⠣ d. ing5. ⠪ e. ow6. ⠬ f. ed` — 짝짓기 문항(기호·축약어 대응 표). 영문↔점자 문장 쌍이 아니다 — CLAUDE.md 3장 "객관식"(짝짓기는 대상 아님), 3장 "표"(축약어 자체)
  - Q8: 문구 `True or False: When writing braille, using the contraction (the) is preferred over using (th)(er). ie: ga(the)…`, 보기 `['True', 'False']` — 참/거짓 지식 문항(점자 없음) — CLAUDE.md 3장 "객관식"(대상 아님)
  - Q9: 문구 `Match the braille contraction to the print letters.`, 표 `1. finger a. ⠏⠫⠙⠇⠑2. lower b. ⠎⠻⠊⠑⠎3. laugh c. ⠇⠪⠻4. series d. ⠋⠬⠻5. peddle e. ⠗⠑⠍⠜⠅6. rem…` — 짝짓기 문항(기호·축약어 대응 표). 영문↔점자 문장 쌍이 아니다 — CLAUDE.md 3장 "객관식"(짝짓기는 대상 아님), 3장 "표"(축약어 자체)
  - Q10: 문구 `True or False: Without exception, all strong groupsigns can be used in the beginning, middle, or end of a word…`, 보기 `['True', 'False']` — 참/거짓 지식 문항(점자 없음) — CLAUDE.md 3장 "객관식"(대상 아님)
- `/uebliterary/practice/7b`: 문항 10개 중 수집 10, 미수집 0

### 지문

- `/uebliterary/unit7reading`: 영문 문단 전부가 점자와 짝지어짐(빠진 문단 0). 문장 단위 제외는 아래 "사이트 오류 제외".

### 정책 제외 (writer)

없음(normalize_log에 `field: row` 없음).

### 사이트 오류 제외 (사용자 결정 `--exclude`)

없음.

### grade 1 미생성

- #14 `They play together every afternoon.` (`/uebliterary/unit7b`) — g1_engine_mismatch: 엔진 grade 1과 다름: `They` 규칙 ⠠⠞⠓⠑⠽ / 엔진 ⠠⠹⠑⠽ (엔진 grade 1이 축약 ⠹을 씀(엔진 오류))
- #17 `That is altogether impossible.` (`/uebliterary/unit7b`) — g1_engine_mismatch: 엔진 grade 1과 다름: `That` 규칙 ⠠⠞⠓⠁⠞ / 엔진 ⠠⠹⠁⠞ (엔진 grade 1이 축약 ⠹을 씀(엔진 오류))
- #29 `That is perhaps the greatest story!` (`/uebliterary/practice/7b`) — g1_engine_mismatch: 엔진 grade 1과 다름: `That` 규칙 ⠠⠞⠓⠁⠞ / 엔진 ⠠⠹⠁⠞ (엔진 grade 1이 축약 ⠹을 씀(엔진 오류))
- #30 `This page is already brailled.` (`/uebliterary/practice/7b`) — g1_engine_mismatch: 엔진 grade 1과 다름: `This` 규칙 ⠠⠞⠓⠊⠎ / 엔진 ⠠⠹⠊⠎ (엔진 grade 1이 축약 ⠹을 씀(엔진 오류))
- #38 `Still other periods passed until humans arrived.` (`/uebliterary/unit7reading`) — g1_engine_mismatch: 엔진 grade 1과 다름: `Still` 규칙 ⠠⠎⠞⠊⠇⠇ / 엔진 ⠠⠌⠊⠇⠇ (엔진 grade 1이 축약 ⠌을 씀(엔진 오류))

### LaTeX 미생성

없음.


## Unit 8

최종 TSV `outputs/4_th/UEB_Foundation/Unit_8/Chapter8.tsv`: 26행(grade 2 14 / grade 1 12).

### 페이지 제외

없음.

### 본문·표 미수집 (lesson)

- `/uebliterary/unit8a`
  - 표 #0(점자 칸 5개): 영문 칸 `a, A, 1` / 점자 `⠁ ⠠ ⠁ ⠼ ⠁` — 표시자 예시 표(`⠁` = a, `⠠⠁` = A, `⠼⠁` = 1). 같은 칸이 표시자에 따라 달라짐을 보여 주는 설명표이며 영문 원문 칸이 없다 — CLAUDE.md 3장 "표"(이름표)
  - 인라인 점자 <p> `You have already encountered two of these indicators: Capital letter indicator ⠠ (dot 6), and Numeric indicato…` — 점자 `⠠`, `⠼` — 설명문 안에 끼운 인라인 점자(기호·글자·단어 예시). 영문이 설명문이라 1:1 쌍이 아니다 — CLAUDE.md 3장 lesson 정의(점자 `<p>`·표만 대상), 3장 "본문 쌍 규칙"
  - 인라인 점자 <p> `To avoid this mistake, we must indicate that the symbol is to be read in uncontracted mode rather than the con…` — 점자 `⠰` — 설명문 안에 끼운 인라인 점자(기호·글자·단어 예시). 영문이 설명문이라 1:1 쌍이 아니다 — CLAUDE.md 3장 lesson 정의(점자 `<p>`·표만 대상), 3장 "본문 쌍 규칙"
  - 인라인 점자 <p> `Like the capital indicator, two unspaced grade 1 indicators ⠰⠰(dots 5-6)(dots 5-6) tell us that the whole word…` — 점자 `⠰⠰` — 설명문 안에 끼운 인라인 점자(기호·글자·단어 예시). 영문이 설명문이라 1:1 쌍이 아니다 — CLAUDE.md 3장 lesson 정의(점자 `<p>`·표만 대상), 3장 "본문 쌍 규칙"
- `/uebliterary/unit8b`
  - 영문 `The first 50 digits of pi are: 3.1415926535897932384626433832795(insert continuation indicator here)02884197169399375105…` / 점자 `⠠⠮⠀⠋⠌⠀⠼⠑⠚⠀⠙⠊⠛⠊⠞⠎⠀⠕⠋⠀⠏⠊⠀⠜⠑⠒⠀⠼⠉⠲⠁⠙⠁⠑⠊⠃⠋⠑⠉⠑…` — 영문에 사이트 학습용 안내 `(insert continuation indicator here)`가 끼어 있어(강조 span) 영문 11단어 ↔ 점자 단어 수가 다르다. 점자는 계속 기호로 이은 3줄 블록이다 — CLAUDE.md 3장 "본문 쌍 규칙"(단어 수 검사)
  - 표 #0(점자 칸 5개): 영문 칸 `Numeric Digits (0-9), Comma, Period or Decimal, Simple Fraction Line, Continuation Indicator or Numeric Space …` / 점자 `⠼⠚⠤⠼⠊ ⠂ ⠲ ⠌ ⠐` — 기호 이름표(`이름 | 점자` 가로 배치). 왼쪽이 영문 원문이 아니라 기호 이름이다 — CLAUDE.md 3장 "표"(기호·서체·도형 이름표는 수집하지 않음)
  - 인라인 점자 <h2> `Continuation indicator (dot 5) ⠐` — 점자 `⠐` — 제목 안의 기호 점자(기호 이름 + 점자). 설명용 기호 표시이며 전사 쌍이 아니다 — CLAUDE.md 3장 lesson 정의(점자 `<p>`·표만 대상)
  - 인라인 점자 <h2> `Numeric Space Indicator (dot 5) ⠐` — 점자 `⠐` — 제목 안의 기호 점자(기호 이름 + 점자). 설명용 기호 표시이며 전사 쌍이 아니다 — CLAUDE.md 3장 lesson 정의(점자 `<p>`·표만 대상)

### 연습 문항 미수집 (practice)

- `/uebliterary/practice/8`: 문항 12개 중 수집 4, 미수집 8
  - Q1: 문구 `Fill in the blank:`, 제시 `We were in ____ place.`, 보기 `['⠼⠙⠀⠹', '⠼⠙⠞⠓', '⠼⠙⠹']` — 빈칸 채우기·기호 고르기(보기가 점자 조각이고 영문 문장 전체의 점자가 아님) — CLAUDE.md 3장 "객관식"(대상 아님)
  - Q3: 문구 `When a number is written with spaces between the numbers instead of commas, we insert a ____ between the numbe…`, 보기 `['numeric space indicator', 'continuation indicator', 'numeric indicator']` — 지식 문항(영문 보기, 문항에 점자 없음) — CLAUDE.md 3장 "객관식"(대상 아님)
  - Q4: 문구 `True or False: A simple fraction line does NOT terminate number mode.`, 보기 `['True', 'False']` — 참/거짓 지식 문항(점자 없음) — CLAUDE.md 3장 "객관식"(대상 아님)
  - Q5: 문구 `When there is not enough room on the line for a long running number, this indicator tells us that the number i…`, 보기 `['numeric indicator', 'numeric space indicator', 'continuation indicator']` — 지식 문항(영문 보기, 문항에 점자 없음) — CLAUDE.md 3장 "객관식"(대상 아님)
  - Q6: 문구 `The numeric indicator also turns on ____. This means that when letters appear in the sequence of numbers follo…`, 보기 `['Grade 2 mode', 'Grade 1 mode', 'Contracted mode']` — 지식 문항(영문 보기, 문항에 점자 없음) — CLAUDE.md 3장 "객관식"(대상 아님)
  - Q8: 문구 `Is this number brailled correctly? 0.000127`, 제시 `⠼⠚⠲⠼⠚⠚⠚⠁⠃⠛`, 보기 `['Yes', 'No']` — Yes/No 문항인데 정답이 No(일부러 틀리게 쓴 점자) — CLAUDE.md 3장 "객관식"(정답 Yes일 때만)
  - Q9: 문구 `Is this number brailled correctly for 1,345?`, 제시 `⠼⠁⠂⠉⠙⠑`, 보기 `['Yes', 'No']` — 정답은 Yes(채점 확인)인데, 문구가 `… brailled correctly for 1,345?`처럼 `for:`(쌍점) 없이 영문이 붙어 있어 도구가 문구 전체를 영문으로 읽었고 단어 수 검사에서 빠졌다(pages.py `_yesno_print`는 `for:` 형태만 떼어 냄). 규칙상 버릴 이유는 아니다 → 확인 필요
  - Q11: 문구 `True or False: With the exception of the numeric indicator, all indicators are formed from dots on the right s…`, 보기 `['True', 'False']` — 참/거짓 지식 문항(점자 없음) — CLAUDE.md 3장 "객관식"(대상 아님)

### 정책 제외 (writer)

없음(normalize_log에 `field: row` 없음).

### 사이트 오류 제외 (사용자 결정 `--exclude`)

- `/uebliterary/unit8b` 영문 `\frac{1}{2} sandwich and a cup of soup` / 점자 `⠼⠁⠌⠃⠀⠎⠯⠺⠊⠡⠀⠯⠀⠁⠀⠉⠥⠏⠀⠾⠀⠎⠳⠏` — 영문은 `of`인데 점자는 `⠾`(with, of는 `⠷`, UEB 10.3)라 내용이 다르다 — CLAUDE.md 0장 사이트 오류, Unit 8 decisions.md 2026-12-08

### grade 1 미생성

참고(누락 아님): 사이트 점자가 grade 1로 판별되어 grade 2 행 없이 grade 1 행만 둔 항목 3개(engine_g1 3). CLAUDE.md 1장 "Grade 행 규칙"에 따른 것이다.

- #2 `T-shirt` (`/uebliterary/unit8a`) — g1_engine_mismatch: 엔진 grade 1과 다름: `T-shirt` 규칙 ⠠⠞⠤⠎⠓⠊⠗⠞ / 엔진 ⠰⠠⠞⠤⠩⠊⠗⠞ (엔진 grade 1이 축약 ⠩을 씀(엔진 오류), 엔진이 grade 1 기호 ⠰를 덧붙임)
- #9 `1¼ cup sugar` (`/uebliterary/unit8b`) — g1_unsupported: 대응표에 없는 기호 `¼`(낱말 `1¼`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #11 `My number is 432 567 4000` (`/uebliterary/unit8b`) — g1_engine_mismatch: 규칙은 공백으로 나뉜 수를 단어마다 `⠀⠼`로 쓰고, 엔진은 숫자 공백 `⠐`(UEB 6.6)로 잇는다(사이트 점자도 `⠐`). 엔진과 다르다. 단어 수 다름: 규칙 ⠠⠍⠽⠀⠝⠥⠍⠃⠑⠗⠀⠊⠎⠀⠼⠙⠉⠃⠀⠼⠑⠋⠛⠀⠼⠙⠚⠚⠚ / 엔진 ⠠⠍⠽⠀⠝⠥⠍⠃⠑⠗⠀⠊⠎⠀⠼⠙⠉⠃⠐⠼⠑⠋⠛⠐⠼⠙⠚⠚⠚
- #12 `SS 009 88 0000` (`/uebliterary/unit8b`) — g1_engine_mismatch: 규칙은 공백으로 나뉜 수를 단어마다 `⠀⠼`로 쓰고, 엔진은 숫자 공백 `⠐`(UEB 6.6)로 잇는다(사이트 점자도 `⠐`). 엔진과 다르다. 단어 수 다름: 규칙 ⠠⠠⠎⠎⠀⠼⠚⠚⠊⠀⠼⠓⠓⠀⠼⠚⠚⠚⠚ / 엔진 ⠠⠠⠎⠎⠀⠼⠚⠚⠊⠐⠼⠓⠓⠐⠼⠚⠚⠚⠚

### LaTeX 미생성

없음.


## Unit 9

최종 TSV `outputs/4_th/UEB_Foundation/Unit_9/Chapter9.tsv`: 40행(grade 2 22 / grade 1 18).

### 페이지 제외

- `/uebliterary/unit9writing` — Section `Unit 9 Writing Workout`: 쓰기 연습(writing) 페이지: 영문 지문만 있고 점자는 사용자가 입력한다. 사이트에 점자 정답이 없다 — CLAUDE.md 3장 `writing`(항상 skip), 사용자 결정 2026-12-04

### 본문·표 미수집 (lesson)

- `/uebliterary/unit9a`
  - 표 #0(점자 칸 22개): 영문 칸 `day, (dot 5) d, right, (dot 5) r, ever, (dot 5) e, some, (dot 5) s, father, (dot 5) f, time, (dot 5) t, here, …` / 점자 `⠐⠙ ⠐⠗ ⠐⠑ ⠐⠎ ⠐⠋ ⠐⠞ ⠐⠓ ⠐⠥ ⠐⠅ ⠐⠺ …` — 축약 기호 목록 표(단어·글자묶음 | 점자 | 점 번호 설명). 축약어 자체 나열 — CLAUDE.md 3장 "표"(수집하지 않는 표)

### 연습 문항 미수집 (practice)

- `/uebliterary/practice/9`: 문항 12개 중 수집 8, 미수집 4
  - Q2: 문구 `True or False: Dot 5 initial-letter contractions are made up of an indicator and the initial letter or letters…`, 보기 `['True', 'False']` — 참/거짓 지식 문항(점자 없음) — CLAUDE.md 3장 "객관식"(대상 아님)
  - Q3: 문구 `True or False: Dot 5 initial-letter contractions can represent a whole word or part of a word.`, 보기 `['True', 'False']` — 참/거짓 지식 문항(점자 없음) — CLAUDE.md 3장 "객관식"(대상 아님)
  - Q7: 문구 `Match the braille word to the print word.`, 표 `1. ⠇⠯⠐⠇ a. copyright2. ⠉⠕⠏⠽⠐⠗ b. landlord3. ⠃⠇⠐⠥ c. characteristic4. ⠐⠝⠎⠁⠅⠑ d. namesake5. …` — 짝짓기 문항(기호·축약어 대응 표). 영문↔점자 문장 쌍이 아니다 — CLAUDE.md 3장 "객관식"(짝짓기는 대상 아님), 3장 "표"(축약어 자체)
  - Q10: 문구 `Match the braille word to the print word.`, 표 `1. ⠐⠟⠬ a. departure2. ⠙⠑⠐⠏⠥⠗⠑ b. honey3. ⠓⠐⠕⠽ c. known4. ⠐⠅⠝ d. clever5. ⠉⠇⠐⠑ e. questioni…` — 짝짓기 문항(기호·축약어 대응 표). 영문↔점자 문장 쌍이 아니다 — CLAUDE.md 3장 "객관식"(짝짓기는 대상 아님), 3장 "표"(축약어 자체)

### 지문

- `/uebliterary/unit9reading`: 영문 문단 전부가 점자와 짝지어짐(빠진 문단 0). 문장 단위 제외는 아래 "사이트 오류 제외".

### 정책 제외 (writer)

없음(normalize_log에 `field: row` 없음).

### 사이트 오류 제외 (사용자 결정 `--exclude`)

- `/uebliterary/unit9reading` 영문 `The flat roofs on the houses allowed people to sleep right outside during the hottest days.` / 점자 `⠠⠮⠀⠓⠳⠎⠑⠎⠀⠸⠓⠀⠋⠇⠁⠞⠀⠗⠕⠷⠎⠀⠎⠀⠞⠀⠏⠀⠉⠙⠀⠎⠇⠑⠑⠏⠀⠐⠗⠀…` — 지문 마지막 문장. 점자는 `The houses had flat roofs so that people could sleep…`로 영문과 문장 자체가 다르다 — CLAUDE.md 0장, Unit 9 decisions.md 2026-12-08(문장 하나만 제외, normalize_log `user_excluded_sentence`)

### grade 1 미생성

참고(누락 아님): 사이트 점자가 grade 1로 판별되어 grade 2 행 없이 grade 1 행만 둔 항목 1개(engine_g1 1). CLAUDE.md 1장 "Grade 행 규칙"에 따른 것이다.

- #1 `Where did Mother and Father go all day?` (`/uebliterary/unit9a`) — g1_engine_mismatch: 엔진 grade 1과 다름: `Where` 규칙 ⠠⠺⠓⠑⠗⠑ / 엔진 ⠠⠱⠑⠗⠑ (엔진 grade 1이 축약 ⠱을 씀(엔진 오류))
- #6 `There is never time to play.` (`/uebliterary/unit9a`) — g1_engine_mismatch: 엔진 grade 1과 다름: `There` 규칙 ⠠⠞⠓⠑⠗⠑ / 엔진 ⠠⠹⠑⠗⠑ (엔진 grade 1이 축약 ⠹을 씀(엔진 오류))
- #11 `Where did Mother go?` (`/uebliterary/practice/9`) — g1_engine_mismatch: 엔진 grade 1과 다름: `Where` 규칙 ⠠⠺⠓⠑⠗⠑ / 엔진 ⠠⠱⠑⠗⠑ (엔진 grade 1이 축약 ⠱을 씀(엔진 오류))
- #13 `That character has a small part to play.` (`/uebliterary/practice/9`) — g1_engine_mismatch: 엔진 grade 1과 다름: `That` 규칙 ⠠⠞⠓⠁⠞ / 엔진 ⠠⠹⠁⠞ (엔진 grade 1이 축약 ⠹을 씀(엔진 오류))
- #23 `They built houses from bricks made from the mud of the Nile River.` (`/uebliterary/unit9reading`) — g1_engine_mismatch: 엔진 grade 1과 다름: `They` 규칙 ⠠⠞⠓⠑⠽ / 엔진 ⠠⠹⠑⠽ (엔진 grade 1이 축약 ⠹을 씀(엔진 오류))

### LaTeX 미생성

없음.


## Unit 10

최종 TSV `outputs/4_th/UEB_Foundation/Unit_10/Chapter10.tsv`: 57행(grade 2 34 / grade 1 23).

### 페이지 제외

없음.

### 본문·표 미수집 (lesson)

- `/uebliterary/unit10a`
  - 표 #0(점자 칸 2개): 영문 칸 `Simple Fraction Line, Forward Slash` / 점자 `⠌ ⠸⠌` — 기호 이름표(`이름 | 점자` 가로 배치). 왼쪽이 영문 원문이 아니라 기호 이름이다 — CLAUDE.md 3장 "표"(기호·서체·도형 이름표는 수집하지 않음)
  - 표 #1(점자 칸 6개): 영문 칸 `General Fraction Open indicator, General Fraction Close indicator, General Fraction line, Open radical/root in…` / 점자 `⠷ ⠾ ⠨⠌ ⠩ ⠬ ⠸⠡` — 기호 이름표(`이름 | 점자` 가로 배치). 왼쪽이 영문 원문이 아니라 기호 이름이다 — CLAUDE.md 3장 "표"(기호·서체·도형 이름표는 수집하지 않음)
  - 인라인 점자 <p> `A mixed number is a whole number and a fraction combined into one mixed number. The fraction follows the whole…` — 점자 `⠼⠁⠼⠁⠌⠃` — 설명문 안에 끼운 인라인 점자(기호·글자·단어 예시). 영문이 설명문이라 1:1 쌍이 아니다 — CLAUDE.md 3장 lesson 정의(점자 `<p>`·표만 대상), 3장 "본문 쌍 규칙"
- `/uebliterary/unit10b`
  - 표 #0(점자 칸 4개): 영문 칸 `Parenthesis, Square bracket, Curly bracket, Angle bracket` / 점자 `⠐ ⠨ ⠸ ⠈` — 기호 이름표(Parenthesis, Square bracket, Curly bracket, Angle bracket). 칸별 단어 수가 맞지 않아 이름표로 판정 — CLAUDE.md 3장 "표"
  - 표 #1(점자 칸 2개): 영문 칸 `Left or Open, Right or Close` / 점자 `⠣ ⠜` — 기호 이름표(Left or Open, Right or Close). 칸별 단어 수가 맞지 않아 이름표로 판정 — CLAUDE.md 3장 "표"
  - 표 #2(점자 칸 8개): 영문 칸 `Left or open, Right or close, Parentheses ( ), Square bracket [ ], Curly bracket { }, Angle bracket ‹ ›` / 점자 `⠐⠣ ⠐⠜ ⠨⠣ ⠨⠜ ⠸⠣ ⠸⠜ ⠈⠣ ⠈⠜` — 기호 이름표(`이름 | 점자` 가로 배치). 왼쪽이 영문 원문이 아니라 기호 이름이다 — CLAUDE.md 3장 "표"(기호·서체·도형 이름표는 수집하지 않음)

### 연습 문항 미수집 (practice)

- `/uebliterary/practice/10a`: 문항 10개 중 수집 9, 미수집 1
  - Q3: 문구 `What does this sentence say?`, 제시 `⠠⠥⠎⠑⠀⠼⠁⠁⠐⠦⠼⠁⠁⠼⠁⠌⠃⠀⠎⠊⠵⠑⠀⠃⠗⠇⠀⠏⠁⠏⠻⠲`, 보기 `['Use 11x11½ size braille paper.', 'Use 11x11 1/2 size braille paper.', 'Use 11 - 11½ size…` — 점자→영문 방향(점자를 보고 영문 보기를 고름) — CLAUDE.md 3장 "객관식"(영문→점자만 대상)
- `/uebliterary/practice/10b`: 문항 10개 중 수집 7, 미수집 3
  - Q2: 문구 `Which bracket symbols are used for the following:`, 제시 `Select a color {violet, orange, blue} to start your project.`, 보기 `['⠨⠣⠀⠀⠀⠨⠜', '⠸⠣⠀⠀⠀⠸⠜', '⠐⠣⠀⠀⠀⠐⠜']` — 빈칸 채우기·기호 고르기(보기가 점자 조각이고 영문 문장 전체의 점자가 아님) — CLAUDE.md 3장 "객관식"(대상 아님)
  - Q4: 문구 `True or False: The first indicator denotes what type of grouping symbol is to be used.`, 보기 `['True', 'False']` — 참/거짓 지식 문항(점자 없음) — CLAUDE.md 3장 "객관식"(대상 아님)
  - Q5: 문구 `Which bracket symbols are used for the following:`, 제시 `Output: a<<1 = 10`, 보기 `['⠸⠣⠸⠣', '⠈⠣⠈⠣', '⠐⠣⠐⠣']` — 빈칸 채우기·기호 고르기(보기가 점자 조각이고 영문 문장 전체의 점자가 아님) — CLAUDE.md 3장 "객관식"(대상 아님)

### 정책 제외 (writer)

없음(normalize_log에 `field: row` 없음).

### 사이트 오류 제외 (사용자 결정 `--exclude`)

없음.

### grade 1 미생성

참고(누락 아님): 사이트 점자가 grade 1로 판별되어 grade 2 행 없이 grade 1 행만 둔 항목 12개(engine_g1 12). CLAUDE.md 1장 "Grade 행 규칙"에 따른 것이다.

- #1 `5 + 1 ½ =` (`/uebliterary/unit10a`) — g1_unsupported: 대응표에 없는 기호 `+`(낱말 `+`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #2 `2¼ C flour` (`/uebliterary/unit10a`) — g1_unsupported: 대응표에 없는 기호 `¼`(낱말 `2¼`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #7 `5=\frac{X}{2}` (`/uebliterary/unit10a`) — g1_unsupported: TeX 수식(`5=\frac{X}{2}`)은 대응표에 없다 — CLAUDE.md 1장 "grade 1 생성 규칙"
- #8 `\frac{a+b}{c}` (`/uebliterary/unit10a`) — g1_unsupported: TeX 수식(`\frac{a+b}{c}`)은 대응표에 없다 — CLAUDE.md 1장 "grade 1 생성 규칙"
- #10 `-\sqrt{25}` (`/uebliterary/unit10a`) — g1_unsupported: TeX 수식(`-\sqrt{25}`)은 대응표에 없다 — CLAUDE.md 1장 "grade 1 생성 규칙"
- #11 `2\sqrt{25}` (`/uebliterary/unit10a`) — g1_unsupported: TeX 수식(`2\sqrt{25}`)은 대응표에 없다 — CLAUDE.md 1장 "grade 1 생성 규칙"
- #13 `Can I borrow ¼ ounce of nutmeg?` (`/uebliterary/practice/10a`) — g1_unsupported: 대응표에 없는 기호 `¼`(낱말 `¼`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #16 `2¼ C nuts` (`/uebliterary/practice/10a`) — g1_unsupported: 대응표에 없는 기호 `¼`(낱말 `2¼`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #18 `Mother added ¾ cup of chocolate chips.` (`/uebliterary/practice/10a`) — g1_unsupported: 대응표에 없는 기호 `¾`(낱말 `¾`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #19 `Brother ate ½ of the pie.` (`/uebliterary/practice/10a`) — g1_unsupported: 대응표에 없는 기호 `½`(낱말 `½`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #25 `buenos dias [good day]` (`/uebliterary/unit10b`) — g1_engine_mismatch: 엔진 grade 1과 다름: `[good` 규칙 ⠨⠣⠛⠕⠕⠙ / 엔진 ⠨⠣⠰⠛⠕⠕⠙ (엔진이 grade 1 기호 ⠰를 덧붙임)
- #26 `Hapy [sic] birthday!` (`/uebliterary/unit10b`) — g1_engine_mismatch: 엔진 grade 1과 다름: `[sic]` 규칙 ⠨⠣⠎⠊⠉⠨⠜ / 엔진 ⠨⠣⠰⠎⠊⠉⠨⠜ (엔진이 grade 1 기호 ⠰를 덧붙임)
- #27 `Number set: {2, 4, 6, 8, 10}` (`/uebliterary/unit10b`) — g1_unsupported: 대응표에 없는 기호 `{`(낱말 `{2,`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #28 `Choose a side {onion rings, fries, coleslaw, salad} and order.` (`/uebliterary/unit10b`) — g1_unsupported: 대응표에 없는 기호 `{`(낱말 `{onion`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #29 `<frown>` (`/uebliterary/unit10b`) — g1_unsupported: 대응표에 없는 기호 `<`, `>`(낱말 `<frown>`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #30 `<customer@memail.con>` (`/uebliterary/unit10b`) — g1_unsupported: 대응표에 없는 기호 `<`, `@`, `>`(낱말 `<customer@memail.con>`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #31 `We have more then [sic] we can eat.` (`/uebliterary/practice/10b`) — g1_engine_mismatch: 엔진 grade 1과 다름: `[sic]` 규칙 ⠨⠣⠎⠊⠉⠨⠜ / 엔진 ⠨⠣⠰⠎⠊⠉⠨⠜ (엔진이 grade 1 기호 ⠰를 덧붙임)
- #34 `Feliz Navidad [Merry Christmas]` (`/uebliterary/practice/10b`) — g1_engine_mismatch: 엔진 grade 1과 다름: `[Merry` 규칙 ⠨⠣⠠⠍⠑⠗⠗⠽ / 엔진 ⠨⠣⠰⠠⠍⠑⠗⠗⠽ (엔진이 grade 1 기호 ⠰를 덧붙임); `Christmas]` 규칙 ⠠⠉⠓⠗⠊⠎⠞⠍⠁⠎⠨⠜ / 엔진 ⠠⠡⠗⠊⠎⠞⠍⠁⠎⠨⠜ (엔진 grade 1이 축약 ⠡을 씀(엔진 오류))

### LaTeX 미생성

- #1 `5 + 1 ½ =` (`/uebliterary/unit10a`) — latex_unsupported: 수식 끝이 짝 없는 `=`로 끝나 범위 끝에 연산자가 걸린다(범위 확정 불가) — CLAUDE.md 1장 "LaTeX 표기"(범위를 확실히 정할 수 없는 항목, latex_unsupported)


## Unit 11

최종 TSV `outputs/4_th/UEB_Foundation/Unit_11/Chapter11.tsv`: 78행(grade 2 39 / grade 1 39).

### 페이지 제외

- `/uebliterary/unit11writing` — Section `Unit 11 Writing Workout`: 쓰기 연습(writing) 페이지: 영문 지문만 있고 점자는 사용자가 입력한다. 사이트에 점자 정답이 없다 — CLAUDE.md 3장 `writing`(항상 skip), 사용자 결정 2026-12-04

### 본문·표 미수집 (lesson)

- `/uebliterary/unit11a`
  - 표 #0(점자 칸 10개): 영문 칸 `Dollar, Cent, Ampersand, @ symbol, Asterisk, Percent (%), Degree (°), Bullet, Hashtag, Dash (capital hyphen)` / 점자 `⠈⠎ ⠈⠉ ⠈⠯ ⠈⠁ ⠐⠔ ⠨⠴ ⠘⠚ ⠸⠲ ⠸⠹ ⠠⠤` — 기호 이름표(`이름 | 점자` 가로 배치). 왼쪽이 영문 원문이 아니라 기호 이름이다 — CLAUDE.md 3장 "표"(기호·서체·도형 이름표는 수집하지 않음)
  - 인라인 점자 <h3> `Dollar \$ ⠈⠎` — 점자 `⠈⠎` — 제목 안의 기호 점자(기호 이름 + 점자). 설명용 기호 표시이며 전사 쌍이 아니다 — CLAUDE.md 3장 lesson 정의(점자 `<p>`·표만 대상)
  - 인라인 점자 <h3> `Cent ¢ ⠈⠉` — 점자 `⠈⠉` — 제목 안의 기호 점자(기호 이름 + 점자). 설명용 기호 표시이며 전사 쌍이 아니다 — CLAUDE.md 3장 lesson 정의(점자 `<p>`·표만 대상)
  - 인라인 점자 <h3> `At Sign @ ⠈⠁` — 점자 `⠈⠁` — 제목 안의 기호 점자(기호 이름 + 점자). 설명용 기호 표시이며 전사 쌍이 아니다 — CLAUDE.md 3장 lesson 정의(점자 `<p>`·표만 대상)
  - 인라인 점자 <h3> `Ampersand & ⠈⠯` — 점자 `⠈⠯` — 제목 안의 기호 점자(기호 이름 + 점자). 설명용 기호 표시이며 전사 쌍이 아니다 — CLAUDE.md 3장 lesson 정의(점자 `<p>`·표만 대상)
  - 인라인 점자 <h3> `Asterisk ⠐⠔` — 점자 `⠐⠔` — 제목 안의 기호 점자(기호 이름 + 점자). 설명용 기호 표시이며 전사 쌍이 아니다 — CLAUDE.md 3장 lesson 정의(점자 `<p>`·표만 대상)
  - 인라인 점자 <h3> `Bullet ⠸⠲` — 점자 `⠸⠲` — 제목 안의 기호 점자(기호 이름 + 점자). 설명용 기호 표시이며 전사 쌍이 아니다 — CLAUDE.md 3장 lesson 정의(점자 `<p>`·표만 대상)
  - 인라인 점자 <h3> `crosshatch/hashtag/pound ⠸⠹` — 점자 `⠸⠹` — 제목 안의 기호 점자(기호 이름 + 점자). 설명용 기호 표시이며 전사 쌍이 아니다 — CLAUDE.md 3장 lesson 정의(점자 `<p>`·표만 대상)
  - 인라인 점자 <h3> `Dash – ⠠⠤` — 점자 `⠠⠤` — 제목 안의 기호 점자(기호 이름 + 점자). 설명용 기호 표시이며 전사 쌍이 아니다 — CLAUDE.md 3장 lesson 정의(점자 `<p>`·표만 대상)
- `/uebliterary/unit11b`
  - 표 #0(점자 칸 10개): 영문 칸 `Word, Short Form, Braille, Word, Short Form, Braille, itself, xf, yourselves, yrvs, himself, hmf, ourselves, (…` / 점자 `⠭⠋ ⠽⠗⠧⠎ ⠓⠍⠋ ⠳⠗⠧⠎ ⠽⠗⠋ ⠮⠍⠧⠎ ⠓⠻⠋ …` — 축약형(shortform) 목록 표(단어 | 약자 | 점자 가로 배치). 축약어 자체를 나열한 표이고, 도구는 영문 행 아래 점자 행이 있는 세로 배치 표만 읽는다 — CLAUDE.md 3장 "표"(수집하지 않는 표)

### 연습 문항 미수집 (practice)

- `/uebliterary/practice/11a`: 문항 11개 중 수집 8, 미수집 3
  - Q2: 문구 `Is this phrase brailled correctly for:`, 제시 `⠲⠀⠋⠌⠲⠀⠇⠁⠌`, 보기 `['Yes', 'No']` — Yes/No 문항인데 정답이 No(일부러 틀리게 쓴 점자) — CLAUDE.md 3장 "객관식"(정답 Yes일 때만)
  - Q7: 문구 `Match the braille punctuation symbol to its print definition.`, 표 `1. Ampersand a. ⠈⠁2. @symbol b. ⠈⠯3. Asterisk c. ⠸⠹4. Bullet d. ⠸⠲5. Hashtag/pound sign e.…` — 짝짓기 문항(기호·축약어 대응 표). 영문↔점자 문장 쌍이 아니다 — CLAUDE.md 3장 "객관식"(짝짓기는 대상 아님), 3장 "표"(축약어 자체)
  - Q10: 문구 `Match the braille punctuation symbol to its print definition`, 표 `1. Dollar a. ⠈⠉2. Cent b. ⠨⠴3. Percent c. ⠘⠚4. Degree d. ⠠⠤5. Dash e. ⠈⠎` — 짝짓기 문항(기호·축약어 대응 표). 영문↔점자 문장 쌍이 아니다 — CLAUDE.md 3장 "객관식"(짝짓기는 대상 아님), 3장 "표"(축약어 자체)
- `/uebliterary/practice/11b`: 문항 11개 중 수집 10, 미수집 1
  - Q6: 문구 `Is this sentence brailled correctly for: The cat is licking itself.`, 제시 `⠠⠮⠀⠉⠁⠞⠀⠊⠎⠀⠇⠊⠉⠅⠬⠀⠊⠞⠋⠲`, 보기 `['Yes', 'No']` — Yes/No 문항인데 정답이 No(일부러 틀리게 쓴 점자) — CLAUDE.md 3장 "객관식"(정답 Yes일 때만)

### 지문

- `/uebliterary/unit11reading`: 영문 문단 전부가 점자와 짝지어짐(빠진 문단 0). 문장 단위 제외는 아래 "사이트 오류 제외".

### 정책 제외 (writer)

없음(normalize_log에 `field: row` 없음).

### 사이트 오류 제외 (사용자 결정 `--exclude`)

- `/uebliterary/unit11a` 영문 `jojo@hemail.cam` / 점자 `⠚⠕⠚⠕⠈⠁⠓⠑⠍⠁⠊⠇⠠⠉⠁⠍` — 영문 `.`(dot)이 점자에서 대문자 기호 `⠠`로 적혀 있다. UEB 7.1·10.12.3에 따르면 `⠲`여야 한다 — CLAUDE.md 0장, Unit 11 decisions.md 2026-12-08

### grade 1 미생성

참고(누락 아님): 사이트 점자가 grade 1로 판별되어 grade 2 행 없이 grade 1 행만 둔 항목 11개(engine_g1 11). CLAUDE.md 1장 "Grade 행 규칙"에 따른 것이다.

- #9 `*cash price only` (`/uebliterary/unit11a`) — g1_unsupported: 대응표에 없는 기호 `*`(낱말 `*cash`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #11 `• first` (`/uebliterary/unit11a`) — g1_unsupported: 대응표에 없는 기호 `•`(낱말 `•`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #13 `• third` (`/uebliterary/unit11a`) — g1_unsupported: 대응표에 없는 기호 `•`(낱말 `•`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #15 `Press the # key to start.` (`/uebliterary/unit11a`) — g1_unsupported: 대응표에 없는 기호 `#`(낱말 `#`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #18 `Press the # key.` (`/uebliterary/practice/11a`) — g1_unsupported: 대응표에 없는 기호 `#`(낱말 `#`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #22 `Your change is 75¢.` (`/uebliterary/practice/11a`) — g1_unsupported: 대응표에 없는 기호 `¢`(낱말 `75¢.`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #24 `*cash only*` (`/uebliterary/practice/11a`) — g1_unsupported: 대응표에 없는 기호 `*`(낱말 `*cash`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #32 `They acted without questioning themselves.` (`/uebliterary/unit11b`) — g1_engine_mismatch: 엔진 grade 1과 다름: `They` 규칙 ⠠⠞⠓⠑⠽ / 엔진 ⠠⠹⠑⠽ (엔진 grade 1이 축약 ⠹을 씀(엔진 오류))
- #39 `They helped themselves to dessert.` (`/uebliterary/practice/11b`) — g1_engine_mismatch: 엔진 grade 1과 다름: `They` 규칙 ⠠⠞⠓⠑⠽ / 엔진 ⠠⠹⠑⠽ (엔진 grade 1이 축약 ⠹을 씀(엔진 오류))
- #43 `Shawna saw something quiver on the grass.` (`/uebliterary/unit11reading`) — g1_engine_mismatch: 엔진 grade 1과 다름: `Shawna` 규칙 ⠠⠎⠓⠁⠺⠝⠁ / 엔진 ⠠⠩⠁⠺⠝⠁ (엔진 grade 1이 축약 ⠩을 씀(엔진 오류))
- #50 `The cashier gave them back 89¢ and said, "Thank you and help yourselves."` (`/uebliterary/unit11reading`) — g1_unsupported: 대응표에 없는 기호 `¢`(낱말 `89¢`) — CLAUDE.md 1장 "grade 1 생성 규칙"

### LaTeX 미생성

- #3 `24¢` (`/uebliterary/unit11a`) — latex_unsupported: 역대응표에 없는 수식 기호 `¢` — CLAUDE.md 1장 "LaTeX 표기"(latex_unsupported)
- #4 `55¢` (`/uebliterary/unit11a`) — latex_unsupported: 역대응표에 없는 수식 기호 `¢` — CLAUDE.md 1장 "LaTeX 표기"(latex_unsupported)
- #20 `1 gumball @ 25¢` (`/uebliterary/practice/11a`) — latex_unsupported: 역대응표에 없는 수식 기호 `¢` — CLAUDE.md 1장 "LaTeX 표기"(latex_unsupported)
- #22 `Your change is 75¢.` (`/uebliterary/practice/11a`) — latex_unsupported: 역대응표에 없는 수식 기호 `¢` — CLAUDE.md 1장 "LaTeX 표기"(latex_unsupported)
- #50 `The cashier gave them back 89¢ and said, "Thank you and help yourselves."` (`/uebliterary/unit11reading`) — latex_unsupported: 역대응표에 없는 수식 기호 `¢` — CLAUDE.md 1장 "LaTeX 표기"(latex_unsupported)


## Unit 12

최종 TSV `outputs/4_th/UEB_Foundation/Unit_12/Chapter12.tsv`: 43행(grade 2 26 / grade 1 17).

### 페이지 제외

- `/uebliterary/unit12writing` — Section `Unit 12 Writing Workout`: 쓰기 연습(writing) 페이지: 영문 지문만 있고 점자는 사용자가 입력한다. 사이트에 점자 정답이 없다 — CLAUDE.md 3장 `writing`(항상 skip), 사용자 결정 2026-12-04

### 본문·표 미수집 (lesson)

- `/uebliterary/unit12a`
  - 표 #0(점자 칸 5개): 영문 칸 `upon, (dots 4-5) u, word, (dots 4-5) w, these, (dots 4-5) the, those, (dots 4-5) th, whose, (dots 4-5) wh` / 점자 `⠘⠥ ⠘⠺ ⠘⠮ ⠘⠹ ⠘⠱` — 축약 기호 목록 표(단어·글자묶음 | 점자 | 점 번호 설명). 축약어 자체 나열 — CLAUDE.md 3장 "표"(수집하지 않는 표)
  - 인라인 점자 <p> `The contraction "word" (⠘⠺) may generally be used wherever the letters it represents occurs. It can represent …` — 점자 `⠘⠺` — 설명문 안에 끼운 인라인 점자(기호·글자·단어 예시). 영문이 설명문이라 1:1 쌍이 아니다 — CLAUDE.md 3장 lesson 정의(점자 `<p>`·표만 대상), 3장 "본문 쌍 규칙"
- `/uebliterary/unit12b`
  - 표 #0(점자 칸 6개): 영문 칸 `cannot, (dots 4-5-6) c, had, (dots 4-5-6) h, many, (dots 4-5-6) m, spirit, (dots 4-5-6) s, world, (dots 4-5-6)…` / 점자 `⠸⠉ ⠸⠓ ⠸⠍ ⠸⠎ ⠸⠺ ⠸⠮` — 축약 기호 목록 표(단어·글자묶음 | 점자 | 점 번호 설명). 축약어 자체 나열 — CLAUDE.md 3장 "표"(수집하지 않는 표)

### 연습 문항 미수집 (practice)

- `/uebliterary/practice/12`: 문항 10개 중 수집 6, 미수집 4
  - Q2: 문구 `Is this sentence brailled correctly for: These are world famous hamburgers.`, 제시 `⠠⠘⠮⠀⠜⠑⠀⠘⠺⠀⠋⠁⠍⠳⠎⠀⠓⠁⠍⠃⠥⠗⠛⠻⠎⠲`, 보기 `['Yes', 'No']` — Yes/No 문항인데 정답이 No(일부러 틀리게 쓴 점자) — CLAUDE.md 3장 "객관식"(정답 Yes일 때만)
  - Q4: 문구 `Match the braille contraction to the printed word.`, 표 `1. ⠘⠥ a. these2. ⠘⠮ b. upon3. ⠘⠹ c. word4. ⠘⠱ d. whose5. ⠘⠺ e. those` — 짝짓기 문항(기호·축약어 대응 표). 영문↔점자 문장 쌍이 아니다 — CLAUDE.md 3장 "객관식"(짝짓기는 대상 아님), 3장 "표"(축약어 자체)
  - Q5: 문구 `Match the braille contraction to the printed word.`, 표 `1. ⠸⠉ a. world2. ⠸⠓ b. had3. ⠸⠍ c. their4. ⠸⠎ d. cannot5. ⠸⠺ e. spirit6. ⠸⠮ f. many` — 짝짓기 문항(기호·축약어 대응 표). 영문↔점자 문장 쌍이 아니다 — CLAUDE.md 3장 "객관식"(짝짓기는 대상 아님), 3장 "표"(축약어 자체)
  - Q9: 문구 `Is this sentence brailled correctly for: I have had too many tacos!`, 제시 `⠠⠊⠀⠓⠀⠸⠓⠀⠞⠕⠕⠀⠐⠍⠀⠞⠁⠉⠕⠎⠖`, 보기 `['Yes', 'No']` — Yes/No 문항인데 정답이 No(일부러 틀리게 쓴 점자) — CLAUDE.md 3장 "객관식"(정답 Yes일 때만)

### 지문

- `/uebliterary/unit12reading`: 영문 문단 전부가 점자와 짝지어짐(빠진 문단 0). 문장 단위 제외는 아래 "사이트 오류 제외".

### 정책 제외 (writer)

없음(normalize_log에 `field: row` 없음).

### 사이트 오류 제외 (사용자 결정 `--exclude`)

없음.

### grade 1 미생성

- #1 `Whose shoes are these?` (`/uebliterary/unit12a`) — g1_engine_mismatch: 엔진 grade 1과 다름: `Whose` 규칙 ⠠⠺⠓⠕⠎⠑ / 엔진 ⠠⠱⠕⠎⠑ (엔진 grade 1이 축약 ⠱을 씀(엔진 오류))
- #4 `Whose dog is on my porch?` (`/uebliterary/unit12a`) — g1_engine_mismatch: 엔진 grade 1과 다름: `Whose` 규칙 ⠠⠺⠓⠕⠎⠑ / 엔진 ⠠⠱⠕⠎⠑ (엔진 grade 1이 축약 ⠱을 씀(엔진 오류))
- #5 `Those words are hard to say.` (`/uebliterary/unit12a`) — g1_engine_mismatch: 엔진 grade 1과 다름: `Those` 규칙 ⠠⠞⠓⠕⠎⠑ / 엔진 ⠠⠹⠕⠎⠑ (엔진 grade 1이 축약 ⠹을 씀(엔진 오류))
- #8 `Their child is full of spirit.` (`/uebliterary/unit12b`) — g1_engine_mismatch: 엔진 grade 1과 다름: `Their` 규칙 ⠠⠞⠓⠑⠊⠗ / 엔진 ⠠⠹⠑⠊⠗ (엔진 grade 1이 축약 ⠹을 씀(엔진 오류))
- #11 `They had their package brought to their house.` (`/uebliterary/unit12b`) — g1_engine_mismatch: 엔진 grade 1과 다름: `They` 규칙 ⠠⠞⠓⠑⠽ / 엔진 ⠠⠹⠑⠽ (엔진 grade 1이 축약 ⠹을 씀(엔진 오류))
- #13 `Whose socks are these?` (`/uebliterary/practice/12`) — g1_engine_mismatch: 엔진 grade 1과 다름: `Whose` 규칙 ⠠⠺⠓⠕⠎⠑ / 엔진 ⠠⠱⠕⠎⠑ (엔진 grade 1이 축약 ⠱을 씀(엔진 오류))
- #14 `Those kids have spirit!` (`/uebliterary/practice/12`) — g1_engine_mismatch: 엔진 grade 1과 다름: `Those` 규칙 ⠠⠞⠓⠕⠎⠑ / 엔진 ⠠⠹⠕⠎⠑ (엔진 grade 1이 축약 ⠹을 씀(엔진 오류))
- #16 `Their spirited child drove them wild.` (`/uebliterary/practice/12`) — g1_engine_mismatch: 엔진 grade 1과 다름: `Their` 규칙 ⠠⠞⠓⠑⠊⠗ / 엔진 ⠠⠹⠑⠊⠗ (엔진 grade 1이 축약 ⠹을 씀(엔진 오류))
- #20 `These giant waves are some of the world's greatest natural forces.` (`/uebliterary/unit12reading`) — g1_engine_mismatch: 엔진 grade 1과 다름: `These` 규칙 ⠠⠞⠓⠑⠎⠑ / 엔진 ⠠⠹⠑⠎⠑ (엔진 grade 1이 축약 ⠹을 씀(엔진 오류))

### LaTeX 미생성

없음.


## Unit 13

최종 TSV `outputs/4_th/UEB_Foundation/Unit_13/Chapter13.tsv`: 24행(grade 2 22 / grade 1 2).

### 페이지 제외

없음.

### 본문·표 미수집 (lesson)

- `/uebliterary/unit13a`
  - 표 #0(점자 칸 4개): 영문 칸 `Bold, Italic, Underline, Script` / 점자 `⠘ ⠨ ⠸ ⠈` — 서체·도형 이름표(Bold, Italic, Underline, Script) — CLAUDE.md 3장 "표"(수집하지 않는 표), Unit 13 decisions.md
  - 표 #1(점자 칸 4개): 영문 칸 `Symbol, Activates the typeform for the following braille symbol only, Word, Activates the typeform for the fol…` / 점자 `⠆ ⠂ ⠶ ⠄` — 서체·모드 표시자 구성 설명표(기호 이름·구성 요소와 점자 조각). 기호·서체 이름표 — CLAUDE.md 3장 "표"(수집하지 않는 표)
  - 표 #2(점자 칸 16개): 영문 칸 `Bold, Italic, Underline, Script, Symbol, Word, Passage, Terminator` / 점자 `⠘⠆ ⠨⠆ ⠸⠆ ⠈⠆ ⠘⠂ ⠨⠂ ⠸⠂ ⠈⠂ ⠘⠶ ⠨⠶ …` — 서체·모드 표시자 구성 설명표(기호 이름·구성 요소와 점자 조각). 기호·서체 이름표 — CLAUDE.md 3장 "표"(수집하지 않는 표)
  - 표 #3(점자 칸 3개): 영문 칸 `Typeform, Extent, Letter/Symbol, Bold Indicator, +, Symbol Indicator, +, W, +, +` / 점자 `⠘ ⠆ ⠠⠺` — 서체·모드 표시자 구성 설명표(기호 이름·구성 요소와 점자 조각). 기호·서체 이름표 — CLAUDE.md 3장 "표"(수집하지 않는 표)
  - 표 #4(점자 칸 3개): 영문 칸 `Typeform, Extent, Letter/Symbol(s), Underline Indicator, +, Word, +, best, +, +` / 점자 `⠸ ⠂ ⠃⠑⠌` — 서체·모드 표시자 구성 설명표(기호 이름·구성 요소와 점자 조각). 기호·서체 이름표 — CLAUDE.md 3장 "표"(수집하지 않는 표)
  - 표 #5(점자 칸 3개): 영문 칸 `Typeform, Extent, Letter/symbol, Italic Indicator, +, Passage Indicator, +, First Letter/Symbol, +, +` / 점자 `⠨ ⠶ ⠠⠋` — 서체·모드 표시자 구성 설명표(기호 이름·구성 요소와 점자 조각). 기호·서체 이름표 — CLAUDE.md 3장 "표"(수집하지 않는 표)
  - 표 #6(점자 칸 3개): 영문 칸 `Letter/Symbol(s), Typeform, Extent, Last Symbol, Italic Indicator, +, Terminator, +, +` / 점자 `⠲ ⠨ ⠄` — 서체·모드 표시자 구성 설명표(기호 이름·구성 요소와 점자 조각). 기호·서체 이름표 — CLAUDE.md 3장 "표"(수집하지 않는 표)
- `/uebliterary/unit13b`
  - 표 #0(점자 칸 3개): 영문 칸 `Letter/Symbol(s), Mode, Extent, Last Symbol, Capital, +, Terminator, +, +` / 점자 `⠲ ⠠ ⠄` — 서체·모드 표시자 구성 설명표(기호 이름·구성 요소와 점자 조각). 기호·서체 이름표 — CLAUDE.md 3장 "표"(수집하지 않는 표)
  - 표 #1(점자 칸 3개): 영문 칸 `Letter/Symbol(s), Mode, Extent, Last Symbol, Grade 1, +, Terminator, +, +` / 점자 `⠲ ⠰ ⠄` — 서체·모드 표시자 구성 설명표(기호 이름·구성 요소와 점자 조각). 기호·서체 이름표 — CLAUDE.md 3장 "표"(수집하지 않는 표)

### 연습 문항 미수집 (practice)

- `/uebliterary/practice/13`: 문항 12개 중 수집 8, 미수집 4
  - Q2: 문구 `Is this formula correct for constructing a typeform indicator?`, 제시 `Typeform Mode + Extent/Action + Letter/Symbol(s)`, 보기 `['Yes', 'No']` — 지식 문항(영문 보기, 문항에 점자 없음) — CLAUDE.md 3장 "객관식"(대상 아님)
  - Q4: 문구 `True or False: A mode can be terminated at any time.`, 보기 `['True', 'False']` — 참/거짓 지식 문항(점자 없음) — CLAUDE.md 3장 "객관식"(대상 아님)
  - Q6: 문구 `Is this sentence transcribed correctly for: They wrote the title with script.`, 제시 `⠠⠮⠽⠀⠺⠗⠕⠞⠑⠀⠮⠀⠞⠊⠞⠇⠑⠀⠾⠀⠈⠂⠎⠉⠗⠊⠏⠞⠲`, 보기 `['Yes', 'No']` — 정답 Yes지만 점자에 스크립트 서체 기호 `⠈⠂`(UEB 9.2)가 있어 영문 태그로 나타낼 수 없다 — Unit 13 decisions.md 2026-12-08(사용자 결정), CLAUDE.md 1장 "서체"
  - Q10: 문구 `Is this phrase brailled correctly for: Hurrah! Hurrah!`, 제시 `⠨⠂⠠⠓⠥⠗⠗⠁⠓⠖⠀⠠⠓⠥⠗⠗⠁⠓⠖`, 보기 `['Yes', 'No']` — Yes/No 문항인데 정답이 No(일부러 틀리게 쓴 점자) — CLAUDE.md 3장 "객관식"(정답 Yes일 때만)

### 정책 제외 (writer)

없음(normalize_log에 `field: row` 없음).

### 사이트 오류 제외 (사용자 결정 `--exclude`)

- `/uebliterary/unit13a` 영문 `<i>Love the life you live. Live the life you love.</i> Bob Marley` / 점자 `⠨⠶⠠⠇⠕⠧⠑⠀⠮⠀⠇⠊⠋⠑⠀⠽⠀⠇⠊⠧⠑⠲⠀⠠⠇⠊⠧⠑⠀⠮⠀⠇⠊⠋⠑⠀⠽⠀⠇⠕…` — `Marley`의 대문자 기호 `⠠`가 없다(UEB Section 8) — CLAUDE.md 0장, Unit 13 decisions.md 2026-12-08

### grade 1 미생성

- #1 `<b>W</b>ee <b>W</b>illy <b>W</b>ilson` (`/uebliterary/unit13a`) — g1_unsupported: 서체 태그(`<b>W</b>ee`)는 대응표에 없다 — CLAUDE.md 1장 "grade 1 생성 규칙"
- #2 `Mom's cookies are the <u>best!</u>` (`/uebliterary/unit13a`) — g1_unsupported: 서체 태그(`<u>best!</u>`)는 대응표에 없다 — CLAUDE.md 1장 "grade 1 생성 규칙"
- #3 `<b>Super</b>Market` (`/uebliterary/unit13a`) — g1_unsupported: 서체 태그(`<b>Super</b>Market`)는 대응표에 없다 — CLAUDE.md 1장 "grade 1 생성 규칙"
- #4 `You spell it <i>truly</i> not <i>tru<u>e</u>ly</i>.` (`/uebliterary/unit13a`) — g1_unsupported: 서체 태그(`<i>truly</i>`)는 대응표에 없다 — CLAUDE.md 1장 "grade 1 생성 규칙"
- #5 `Letter b + ought = <b>b</b>ought.` (`/uebliterary/unit13a`) — g1_unsupported: 대응표에 없는 기호 `+`(낱말 `+`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #6 `As the glass fell, Andrew saw it <i>crash!</i>` (`/uebliterary/unit13a`) — g1_unsupported: 서체 태그(`<i>crash!</i>`)는 대응표에 없다 — CLAUDE.md 1장 "grade 1 생성 규칙"
- #7 `I prefer <i>Time</i> to <i>Wall Street Journal</i>.` (`/uebliterary/unit13a`) — g1_unsupported: 서체 태그(`<i>Time</i>`)는 대응표에 없다 — CLAUDE.md 1장 "grade 1 생성 규칙"
- #8 `Do you know of <u>The Walls of the World</u>?` (`/uebliterary/unit13a`) — g1_unsupported: 서체 태그(`<u>The`)는 대응표에 없다 — CLAUDE.md 1장 "grade 1 생성 규칙"
- #9 `One <b>should not</b> eat too much candy.` (`/uebliterary/unit13a`) — g1_unsupported: 서체 태그(`<b>should`)는 대응표에 없다 — CLAUDE.md 1장 "grade 1 생성 규칙"
- #10 `He drove by the sign that said ONE WAY ONLY! / He didn't see the oncoming cars.` (`/uebliterary/unit13b`) — g1_unsupported: 대문자 단어가 셋 이상 이어지는 대문자 구절(UEB 8.5). 구절 기호·종료 기호 위치는 만들지 않는다 — grade1.py `_caps_passage`
- #13 `The sign said, BIG PARTY AT COLLEGE HALL! RSVP.` (`/uebliterary/unit13b`) — g1_unsupported: 대문자 단어가 셋 이상 이어지는 대문자 구절(UEB 8.5). 구절 기호·종료 기호 위치는 만들지 않는다 — grade1.py `_caps_passage`
- #14 `You say hoTEL not HOtel.` (`/uebliterary/unit13b`) — g1_unsupported: 대소문자가 섞인 낱말(`hoTEL`)의 대문자 단어 모드 범위·종료 기호(UEB 8.3, 8.6.3)는 만들지 않는다 — grade1.py
- #15 `<i>Boom!</i> The fireworks exploded.` (`/uebliterary/practice/13`) — g1_unsupported: 서체 태그(`<i>Boom!</i>`)는 대응표에 없다 — CLAUDE.md 1장 "grade 1 생성 규칙"
- #16 `BTW U R MY BFF` (`/uebliterary/practice/13`) — g1_unsupported: 대문자 단어가 셋 이상 이어지는 대문자 구절(UEB 8.5). 구절 기호·종료 기호 위치는 만들지 않는다 — grade1.py `_caps_passage`
- #17 `Have you heard of the TV series <u>Camelot?</u>` (`/uebliterary/practice/13`) — g1_unsupported: 서체 태그(`<u>Camelot?</u>`)는 대응표에 없다 — CLAUDE.md 1장 "grade 1 생성 규칙"
- #18 `Letter b + right = <b>b</b>right.` (`/uebliterary/practice/13`) — g1_unsupported: 대응표에 없는 기호 `+`(낱말 `+`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #19 `I will <b>not</b> go to the party!` (`/uebliterary/practice/13`) — g1_unsupported: 서체 태그(`<b>not</b>`)는 대응표에 없다 — CLAUDE.md 1장 "grade 1 생성 규칙"
- #20 `I said we live on a <b>cul-de-sac.</b>` (`/uebliterary/practice/13`) — g1_unsupported: 서체 태그(`<b>cul-de-sac.</b>`)는 대응표에 없다 — CLAUDE.md 1장 "grade 1 생성 규칙"
- #21 `The sign said, MEGA SALE ON NOW!` (`/uebliterary/practice/13`) — g1_unsupported: 대문자 단어가 셋 이상 이어지는 대문자 구절(UEB 8.5). 구절 기호·종료 기호 위치는 만들지 않는다 — grade1.py `_caps_passage`
- #22 `We sang <u>Hark Hear the Bells</u> at the program.` (`/uebliterary/practice/13`) — g1_unsupported: 서체 태그(`<u>Hark`)는 대응표에 없다 — CLAUDE.md 1장 "grade 1 생성 규칙"

### LaTeX 미생성

없음.


## Unit 14

최종 TSV `outputs/4_th/UEB_Foundation/Unit_14/Chapter14.tsv`: 79행(grade 2 42 / grade 1 37).

### 페이지 제외

- `/uebliterary/unit14writing` — Section `Unit 14 Writing Workout`: 쓰기 연습(writing) 페이지: 영문 지문만 있고 점자는 사용자가 입력한다. 사이트에 점자 정답이 없다 — CLAUDE.md 3장 `writing`(항상 skip), 사용자 결정 2026-12-04

### 본문·표 미수집 (lesson)

- `/uebliterary/unit14a`
  - 표 #0(점자 칸 6개): 영문 칸 `his, was, were, be, in, enough` / 점자 `⠦ ⠴ ⠶ ⠆ ⠔ ⠢` — 낱말약자 이름표(점자가 모두 1칸: his, was, were, be, in, enough). 축약어 자체 나열 — CLAUDE.md 3장 "표", 1장 "단어 하나짜리 항목"
- `/uebliterary/unit14b`
  - 표 #0(점자 칸 11개): 영문 칸 `Word, Shortform, Braille, Word, Shortform, Braille, because, (be)c, today, td, before, (be)f, tomorrow, tm, be…` / 점자 `⠆⠉ ⠞⠙ ⠆⠋ ⠞⠍ ⠆⠓ ⠞⠝ ⠆⠇ ⠆⠝ ⠆⠎ ⠆⠞ …` — 축약형(shortform) 목록 표(단어 | 약자 | 점자 가로 배치). 축약어 자체를 나열한 표이고, 도구는 영문 행 아래 점자 행이 있는 세로 배치 표만 읽는다 — CLAUDE.md 3장 "표"(수집하지 않는 표)
  - 인라인 점자 <p> `NOTE: Notice that the shortform word beside (⠆⠎) can be used to form the word besides (⠆⠎⠎) by adding an extra…` — 점자 `⠆⠎`, `⠆⠎⠎` — 설명문 안에 끼운 인라인 점자(기호·글자·단어 예시). 영문이 설명문이라 1:1 쌍이 아니다 — CLAUDE.md 3장 lesson 정의(점자 `<p>`·표만 대상), 3장 "본문 쌍 규칙"

### 연습 문항 미수집 (practice)

- `/uebliterary/practice/14a`: 문항 11개 중 수집 8, 미수집 3
  - Q1: 문구 `True or False: A lower wordsign can be used as part of a larger word.`, 보기 `['True', 'False']` — 참/거짓 지식 문항(점자 없음) — CLAUDE.md 3장 "객관식"(대상 아님)
  - Q2: 문구 `Match the print word to the Braille contraction.`, 표 `1. his a. ⠶2. was b. ⠦3. were c. ⠆4. be d. ⠢5. in e. ⠔6. enough f. ⠴` — 짝짓기 문항(기호·축약어 대응 표). 영문↔점자 문장 쌍이 아니다 — CLAUDE.md 3장 "객관식"(짝짓기는 대상 아님), 3장 "표"(축약어 자체)
  - Q3: 문구 `True or False: Lower wordsigns may be used after a capital sign but may not touch end punctuation.`, 보기 `['True', 'False']` — 참/거짓 지식 문항(점자 없음) — CLAUDE.md 3장 "객관식"(대상 아님)
- `/uebliterary/practice/14b`: 문항 10개 중 수집 10, 미수집 0

### 지문

- `/uebliterary/unit14reading`: 영문 문단 전부가 점자와 짝지어짐(빠진 문단 0). 문장 단위 제외는 아래 "사이트 오류 제외".

### 정책 제외 (writer)

없음(normalize_log에 `field: row` 없음).

### 사이트 오류 제외 (사용자 결정 `--exclude`)

- `/uebliterary/unit14b` 영문 `Sandra was behind on the paper that was due today.` / 점자 `⠠⠁⠯⠗⠁⠀⠴⠀⠆⠓⠀⠕⠝⠀⠮⠀⠏⠁⠏⠻⠀⠞⠀⠴⠀⠙⠥⠑⠀⠞⠙⠲` — 점자가 `Aandra`(`⠠⠁⠯⠗⠁`)로 영문 `Sandra`와 내용이 다르다 — CLAUDE.md 0장, Unit 14 decisions.md 2026-12-08
- `/uebliterary/unit14b` 영문 `Aren't below and beneath the same thing?` / 점자 `⠠⠜⠑⠝⠄⠞⠀⠆⠇⠀⠯⠀⠆⠝⠀⠮⠀⠎⠁⠍⠑⠀⠹⠬⠦` — `Aren't`의 `en`에 groupsign `⠢`를 써야 하는데(UEB 10.6.8) 풀어 썼다(`⠑⠝`) — CLAUDE.md 0장(사이트 점자를 고치지 않음), Unit 14 decisions.md 2026-12-08

### grade 1 미생성

- #5 `They were having a big festival.` (`/uebliterary/unit14a`) — g1_engine_mismatch: 엔진 grade 1과 다름: `They` 규칙 ⠠⠞⠓⠑⠽ / 엔진 ⠠⠹⠑⠽ (엔진 grade 1이 축약 ⠹을 씀(엔진 오류))
- #8 `Where can he be?` (`/uebliterary/unit14a`) — g1_engine_mismatch: 엔진 grade 1과 다름: `Where` 규칙 ⠠⠺⠓⠑⠗⠑ / 엔진 ⠠⠱⠑⠗⠑ (엔진 grade 1이 축약 ⠱을 씀(엔진 오류))
- #11 `They were here again.` (`/uebliterary/practice/14a`) — g1_engine_mismatch: 엔진 grade 1과 다름: `They` 규칙 ⠠⠞⠓⠑⠽ / 엔진 ⠠⠹⠑⠽ (엔진 grade 1이 축약 ⠹을 씀(엔진 오류))
- #24 `There were milk and cookies before bed.` (`/uebliterary/practice/14b`) — g1_engine_mismatch: 엔진 grade 1과 다름: `There` 규칙 ⠠⠞⠓⠑⠗⠑ / 엔진 ⠠⠹⠑⠗⠑ (엔진 grade 1이 축약 ⠹을 씀(엔진 오류))
- #38 `Thick clouds can be called cumulus, wispy ones are called cirrus, and fog is just an area of low-lying clouds.` (`/uebliterary/unit14reading`) — g1_engine_mismatch: 엔진 grade 1과 다름: `Thick` 규칙 ⠠⠞⠓⠊⠉⠅ / 엔진 ⠠⠹⠊⠉⠅ (엔진 grade 1이 축약 ⠹을 씀(엔진 오류))

### LaTeX 미생성

없음.


## Unit 15

최종 TSV `outputs/4_th/UEB_Foundation/Unit_15/Chapter15.tsv`: 124행(grade 2 65 / grade 1 59).

### 페이지 제외

- `/uebliterary/unit15writing` — Section `Unit 15 Writing Workout`: 쓰기 연습(writing) 페이지: 영문 지문만 있고 점자는 사용자가 입력한다. 사이트에 점자 정답이 없다 — CLAUDE.md 3장 `writing`(항상 skip), 사용자 결정 2026-12-04

### 본문·표 미수집 (lesson)

- `/uebliterary/unit15a`
  - 표 #0(점자 칸 2개): 영문 칸 `in, en` / 점자 `⠔ ⠢` — 축약어 자체를 나열한 표(in, en) — CLAUDE.md 3장 "표"(수집하지 않는 표)
  - 표 #1(점자 칸 3개): 영문 칸 `be, con, dis` / 점자 `⠆ ⠒ ⠲` — 축약어 자체를 나열한 표(be, con, dis) — CLAUDE.md 3장 "표"(수집하지 않는 표)
  - 표 #2(점자 칸 5개): 영문 칸 `ea, bb, cc, ff, gg` / 점자 `⠂ ⠆ ⠒ ⠖ ⠶` — 축약어 자체를 나열한 표(ea, bb, cc, ff, gg) — CLAUDE.md 3장 "표"(수집하지 않는 표)
  - 인라인 점자 <p> `distort (⠲⠞⠕⠗⠞) and distrust (⠲⠞⠗⠥⠌), but not dish (⠙⠊⠩) because it would interfere with pronunciation.` — 점자 `⠲`, `⠞⠕⠗⠞`, `⠞⠗⠥⠌`, `⠙⠊⠩` — 설명문 안에 끼운 인라인 점자(기호·글자·단어 예시). 영문이 설명문이라 1:1 쌍이 아니다 — CLAUDE.md 3장 lesson 정의(점자 `<p>`·표만 대상), 3장 "본문 쌍 규칙"
- `/uebliterary/unit15b`
  - 표 #0(점자 칸 12개): 영문 칸 `Word, Shortform, Braille, Word, Shortform, Braille, declare, dcl, declaring, dclg, rejoice, rjc, rejoicing, rj…` / 점자 `⠙⠉⠇ ⠙⠉⠇⠛ ⠗⠚⠉ ⠗⠚⠉⠛ ⠒⠉⠧ ⠒⠉⠧⠛ ⠙⠉⠧…` — 축약형(shortform) 목록 표(단어 | 약자 | 점자 가로 배치). 축약어 자체를 나열한 표이고, 도구는 영문 행 아래 점자 행이 있는 세로 배치 표만 읽는다 — CLAUDE.md 3장 "표"(수집하지 않는 표)

### 연습 문항 미수집 (practice)

- `/uebliterary/practice/15a`: 문항 10개 중 수집 8, 미수집 2
  - Q6: 문구 `Match the braille word to the print word.`, 표 `1. ⠲⠞⠗⠁⠉⠞ a. contract2. ⠒⠞⠗⠁⠉⠞ b. distract3. ⠆⠛⠔ c. distant4. ⠆⠺⠊⠞⠡ d. bewitch5. ⠲⠞⠁⠝⠞ e. …` — 짝짓기 문항(기호·축약어 대응 표). 영문↔점자 문장 쌍이 아니다 — CLAUDE.md 3장 "객관식"(짝짓기는 대상 아님), 3장 "표"(축약어 자체)
  - Q10: 문구 `Match the print word to the braille word.`, 표 `1. in a. ⠢2. enough b. ⠔⠞⠕3. into c. ⠢⠛⠁⠛⠑4. engage d. ⠔⠞⠢⠞5. intent e. ⠔` — 짝짓기 문항(기호·축약어 대응 표). 영문↔점자 문장 쌍이 아니다 — CLAUDE.md 3장 "객관식"(짝짓기는 대상 아님), 3장 "표"(축약어 자체)
- `/uebliterary/practice/15b`: 문항 10개 중 수집 9, 미수집 1
  - Q8: 문구 `Is this sentence transcribed correctly for: There was much rejoicing when the clock struck 12:00.`, 제시 `⠠⠐⠮⠀⠦⠀⠍⠡⠀⠗⠚⠉⠀⠱⠢⠀⠮⠀⠉⠇⠕⠉⠅⠀⠌⠗⠥⠉⠅⠀⠼⠁⠃⠒⠚⠚⠲`, 보기 `['Yes', 'No']` — Yes/No 문항인데 정답이 No(일부러 틀리게 쓴 점자) — CLAUDE.md 3장 "객관식"(정답 Yes일 때만)

### 지문

- `/uebliterary/unit15reading`: 영문 문단 전부가 점자와 짝지어짐(빠진 문단 0). 문장 단위 제외는 아래 "사이트 오류 제외".

### 정책 제외 (writer)

없음(normalize_log에 `field: row` 없음).

### 사이트 오류 제외 (사용자 결정 `--exclude`)

없음.

### grade 1 미생성

- #2 `Ingrid grows green ginger.` (`/uebliterary/unit15a`) — g1_engine_mismatch: 엔진 grade 1과 다름: `Ingrid` 규칙 ⠠⠊⠝⠛⠗⠊⠙ / 엔진 ⠠⠬⠗⠊⠙ (엔진 grade 1이 축약 ⠬을 씀(엔진 오류))
- #4 `That is quite disconcerting.` (`/uebliterary/unit15a`) — g1_engine_mismatch: 엔진 grade 1과 다름: `That` 규칙 ⠠⠞⠓⠁⠞ / 엔진 ⠠⠹⠁⠞ (엔진 grade 1이 축약 ⠹을 씀(엔진 오류))
- #41 `There was much to rejoice about after the game.` (`/uebliterary/unit15b`) — g1_engine_mismatch: 엔진 grade 1과 다름: `There` 규칙 ⠠⠞⠓⠑⠗⠑ / 엔진 ⠠⠹⠑⠗⠑ (엔진 grade 1이 축약 ⠹을 씀(엔진 오류))
- #59 `When you think of Washington D.C., do you imagine the White House?` (`/uebliterary/unit15reading`) — g1_unsupported: 대문자 낱말 `D.C.,` 안에 마침표가 있어 대문자 모드가 이어지는 범위(UEB 8.4)를 확정하지 않는다 — grade1.py
- #60 `It is the official home to the president of the United States.` (`/uebliterary/unit15reading`) — g1_engine_mismatch: 엔진 grade 1과 다름: `States.` 규칙 ⠠⠎⠞⠁⠞⠑⠎⠲ / 엔진 ⠠⠌⠁⠞⠑⠎⠲ (엔진 grade 1이 축약 ⠌을 씀(엔진 오류))
- #62 `It was Thomas Jefferson who suggested holding the contest that would declare James Hoban the winner.` (`/uebliterary/unit15reading`) — g1_engine_mismatch: 엔진 grade 1과 다름: `Thomas` 규칙 ⠠⠞⠓⠕⠍⠁⠎ / 엔진 ⠠⠹⠕⠍⠁⠎ (엔진 grade 1이 축약 ⠹을 씀(엔진 오류))

### LaTeX 미생성

없음.


## Unit 16

최종 TSV `outputs/4_th/UEB_Foundation/Unit_16/Chapter16.tsv`: 44행(grade 2 32 / grade 1 12).

### 페이지 제외

없음.

### 본문·표 미수집 (lesson)

- `/uebliterary/unit16a`
  - 표 #0(점자 칸 2개): 영문 칸 `Shape Indicator, Filled Shape Indicator` / 점자 `⠫ ⠸⠫` — 기호 이름표(Shape Indicator, Filled Shape Indicator). 칸별 단어 수가 맞지 않아 이름표로 판정 — CLAUDE.md 3장 "표"
  - 표 #1(점자 칸 3개): 영문 칸 `Square, Circle, Triangle` / 점자 `⠼⠙ ⠿ ⠼⠉` — 서체·도형 이름표(Square, Circle, Triangle) — CLAUDE.md 3장 "표"(수집하지 않는 표), Unit 16 decisions.md
  - 표 #2(점자 칸 8개): 영문 칸 `Shape, Filled Shape, Square, Circle, Triangle, Shape Terminator` / 점자 `⠫⠼⠙ ⠸⠫⠼⠙ ⠫⠿ ⠸⠫⠿ ⠫⠼⠉ ⠸⠫⠼⠉ ⠱ ⠱` — 기호 이름표(`이름 | 점자` 가로 배치). 왼쪽이 영문 원문이 아니라 기호 이름이다 — CLAUDE.md 3장 "표"(기호·서체·도형 이름표는 수집하지 않음)
  - 표 #3(점자 칸 3개): 영문 칸 `Underscore blank, Stand-alone question mark, Long dash` / 점자 `⠨⠤ ⠰⠦ ⠐⠠⠤` — 기호 이름표(`이름 | 점자` 가로 배치). 왼쪽이 영문 원문이 아니라 기호 이름이다 — CLAUDE.md 3장 "표"(기호·서체·도형 이름표는 수집하지 않음)
- `/uebliterary/unit16b`
  - 표 #0(점자 칸 7개): 영문 칸 `Angle (∠), Superscript, Subscript, Greek Letter Indicator, Pi (π), Prime (feet or arcminutes), Double Prime (i…` / 점자 `⠸⠪ ⠔ ⠢ ⠨ ⠨⠏ ⠶ ⠶⠶` — 기호 이름표(`이름 | 점자` 가로 배치). 왼쪽이 영문 원문이 아니라 기호 이름이다 — CLAUDE.md 3장 "표"(기호·서체·도형 이름표는 수집하지 않음)
  - 인라인 점자 <p> `The Greek letter indicator (dots 4-6) is placed before a letter of the alphabet to indicate that it is to be r…` — 점자 `⠨⠁`, `⠨⠃`, `⠨⠛`, `⠨⠙` — 설명문 안에 끼운 인라인 점자(기호·글자·단어 예시). 영문이 설명문이라 1:1 쌍이 아니다 — CLAUDE.md 3장 lesson 정의(점자 `<p>`·표만 대상), 3장 "본문 쌍 규칙"
  - 인라인 점자 <p> `The pi symbol (⠨⠏) is made up of a Greek letter indicator followed by the letter p. It follows print spacing a…` — 점자 `⠨⠏` — 설명문 안에 끼운 인라인 점자(기호·글자·단어 예시). 영문이 설명문이라 1:1 쌍이 아니다 — CLAUDE.md 3장 lesson 정의(점자 `<p>`·표만 대상), 3장 "본문 쌍 규칙"

### 연습 문항 미수집 (practice)

- `/uebliterary/practice/16a`: 문항 12개 중 수집 6, 미수집 6
  - Q4: 문구 `True or False: When the stand-alone question mark serves as an omission, it is preceded by a grade 1 indicator…`, 보기 `['True', 'False']` — 참/거짓 지식 문항(점자 없음) — CLAUDE.md 3장 "객관식"(대상 아님)
  - Q5: 문구 `True or False: The shape terminator is required when the shape is not followed by a space.`, 보기 `['True', 'False']` — 참/거짓 지식 문항(점자 없음) — CLAUDE.md 3장 "객관식"(대상 아님)
  - Q6: 문구 `True or False: A grade 1 indicator must be used if a shape symbol can be misinterpreted as a contraction.`, 보기 `['True', 'False']` — 참/거짓 지식 문항(점자 없음) — CLAUDE.md 3장 "객관식"(대상 아님)
  - Q8: 문구 `True or False: The filled shape indicator does not require a grade 1 indicator.`, 보기 `['True', 'False']` — 참/거짓 지식 문항(점자 없음) — CLAUDE.md 3장 "객관식"(대상 아님)
  - Q9: 문구 `Match the geometric shape to the braille indicator and shape symbol.`, 표 `1. ◯ a. ⠰⠫⠼⠙2. □ b. ⠰⠫⠿3. △ c. ⠸⠫⠼⠙4. 🔵 d. ⠸⠫⠿5. 🟦 e. ⠰⠫⠼⠉` — 짝짓기 문항(기호·축약어 대응 표). 영문↔점자 문장 쌍이 아니다 — CLAUDE.md 3장 "객관식"(짝짓기는 대상 아님), 3장 "표"(축약어 자체)
  - Q11: 문구 `Match the braille symbol with its description.`, 표 `1. ⠨⠤ a. stand-alone question mark2. ⠰⠦ b. underscore/blank3. ⠐⠠⠤ c. long dash` — 짝짓기 문항(기호·축약어 대응 표). 영문↔점자 문장 쌍이 아니다 — CLAUDE.md 3장 "객관식"(짝짓기는 대상 아님), 3장 "표"(축약어 자체)
- `/uebliterary/practice/16b`: 문항 10개 중 수집 3, 미수집 7
  - Q3: 문구 `What does the following braille phrase say?`, 제시 `⠼⠃⠔⠼⠃`, 보기 `['2 in 2', '${2}^{b}$', '${2}^{2}$']` — 점자→영문 방향(점자를 보고 영문 보기를 고름) — CLAUDE.md 3장 "객관식"(영문→점자만 대상)
  - Q4: 문구 `What does the following braille phrase say?`, 제시 `⠁⠰⠔⠼⠃⠐⠖⠃⠔⠼⠃`, 보기 `['${1}^{2}+{2}^{2}$', '${a}^{2}={b}^{2}$', '${a}^{2}+{b}^{2}$']` — 점자→영문 방향(점자를 보고 영문 보기를 고름) — CLAUDE.md 3장 "객관식"(영문→점자만 대상)
  - Q6: 문구 `Choose the correct answer to fill in the blank.`, 제시 `⠠⠱⠁⠞⠀⠙⠀⠺⠑⠀⠐⠅⠀⠁⠃⠀⠨⠤⠀⠇⠑⠧⠑⠇⠎⠦`, 보기 `['⠠⠉⠕⠢⠼⠃', '⠠⠉⠠⠕⠰⠔⠼⠃', '⠠⠉⠠⠕⠰⠢⠼⠃']` — 빈칸 채우기·기호 고르기(보기가 점자 조각이고 영문 문장 전체의 점자가 아님) — CLAUDE.md 3장 "객관식"(대상 아님)
  - Q7: 문구 `Is this sentence brailled correctly for π= 3.14?`, 제시 `⠨⠏⠐⠶⠼⠉⠲⠁⠙`, 보기 `['Yes', 'No']` — Yes/No 문항인데 정답이 No(일부러 틀리게 쓴 점자) — CLAUDE.md 3장 "객관식"(정답 Yes일 때만)
  - Q8: 문구 `What does the following braille phrase say?`, 제시 `⠰⠠⠉⠀⠐⠶⠀⠼⠃⠨⠏⠗`, 보기 `['C = 2πr', 'C = 2pir', 'c = 2π']` — 점자→영문 방향(점자를 보고 영문 보기를 고름) — CLAUDE.md 3장 "객관식"(영문→점자만 대상)
  - Q9: 문구 `What does the following braille phrase say?`, 제시 `⠐⠣⠁⠐⠖⠃⠐⠜⠰⠔⠼⠃`, 보기 `['$(1+2{)}^{2}$', '(a+b)2', '$(a+b{)}^{2}$']` — 점자→영문 방향(점자를 보고 영문 보기를 고름) — CLAUDE.md 3장 "객관식"(영문→점자만 대상)
  - Q10: 문구 `What does the following braille phrase say?`, 제시 `⠸⠪⠠⠁`, 보기 `['low A', '∠A', '∠bA']` — 점자→영문 방향(점자를 보고 영문 보기를 고름) — CLAUDE.md 3장 "객관식"(영문→점자만 대상)

### 정책 제외 (writer)

없음(normalize_log에 `field: row` 없음).

### 사이트 오류 제외 (사용자 결정 `--exclude`)

- `/uebliterary/unit16b` 영문 `niacin is vitamin B₃` / 점자 `⠝⠊⠁⠉⠊⠝⠀⠊⠎⠀⠧⠊⠞⠁⠍⠔⠀⠠⠃⠰⠢⠼⠉` — `niacin`의 `in`에 lower groupsign `⠔`를 써야 하는데(UEB 10.6.8) 풀어 썼다. 같은 행 `vitamin`은 `⠔`를 썼다 — CLAUDE.md 0장, Unit 16 decisions.md 2026-12-08

### grade 1 미생성

참고(누락 아님): 사이트 점자가 grade 1로 판별되어 grade 2 행 없이 grade 1 행만 둔 항목 7개(engine_g1 7). CLAUDE.md 1장 "Grade 행 규칙"에 따른 것이다.

- #1 `△ XYZ` (`/uebliterary/unit16a`) — g1_unsupported: 대응표에 없는 기호 `△`(낱말 `△`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #2 `4+4=□` (`/uebliterary/unit16a`) — g1_unsupported: 대응표에 없는 기호 `+`, `=`, `□`(낱말 `4+4=□`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #3 `△XYZ` (`/uebliterary/unit16a`) — g1_unsupported: 대응표에 없는 기호 `△`(낱말 `△XYZ`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #4 `4◯4=8` (`/uebliterary/unit16a`) — g1_unsupported: 대응표에 없는 기호 `◯`, `=`(낱말 `4◯4=8`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #5 `▲XYZ` (`/uebliterary/unit16a`) — g1_unsupported: 대응표에 없는 기호 `▲`(낱말 `▲XYZ`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #6 `2+2 = ?` (`/uebliterary/unit16a`) — g1_unsupported: 대응표에 없는 기호 `+`(낱말 `2+2`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #8 `Drop d—d – <i>just kidding</i>.` (`/uebliterary/unit16a`) — g1_unsupported: 서체 태그(`<i>just`)는 대응표에 없다 — CLAUDE.md 1장 "grade 1 생성 규칙"
- #9 `The weather is _ outside.` (`/uebliterary/unit16a`) — g1_unsupported: 대응표에 없는 기호 `_`(낱말 `_`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #10 `4 □ 3= 12` (`/uebliterary/practice/16a`) — g1_unsupported: 대응표에 없는 기호 `□`(낱말 `□`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #11 `△EFG` (`/uebliterary/practice/16a`) — g1_unsupported: 대응표에 없는 기호 `△`(낱말 `△EFG`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #12 `▲XYZ` (`/uebliterary/practice/16a`) — g1_unsupported: 대응표에 없는 기호 `▲`(낱말 `▲XYZ`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #13 `25÷5 = ◯` (`/uebliterary/practice/16a`) — g1_unsupported: 대응표에 없는 기호 `÷`(낱말 `25÷5`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #14 `2x_ = 4` (`/uebliterary/practice/16a`) — g1_unsupported: 대응표에 없는 기호 `_`(낱말 `2x_`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #15 `12-5 = ?` (`/uebliterary/practice/16a`) — g1_unsupported: 대응표에 없는 기호 `=`(낱말 `=`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #17 `Measure ∠CED.` (`/uebliterary/unit16b`) — g1_unsupported: 대응표에 없는 기호 `∠`(낱말 `∠CED.`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #23 `C = 2πr` (`/uebliterary/unit16b`) — g1_unsupported: 대응표에 없는 기호 `=`(낱말 `=`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #24 `5' 6"` (`/uebliterary/unit16b`) — g1_unsupported: `5'`의 `'`는 프라임(피트, UEB 3.15)인데 대응표에 없다(아포스트로피와 구분 불가) — grade1.py
- #25 `I would like the 6" sub please.` (`/uebliterary/unit16b`) — g1_engine_mismatch: 엔진 grade 1과 다름: `6"` 규칙 ⠼⠋⠴ / 엔진 ⠼⠋⠠⠶ (엔진은 `"`를 ⠠⠶로, 규칙은 닫는 따옴표 ⠴로 옮김(사이트는 이중 프라임 ⠶⠶, UEB 3.15))
- #26 `Vitamin B₁₂ is a supplement.` (`/uebliterary/practice/16b`) — g1_unsupported: 대응표에 없는 기호 `₁`, `₂`(낱말 `B₁₂`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #27 `3' 5"` (`/uebliterary/practice/16b`) — g1_unsupported: `3'`의 `'`는 프라임(피트, UEB 3.15)인데 대응표에 없다(아포스트로피와 구분 불가) — grade1.py
- #28 `measure ∠EFG` (`/uebliterary/practice/16b`) — g1_unsupported: 대응표에 없는 기호 `∠`(낱말 `∠EFG`) — CLAUDE.md 1장 "grade 1 생성 규칙"

### LaTeX 미생성

- #6 `2+2 = ?` (`/uebliterary/unit16a`) — latex_unsupported: `=` 뒤가 `?`(빈칸)라 범위 끝에 연산자가 걸린다(범위 확정 불가) — CLAUDE.md 1장 "LaTeX 표기"(범위를 확실히 정할 수 없는 항목, latex_unsupported)
- #10 `4 □ 3= 12` (`/uebliterary/practice/16a`) — latex_unsupported: 역대응표에 없는 수식 기호 `□` — CLAUDE.md 1장 "LaTeX 표기"(latex_unsupported)
- #12 `▲XYZ` (`/uebliterary/practice/16a`) — latex_unsupported: 역대응표에 없는 수식 기호 `▲` — CLAUDE.md 1장 "LaTeX 표기"(latex_unsupported)
- #22 `π = 3.14…` (`/uebliterary/unit16b`) — latex_unsupported: `3.14…`(줄임표 붙은 수)를 피연산자로 보지 않아 `π` 다음 `=`가 범위 밖에 걸린다(범위 확정 불가) — CLAUDE.md 1장 "LaTeX 표기"(범위를 확실히 정할 수 없는 항목, latex_unsupported)


## Unit 17

최종 TSV `outputs/4_th/UEB_Foundation/Unit_17/Chapter17.tsv`: 157행(grade 2 81 / grade 1 76).

### 페이지 제외

- `/uebliterary/unit17writing` — Section `Unit 17 Writing Workout`: 쓰기 연습(writing) 페이지: 영문 지문만 있고 점자는 사용자가 입력한다. 사이트에 점자 정답이 없다 — CLAUDE.md 3장 `writing`(항상 skip), 사용자 결정 2026-12-04

### 본문·표 미수집 (lesson)

- `/uebliterary/unit17a`
  - 표 #0(점자 칸 5개): 영문 칸 `ance, (dots 4-6) e, ound, (dots 4-6) d, less, (dots 4-6) s, sion, (dots 4-6) n, ount, (dots 4-6) t` / 점자 `⠨⠑ ⠨⠙ ⠨⠎ ⠨⠝ ⠨⠞` — 축약 기호 목록 표(단어·글자묶음 | 점자 | 점 번호 설명). 축약어 자체 나열 — CLAUDE.md 3장 "표"(수집하지 않는 표)
- `/uebliterary/unit17b`
  - 표 #0(점자 칸 7개): 영문 칸 `ence, (dots 5-6) e, ong, (dots 5-6) g, ful, (dots 5-6) l, tion, (dots 5-6) n, ness, (dots 5-6) s, ment, (dots …` / 점자 `⠰⠑ ⠰⠛ ⠰⠇ ⠰⠝ ⠰⠎ ⠰⠞ ⠰⠽` — 축약 기호 목록 표(단어·글자묶음 | 점자 | 점 번호 설명). 축약어 자체 나열 — CLAUDE.md 3장 "표"(수집하지 않는 표)

### 연습 문항 미수집 (practice)

- `/uebliterary/practice/17`: 문항 11개 중 수집 7, 미수집 4
  - Q1: 문구 `True or False: Final-letter contractions can be used as a whole word.`, 보기 `['True', 'False']` — 참/거짓 지식 문항(점자 없음) — CLAUDE.md 3장 "객관식"(대상 아님)
  - Q2: 문구 `Match the braille contraction to the letters it represents.`, 표 `1. ⠰⠑ a. ong2. ⠰⠛ b. tion3. ⠰⠇ c. ness4. ⠰⠝ d. ence5. ⠰⠎ e. ful6. ⠰⠞ f. ity7. ⠰⠽ g. ment` — 짝짓기 문항(기호·축약어 대응 표). 영문↔점자 문장 쌍이 아니다 — CLAUDE.md 3장 "객관식"(짝짓기는 대상 아님), 3장 "표"(축약어 자체)
  - Q3: 문구 `Match the braille contraction to the letters it represents.`, 표 `1. ⠨⠑ a. ount2. ⠨⠙ b. sion3. ⠨⠎ c. ound4. ⠨⠝ d. ance5. ⠨⠞ e. less` — 짝짓기 문항(기호·축약어 대응 표). 영문↔점자 문장 쌍이 아니다 — CLAUDE.md 3장 "객관식"(짝짓기는 대상 아님), 3장 "표"(축약어 자체)
  - Q4: 문구 `True or False: Where there is more than one choice, preference is generally given to the contraction that save…`, 보기 `['True', 'False']` — 참/거짓 지식 문항(점자 없음) — CLAUDE.md 3장 "객관식"(대상 아님)

### 지문

- `/uebliterary/unit17reading`: 영문 문단 전부가 점자와 짝지어짐(빠진 문단 0). 문장 단위 제외는 아래 "사이트 오류 제외".

### 정책 제외 (writer)

없음(normalize_log에 `field: row` 없음).

### 사이트 오류 제외 (사용자 결정 `--exclude`)

없음.

### grade 1 미생성

- #30 `There was excitement and expectation.` (`/uebliterary/unit17b`) — g1_engine_mismatch: 엔진 grade 1과 다름: `There` 규칙 ⠠⠞⠓⠑⠗⠑ / 엔진 ⠠⠹⠑⠗⠑ (엔진 grade 1이 축약 ⠹을 씀(엔진 오류))
- #72 `What a beautiful mountain!` (`/uebliterary/practice/17`) — g1_engine_mismatch: 엔진 grade 1과 다름: `What` 규칙 ⠠⠺⠓⠁⠞ / 엔진 ⠠⠱⠁⠞ (엔진 grade 1이 축약 ⠱을 씀(엔진 오류))
- #74 `What is an invention?` (`/uebliterary/unit17reading`) — g1_engine_mismatch: 엔진 grade 1과 다름: `What` 규칙 ⠠⠺⠓⠁⠞ / 엔진 ⠠⠱⠁⠞ (엔진 grade 1이 축약 ⠱을 씀(엔진 오류))
- #79 `They had to be careful to get it just right before adding the yeast.` (`/uebliterary/unit17reading`) — g1_engine_mismatch: 엔진 grade 1과 다름: `They` 규칙 ⠠⠞⠓⠑⠽ / 엔진 ⠠⠹⠑⠽ (엔진 grade 1이 축약 ⠹을 씀(엔진 오류))
- #81 `This is why people still use the expression "rule of thumb" to this day.` (`/uebliterary/unit17reading`) — g1_engine_mismatch: 엔진 grade 1과 다름: `This` 규칙 ⠠⠞⠓⠊⠎ / 엔진 ⠠⠹⠊⠎ (엔진 grade 1이 축약 ⠹을 씀(엔진 오류))

### LaTeX 미생성

없음.


## Unit 18

최종 TSV `outputs/4_th/UEB_Foundation/Unit_18/Chapter18.tsv`: 22행(grade 2 9 / grade 1 13).

### 페이지 제외

- `/uebliterary/unit18b` — Section `Unit 18 Spatial Math [UEB §§ 6.9, 16.2-16.3]`: 공간 배치 수식(세로셈·나눗셈 배치) 페이지(no_pairs): 점자 표 4개 중 1개는 기호 이름표(`Begin horizontal line ⠐⠒` 등), 3개는 세로셈 MathML(`<mtable>`)이라 1:1 쌍이 없다 — CLAUDE.md 3장 `no_pairs`(항상 skip), 1장 "공간 배치 수식"

### 본문·표 미수집 (lesson)

- `/uebliterary/unit18a`
  - 표 #0(점자 칸 2개): 영문 칸 `Plus or minus (±), Ratio (:)` / 점자 `⠸⠖ ⠒` — 기호 이름표(`이름 | 점자` 가로 배치). 왼쪽이 영문 원문이 아니라 기호 이름이다 — CLAUDE.md 3장 "표"(기호·서체·도형 이름표는 수집하지 않음)
  - 표 #1(점자 칸 7개): 영문 칸 `More Signs of Comparison, Not equal to (≠), Less than or equal to (≤), Greater than or equal to (≥), Perpendic…` / 점자 `⠐⠶⠈⠱ ⠸⠈⠣ ⠸⠈⠜ ⠼⠤ ⠼⠇ ⠐⠸⠔ ⠒⠒` — 기호 이름표(`이름 | 점자` 가로 배치). 왼쪽이 영문 원문이 아니라 기호 이름이다 — CLAUDE.md 3장 "표"(기호·서체·도형 이름표는 수집하지 않음)

### 연습 문항 미수집 (practice)

- `/uebliterary/practice/18`: 문항 11개 중 수집 6, 미수집 5
  - Q2: 문구 `True or False: Symbols of comparison, like greater than or equal to, do not need a space on either side of the…`, 보기 `['True', 'False']` — 참/거짓 지식 문항(점자 없음) — CLAUDE.md 3장 "객관식"(대상 아님)
  - Q4: 문구 `What does this braille phrase say?`, 제시 `⠐⠤⠼⠑⠀⠸⠈⠣⠀⠼⠑`, 보기 `['- 5 ≥ 5', '- 5 ≠ 5', '- 5 ≤ 5']` — 점자→영문 방향(점자를 보고 영문 보기를 고름) — CLAUDE.md 3장 "객관식"(영문→점자만 대상)
  - Q6: 문구 `True or False: Plus or minus and ratio signs are signs of operation and do not require a space in front of or …`, 보기 `['True', 'False']` — 참/거짓 지식 문항(점자 없음) — CLAUDE.md 3장 "객관식"(대상 아님)
  - Q7: 문구 `What does this braille phrase say?`, 제시 `⠠⠠⠓⠊⠀⠼⠇⠀⠠⠠⠚⠅`, 보기 `['HI ≠ JK', 'HI ⊥ JK', 'HI ∥ JK']` — 점자→영문 방향(점자를 보고 영문 보기를 고름) — CLAUDE.md 3장 "객관식"(영문→점자만 대상)
  - Q10: 문구 `Choose the print sentence that matches this braille phrase.`, 제시 `⠸⠪⠠⠠⠁⠭⠙⠀⠐⠸⠔⠀⠸⠪⠠⠠⠙⠭⠃`, 보기 `['∠AXD :: ∠DXB', '∠AXD ≅ ∠DXB', '∠AXD ± ∠DXB']` — 점자→영문 방향(점자를 보고 영문 보기를 고름) — CLAUDE.md 3장 "객관식"(영문→점자만 대상)

### 정책 제외 (writer)

없음(normalize_log에 `field: row` 없음).

### 사이트 오류 제외 (사용자 결정 `--exclude`)

- `/uebliterary/unit18a` 영문 `2:3` / 점자 `⠼⠃⠒⠼⠒` — 마지막 칸이 3(`⠉`)이 아니라 `⠒`다. 숫자 내용이 영문과 다르다(UEB Section 6, 같은 단원 `3:8` ↔ `⠼⠉⠒⠼⠓`) — CLAUDE.md 0장, Unit 18 decisions.md 2026-12-08
- `/uebliterary/unit18a` 영문 `3:6 :: 6:_` / 점자 `⠼⠉⠒⠋⠀⠒⠒⠀⠼⠋⠒⠨⠤` — 콜론 뒤 `6`에 숫자 기호 `⠼`가 없어 글자 f(`⠋`)로 읽힌다. 콜론은 숫자 모드를 잇는 기호가 아니다(UEB Section 6) — CLAUDE.md 0장, Unit 18 decisions.md 2026-12-08

### grade 1 미생성

참고(누락 아님): 사이트 점자가 grade 1로 판별되어 grade 2 행 없이 grade 1 행만 둔 항목 7개(engine_g1 7). CLAUDE.md 1장 "Grade 행 규칙"에 따른 것이다.

- #3 `a ≠ b` (`/uebliterary/unit18a`) — g1_unsupported: 대응표에 없는 기호 `≠`(낱말 `≠`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #6 `line m ∥ line n` (`/uebliterary/unit18a`) — g1_unsupported: 대응표에 없는 기호 `∥`(낱말 `∥`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #9 `x+1 = ±5` (`/uebliterary/practice/18`) — g1_unsupported: 대응표에 없는 기호 `+`(낱말 `x+1`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #10 `-7 ≥ -8` (`/uebliterary/practice/18`) — g1_unsupported: 대응표에 없는 기호 `≥`(낱말 `≥`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #12 `Line Q ⊥ R` (`/uebliterary/practice/18`) — g1_unsupported: 대응표에 없는 기호 `⊥`(낱말 `⊥`) — CLAUDE.md 1장 "grade 1 생성 규칙"

### LaTeX 미생성

- #6 `line m ∥ line n` (`/uebliterary/unit18a`) — latex_unsupported: 역대응표에 없는 수식 기호 `∥` — CLAUDE.md 1장 "LaTeX 표기"(latex_unsupported)
- #7 `EF ⊥ EG` (`/uebliterary/unit18a`) — latex_unsupported: 역대응표에 없는 수식 기호 `⊥` — CLAUDE.md 1장 "LaTeX 표기"(latex_unsupported)
- #8 `∠L ≅ ∠M` (`/uebliterary/unit18a`) — latex_unsupported: 역대응표에 없는 수식 기호 `≅` — CLAUDE.md 1장 "LaTeX 표기"(latex_unsupported)
- #10 `-7 ≥ -8` (`/uebliterary/practice/18`) — latex_unsupported: `-7`, `-8`(음수)을 피연산자로 보지 않아 `≥`만 범위가 되어 범위 끝이 연산자다(범위 확정 불가) — CLAUDE.md 1장 "LaTeX 표기"(범위를 확실히 정할 수 없는 항목, latex_unsupported)
- #12 `Line Q ⊥ R` (`/uebliterary/practice/18`) — latex_unsupported: 역대응표에 없는 수식 기호 `⊥` — CLAUDE.md 1장 "LaTeX 표기"(latex_unsupported)


## Unit 19

최종 TSV `outputs/4_th/UEB_Foundation/Unit_19/Chapter19.tsv`: 28행(grade 2 16 / grade 1 12).

### 페이지 제외

없음.

### 본문·표 미수집 (lesson)

- `/uebliterary/unit19a`
  - 영문 `Lyrics Copyright © 2020 Jane Bonny` / 점자 `⠠⠇⠽⠗⠊⠉⠎⠀⠘⠉⠀⠼⠃⠚⠃⠚⠀⠠⠚⠁⠝⠑⠀⠠⠃⠕⠝⠝⠽` — 영문은 `Copyright ©` 두 단어인데 점자는 `⠘⠉`(©) 하나뿐이라 단어 수가 다르다(영문 6단어, 점자 5단어). 내용이 1:1이 아니다 — CLAUDE.md 3장 "본문 쌍 규칙"(단어 수 검사)
  - 표 #0(점자 칸 9개): 영문 칸 `Copyright (©), Trademark (™), Registered Trademark (®), Ditto, Paragraph (¶), Section (§), Acute Accent (´), T…` / 점자 `⠘⠉ ⠘⠞ ⠘⠗ ⠐⠂ ⠘⠏ ⠘⠎ ⠘⠌ ⠘⠻ ⠈⠔` — 기호 이름표(`이름 | 점자` 가로 배치). 왼쪽이 영문 원문이 아니라 기호 이름이다 — CLAUDE.md 3장 "표"(기호·서체·도형 이름표는 수집하지 않음)
- `/uebliterary/unit19b`
  - 표 #0(점자 칸 2개): 영문 칸 `iv, x` / 점자 `⠊⠧ ⠰⠭` — 로마 숫자 예시 표(가로 배치 `iv ⠊⠧`, `x ⠰⠭`) — CLAUDE.md 3장 "표"(로마 숫자표는 수집하지 않음)
  - 표 #1(점자 칸 5개): 영문 칸 `I, II, III, IV, V` / 점자 `⠠⠊ ⠠⠠⠊⠊ ⠠⠠⠊⠊⠊ ⠠⠠⠊⠧ ⠰⠠⠧` — 로마 숫자표 — CLAUDE.md 3장 "표"(수집하지 않는 표)
  - 표 #2(점자 칸 5개): 영문 칸 `VI, VII, VIII, IX, X` / 점자 `⠠⠠⠧⠊ ⠠⠠⠧⠊⠊ ⠠⠠⠧⠊⠊⠊ ⠠⠠⠊⠭ ⠰⠠⠭` — 로마 숫자표 — CLAUDE.md 3장 "표"(수집하지 않는 표)

### 연습 문항 미수집 (practice)

- `/uebliterary/practice/19`: 문항 10개 중 수집 8, 미수집 2
  - Q1: 문구 `Match the braille symbol to the print symbol.`, 표 `1. ⠘⠉ a. ®2. ⠘⠗ b. ©3. ⠘⠞ c. §4. ⠘⠏ d. ¶5. ⠘⠎ e. ™` — 짝짓기 문항(기호·축약어 대응 표). 영문↔점자 문장 쌍이 아니다 — CLAUDE.md 3장 "객관식"(짝짓기는 대상 아님), 3장 "표"(축약어 자체)
  - Q6: 문구 `What does this braille phrase say?`, 제시 `⠠⠉⠁⠇⠇⠀⠠⠍⠕⠍⠐⠂⠀⠀⠀⠀⠠⠎⠊⠎⠐⠂⠀⠀⠀⠀⠠⠛⠗⠁⠝⠝⠽`, 보기 `['Call Mom: Sis: Granny', 'Call Mom" Sis" Granny', 'Call Mom- Sis- Granny']` — 점자→영문 방향(점자를 보고 영문 보기를 고름) — CLAUDE.md 3장 "객관식"(영문→점자만 대상)

### 정책 제외 (writer)

없음(normalize_log에 `field: row` 없음).

### 사이트 오류 제외 (사용자 결정 `--exclude`)

없음.

### grade 1 미생성

참고(누락 아님): 사이트 점자가 grade 1로 판별되어 grade 2 행 없이 grade 1 행만 둔 항목 7개(engine_g1 7). CLAUDE.md 1장 "Grade 행 규칙"에 따른 것이다.

- #1 `McDog™ dog treats` (`/uebliterary/unit19a`) — g1_unsupported: 대응표에 없는 기호 `™`(낱말 `McDog™`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #2 `Toasty Mo's® brand cereal` (`/uebliterary/unit19a`) — g1_unsupported: 대응표에 없는 기호 `®`(낱말 `Mo's®`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #4 `~20 minutes` (`/uebliterary/unit19a`) — g1_unsupported: 대응표에 없는 기호 `~`(낱말 `~20`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #6 `buenos días` (`/uebliterary/unit19a`) — g1_unsupported: 대응표에 없는 기호 `í`(낱말 `días`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #7 `Miers, 2000, ¶5` (`/uebliterary/unit19a`) — g1_unsupported: 대응표에 없는 기호 `¶`(낱말 `¶5`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #8 `Refer to doc. A §2` (`/uebliterary/unit19a`) — g1_unsupported: 대응표에 없는 기호 `§`(낱말 `§2`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #10 `2. phone "` (`/uebliterary/unit19a`) — g1_unsupported: 사이트는 `"`를 반복 기호(ditto) ⠐⠂로 적었는데(UEB 3.12.1) 규칙 후보는 따옴표 ⠦로 옮겨 뜻이 다르다 — Unit 19 decisions.md 2026-12-08, write.py `OPERATION_SIGNS`
- #11 `3. water "` (`/uebliterary/unit19a`) — g1_unsupported: 사이트는 `"`를 반복 기호(ditto) ⠐⠂로 적었는데(UEB 3.12.1) 규칙 후보는 따옴표 ⠦로 옮겨 뜻이 다르다 — Unit 19 decisions.md 2026-12-08, write.py `OPERATION_SIGNS`
- #16 `Lovesick Loser © 1990` (`/uebliterary/practice/19`) — g1_unsupported: 대응표에 없는 기호 `©`(낱말 `©`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #19 `Hi all ~ just a quick reminder…` (`/uebliterary/practice/19`) — g1_unsupported: 대응표에 없는 기호 `~`(낱말 `~`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #20 `GreenJeans™` (`/uebliterary/practice/19`) — g1_unsupported: 대응표에 없는 기호 `™`(낱말 `GreenJeans™`) — CLAUDE.md 1장 "grade 1 생성 규칙"
- #22 `I met my fiancé in the café.` (`/uebliterary/practice/19`) — g1_unsupported: 대응표에 없는 기호 `é`(낱말 `fiancé`) — CLAUDE.md 1장 "grade 1 생성 규칙"

### LaTeX 미생성

없음.


## Unit 20

최종 TSV 없음(수집 항목 0개, Unit 20 decisions.md 2026-12-07).

### 페이지 제외

- `/uebliterary/unit20a` — Section `Unit 20 Braille Specific Symbols and Formatting [UEB §§ 3.13, 3.27.1, 8.5.7]`: 점자 고유 기호·서식 페이지(no_pairs): 점자 쪽 번호(`⠼⠁`, `⠁⠼⠁`), 줄긋기 `⠤⠤⠤…⠼⠁⠃`, 전사자 주 기호(`⠈⠨⠣ ⠈⠨⠜`), 기호 위치 표시 `⠨⠿` 예시처럼 인쇄 대응이 없는 점자 서식뿐이다. 영문이 붙은 두 곳도 `Etc.` ↔ `⠠⠝⠑⠺⠀⠠⠽⠕⠗⠅ …`(주 이름 목록 앞부분), `[picture here]` ↔ `⠦⠠⠗⠑⠛⠜⠙⠨⠎ …`(다른 문장)처럼 내용이 다르다 — CLAUDE.md 3장 `no_pairs`(항상 skip)
- `/uebliterary/practice/20` — Section `Unit 20 Braille Specific Symbols Practice`: 객관식만 있는 페이지(choice_only): 짝짓기 1문항(`additional print page number` ↔ `⠈⠨⠜` …)과 점자만 있는 보기(`⠁⠼⠁⠀⠃⠼⠁` …)뿐이고 영문→점자 문장 쌍이 없다 — CLAUDE.md 3장 `choice_only`(항상 skip), Unit 20 decisions.md

### 본문·표 미수집 (lesson)

없음(lesson 페이지의 점자 문단·표가 모두 수집되었거나 lesson 페이지가 없음).

### 연습 문항 미수집 (practice)

연습 페이지 없음.

### 정책 제외 (writer)

없음(normalize_log에 `field: row` 없음).

### 사이트 오류 제외 (사용자 결정 `--exclude`)

없음.

### grade 1 미생성

없음.

### LaTeX 미생성

없음.


## Unit 21

최종 TSV `outputs/4_th/UEB_Foundation/Unit_21/Chapter21.tsv`: 20행(grade 2 11 / grade 1 9).

### 페이지 제외

- `/uebliterary/unit21d` — Section `Brain Boost`: 쓰기 연습(writing) 페이지: 영문 지문만 있고 점자는 사용자가 입력한다. 사이트에 점자 정답이 없다 — CLAUDE.md 3장 `writing`(항상 skip), 사용자 결정 2026-12-04

### 본문·표 미수집 (lesson)

없음(lesson 페이지의 점자 문단·표가 모두 수집되었거나 lesson 페이지가 없음).

### 연습 문항 미수집 (practice)

연습 페이지 없음.

### 지문

- `/uebliterary/unit21a`: 영문 문단 전부가 점자와 짝지어짐(빠진 문단 0). 문장 단위 제외는 아래 "사이트 오류 제외".
- `/uebliterary/unit21b`: 영문 문단 전부가 점자와 짝지어짐(빠진 문단 0). 문장 단위 제외는 아래 "사이트 오류 제외".
- `/uebliterary/unit21c`: 영문 문단 전부가 점자와 짝지어짐(빠진 문단 0). 문장 단위 제외는 아래 "사이트 오류 제외".

### 정책 제외 (writer)

없음(normalize_log에 `field: row` 없음).

### 사이트 오류 제외 (사용자 결정 `--exclude`)

- `/uebliterary/unit21a` 영문 `I told him, "Perhaps we should continue to work on it ourselves and get a basic knowledge of the first sentence by tomorrow."` / 점자 `⠠⠊⠀⠞⠕⠇⠙⠀⠓⠍⠂⠀⠦⠠⠏⠻⠓⠀⠺⠑⠀⠩⠙⠀⠒⠞⠔⠥⠑⠀⠞⠕⠀⠐⠺⠀⠕⠝⠀⠭…` — 영문 `sentence`인데 점자는 `section`(`⠎⠑⠉⠰⠝`) — CLAUDE.md 0장, Unit 21 decisions.md 2026-12-08(문장 하나만 제외)
- `/uebliterary/unit21b` 영문 `I decided that I would rather make a video production of historical characters describing the document.` / 점자 `⠠⠊⠀⠙⠑⠉⠊⠙⠫⠀⠞⠀⠠⠊⠀⠺⠙⠀⠗⠀⠍⠁⠅⠑⠀⠁⠀⠧⠊⠙⠑⠕⠀⠏⠗⠕⠙⠥⠉⠰…` — 영문 `of`인데 점자는 `with`(`⠾`, UEB 10.3) — CLAUDE.md 0장, Unit 21 decisions.md 2026-12-08(문장 하나만 제외)
- `/uebliterary/unit21b` 영문 `I took many tries, but just as I was almost finished, the computer turned off.` / 점자 `⠠⠭⠀⠞⠕⠕⠅⠀⠸⠍⠀⠞⠗⠊⠑⠎⠂⠀⠃⠀⠚⠀⠵⠀⠠⠊⠀⠴⠀⠁⠇⠍⠀⠋⠔⠊⠩⠫⠂⠀…` — 영문 `I`인데 점자는 `It`(`⠠⠭`, UEB 10.1) — CLAUDE.md 0장, Unit 21 decisions.md 2026-12-08(문장 하나만 제외)
- `/uebliterary/unit21c` 영문 `My spirits were lost; there was no time for a second chance.` / 점자 `⠠⠍⠽⠀⠸⠎⠎⠀⠶⠀⠇⠪⠆⠀⠐⠮⠀⠴⠀⠝⠕⠀⠐⠞⠀⠿⠀⠁⠀⠎⠑⠉⠕⠝⠙⠀⠡⠨⠑⠲` — 영문 `lost;`인데 점자는 `low;`(`⠇⠪⠆`, UEB 10.4) — CLAUDE.md 0장, Unit 21 decisions.md 2026-12-08(문장 하나만 제외)

### grade 1 미생성

- #7 `What in the world had I done?` (`/uebliterary/unit21c`) — g1_engine_mismatch: 엔진 grade 1과 다름: `What` 규칙 ⠠⠺⠓⠁⠞ / 엔진 ⠠⠱⠁⠞ (엔진 grade 1이 축약 ⠱을 씀(엔진 오류))
- #9 `When I explained my blunder to my mother, she said, "Don't worry, the computer performed an automatic back-up.` (`/uebliterary/unit21c`) — g1_engine_mismatch: 엔진 grade 1과 다름: `When` 규칙 ⠠⠺⠓⠑⠝ / 엔진 ⠠⠱⠑⠝ (엔진 grade 1이 축약 ⠱을 씀(엔진 오류))

### LaTeX 미생성

없음.


## 사유 불명·확인 필요

규칙으로 이유를 설명할 수 없는 항목은 없다. 다만 아래는 규칙대로 빠졌어도 1:1 쌍으로 보여 확인이 필요하다.

- Unit 8 `/uebliterary/practice/8` Q9: `Is this number brailled correctly for 1,345?` + 점자 `⠼⠁⠂⠉⠙⠑`, 정답 Yes(보기별 채점 화면 2개에서 Yes만 Correct, 고른 보기 체크 일치). 문구에 `for:`(쌍점)가 없어 pages.py `_yesno_print`가 영문 `1,345`를 떼어 내지 못했고, 문구 전체를 영문으로 본 단어 수 검사에서 빠졌다. 같은 형태인 Unit 16 practice/16b Q7(`… for π= 3.14?`)은 정답 No라 원래 제외 대상이다. 도구 처리 한계로 빠진 쌍이라 넣을지 결정이 필요하다.
- Unit 5 `/uebliterary/unit5a`: 한 `<p>` 안에 `Bob makes a pass; we score.` + `<br>` + 점자 `⠠⠃⠕⠃⠀⠍⠁⠅⠑⠎⠀⠁⠀⠏⠁⠎⠎⠆⠀⠺⠑⠀⠎⠉⠕⠗⠑⠲`. 영문 바로 뒤에 점자가 붙은 1:1 쌍이지만 "영문과 점자가 한 `<p>`"인 배치는 3장 카탈로그에 없어 읽지 않았다(세미콜론은 학습용 강조 `span.brlemphasis`). 카탈로그에 넣을지 결정이 필요하다.
- Unit 4 `/uebliterary/unit4`: 같은 배치의 `||||| |||` + 점자 `⠸⠸⠸⠸⠸⠀⠸⠸⠸`(집계 표시, `<del>` 없음). 위와 같은 이유로 읽지 않았다. 영문이 기호뿐이라 Unit 4 decisions.md 2026-12-04 결정 2(기호가 점자에도 있으면 내용)를 따를지 함께 결정이 필요하다.


## 2026-12-09 갱신: 아직 수집하지 않은 데이터 (네 과정 전체)

작성 2026-12-09. 사용자 결정(2026-12-09)으로 아래를 **새로 수집**했으므로, 위 Unit별 목록(2026-12-08 기준) 가운데 이 항목들은 더는 제외가 아니다.
- Foundation 2 wordsign 표 #0(`but`↔`⠃` 23행), Foundation 3a #0(`and for of the with`), Foundation 3b Example 두 문장과 `Period: ⠲` 문단.
- 기호 이름표에서 이름을 문자 하나로 확정할 수 있는 칸(`Period (.)`, `Angle ∠`, 그리스 문자 등), 점자→영문 3지선다(보기별 채점으로 정답 1개 확인).
- 영문 단어 하나 ↔ 점자 1칸(정책 제외 `excluded_single_cell_word` 폐지, grade 2 행).

아래는 이 기준으로 **아직 TSV에 들어가지 않은 것**이다. 캐시 `data/raw_v4/`와 현재 plan을 `pages.py` 판정 함수로 다시 확인했다(데이터·코드는 바꾸지 않았다).

### 1. 수집하지 않은 표 (38개)

| 과정 | Unit | 페이지 | 표 # | 표 내용(앞부분) | 사유 |
|---|---|---|---:|---|---|
| UEB_Foundation | 5 | `/uebliterary/unit5b` | 0 | Word Shortform Braille Word Shortform Braille abou… | shortform 단어 표(`--word-table` 미지정, 결정 대기) |
| UEB_Foundation | 6 | `/uebliterary/unit6a` | 0 | ch sh th wh ou st ⠡ ⠩ ⠹ ⠱ ⠳ ⠌ | 축약 글자 묶음 표(단어 아님, CLAUDE.md 1장 "축약 글자 묶음") |
| UEB_Foundation | 6 | `/uebliterary/unit6a` | 2 | (ch)ur(ch) (sh)(ou)t (th)ra(sh) (wh)ite (ou)(ch) (… | 축약 위치 괄호 표(`(ch)ur(ch)`, CLAUDE.md 3장 "수집하지 않는 표") |
| UEB_Foundation | 6 | `/uebliterary/unit6a` | 3 | child shall this which out still ⠡ ⠩ ⠹ ⠱ ⠳ ⠌ | wordsign·단어 표(`--word-table` 미지정, 결정 대기) |
| UEB_Foundation | 6 | `/uebliterary/unit6b` | 0 | Word Short Form Braille Word Short Form Braille ch… | shortform 단어 표(`--word-table` 미지정, 결정 대기) |
| UEB_Foundation | 7 | `/uebliterary/unit7a` | 0 | ar ed er gh ow ing ⠜ ⠫ ⠻ ⠣ ⠪ ⠬ | 축약 글자 묶음 표(단어 아님, CLAUDE.md 1장 "축약 글자 묶음") |
| UEB_Foundation | 7 | `/uebliterary/unit7a` | 2 | p(ar)k(ed) m(ow)(ed) c(ar)v(er) hi(gh)(er) sn(ow)(… | 축약 위치 괄호 표(`(ch)ur(ch)`, CLAUDE.md 3장 "수집하지 않는 표") |
| UEB_Foundation | 7 | `/uebliterary/unit7b` | 0 | Word Short Form Braille Word Short Form Braille ab… | shortform 단어 표(`--word-table` 미지정, 결정 대기) |
| UEB_Foundation | 8 | `/uebliterary/unit8a` | 0 | ⠁ a ⠠ ⠁ A ⠼ ⠁ 1 | 영문↔점자 칸 쌍이 없는 표(배치·설명용) |
| UEB_Foundation | 9 | `/uebliterary/unit9a` | 0 | day ⠐⠙ (dot 5) d right ⠐⠗ (dot 5) r ever ⠐⠑ (dot 5… | 가로 배치 wordsign·단어 표(`--word-table` 미지정, 결정 대기) |
| UEB_Foundation | 11 | `/uebliterary/unit11b` | 0 | Word Short Form Braille Word Short Form Braille it… | shortform 단어 표(`--word-table` 미지정, 결정 대기) |
| UEB_Foundation | 12 | `/uebliterary/unit12a` | 0 | upon ⠘⠥ (dots 4-5) u word ⠘⠺ (dots 4-5) w these ⠘⠮… | 가로 배치 wordsign·단어 표(`--word-table` 미지정, 결정 대기) |
| UEB_Foundation | 12 | `/uebliterary/unit12b` | 0 | cannot ⠸⠉ (dots 4-5-6) c had ⠸⠓ (dots 4-5-6) h man… | 가로 배치 wordsign·단어 표(`--word-table` 미지정, 결정 대기) |
| UEB_Foundation | 13 | `/uebliterary/unit13a` | 0 | Bold Italic Underline Script ⠘ ⠨ ⠸ ⠈ | 서체·도형·기호 이름표(문자로 적을 수 없음) |
| UEB_Foundation | 13 | `/uebliterary/unit13a` | 3 | Typeform Extent Letter/Symbol Bold Indicator + Sym… | 기호 조합 설명 표(`⠨ + ⠆` 형태, 영문 원문 없음) |
| UEB_Foundation | 13 | `/uebliterary/unit13a` | 4 | Typeform Extent Letter/Symbol(s) Underline Indicat… | 기호 조합 설명 표(`⠨ + ⠆` 형태, 영문 원문 없음) |
| UEB_Foundation | 13 | `/uebliterary/unit13a` | 5 | Typeform Extent Letter/symbol Italic Indicator + P… | 기호 조합 설명 표(`⠨ + ⠆` 형태, 영문 원문 없음) |
| UEB_Foundation | 13 | `/uebliterary/unit13a` | 6 | Letter/Symbol(s) Typeform Extent Last Symbol Itali… | 기호 조합 설명 표(`⠨ + ⠆` 형태, 영문 원문 없음) |
| UEB_Foundation | 13 | `/uebliterary/unit13b` | 0 | Letter/Symbol(s) Mode Extent Last Symbol Capital +… | 기호 조합 설명 표(`⠨ + ⠆` 형태, 영문 원문 없음) |
| UEB_Foundation | 13 | `/uebliterary/unit13b` | 1 | Letter/Symbol(s) Mode Extent Last Symbol Grade 1 +… | 기호 조합 설명 표(`⠨ + ⠆` 형태, 영문 원문 없음) |
| UEB_Foundation | 14 | `/uebliterary/unit14a` | 0 | his was were be in enough ⠦ ⠴ ⠶ ⠆ ⠔ ⠢ | wordsign·단어 표(`--word-table` 미지정, 결정 대기) |
| UEB_Foundation | 14 | `/uebliterary/unit14b` | 0 | Word Shortform Braille Word Shortform Braille beca… | shortform 단어 표(`--word-table` 미지정, 결정 대기) |
| UEB_Foundation | 15 | `/uebliterary/unit15a` | 0 | in en ⠔ ⠢ | 축약 글자 묶음 표(단어 아님, CLAUDE.md 1장 "축약 글자 묶음") |
| UEB_Foundation | 15 | `/uebliterary/unit15a` | 1 | be con dis ⠆ ⠒ ⠲ | 축약 글자 묶음 표(단어 아님, CLAUDE.md 1장 "축약 글자 묶음") |
| UEB_Foundation | 15 | `/uebliterary/unit15a` | 2 | ea bb cc ff gg ⠂ ⠆ ⠒ ⠖ ⠶ | 축약 글자 묶음 표(단어 아님, CLAUDE.md 1장 "축약 글자 묶음") |
| UEB_Foundation | 15 | `/uebliterary/unit15b` | 0 | Word Shortform Braille Word Shortform Braille decl… | shortform 단어 표(`--word-table` 미지정, 결정 대기) |
| UEB_Foundation | 16 | `/uebliterary/unit16a` | 1 | Square Circle Triangle ⠼⠙ ⠿ ⠼⠉ | 서체·도형·기호 이름표(문자로 적을 수 없음) |
| UEB_Foundation | 17 | `/uebliterary/unit17a` | 0 | ance ⠨⠑ (dots 4-6) e ound ⠨⠙ (dots 4-6) d less ⠨⠎ … | 가로 배치 축약 글자 묶음 표(단어 아님, CLAUDE.md 1장 "축약 글자 묶음") |
| UEB_Foundation | 17 | `/uebliterary/unit17b` | 0 | ence ⠰⠑ (dots 5-6) e ong ⠰⠛ (dots 5-6) g ful ⠰⠇ (d… | 가로 배치 축약 글자 묶음 표(단어 아님, CLAUDE.md 1장 "축약 글자 묶음") |
| UEB_Foundation | 19 | `/uebliterary/unit19b` | 0 | iv ⠊⠧ x ⠰⠭ | 가로 배치 로마 숫자 표(CLAUDE.md 3장 "수집하지 않는 표") |
| UEB_Foundation | 19 | `/uebliterary/unit19b` | 1 | I II III IV V ⠠⠊ ⠠⠠⠊⠊ ⠠⠠⠊⠊⠊ ⠠⠠⠊⠧ ⠰⠠⠧ | 로마 숫자 표(CLAUDE.md 3장 "수집하지 않는 표") |
| UEB_Foundation | 19 | `/uebliterary/unit19b` | 2 | VI VII VIII IX X ⠠⠠⠧⠊ ⠠⠠⠧⠊⠊ ⠠⠠⠧⠊⠊⠊ ⠠⠠⠊⠭ ⠰⠠⠭ | 로마 숫자 표(CLAUDE.md 3장 "수집하지 않는 표") |
| Nemeth | 1 | `/nemeth/unit1a` | 1 | ⠼⠂ ⠼⠆ ⠼⠒ ⠼⠲ ⠼⠢ ⠼⠖ ⠼⠶ ⠼⠦ ⠼⠔ ⠼⠴ 1 2 3 4 5 6 7 8 9 0 | 영문↔점자 칸 쌍이 없는 표(배치·설명용) |
| Nemeth | 9 | `/nemeth/unit9a` | 0 | ⠰⠊ ⠰⠊⠊ ⠰⠊⠊⠊ ⠰⠊⠧ ⠰⠧ ⠰⠧⠊ ⠰⠧⠊⠊ ⠰⠧⠊⠊⠊ ⠰⠊⠭ ⠰⠭ i ii iii … | 영문↔점자 칸 쌍이 없는 표(배치·설명용) |
| Nemeth | 9 | `/nemeth/unit9a` | 1 | ⠰⠠⠊ ⠰⠠⠧ ⠰⠠⠭ ⠰⠠⠇ ⠰⠠⠉ ⠰⠠⠙ ⠰⠠⠍ I V X L C D M | 영문↔점자 칸 쌍이 없는 표(배치·설명용) |
| Nemeth | 9 | `/nemeth/unit9a` | 2 | ⠠⠠⠊⠊ ⠠⠠⠊⠊⠊ ⠠⠠⠊⠧ ⠠⠠⠧⠊ ⠠⠠⠧⠊⠊ ⠠⠠⠧⠊⠊⠊ ⠠⠠⠊⠭ II III IV V… | 영문↔점자 칸 쌍이 없는 표(배치·설명용) |
| Nemeth | 15 | `/nemeth/unit15a` | 2 | Multipurpose Indicator Expression to be modified D… | 영문↔점자 칸 쌍이 없는 표(배치·설명용) |
| Nemeth | 15 | `/nemeth/unit15a` | 3 | 1 2 3 4 5 ⠐ ⠠⠑⠠⠋ ⠣ ⠫⠕ ⠻ | 번호를 붙인 설명 표(영문 원문 아님) |

### 2. 기호 이름표에서 문자로 적지 못해 뺀 칸 (297개)

사유별: 이름만 있고 고정표에 없음(문자로 확정 불가) 167, 지시자·종료 기호(문자 없음) 93, 괄호 안이 글자·설명(기호 문자 아님) 14, 문자가 하나로 정해지지 않는 이름 9, 같은 표에서 같은 문자가 다른 점자로 나옴(여닫는 기호) 8, 대문자 기호(문자 없음) 3, 통화 `$`(수식 구분자와 헷갈림) 2, 기호가 여러 개·공백 포함 1

| 과정 | Unit | 페이지 | 표 # | 이름 칸 | 점자 | 사유 |
|---|---|---|---:|---|---|---|
| UEB_Foundation | 3 | `/uebliterary/unit3b` | 0 | Capital Letter | ⠠ | 대문자 기호(문자 없음) |
| UEB_Foundation | 3 | `/uebliterary/unit3b` | 0 | Capital Word | ⠠⠠ | 대문자 기호(문자 없음) |
| UEB_Foundation | 4 | `/uebliterary/unit4` | 0 | Multiplication (x) | ⠐⠦ | 괄호 안이 글자·설명(기호 문자 아님) |
| UEB_Foundation | 4 | `/uebliterary/unit4` | 2 | Tally Mark ( \|\|\|\|\| ) | ⠸ | 기호가 여러 개·공백 포함 |
| UEB_Foundation | 4 | `/uebliterary/unit4` | 2 | Strikethrough | ⠒ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Foundation | 5 | `/uebliterary/unit5a` | 0 | Opening Quotation Marks (") | ⠦ | 같은 표에서 같은 문자가 다른 점자로 나옴(여닫는 기호) |
| UEB_Foundation | 5 | `/uebliterary/unit5a` | 0 | Closing Quotation Marks (") | ⠴ | 같은 표에서 같은 문자가 다른 점자로 나옴(여닫는 기호) |
| UEB_Foundation | 5 | `/uebliterary/unit5a` | 0 | Ellipsis (3 periods) | ⠲⠲⠲ | 문자가 하나로 정해지지 않는 이름 |
| UEB_Foundation | 5 | `/uebliterary/unit5a` | 1 | Opening Single Quotation Mark (') | ⠠⠦ | 같은 표에서 같은 문자가 다른 점자로 나옴(여닫는 기호) |
| UEB_Foundation | 5 | `/uebliterary/unit5a` | 1 | Closing Single Quotation Mark (') | ⠠⠴ | 같은 표에서 같은 문자가 다른 점자로 나옴(여닫는 기호) |
| UEB_Foundation | 8 | `/uebliterary/unit8b` | 0 | Numeric Digits (0-9) | ⠼⠚⠤⠼⠊ | 괄호 안이 글자·설명(기호 문자 아님) |
| UEB_Foundation | 8 | `/uebliterary/unit8b` | 0 | Period or Decimal | ⠲ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Foundation | 8 | `/uebliterary/unit8b` | 0 | Simple Fraction Line | ⠌ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Foundation | 8 | `/uebliterary/unit8b` | 0 | Continuation Indicator or Numeric Space Indic… | ⠐ | 지시자·종료 기호(문자 없음) |
| UEB_Foundation | 10 | `/uebliterary/unit10a` | 0 | Simple Fraction Line | ⠌ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Foundation | 10 | `/uebliterary/unit10a` | 1 | General Fraction Open indicator | ⠷ | 지시자·종료 기호(문자 없음) |
| UEB_Foundation | 10 | `/uebliterary/unit10a` | 1 | General Fraction Close indicator | ⠾ | 지시자·종료 기호(문자 없음) |
| UEB_Foundation | 10 | `/uebliterary/unit10a` | 1 | General Fraction line | ⠨⠌ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Foundation | 10 | `/uebliterary/unit10a` | 1 | Open radical/root indicator | ⠩ | 지시자·종료 기호(문자 없음) |
| UEB_Foundation | 10 | `/uebliterary/unit10a` | 1 | Close radical/root indicator | ⠬ | 지시자·종료 기호(문자 없음) |
| UEB_Foundation | 10 | `/uebliterary/unit10a` | 1 | Backslash | ⠸⠡ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Foundation | 10 | `/uebliterary/unit10b` | 0 | Parenthesis | ⠐ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Foundation | 10 | `/uebliterary/unit10b` | 0 | Square bracket | ⠨ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Foundation | 10 | `/uebliterary/unit10b` | 0 | Curly bracket | ⠸ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Foundation | 10 | `/uebliterary/unit10b` | 0 | Angle bracket | ⠈ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Foundation | 10 | `/uebliterary/unit10b` | 1 | Left or Open | ⠣ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Foundation | 10 | `/uebliterary/unit10b` | 1 | Right or Close | ⠜ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Foundation | 10 | `/uebliterary/unit10b` | 2 | Parentheses ( ) | ⠐⠣ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Foundation | 10 | `/uebliterary/unit10b` | 2 | Square bracket [ ] | ⠨⠣ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Foundation | 10 | `/uebliterary/unit10b` | 2 | Curly bracket { } | ⠸⠣ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Foundation | 10 | `/uebliterary/unit10b` | 2 | Angle bracket ‹ › | ⠈⠣ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Foundation | 11 | `/uebliterary/unit11a` | 0 | Dollar | ⠈⠎ | 통화 `$`(수식 구분자와 헷갈림) |
| UEB_Foundation | 11 | `/uebliterary/unit11a` | 0 | @ symbol | ⠈⠁ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Foundation | 11 | `/uebliterary/unit11a` | 0 | Bullet | ⠸⠲ | 문자가 하나로 정해지지 않는 이름 |
| UEB_Foundation | 11 | `/uebliterary/unit11a` | 0 | Dash (capital hyphen) | ⠠⠤ | 문자가 하나로 정해지지 않는 이름 |
| UEB_Foundation | 13 | `/uebliterary/unit13a` | 1 | Symbol | ⠆ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Foundation | 13 | `/uebliterary/unit13a` | 1 | Word | ⠂ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Foundation | 13 | `/uebliterary/unit13a` | 1 | Passage | ⠶ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Foundation | 13 | `/uebliterary/unit13a` | 1 | Terminator | ⠄ | 지시자·종료 기호(문자 없음) |
| UEB_Foundation | 13 | `/uebliterary/unit13a` | 2 | Symbol | ⠘⠆ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Foundation | 13 | `/uebliterary/unit13a` | 2 | Word | ⠘⠂ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Foundation | 13 | `/uebliterary/unit13a` | 2 | Passage | ⠘⠶ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Foundation | 13 | `/uebliterary/unit13a` | 2 | Terminator | ⠘⠄ | 지시자·종료 기호(문자 없음) |
| UEB_Foundation | 16 | `/uebliterary/unit16a` | 0 | Shape Indicator | ⠫ | 지시자·종료 기호(문자 없음) |
| UEB_Foundation | 16 | `/uebliterary/unit16a` | 0 | Filled Shape Indicator | ⠸⠫ | 지시자·종료 기호(문자 없음) |
| UEB_Foundation | 16 | `/uebliterary/unit16a` | 2 | Square | ⠫⠼⠙ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Foundation | 16 | `/uebliterary/unit16a` | 2 | Circle | ⠫⠿ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Foundation | 16 | `/uebliterary/unit16a` | 2 | Triangle | ⠫⠼⠉ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Foundation | 16 | `/uebliterary/unit16a` | 2 | Shape Terminator | ⠱ | 지시자·종료 기호(문자 없음) |
| UEB_Foundation | 16 | `/uebliterary/unit16a` | 3 | Underscore blank | ⠨⠤ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Foundation | 16 | `/uebliterary/unit16a` | 3 | Stand-alone question mark | ⠰⠦ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Foundation | 16 | `/uebliterary/unit16a` | 3 | Long dash | ⠐⠠⠤ | 문자가 하나로 정해지지 않는 이름 |
| UEB_Foundation | 16 | `/uebliterary/unit16b` | 0 | Superscript | ⠔ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Foundation | 16 | `/uebliterary/unit16b` | 0 | Subscript | ⠢ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Foundation | 16 | `/uebliterary/unit16b` | 0 | Greek Letter Indicator | ⠨ | 지시자·종료 기호(문자 없음) |
| UEB_Foundation | 16 | `/uebliterary/unit16b` | 0 | Prime (feet or arcminutes) | ⠶ | 괄호 안이 글자·설명(기호 문자 아님) |
| UEB_Foundation | 16 | `/uebliterary/unit16b` | 0 | Double Prime (inches or arcseconds) | ⠶⠶ | 괄호 안이 글자·설명(기호 문자 아님) |
| UEB_Foundation | 19 | `/uebliterary/unit19a` | 0 | Ditto | ⠐⠂ | 문자가 하나로 정해지지 않는 이름 |
| UEB_Foundation | 19 | `/uebliterary/unit19a` | 0 | Tilde Above | ⠘⠻ | 문자가 하나로 정해지지 않는 이름 |
| UEB_Advanced | 1 | `/uebadvanced/unit1` | 0 | Grade 1 symbol indicator | ⠰ | 지시자·종료 기호(문자 없음) |
| UEB_Advanced | 1 | `/uebadvanced/unit1` | 0 | Grade 1 word indicator | ⠰⠰ | 지시자·종료 기호(문자 없음) |
| UEB_Advanced | 1 | `/uebadvanced/unit1` | 0 | Grade 1 passage indicator | ⠰⠰⠰ | 지시자·종료 기호(문자 없음) |
| UEB_Advanced | 1 | `/uebadvanced/unit1` | 0 | Grade 1 terminator | ⠰⠄ | 지시자·종료 기호(문자 없음) |
| UEB_Advanced | 1 | `/uebadvanced/unit1` | 1 | Numeric digits 0-9 | ⠼⠚⠤⠼⠊ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 1 | `/uebadvanced/unit1` | 1 | Period or decimal | ⠲ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 1 | `/uebadvanced/unit1` | 1 | Simple fraction line | ⠌ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 1 | `/uebadvanced/unit1` | 1 | Continuation indicator | ⠐ | 지시자·종료 기호(문자 없음) |
| UEB_Advanced | 1 | `/uebadvanced/unit1` | 1 | Space indicator | ⠐ | 지시자·종료 기호(문자 없음) |
| UEB_Advanced | 1 | `/uebadvanced/unit1` | 2 | dash | ⠠⠤ | 문자가 하나로 정해지지 않는 이름 |
| UEB_Advanced | 1 | `/uebadvanced/unit1` | 2 | Grade 1 terminator | ⠰⠄ | 지시자·종료 기호(문자 없음) |
| UEB_Advanced | 2 | `/uebadvanced/unit2` | 0 | Superscript (level up) | ⠔ | 괄호 안이 글자·설명(기호 문자 아님) |
| UEB_Advanced | 2 | `/uebadvanced/unit2` | 0 | Subscript (level down) | ⠢ | 괄호 안이 글자·설명(기호 문자 아님) |
| UEB_Advanced | 2 | `/uebadvanced/unit2` | 0 | Opening braille grouping symbol | ⠣ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 2 | `/uebadvanced/unit2` | 0 | Closing braille grouping symbol | ⠜ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 3 | `/uebadvanced/unit3` | 0 | General Fraction Open indicator | ⠷ | 지시자·종료 기호(문자 없음) |
| UEB_Advanced | 3 | `/uebadvanced/unit3` | 0 | General Fraction Close indicator | ⠾ | 지시자·종료 기호(문자 없음) |
| UEB_Advanced | 3 | `/uebadvanced/unit3` | 0 | General Fraction line | ⠨⠌ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 3 | `/uebadvanced/unit3` | 0 | Continuation indicator | ⠐ | 지시자·종료 기호(문자 없음) |
| UEB_Advanced | 3 | `/uebadvanced/unit3` | 1 | opening indicator | ⠷ | 지시자·종료 기호(문자 없음) |
| UEB_Advanced | 3 | `/uebadvanced/unit3` | 1 | numerator | ⠁ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 3 | `/uebadvanced/unit3` | 1 | fraction line | ⠨⠌ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 3 | `/uebadvanced/unit3` | 1 | denominator | ⠃ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 3 | `/uebadvanced/unit3` | 1 | closing indicator | ⠾ | 지시자·종료 기호(문자 없음) |
| UEB_Advanced | 4 | `/uebadvanced/unit4` | 0 | Opening radical/root indicator | ⠩ | 지시자·종료 기호(문자 없음) |
| UEB_Advanced | 4 | `/uebadvanced/unit4` | 0 | Closing radical/root indicator | ⠬ | 지시자·종료 기호(문자 없음) |
| UEB_Advanced | 4 | `/uebadvanced/unit4` | 0 | Square root without vinculum | ⠐⠩ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 4 | `/uebadvanced/unit4` | 1 | Opening radical Indicator | ⠩ | 지시자·종료 기호(문자 없음) |
| UEB_Advanced | 4 | `/uebadvanced/unit4` | 1 | Expression | ⠼⠃⠑ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 4 | `/uebadvanced/unit4` | 1 | Closing radical indicator | ⠬ | 지시자·종료 기호(문자 없음) |
| UEB_Advanced | 5 | `/uebadvanced/unit5` | 0 | Shape Indicator | ⠫ | 지시자·종료 기호(문자 없음) |
| UEB_Advanced | 5 | `/uebadvanced/unit5` | 0 | Shape Terminator | ⠱ | 지시자·종료 기호(문자 없음) |
| UEB_Advanced | 5 | `/uebadvanced/unit5` | 1 | Equilateral Triangle | ⠼⠉ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 5 | `/uebadvanced/unit5` | 1 | Square | ⠼⠙ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 5 | `/uebadvanced/unit5` | 1 | Pentagon | ⠼⠑ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 5 | `/uebadvanced/unit5` | 1 | Hexagon | ⠼⠋ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 5 | `/uebadvanced/unit5` | 1 | Octagon | ⠼⠓ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 5 | `/uebadvanced/unit5` | 1 | Decagon | ⠼⠁⠚ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 5 | `/uebadvanced/unit5` | 1 | Parallelogram | ⠈⠼⠙ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 5 | `/uebadvanced/unit5` | 1 | Circle | ⠿ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 5 | `/uebadvanced/unit5` | 2 | Solid Shape prefix | ⠸ | 지시자·종료 기호(문자 없음) |
| UEB_Advanced | 5 | `/uebadvanced/unit5` | 2 | Shaded Shape prefix | ⠨ | 지시자·종료 기호(문자 없음) |
| UEB_Advanced | 5 | `/uebadvanced/unit5` | 3 | Transcriber defined shape indicator | ⠈⠫ | 지시자·종료 기호(문자 없음) |
| UEB_Advanced | 5 | `/uebadvanced/unit5` | 4 | Visible Space | ⠬ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 5 | `/uebadvanced/unit5` | 5 | Physical enclosure symbol | ⠪ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 6 | `/uebadvanced/unit6` | 1 | Arrow Indicator | ⠳ | 지시자·종료 기호(문자 없음) |
| UEB_Advanced | 6 | `/uebadvanced/unit6` | 2 | Straight, short | ⠒ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 6 | `/uebadvanced/unit6` | 2 | Straight, long | ⠒⠒⠒ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 6 | `/uebadvanced/unit6` | 2 | Double, short | ⠶ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 6 | `/uebadvanced/unit6` | 2 | Dotted shaft | ⠂⠂⠂ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 6 | `/uebadvanced/unit6` | 3 | Greek letter indicator | ⠨ | 지시자·종료 기호(문자 없음) |
| UEB_Advanced | 6 | `/uebadvanced/unit6` | 3 | Capital letter indicator | ⠠ | 지시자·종료 기호(문자 없음) |
| UEB_Advanced | 7 | `/uebadvanced/unit7` | 0 | Euler's Number 𝑒 | ⠰⠑ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 7 | `/uebadvanced/unit7` | 0 | Imaginary Number 𝒾 | ⠰⠊ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 7 | `/uebadvanced/unit7` | 1 | Asterisk (star product) $*$ | ⠐⠔ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 7 | `/uebadvanced/unit7` | 2 | Line through previous, Cancellation, not | ⠈⠱ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 8 | `/uebadvanced/unit8` | 0 | Arc | ⠨⠸⠱ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 8 | `/uebadvanced/unit8` | 0 | Right pointing arrow | ⠘⠱ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 8 | `/uebadvanced/unit8` | 0 | Bar | ⠱ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 8 | `/uebadvanced/unit8` | 0 | Tilde | ⠸⠱ | 문자가 하나로 정해지지 않는 이름 |
| UEB_Advanced | 8 | `/uebadvanced/unit8` | 0 | Dot | ⠘⠲ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 8 | `/uebadvanced/unit8` | 0 | Hat | ⠐⠱ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 8 | `/uebadvanced/unit8` | 1 | Directly Below indicator | ⠨⠢ | 지시자·종료 기호(문자 없음) |
| UEB_Advanced | 8 | `/uebadvanced/unit8` | 1 | Directly Above indicator | ⠨⠔ | 지시자·종료 기호(문자 없음) |
| UEB_Advanced | 9 | `/uebadvanced/unit9` | 0 | sine, sin | ⠎⠔ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 9 | `/uebadvanced/unit9` | 0 | cosine, cos | ⠉⠕⠎ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 9 | `/uebadvanced/unit9` | 0 | tangent, tan | ⠞⠁⠝ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 9 | `/uebadvanced/unit9` | 1 | Logarithm, log | ⠇⠕⠛ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 9 | `/uebadvanced/unit9` | 2 | Factorial ! (product of integers) | ⠖ | 괄호 안이 글자·설명(기호 문자 아님) |
| UEB_Advanced | 10 | `/uebadvanced/unit10` | 1 | No elements - Empty Set { } | ⠸⠣⠬⠸⠜ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 10 | `/uebadvanced/unit10` | 1 | Null - Empty Set ∅ | ⠈⠚ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 10 | `/uebadvanced/unit10` | 2 | Drop (backslash) \ | ⠸⠡ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 10 | `/uebadvanced/unit10` | 2 | Cancellation/not | ⠈⠱ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 10 | `/uebadvanced/unit10` | 3 | Backslash | ⠸⠡ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| UEB_Advanced | 10 | `/uebadvanced/unit10` | 4 | Typeform indicator for script | ⠈ | 지시자·종료 기호(문자 없음) |
| UEB_Advanced | 10 | `/uebadvanced/unit10` | 4 | Extent of indicator: next symbol | ⠆ | 지시자·종료 기호(문자 없음) |
| Nemeth | 1 | `/nemeth/unit1a` | 0 | Numeric Indicator (#) | ⠼ | 지시자·종료 기호(문자 없음) |
| Nemeth | 1 | `/nemeth/unit1a` | 2 | Dollar (\$) | ⠈⠎ | 통화 `$`(수식 구분자와 헷갈림) |
| Nemeth | 1 | `/nemeth/unit1a` | 2 | Capital Letter | ⠠ | 대문자 기호(문자 없음) |
| Nemeth | 2 | `/nemeth/unit2a` | 0 | Multiplication (x) | ⠈⠡ | 괄호 안이 글자·설명(기호 문자 아님) |
| Nemeth | 2 | `/nemeth/unit2a` | 0 | Division; Divide-by (÷) | ⠨⠌ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 2 | `/nemeth/unit2b` | 0 | General sign of omission (full cell) | ⠿ | 괄호 안이 글자·설명(기호 문자 아님) |
| Nemeth | 2 | `/nemeth/unit2b` | 0 | Blank line (long dash) | ⠤⠤⠤⠤ | 괄호 안이 글자·설명(기호 문자 아님) |
| Nemeth | 2 | `/nemeth/unit2b` | 0 | Ellipsis | ⠄⠄⠄ | 문자가 하나로 정해지지 않는 이름 |
| Nemeth | 3 | `/nemeth/unit3a` | 0 | Punctuation Indicator | ⠸ | 지시자·종료 기호(문자 없음) |
| Nemeth | 3 | `/nemeth/unit3a` | 1 | Opening Quotation Marks (") | ⠦ | 같은 표에서 같은 문자가 다른 점자로 나옴(여닫는 기호) |
| Nemeth | 3 | `/nemeth/unit3a` | 1 | Closing Quotation Marks (") | ⠴ | 같은 표에서 같은 문자가 다른 점자로 나옴(여닫는 기호) |
| Nemeth | 3 | `/nemeth/unit3b` | 0 | Opening/closing parenthesis ( ) | ⠷ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 3 | `/nemeth/unit3b` | 0 | Opening/closing brackets [ ] | ⠈⠷ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 3 | `/nemeth/unit3b` | 0 | Opening/closing braces { } | ⠨⠷ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 4 | `/nemeth/unit4a` | 0 | Opening Nemeth Code Indicator | ⠸⠩ | 지시자·종료 기호(문자 없음) |
| Nemeth | 4 | `/nemeth/unit4a` | 0 | Nemeth Code Terminator | ⠸⠱ | 지시자·종료 기호(문자 없음) |
| Nemeth | 4 | `/nemeth/unit4a` | 1 | Single Word Switch Indicator | ⠠⠄ | 지시자·종료 기호(문자 없음) |
| Nemeth | 5 | `/nemeth/unit5a` | 0 | Separation Line for spatial math | ⠒⠒⠒⠒ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 5 | `/nemeth/unit5a` | 1 | Opening Cancellation Indicator | ⠪ | 지시자·종료 기호(문자 없음) |
| Nemeth | 5 | `/nemeth/unit5a` | 1 | Closing Cancellation Indicator | ⠻ | 지시자·종료 기호(문자 없음) |
| Nemeth | 5 | `/nemeth/unit5a` | 2 | Carried Number Indicator | ⠶⠶⠶⠶ | 지시자·종료 기호(문자 없음) |
| Nemeth | 6 | `/nemeth/unit6a` | 0 | Opening Simple Fraction Indicator | ⠹ | 지시자·종료 기호(문자 없음) |
| Nemeth | 6 | `/nemeth/unit6a` | 0 | Closing Simple Fraction Indicator | ⠼ | 지시자·종료 기호(문자 없음) |
| Nemeth | 6 | `/nemeth/unit6a` | 0 | Horizontal Fraction Line | ⠌ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 6 | `/nemeth/unit6a` | 0 | Diagonal Fraction Line | ⠸⠌ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 6 | `/nemeth/unit6a` | 0 | Opening Mixed Number Indicator | ⠸⠹ | 지시자·종료 기호(문자 없음) |
| Nemeth | 6 | `/nemeth/unit6a` | 0 | Closing Mixed Number Indicator | ⠸⠼ | 지시자·종료 기호(문자 없음) |
| Nemeth | 6 | `/nemeth/unit6a` | 1 | Opening Simple Fraction Indicator | ⠹ | 지시자·종료 기호(문자 없음) |
| Nemeth | 6 | `/nemeth/unit6a` | 1 | Number | ⠒ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 6 | `/nemeth/unit6a` | 1 | Horizontal Fraction Line | ⠌ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 6 | `/nemeth/unit6a` | 1 | Number | ⠲ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 6 | `/nemeth/unit6a` | 1 | Closing Simple Fraction Indicator | ⠍ | 지시자·종료 기호(문자 없음) |
| Nemeth | 6 | `/nemeth/unit6a` | 2 | Opening Simple Fraction Indicator | ⠹ | 지시자·종료 기호(문자 없음) |
| Nemeth | 6 | `/nemeth/unit6a` | 2 | Number | ⠆ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 6 | `/nemeth/unit6a` | 2 | Diagonal Fraction Line | ⠸⠌ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 6 | `/nemeth/unit6a` | 2 | Number | ⠒ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 6 | `/nemeth/unit6a` | 2 | Closing Simple Fraction Indicator | ⠼ | 지시자·종료 기호(문자 없음) |
| Nemeth | 6 | `/nemeth/unit6a` | 3 | Whole Number | ⠼⠂ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 6 | `/nemeth/unit6a` | 3 | Opening Mixed Number Indicator | ⠸⠹ | 지시자·종료 기호(문자 없음) |
| Nemeth | 6 | `/nemeth/unit6a` | 3 | Number | ⠒ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 6 | `/nemeth/unit6a` | 3 | Horizontal Fraction Line | ⠌ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 6 | `/nemeth/unit6a` | 3 | Number | ⠲ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 6 | `/nemeth/unit6a` | 3 | Closing Mixed Number Indicator | ⠸⠼ | 지시자·종료 기호(문자 없음) |
| Nemeth | 6 | `/nemeth/unit6a` | 4 | Opening Fraction Indicator | ⠹ | 지시자·종료 기호(문자 없음) |
| Nemeth | 6 | `/nemeth/unit6a` | 4 | Closing Fraction Indicator | ⠼ | 지시자·종료 기호(문자 없음) |
| Nemeth | 6 | `/nemeth/unit6a` | 4 | Spatial Fraction Line (varying length) | ⠒⠒⠒ | 괄호 안이 글자·설명(기호 문자 아님) |
| Nemeth | 6 | `/nemeth/unit6a` | 5 | Opening Cancellation | ⠪ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 6 | `/nemeth/unit6a` | 5 | Closing Cancellation | ⠻ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 7 | `/nemeth/unit7a` | 0 | English Letter Indicator | ⠰ | 지시자·종료 기호(문자 없음) |
| Nemeth | 9 | `/nemeth/unit9b` | 0 | Greek Letter Indicator | ⠨ | 지시자·종료 기호(문자 없음) |
| Nemeth | 9 | `/nemeth/unit9b` | 2 | Alpha | ⠨⠁ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 9 | `/nemeth/unit9b` | 2 | Beta | ⠨⠃ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 9 | `/nemeth/unit9b` | 2 | Gamma | ⠨⠛ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 9 | `/nemeth/unit9b` | 2 | Delta | ⠨⠙ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 9 | `/nemeth/unit9b` | 2 | Epsilon | ⠨⠑ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 9 | `/nemeth/unit9b` | 2 | Zeta | ⠨⠵ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 9 | `/nemeth/unit9b` | 2 | Eta | ⠨⠱ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 9 | `/nemeth/unit9b` | 2 | Theta | ⠨⠹ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 9 | `/nemeth/unit9b` | 2 | Iota | ⠨⠊ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 9 | `/nemeth/unit9b` | 2 | Kappa | ⠨⠅ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 9 | `/nemeth/unit9b` | 2 | Lambda | ⠨⠇ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 9 | `/nemeth/unit9b` | 2 | Mu | ⠨⠍ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 9 | `/nemeth/unit9b` | 2 | Nu | ⠨⠝ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 9 | `/nemeth/unit9b` | 2 | Xi | ⠨⠭ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 9 | `/nemeth/unit9b` | 2 | Omicron | ⠨⠕ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 9 | `/nemeth/unit9b` | 2 | pi | ⠨⠏ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 9 | `/nemeth/unit9b` | 2 | Rho | ⠨⠗ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 9 | `/nemeth/unit9b` | 2 | Sigma | ⠨⠎ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 9 | `/nemeth/unit9b` | 2 | Tau | ⠨⠞ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 9 | `/nemeth/unit9b` | 2 | Upsilon | ⠨⠥ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 9 | `/nemeth/unit9b` | 2 | Phi | ⠨⠋ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 9 | `/nemeth/unit9b` | 2 | Chi | ⠨⠯ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 9 | `/nemeth/unit9b` | 2 | psi | ⠨⠽ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 9 | `/nemeth/unit9b` | 2 | Omega | ⠨⠺ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 10 | `/nemeth/unit10a` | 0 | Bold | ⠸ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 10 | `/nemeth/unit10a` | 0 | Italic | ⠨ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 10 | `/nemeth/unit10a` | 0 | Script | ⠈ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 10 | `/nemeth/unit10a` | 0 | Sanserif | ⠠⠨ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 10 | `/nemeth/unit10a` | 1 | Opening/closing Boldface Indicator | ⠠⠄⠸ | 지시자·종료 기호(문자 없음) |
| Nemeth | 10 | `/nemeth/unit10a` | 1 | Opening/Closing Italic Indicator | ⠠⠄⠨ | 지시자·종료 기호(문자 없음) |
| Nemeth | 11 | `/nemeth/unit11a` | 0 | Superscript Indicator | ⠘ | 지시자·종료 기호(문자 없음) |
| Nemeth | 11 | `/nemeth/unit11a` | 0 | Subscript Indicator | ⠰ | 지시자·종료 기호(문자 없음) |
| Nemeth | 11 | `/nemeth/unit11a` | 0 | Baseline Indicator | ⠐ | 지시자·종료 기호(문자 없음) |
| Nemeth | 11 | `/nemeth/unit11a` | 0 | Multipurpose Indicator | ⠐ | 지시자·종료 기호(문자 없음) |
| Nemeth | 12 | `/nemeth/unit12a` | 0 | Complex Fraction Opening Indicator | ⠠⠹ | 지시자·종료 기호(문자 없음) |
| Nemeth | 12 | `/nemeth/unit12a` | 0 | Complex Fraction Closing Indicator | ⠠⠼ | 지시자·종료 기호(문자 없음) |
| Nemeth | 12 | `/nemeth/unit12a` | 0 | Horizontal Complex Fraction Line | ⠠⠌ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 12 | `/nemeth/unit12a` | 0 | Diagonal Complex Fraction Line | ⠠⠸⠌ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 12 | `/nemeth/unit12a` | 0 | Baseline Indicator | ⠐ | 지시자·종료 기호(문자 없음) |
| Nemeth | 12 | `/nemeth/unit12a` | 1 | Complex Fraction Indicator | ⠠⠹ | 지시자·종료 기호(문자 없음) |
| Nemeth | 12 | `/nemeth/unit12a` | 1 | Numerator | ⠹⠆⠌⠒⠼ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 12 | `/nemeth/unit12a` | 1 | Complex Fraction Line | ⠠⠌ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 12 | `/nemeth/unit12a` | 1 | Denominator | ⠒ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 12 | `/nemeth/unit12a` | 1 | Complex Fraction Indicator | ⠠⠼ | 지시자·종료 기호(문자 없음) |
| Nemeth | 12 | `/nemeth/unit12a` | 2 | Complex Fraction Indicator | ⠠⠹ | 지시자·종료 기호(문자 없음) |
| Nemeth | 12 | `/nemeth/unit12a` | 2 | Numerator | ⠒ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 12 | `/nemeth/unit12a` | 2 | Complex Fraction Line | ⠠⠌ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 12 | `/nemeth/unit12a` | 2 | Denominator | ⠹⠂⠸⠌⠆⠼ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 12 | `/nemeth/unit12a` | 2 | Complex Fraction Indicator | ⠠⠼ | 지시자·종료 기호(문자 없음) |
| Nemeth | 12 | `/nemeth/unit12a` | 3 | Complex Fraction Indicator | ⠠⠹ | 지시자·종료 기호(문자 없음) |
| Nemeth | 12 | `/nemeth/unit12a` | 3 | Numerator | ⠹⠆⠌⠒⠼ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 12 | `/nemeth/unit12a` | 3 | Complex Fraction Line | ⠠⠸⠌ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 12 | `/nemeth/unit12a` | 3 | Denominator | ⠹⠂⠌⠢⠼ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 12 | `/nemeth/unit12a` | 3 | Complex Fraction Indicator | ⠠⠼ | 지시자·종료 기호(문자 없음) |
| Nemeth | 13 | `/nemeth/unit13a` | 0 | Termination Indicator | ⠻ | 지시자·종료 기호(문자 없음) |
| Nemeth | 13 | `/nemeth/unit13a` | 0 | Index Indicator | ⠣ | 지시자·종료 기호(문자 없음) |
| Nemeth | 13 | `/nemeth/unit13a` | 1 | Radical Sign | ⠜ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 13 | `/nemeth/unit13a` | 1 | Term | ⠢ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 13 | `/nemeth/unit13a` | 1 | Termination Ind. | ⠻ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 13 | `/nemeth/unit13a` | 2 | Index Indicator | ⠣ | 지시자·종료 기호(문자 없음) |
| Nemeth | 13 | `/nemeth/unit13a` | 2 | Index of Radical | ⠒ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 13 | `/nemeth/unit13a` | 2 | Radical sign | ⠜ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 13 | `/nemeth/unit13a` | 2 | Term | ⠖⠲ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 13 | `/nemeth/unit13a` | 2 | Termination Indicator | ⠻ | 지시자·종료 기호(문자 없음) |
| Nemeth | 13 | `/nemeth/unit13a` | 3 | Inner Radical Indicator | ⠨⠜ | 지시자·종료 기호(문자 없음) |
| Nemeth | 13 | `/nemeth/unit13a` | 3 | Inner Radical Termination Indicator | ⠨⠻ | 지시자·종료 기호(문자 없음) |
| Nemeth | 14 | `/nemeth/unit14a` | 0 | Shape Indicator | ⠫ | 지시자·종료 기호(문자 없음) |
| Nemeth | 14 | `/nemeth/unit14a` | 1 | Rectangle | ⠫⠗ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 14 | `/nemeth/unit14a` | 1 | Circle | ⠫⠉ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 14 | `/nemeth/unit14a` | 1 | Triangle | ⠫⠞ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 14 | `/nemeth/unit14a` | 1 | Star | ⠫⠎ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 14 | `/nemeth/unit14a` | 1 | Diamond | ⠫⠙ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 14 | `/nemeth/unit14a` | 2 | Square | ⠫⠲ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 14 | `/nemeth/unit14a` | 2 | Pentagon | ⠫⠢ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 14 | `/nemeth/unit14a` | 2 | Hexagon | ⠫⠖ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 14 | `/nemeth/unit14a` | 2 | Octagon | ⠫⠦ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 14 | `/nemeth/unit14a` | 3 | Filled Shape Indicator | ⠸ | 지시자·종료 기호(문자 없음) |
| Nemeth | 14 | `/nemeth/unit14a` | 3 | Shaded Shape Indicator | ⠨ | 지시자·종료 기호(문자 없음) |
| Nemeth | 14 | `/nemeth/unit14a` | 4 | Angle | ⠫⠪ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 14 | `/nemeth/unit14a` | 5 | Structural Shape Modification Indicator | ⠨ | 지시자·종료 기호(문자 없음) |
| Nemeth | 14 | `/nemeth/unit14a` | 5 | Termination Indicator | ⠻ | 지시자·종료 기호(문자 없음) |
| Nemeth | 14 | `/nemeth/unit14a` | 6 | Acute Triangle | ⠫⠞ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 14 | `/nemeth/unit14a` | 6 | Isosceles Triangle | ⠫⠞ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 14 | `/nemeth/unit14a` | 6 | Obtuse Triangle | ⠫⠞ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 14 | `/nemeth/unit14a` | 6 | Right Triangle | ⠫⠞ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 14 | `/nemeth/unit14a` | 6 | Scalene Triangle | ⠫⠞ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 14 | `/nemeth/unit14a` | 7 | Structural Shape Modification Indicator | ⠨ | 지시자·종료 기호(문자 없음) |
| Nemeth | 14 | `/nemeth/unit14a` | 7 | Termination Indicator | ⠻ | 지시자·종료 기호(문자 없음) |
| Nemeth | 14 | `/nemeth/unit14a` | 8 | Angle (non-descript) | ⠫⠪ | 괄호 안이 글자·설명(기호 문자 아님) |
| Nemeth | 14 | `/nemeth/unit14a` | 8 | Obtuse Angle | ⠫⠪ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 14 | `/nemeth/unit14a` | 8 | Right Angle | ⠫⠪ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 14 | `/nemeth/unit14a` | 8 | Straight Angle | ⠫⠪ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 15 | `/nemeth/unit15a` | 0 | Right Pointing Arrow → | ⠫⠒⠒⠕ | 같은 표에서 같은 문자가 다른 점자로 나옴(여닫는 기호) |
| Nemeth | 15 | `/nemeth/unit15a` | 0 | Right Arrow (Contracted) → | ⠫⠕ | 같은 표에서 같은 문자가 다른 점자로 나옴(여닫는 기호) |
| Nemeth | 15 | `/nemeth/unit15a` | 1 | Multipurpose Indicator | ⠐ | 지시자·종료 기호(문자 없음) |
| Nemeth | 15 | `/nemeth/unit15a` | 1 | Directly Over Indicator | ⠣ | 지시자·종료 기호(문자 없음) |
| Nemeth | 15 | `/nemeth/unit15a` | 1 | Directly Under Indicator | ⠩ | 지시자·종료 기호(문자 없음) |
| Nemeth | 15 | `/nemeth/unit15a` | 1 | Terminator | ⠻ | 지시자·종료 기호(문자 없음) |
| Nemeth | 17 | `/nemeth/unit17a` | 1 | Slash for Negation | ⠌ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 17 | `/nemeth/unit17a` | 4 | Minus minus - - | ⠤⠐⠤ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 17 | `/nemeth/unit17a` | 6 | "At sign" @ | ⠈⠁ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 18 | `/nemeth/unit18a` | 1 | No elements - Empty Set { } | ⠨⠷⠀⠨⠾ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 18 | `/nemeth/unit18a` | 1 | Null - Empty Set ∅ | ⠸⠴ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 18 | `/nemeth/unit18a` | 2 | Such That (vertical bar) | ⠳ | 괄호 안이 글자·설명(기호 문자 아님) |
| Nemeth | 19 | `/nemeth/unit19a` | 0 | Sine, sin | ⠎⠊⠝ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 19 | `/nemeth/unit19a` | 0 | Cosine, cos | ⠉⠕⠎ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 19 | `/nemeth/unit19a` | 0 | Tangent, tan | ⠞⠁⠝ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 19 | `/nemeth/unit19a` | 1 | Logarithm, log | ⠇⠕⠛ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 19 | `/nemeth/unit19a` | 1 | Factorial ! (product of integers) | ⠯ | 괄호 안이 글자·설명(기호 문자 아님) |
| Nemeth | 19 | `/nemeth/unit19a` | 1 | Absolute Value \|x\| | ⠳⠭⠳ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 19 | `/nemeth/unit19a` | 2 | Euler's Number 𝑒 | ⠈⠑ | 이름만 있고 고정표에 없음(문자로 확정 불가) |
| Nemeth | 19 | `/nemeth/unit19a` | 2 | Imaginary Number 𝒾 | ⠊ | 이름만 있고 고정표에 없음(문자로 확정 불가) |

### 3. 수집하지 않은 점자→영문 객관식 (11문항)

| 과정 | Unit | 페이지 | 문항 | 점자(legend) | 정답 영문 | 사유 |
|---|---|---|---|---|---|---|
| UEB_Foundation | 4 | `/uebliterary/practice/4` | Question7 | ⠸⠸⠸⠸⠒⠀⠸⠸⠸⠸⠒⠀⠸⠸⠸⠸⠒⠀⠸ | \|\|\|\| \|\|\|\| \|\|\|\| \| | 정답 보기의 영문이 다른 보기와 글자로 같음(분수선 모양·취소선 차이) |
| UEB_Advanced | 2 | `/uebadvanced/practice/2a` | Question3 | ⠭⠔⠃ |  | 문법 지식을 묻는 문항(정답 보기가 점자의 영문이 아님): Where does the grade 1 indicator go in the followi… |
| UEB_Advanced | 3 | `/uebadvanced/practice/3a` | Question6 | ⠰⠷⠃⠰⠔⠼⠙⠰⠉⠨⠌⠼⠃⠰⠙⠾ |  | 문법 지식을 묻는 문항(정답 보기가 점자의 영문이 아님): Why are there grade 1 indicators before the "c" an… |
| Nemeth | 4 | `/nemeth/practice/4` | Question3 | ⠠⠉⠕⠍⠏⠇⠑⠞⠑⠀⠮⠀⠎⠑⠟⠥⠰⠑⠲⠀⠸⠩⠀⠼⠂⠴⠬⠂⠠⠀… | Complete the sequence. 10+1, 1… | 사용자 결정으로 제외(문장 분리 위치를 정할 수 없음) |
| Nemeth | 6 | `/nemeth/practice/6` | Question4 | ⠹⠲⠌⠢⠼ | $\frac{4}{5}$ | 정답 보기의 영문이 다른 보기와 글자로 같음(분수선 모양·취소선 차이) |
| Nemeth | 6 | `/nemeth/practice/6` | Question7 | ⠹⠆⠌⠒⠼⠀⠨⠅⠀⠹⠦⠌⠂⠆⠼ | $\frac{2}{3}=\frac{8}{12}$ | 정답 보기의 영문이 다른 보기와 글자로 같음(분수선 모양·취소선 차이) |
| Nemeth | 12 | `/nemeth/practice/12` | Question7 | ⠠⠹⠹⠂⠌⠞⠼⠤⠂⠠⠌⠹⠂⠌⠞⠼⠬⠂⠠⠼ | $\frac{\frac{1}{t}-1}{\frac{1}… | 정답 보기의 영문이 다른 보기와 글자로 같음(분수선 모양·취소선 차이) |
| Nemeth | 12 | `/nemeth/practice/12` | Question8 | ⠠⠹⠹⠂⠌⠒⠼⠠⠸⠌⠹⠆⠌⠢⠼⠠⠼ | $\frac{\frac{1}{3}}{\frac{2}{5… | 정답 보기의 영문이 다른 보기와 글자로 같음(분수선 모양·취소선 차이) |
| Nemeth | 15 | `/nemeth/practice/15` | Question6 | ⠑⠀⠫⠕⠀⠋ |  | 페이지 제외(plan skip: 사용자 지시로 제외) |
| Nemeth | 18 | `/nemeth/practice/18` | Question2 | ⠠⠉⠨⠬⠠⠙⠀⠨⠅⠀⠨⠷⠀⠨⠾ | C ∪ D = { } | 영문과 점자의 단어 수가 다름 |
| Nemeth | 18 | `/nemeth/practice/18` | Question8 | ⠠⠟⠨⠩⠠⠗⠀⠨⠅⠀⠨⠷⠁⠠⠀⠉⠨⠾ | Q ∩ R = {a, c} | 영문과 점자의 단어 수가 다름 |

### 4. 기타 제외·결정 대기

- Foundation 11 `/uebliterary/unit11a`, Nemeth 1 `/nemeth/unit1a`의 `Dollar` ↔ `⠈⠎`: 통화 `$` 한 글자는 LaTeX 표기의 수식 구분자 `$`와 글자가 같아 기호 이름표에서 쓰지 않는다(2026-12-09, 병합본 검증 A6-3).
- Nemeth 4 `/nemeth/practice/4` `Complete the sequence. 10+1, 10+2, 10+?`: 영문은 두 문장인데 점자 문장 경계(`⠲` 뒤가 `⠸⠩`)를 정할 수 없어 사용자 결정으로 제외(2026-12-09, `decisions.md`).
- **결정 대기** Nemeth 1 `/nemeth/unit1a` `Decimal Point (.)` ↔ `⠨`: 현재 수집됨(grade 2). UEB 마침표 `.` ↔ `⠲`와 영문이 같아 학습 데이터에서 같은 영문이 다른 점자로 나온다. 뺄지 사용자 확인 필요.
- **결정 대기** 수집하지 않은 단어 표(1절의 shortform·단어 표): Unit 2 wordsign 표와 같은 방식으로 `--word-table`로 넣을 수 있다. 사용자 확인 필요.

## 2026-12-09 엔진 불일치 기록
엔진 결과와 다른 항목(grade 2 → grade 1 변환 안 됨 731개, grade 1 → grade 2 변환 안 됨 765개)은 [제외_내역_엔진_불일치.md](제외_내역_엔진_불일치.md)에 항목마다 `---`로 나눠 이유와 함께 적었다(엔진 개선 자료).
