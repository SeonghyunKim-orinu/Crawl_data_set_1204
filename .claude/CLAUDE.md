# 프로젝트 지침

이 프로젝트는 웹사이트에서 **영문(Print)과 점자(Braille) 대응 데이터**를 수집해 TSV로 저장한다.
지금 차수는 **v5**다(사용자 결정 2026-12-14). v5는 **정제 단계만** 새 차수다: 수집·가공·엔진 비교·병합(1~4단계)은 v4 결과(`data/raw_v4`, `data/interim_v4`, `outputs/4_th`)를 그대로 입력으로 쓰고, v5 산출물은 6장 학습 데이터셋 `outputs/5_th/braillebrain_clean_data.csv` 하나다. 1~5장의 v4 규칙과 경로는 그대로다(v4 요구사항 원문: `docs/개선사항.md`, 사용자 결정 2026-12-07).
- 페이지는 Scrapy + Playwright로 렌더링해 받고(4장), 파싱은 BeautifulSoup4로 한다.
- 사이트 점자(grade 2)와 규칙으로 만든 grade 1을 `Grade` 열로 구분해 담는다(1장).
- 모든 행을 엔진 `ueb-braille`과 비교해 정확도를 기록한다(5장).
- 작업은 **수집 → 가공 → 엔진 비교 → 합치기** 순서다. 앞 단계가 모든 대상 Unit에서 끝나야 다음 단계로 간다(2장).
- 합친 병합본은 **학습 데이터셋 정제**를 거쳐 최종 학습 파일 `outputs/5_th/braillebrain_clean_data.csv`(8열)가 된다(6장, 피드백 문서 `braillebrain_clean_changes.md` 기준, 사용자 결정 2026-12-14). 피드백이 준 최종 데이터셋 `data/answer/braillebrain_clean_data.csv`가 정답이고, 검증 수정(6장, 사용자 결정 2026-12-14) 없이 정제한 결과는 이 파일과 줄 끝 붙임표 잇기 한 곳(r04645)만 빼고 바이트 단위로 같아야 한다. 최종 v5는 검증 수정을 더한 9,144행이다.

## 0. 수집 원칙 (최우선, 다른 모든 규칙보다 앞선다)
이 데이터는 **언어 모델 학습용 골든 데이터셋**이다. 양보다 정확성이 우선이다.
- **사이트에서 영문과 점자가 1:1 쌍으로 확인되는 것만 수집한다.** 확인 근거의 예는 다음과 같다.
  - 본문에서 영문 바로 뒤에 점자가 붙어 있다.
  - 채점 결과에 정답(`The correct answer is: …`)이 공개되거나, 보기별로 제출했을 때 한 보기만 `Correct`다.
  - Answers 버튼이나 Text Version 버튼에 정답이 들어 있다.
- **점자를 만들거나 번역하지 않는다.** 영문을 점자로, 점자를 영문으로 옮긴 값은 단 한 건도 넣지 않는다(번역기, 자체 변환, 추측 모두 금지).
  - **유일한 예외: grade 1 행**(사용자 결정 2026-12-07). 1장 "grade 1 생성 규칙"의 고정 대응표로만 만들고, 엔진 grade 1 결과와 **글자 하나까지 같을 때만** 넣는다. 엔진 출력을 그대로 넣지 않는다(엔진은 확인용이다). grade 2 행은 지금처럼 사이트 점자만 쓴다.
- **학습 데이터셋 정제(6장)는 피드백 문서를 따른다**(사용자 결정 2026-12-14). 6장의 중복 삭제, Grade `NA`, 메타데이터 열 추가, 점자 연속 공백 한 칸 정리는 규정집이 아니라 피드백 문서 `braillebrain_clean_changes.md`가 근거이며, 0~5장의 해당 금지 규칙보다 앞선다. 이 정제는 4단계 병합본 뒤에만 하고, Unit별 TSV와 병합본은 0~5장 규칙 그대로 둔다. 점자 셀(점 모양)과 순서는 정제에서도 바꾸지 않는다.
- **사이트 원문을 정확하게 옮기고, 쌍이 되는 문장은 빠뜨리지 않는다**(사용자 결정 2026-12-07). 원문에 없는 글자(따옴표 등)를 넣지 않는다.
- 쌍을 확인할 수 없는 항목은 버린다. 예: 정답이 공개되지 않는 객관식, 영문 없이 점자만 있는 배치, 영문과 점자의 내용이 다른 사이트 오류.
- 쌍이 맞는지 애매하면 **수집하지 않고 멈춘다**(`needs_review`). 의심스러운 쌍 하나가 빠진 쌍 하나보다 해롭다.
- **수집·파싱·가공 규칙은 모두 `docs/Rule/`의 규정집에 근거한다**(사용자 지시 2026-12-08). 아래 "규정 근거표"에 조항이 적힌 규칙만 쓰고, 새 규칙을 만들거나 애매한 상황을 판단할 때는 **반드시 규정집을 먼저 확인**한다. 사이트 표기·엔진 출력·추측만으로 정하지 않는다.
  - 판단과 보고에는 조항 번호를 적는다(예: `UEB 2.5.5`, `Nemeth Rule 4`).
  - 규정이 여러 방법을 허용하거나 규정에 없는 것(데이터 형식, 행 나누기 등)만 사용자에게 묻는다.
  - 사이트 점자가 규정과 분명히 어긋나 보이면 고치지 않고 `needs_review`로 보고한다(사이트 점자를 규정에 맞춰 바꾸는 것도 점자 생성이다).
  - 규정집 검색: `uv run python scripts/rule_text.py --book ueb|tech|tech2023|nemeth --grep "검색어"`(PDF 본문을 텍스트로 풀어 조항 문맥을 보여 준다. Nemeth 규정집의 점자는 ASCII 점자로 적혀 있다. 예: `_%` = `⠸⠩`).

### 규정 근거표 (규칙 ↔ 조항)
| 규칙 | 근거 조항 | 이 문서의 위치 |
|---|---|---|
| 비축약(grade 1) 점자에는 grade 1 기호를 쓰지 않아도 된다 | UEB 2.5.5 | 1장 "grade 1 생성 규칙" |
| 단독 글자 앞 grade 1 기호는 축약 단어로 잘못 읽히는 것을 막기 위한 것이다 | UEB 5.7.1, 2.6.1("standing alone") | 1장 "grade 1 생성 규칙" |
| grade 1 기호(글자·단어·구절·종료)는 축약 뜻과 헷갈릴 때 grade 1 모드를 연다. 사이트가 이 기호로 글자를 표시한 항목은 규칙 grade 1을 만들지 않는다 | UEB 5.1.1, 5.2~5.5, 5.7.1·5.7.2, 10.1.1, 10.9.1 | 1장 "grade 1 생성 규칙" |
| 단어 끝 groupsign `⠰⠑ ⠰⠛ ⠰⠇ ⠰⠝ ⠰⠎ ⠰⠞ ⠰⠽`는 grade 1 기호가 아니다 | UEB 10.8 | 1장 "grade 1 생성 규칙" |
| 숫자 기호가 grade 1 모드를 시작하고, 숫자 뒤 a~j 글자 앞에서 끝낸다 | UEB 5.2·5.6, 6.5 | 1장 "grade 1 생성 규칙" |
| 대문자 기호(글자·단어·구절) | UEB Section 8 | 1장 "grade 1 생성 규칙" |
| 문장부호(문장 끝 `⠲ ⠖ ⠦`, 따옴표 `⠦ ⠴`) | UEB Section 7 | 1장 "데이터 정제 규칙" |
| 서체 기호(굵게·기울임·밑줄) | UEB Section 9 | 1장 "영문은 실제 영어만" |
| 축약 | UEB Section 10 | 3장 "표" |
| 수식의 띄어쓰기는 원문(print) 띄어쓰기를 따른다. 보통 연산 기호는 붙이고 비교 기호는 띄운다 | UEB 11.2.2 | 1장 "수식 표기" |
| 수식 기호·기술 문서 | UEB Section 11, 기술 지침(2014, 2023 개정) | 1장 "수식 표기" |
| Nemeth 전환: `⠸⠩` 시작, `⠸⠱` 끝, `⠠⠄` 한 단어 전환 | Nemeth 2022 Rule 4, UEB Section 14 | 1장 "grade 1 생성 규칙", 3장 "본문 쌍 규칙" |
| 연산·비교 기호(`⠐⠖ ⠐⠤ ⠐⠦ ⠐⠌ ⠐⠶ ⠈⠣ ⠈⠜`)와 반복 기호(ditto `⠐⠂`)는 사이트 점자의 뜻을 따른다 | UEB 3.17, 3.12 | 1장 "grade 1 생성 규칙" |
| 숫자 안의 공백은 숫자 공백 `⠐`(+숫자)로 적는다 | UEB 6.6 | 3장 "본문 쌍 규칙" |
| 스크립트 서체 기호(`⠈` + `⠆`/`⠂`/`⠶`) | UEB 9.2 | 1장 "영문은 실제 영어만" |
| 사이트 오류 판단 예: "en"·"in" 글자열에는 groupsign `⠢`·`⠔`를 쓴다 | UEB 10.6.8 | 0장, 2장 "사용자 결정 반영" |

---

## 1. 산출물 규격 (고정, 임의 변경 금지)

### 파일 형식 (사용자 결정 2026-12-07)
| 항목 | 값 |
|---|---|
| 형식 | TSV (탭 구분). 따옴표 처리를 하지 않아(`csv.QUOTE_NONE`) 영문의 `"`가 원문 그대로 보인다 |
| 인코딩 | `utf-8-sig` (BOM 포함 UTF-8) |
| 줄바꿈 | 행 끝은 CRLF. **셀 안 문장 줄바꿈은 두 글자 `\n`으로 적는다**(한 행이 한 줄이다). 읽을 때 `\n` 뒤에 영문 소문자가 오면 TeX 명령(`\neq` `\notin` `\nu`)이고 줄바꿈이 아니다. 셀 안 줄바꿈은 문장 끝에만 있고 다음 문장은 대문자·숫자(점자는 점자 문자)로 시작하므로 겹치지 않는다(v3 2,493곳 확인). 읽기 코드는 `merge.py`의 `decode_cell` 하나를 쓴다 |
| 헤더 | 첫 행은 반드시 `Section	Print	Braille	Grade` |
| 파일 단위 | Unit 하나에 파일 하나: `outputs/4_th/{course}/Unit_{N}/Chapter{N}.tsv` (예: `outputs/4_th/UEB_Foundation/Unit_1/Chapter1.tsv`). 이전 차수 `outputs/1_st/`(v1, CSV), `outputs/2_nd/`(v2), `outputs/3_rd/`(v3)는 보존하고 덮어쓰지 않는다. 버전 폴더는 `paths.py`의 `OUTPUTS`·`INTERIM`·`RAW`가 정한다 |

저장 코드는 `engine_check.py`에 있다(셀에 탭이 있거나, 원래 값에 뒤에 소문자가 오지 않는 `\n` 두 글자가 있으면 줄바꿈과 헷갈리므로 오류로 멈춘다. `\neq` 같은 TeX 명령은 그대로 쓴다). 엑셀은 '데이터 → 텍스트/CSV에서 가져오기'로 연다.

### 열 정의 (4개 고정, 추가/삭제/순서 변경 금지)
| 열 | 내용 | 규칙 |
|---|---|---|
| `Section` | 데이터가 속한 단원/섹션 제목 | 사이트에 표시된 제목을 그대로 쓴다. 예: `Unit 1 The Braille Alphabet and Numbers [UEB § 1.1]`. 빈 값 금지 |
| `Print` | 영문 원문 | 사이트 원문 그대로 둔다. 대소문자, 구두점, 특수문자(`é`, `÷`, `π`, `…` 등)를 보존한다. 빈 값 금지 |
| `Braille` | 그 행의 `Grade`에 해당하는 유니코드 점자 | U+2800~U+28FF 문자만 쓴다. 띄어쓰기는 점자 공백 `⠀`(U+2800)이다. 빈 값 금지 |
| `Grade` | `2` 또는 `1` | `2` = 사이트 점자(축약이 있는 정자). `1` = 규칙으로 만든 비축약 점자(글자 하나하나를 풀어 쓴 형태) |

### Grade 행 규칙 (사용자 결정 2026-12-07)
- **사이트 점자의 grade를 항목마다 판별한다**(사용자 결정 2026-12-08). 축약이 있으면 grade 2다(UEB Section 10). engine-checker가 `engine_check.py`의 `classify`로 판별하고 근거를 `grade_basis`에 남긴다.
  - `engine_g1`: 사이트 점자 = 엔진 grade 1 결과 → **grade 1 행만** 둔다(사이트 점자, grade 2 행 없음). 예: `floor 18`. 단 규칙 grade 1 후보(`candidate`)가 있으면 그 후보도 사이트 점자와 같아야 한다(엔진 grade 1의 축약 오류 `They` → `⠠⠹⠑⠽` 대비, 사용자 결정 2026-12-08). 후보를 못 만드는 항목(수식 등)은 엔진 grade 1 일치만 본다.
  - `engine_g2`: 사이트 점자 = 엔진 grade 2 결과 → grade 2 행(사이트 점자) + 규칙으로 만든 grade 1 행(선별 기준 통과 시).
  - `rule_g1`: 엔진 grade 1과는 다르지만 규칙의 비축약 점자와 같음 → grade 1 행만 둔다. 예: 단독 글자 `b` ↔ `⠃`(grade 2라면 `⠰`가 필요하다 UEB 5.7.1, 비축약에는 없어도 된다 UEB 2.5.5). **엔진 grade 2와 같아도 `engine_g2`보다 먼저 본다**(사용자 결정 2026-12-09): 규칙 비축약과 같으면 축약이 없기 때문이다. 예: `‘` ↔ `⠠⠦`(엔진 grade 1은 `⠰⠠⠦`), `Room 24a`, `LHMDS`.
  - `undetermined`: 어느 쪽과도 다름 → grade 2 행으로 두고(사이트 점자가 정답) 판별 불가로 기록만 한다. 그 뒤 규칙 grade 1 행은 선별 기준대로.
  - `site_page`: 페이지가 비축약으로 표시됨(아래 `site_grade: 1`) → grade 1 행만.
  - `math_g2`: **수식 항목은 grade 2로 통일한다**(사용자 결정 2026-12-09). 수식 항목은 수식 표기가 있는 항목(`latex_status`가 `no_math`가 아님)이거나 Nemeth 전환 `⠸⠩`가 든 항목이다(`write.is_math_item`). 사이트 점자 grade 2 행만 두고(기호 표기·LaTeX 표기), 규칙 grade 1은 만들지 않는다(`g1_unsupported`). 위 판별보다 먼저 본다(`site_page`만 예외). 수식만 있는 항목은 축약이 생길 수 없어 점자가 grade 1과 같아도 grade 2로 적는다.
  - Nemeth 항목은 문장 부분(`⠸⠩ … ⠸⠱` 바깥)만으로 판별한다. 문장 부분이 없으면 `undetermined`.
- 그래서 **항목에 따라 grade 2 행이 없을 수 있다.** grade 2로 판별된 항목은 **grade 2 행 다음에 grade 1 행**이 오고, grade 1이 선별 기준(아래)을 통과하지 못하면 grade 2 행만 남는다. 수식이 든 항목은 이 묶음이 기호 표기, LaTeX 표기 순서로 두 번 나온다(아래 "수식 표기").
- 사이트 점자를 grade 1로 판별한 항목의 grade 1 행은 사이트 점자 그대로이고 `status: site`다(규칙 결과를 쓰지 않는다).
- 사이트 점자가 처음부터 비축약으로 표시된 페이지는 analyst가 plan에 `site_grade: 1`로 적고, 그 점자를 grade 1 행으로만 쓴다(grade 2 행은 사이트에 없으므로 만들지 않는다). 이 행은 사이트 점자이므로 grade 2 행처럼 **엔진과 달라도 그대로 두고**(`grade1_status: site`) 수치만 기록한다.
- grade 2 행이 정책으로 빠진 항목은 grade 1 행도 만들지 않는다.
- **grade 2는 같은 항목의 grade 1보다 항상 짧다**(사용자 규칙 2026-12-09): grade 2는 축약을 쓰기 때문이다(UEB Section 10). 칸 수(`⠀`·줄바꿈 제외)를 비교하고, grade 2 행이 grade 1 행보다 짧지 않은 항목은 사이트 오류(영문에 없는 글, 다른 철자, 축약 없는 배치)로 보고 그 항목(지문은 그 문장)을 뺀다. 병합본 검증 `D10`이 확인한다.
- **grade 2 행은 엔진과 달라도 그대로 둔다**(판별은 행을 grade 1로 옮길지만 정하고, 점자는 바꾸지 않는다). 사이트 점자가 정답이고, 엔진 비교는 기록만 한다.

### grade 1 생성 규칙 (`grade1.py`)
- **대응표는 고정이며 출처는 사이트 데이터와 규정집뿐이다**: 알파벳 a~z와 숫자는 Foundation Unit 1에서 수집한 쌍, 대문자 기호(`⠠` 글자, `⠠⠠` 단어, `⠠⠠⠠ … ⠠⠄` 구절)·숫자 기호 `⠼`·grade 1 기호 `⠰`·문장부호는 사이트 해당 단원의 쌍과 `docs/Rule/Rules-of-Unified-English-Braille-2024.pdf`. 대응표의 글자마다 출처를 주석으로 단다.
- 단어 사이는 `⠀`, 글자는 한 글자씩 바꾸고 **축약은 쓰지 않는다**. 숫자는 앞에 `⠼`, 숫자 안의 `,` `.`은 `⠂` `⠲`, 숫자 바로 뒤의 a~j 글자 앞에는 `⠰`(UEB 6.5). Print의 셀 안 `\n`은 줄마다 따로 바꾸고 같은 자리에 `\n`을 둔다.
- **단독 글자 앞에는 grade 1 기호 `⠰`를 붙이지 않는다**(사용자 위임 결정 2026-12-08, UEB 2.5.5). 이 기호는 축약 점자에서 글자가 축약 단어로 읽히는 것을 막는 것인데(UEB 5.7.1), 비축약 점자에는 축약이 없어 헷갈릴 일이 없다. 예: `f` → `⠋`, `the letters l m n o p` → `…⠇⠀⠍⠀⠝⠀⠕⠀⠏`.
  - 엔진은 항목 전체가 글자 하나일 때만 `⠰`를 붙이고(`f` → `⠰⠋`) 문장 안의 단독 글자에는 붙이지 않는다. 일관된 규칙이 아니므로 엔진에 맞추지 않는다. 글자 하나짜리 항목은 엔진과 달라 grade 1 행이 빠진다(`g1_engine_mismatch`).
- 대응표에 없는 글자(TeX 수식, 서체 태그 `<b>` `<i>` `<u>`, 특수 기호 등)가 하나라도 있으면 grade 1을 만들지 않는다(`g1_unsupported`). 추측해서 채우지 않는다.
- **사이트가 grade 1 기호로 글자를 표시한 항목은 규칙 grade 1을 만들지 않는다**(사용자 결정 2026-12-09, Foundation 8). 사이트 점자의 grade 1 기호(UEB 5.2 글자 `⠰`, 5.3 단어 `⠰⠰`, 5.4 구절 `⠰⠰⠰`, 5.5 종료 `⠰⠄`) 수가 후보와 다르면 `g1_unsupported`다(`write.grade1_indicators`). 예: `a. b. c.` ↔ `⠁⠲⠀⠰⠃⠲⠀⠰⠉⠲`, `I spell it C-h-a-r-l-i-e` ↔ `…⠰⠰⠠⠉⠤…`, `X marks the spot.` ↔ `⠰⠠⠭…`. 이 기호는 "이 글자(글자열)를 축약이 아니라 글자로 읽으라"는 표시이고(UEB 5.1.1, 5.7.1 wordsign·5.7.2 shortform과 구분), 그 항목이 보여 주는 내용이다. 비축약 점자는 기호 없이 써도 되지만(UEB 2.5.5 "may be employed without") 그렇게 옮기면 사이트가 표시한 뜻이 사라진다. 단어 안에서 글자 뒤에 오는 `⠰⠑ ⠰⠛ ⠰⠇ ⠰⠝ ⠰⠎ ⠰⠞ ⠰⠽`는 단어 끝 groupsign(UEB 10.8)이라 세지 않고, 숫자 뒤 a~j 앞의 `⠰`(UEB 6.5)는 후보에도 있어 개수가 같다(`Room 24a`). 같은 이유로 이런 사이트 점자는 엔진 grade 1과 같아도 grade 1로 판별하지 않는다(`m-CPBA` ↔ `⠰⠍⠤…`은 grade 2).
- **사이트 점자의 기호 뜻과 다르게 옮긴 후보는 만들지 않는다**(사용자 결정 2026-12-08, `write.py`의 `OPERATION_SIGNS`): 사이트 점자와 후보에서 연산·비교 기호(UEB 3.17: `⠐⠖ ⠐⠤ ⠐⠦ ⠐⠌ ⠐⠶ ⠈⠣ ⠈⠜`)나 반복 기호 `⠐⠂`(UEB 3.12)의 개수가 하나라도 다르면 `g1_unsupported`다. 예: `10-2`의 빼기 `⠐⠤`를 붙임표 `⠤`로, `100x52`의 곱하기 `⠐⠦`를 글자 `x`로, `2. phone "`의 반복 기호 `⠐⠂`를 따옴표 `⠦`로 옮긴 후보. 엔진과 같아도 넣지 않는다.
- **Nemeth**: Nemeth 2022 Rule 4에 따라 `⠸⠩`(Opening Nemeth Code indicator)와 `⠸⠱`(Nemeth Code terminator) **사이가 수식(Nemeth) 부분**이고, 그 **바깥이 문장(UEB) 부분**이다. 단어 하나만 Nemeth로 바꾸는 `⠠⠄`(single-word switch indicator)도 있다. 문장 부분만 위 규칙으로 만들고, 수식 부분은 사이트 점자를 그대로 잇는다. 영문과 점자를 문장·수식 부분으로 확실히 나눌 수 없으면(전환 기호가 없는 순수 수식 등) 만들지 않는다(`g1_unsplittable`).
- Nemeth의 영문 쪽 나누기: parsed의 내부 수식 표지 `$…$`(3장 "수식 관련 추가 규칙") 하나가 점자의 `⠸⠩ … ⠸⠱` 한 구간에 대응한다. 수식 표지 수와 전환 구간 수가 다르면 `g1_unsplittable`.
- **선별 기준**: 규칙 결과가 엔진 `UEBConverter().text_to_braille(print, grade=1)`(일반 공백은 `⠀`로 바꿈)과 **완전히 같을 때만** grade 1 행을 넣는다. Nemeth는 문장 부분마다 따로 엔진에 넣어 모두 같아야 한다. 다르면 넣지 않고 `g1_engine_mismatch`로 기록한다.
- 엔진의 grade 1 결과에는 오류도 있다(예: `They` → `⠠⠹⠑⠽`처럼 축약 `th`를 씀). 이런 항목은 선별에서 빠질 뿐이고, 규칙을 엔진에 맞춰 고치지 않는다. 규칙을 바꾸려면 규정 조항을 근거로 사용자 확인을 받는다.

### 데이터 정제 규칙
- `Braille` 안의 탭과 일반 공백은 오류로 본다. 점자 공백 `⠀` 바로 옆의 일반 공백은 HTML 줄바꿈이 접힌 것이라 지우고(`⠀⠀` 방지), 나머지는 `⠀`로 바꾼다.
- 모든 셀의 앞뒤 공백을 지운다. `Braille` 셀 앞뒤의 점자 공백 `⠀`(들여쓰기)도 지운다. 문장 안의 `⠀`(같음표를 윗줄 단어 아래에 맞춘 연속 공백 포함)은 사이트 값 그대로 둔다.
- **문장 단위 행 나누기**(사용자 결정 2026-12-09): 한 항목에 문장이 두 개 이상 있으면 **문장이 끝나는 곳마다 행을 나눈다**(셀 안 줄바꿈 `\n`을 쓰지 않는다). 나뉜 행은 `processed.jsonl`의 `split`이 `split`이다. 나누는 위치는 아래 기준이다.
  - 기준은 **문장의 끝**이다. HTML 줄바꿈이나 화면 폭 때문에 줄이 바뀐 것으로는 나누지 않는다.
  - 문장 끝: 영문 단어가 `.` `!` `?`(뒤에 닫는 따옴표나 괄호가 붙을 수 있음)로 끝나고, 다음 단어가 대문자나 숫자로 시작하는 곳이다. `Mr.` `Dr.` `e.g.` 같은 약어와 한 글자 이니셜은 문장 끝이 아니다.
  - **한 단어짜리 문장은 따로 떼지 않는다**(`Hey!`, `Wow!`, `P.S.`). 뒤 문장에 붙이고, 마지막 조각이면 앞 문장에 붙인다. 예: `Hey! The score is a tie!`는 한 줄, `…saw the recipe. P.S. He also sold…`는 `…saw the recipe.` / `P.S. He also sold…`.
  - 점자는 **점자 쪽의 문장 끝으로** 나눈다(`sentences.py`). 점자 문장 끝은 단어가 `⠲`(.) `⠖`(!) `⠦`(?)로 끝나고(뒤에 `⠠⠄`, `⠴`가 붙을 수 있음), 다음 단어가 `⠠`나 `⠼`로 시작하는 곳이다. 다음 단어 앞의 여는 따옴표·괄호·아포스트로피 `⠄`(`'Twas`, UEB 7.5)는 건너뛰고 보며, `⠠⠤`(dash UEB 7.2)의 `⠠`는 대문자 기호가 아니다. 더하기 `⠐⠖`·곱하기 `⠐⠦`(UEB 3.17)와 wordsign `⠠⠦`(His, UEB 10.1)는 문장 끝이 아니다(2026-12-09). 마지막 조각이 쌍점·쉼표·대시로 끝나도(`…directions:`) 나눈다
    - 1순위: 영문과 점자의 문장 끝 개수와 종류가 순서대로 모두 같을 때 짝지어 나눈다.
    - 2순위: 단어 수가 같으면 같은 단어 위치에서 나누고, 나눈 자리의 점자가 문장부호로 끝나는지 확인한다.
    - 둘 다 안 되면 나누지 않고 사용자에게 확인한다(writer `NEEDS_USER`). 점자를 고쳐서 맞추지 않는다. 사이트 점자의 문장 사이 공백이 빠진 경우(`⠐⠜⠲⠠⠭`)도 이렇게 멈춘다.
  - 나뉜 `Print`와 `Braille`의 문장 수는 항상 같아야 한다.
- **지문은 문장 하나를 한 행으로 쓴다**(v4, 사용자 결정 2026-12-07): `reading`, `assessment` 유형도 위처럼 문단을 문장마다 나눠 **행을 나누되**, 아래 지문 기준을 따른다.
  - 나누는 위치는 영문과 점자의 문장 끝(UEB Section 7의 `⠲ ⠖ ⠦`) 개수와 종류가 순서대로 모두 같을 때만 정한다(1순위). 2순위(단어 위치)는 지문에 쓰지 않는다.
  - 1순위가 안 되는 문단은 **나누지 않고 문단 전체를 한 행**으로 둔다(사용자 위임 결정 2026-12-08). 셀 안 `\n`도 넣지 않는다. 쌍 자체는 사이트가 확인한 것이므로 맞고, 잘못 나눈 문장 쌍이 생기지 않는다. `sentence_check.jsonl`에 `split: "unsplit"`으로 남겨 보고서 2에서 따로 센다(v3 기준 1,320문단 중 8개).
  - 나눈 문장과 나누지 않은 문단 모두 엔진 비교 수치를 남긴다(5장 보고서 2).
- **여닫는 큰따옴표를 구분한다**(사용자 결정 2026-12-09, UEB 7.6): 영문의 곧은 따옴표 `"`를 자리에 따라 여는 `“`(U+201C)·닫는 `”`(U+201D)로 적는다(`write.directional_quotes`, 정제 사유 `directional_quotes`). 여는 따옴표는 공백·여는 괄호·대시 뒤에서 글자 앞, 닫는 따옴표는 글자 뒤에서 공백·문장부호 앞이고, 여닫음이 차례로 번갈아 짝이 모두 맞을 때만 바꾼다. 점자는 바꾸지 않는다(사이트 점자 `⠦ ⠴`가 이미 여닫음을 구분한다). 그대로 `"`로 두는 것: 인치 표시(`6'4"`), 반복 기호 `⠐⠂` 항목(UEB 3.12), 방향 없는 따옴표 `⠠⠶` 항목, 짝이 맞지 않거나 자리로 정할 수 없는 항목(추측하지 않는다). 지문 문단에서 사이트 오류 문장을 뺀 경우(`exclude_sentences`)는 남은 문장들로 짝을 다시 센다(사용자 결정 2026-12-09, Foundation 11 `Shawna…`, `write.requote`).
  - **작은따옴표도 같다**(사용자 결정 2026-12-09, UEB 7.6): 곧은 `'`를 여는 `‘`(U+2018)·닫는 `’`(U+2019)로 적는다(`write.directional_single_quotes`). 단어 안의 `'`(`Frost's`, `don't`)는 아포스트로피(`⠄`)라 그대로 둔다. 단어 앞뒤의 `'`는 자리로 방향을 정하고, 여닫음이 번갈아 짝이 모두 맞고 그 수가 점자의 여는 `⠠⠦`(뒤에 같은 단어가 이어짐)·닫는 `⠠⠴`(앞에 같은 단어가 있음) 수와 같을 때만 바꾼다(혼자 쓴 `⠠⠦` His·`⠠⠴` Was와 구분). 복수 소유격(`parents'`), 생략(`'em`), 피트 표시(`5' 6"`)는 `'` 그대로다. grade 1 대응표: `‘` → `⠠⠦`, 단어 끝 `’` → `⠠⠴`.
- 중복 행은 임의로 삭제하지 않는다. 발견하면 보고만 한다(Unit TSV와 병합본까지. 학습 데이터셋 정제는 6장 기준으로 중복을 지운다).
- 문장 안 연속 점자 공백은 Unit TSV와 병합본에서는 사이트 값 그대로이고, 학습 데이터셋 정제에서 한 칸으로 줄인다(6장).

### 정답 예시 (few-shot) — 산출물은 반드시 이 형태로만 만든다
파일을 텍스트로 열었을 때 보이는 그대로다(칸 사이는 탭). **이 밖의 것은 추가하지 않는다.**
```tsv
Section	Print	Braille	Grade
Unit 1 The Braille Alphabet and Numbers [UEB § 1.1]	welcome	⠺⠑⠇⠉⠕⠍⠑	1
Unit 1 The Braille Alphabet and Numbers [UEB § 1.1]	floor 18	⠋⠇⠕⠕⠗⠀⠼⠁⠓	1
Unit 3 Practice	Can you call me?	⠠⠉⠀⠽⠀⠉⠁⠇⠇⠀⠍⠑⠦	2
Unit 3 Practice	Can you call me?	⠠⠉⠁⠝⠀⠽⠕⠥⠀⠉⠁⠇⠇⠀⠍⠑⠦	1
Unit 3 Practice	I will wait for you.	⠠⠊⠀⠺⠀⠺⠁⠊⠞⠀⠿⠀⠽⠲	2
Unit 3 Practice	I will wait for you.	⠠⠊⠀⠺⠊⠇⠇⠀⠺⠁⠊⠞⠀⠋⠕⠗⠀⠽⠕⠥⠲	1
Unit 5 More Single-Cell Punctuation [UEB § 7.4]	“Hey, that is not fair!” he yelled.	⠦⠠⠓⠑⠽⠂⠀⠞⠀⠊⠎⠀⠝⠀⠋⠁⠊⠗⠖⠴⠀⠓⠑⠀⠽⠑⠇⠇⠫⠲	2
Unit 4 Signs of Operation and Comparison Practice	9÷3 = 3	⠼⠊⠐⠌⠼⠉⠀⠐⠶⠀⠼⠉	2
Unit 4 Signs of Operation and Comparison Practice	$9\div3 = 3$	⠼⠊⠐⠌⠼⠉⠀⠐⠶⠀⠼⠉	2
```
- `welcome`·`floor 18`은 사이트 점자가 엔진 grade 1과 같아(`engine_g1`, 1장 "Grade 행 규칙") grade 2 행 없이 사이트 점자 grade 1 행만 있다. `Can you call me?`·`I will wait for you.`(사이트에서는 한 항목이고 문장마다 행을 나눴다)와 `“Hey…”`는 축약이 있어(`engine_g2`) grade 2 행이 먼저 온다.
- 규칙으로 만든 grade 1 행의 점자는 **형태를 보여 주는 예**다. 실제 값은 `grade1.py`가 만들고 엔진과 같을 때만 들어간다. `“Hey…”` 예처럼 grade 1이 기준을 통과하지 못한 항목은 grade 2 행만 있다.
- 마지막 두 행은 수식 항목이다(v3 Foundation Unit 4 실제 행). 같은 사이트 점자에 기호 표기 행과 LaTeX 표기 행이 둘 다 있다. 수식 항목은 grade 2로 통일하므로(`math_g2`, 사용자 결정 2026-12-09) 기호 표기 grade 2 → LaTeX 표기 grade 2 두 행이다.
- 한 행은 문장 하나다(한 단어짜리 문장은 이웃 문장에 붙인다). Section은 그 항목이 나온 페이지의 제목이다.
- 행 순서는 사이트에 나오는 순서 그대로다(Unit 안에서 페이지를 따라간 순서).
- 아래 두 항목은 나누지 않고 한 줄 그대로 둔다: `Hey! The score is a tie!`(한 단어 감탄사), `Mr. Goodman paid your bill.`(약어).

### 참고 파일 (`sample/` 폴더, 읽기 전용)
- `sample/Chapter1.csv`: 예전 CSV 규격으로 만든 Unit 1 정답 예시다. 형식(쉼표·따옴표)은 지금 규격과 다르지만 **값**(영문·점자·Section)은 기준이다. 테스트가 값으로 비교한다.
- `sample/예상 산출물.csv`: 사용자가 손으로 만든 초기 예시다. Section 이름을 대략 파악하는 데만 쓴다. Section 번호 오류, 빈 Section, Braille 속 탭·공백, 제각각인 여러 줄 형식이 있으니 따라 하지 않는다.
- `sample/` 안의 파일은 **수정, 이동, 삭제하지 않는다.**

### 금지 사항
- **점자를 직접 생성하지 않는다.** grade 2 행의 `Braille` 값은 반드시 웹사이트에서 수집한 값이어야 한다. grade 1 행은 `grade1.py`의 고정 규칙으로만 만든다(0장 예외).
- 수집한 `Print` 원문을 고치지 않는다(맞춤법 교정, 대소문자 변경 등 금지). 이 문서가 정한 표시 정리(축약 괄호, 낭독 표시, 수식 표기)만 한다.

### 수식 표기 (사용자 결정 2026-12-07, 모든 과정 공통)
수식이 든 항목은 영문을 **기호 표기**와 **LaTeX 표기** 두 가지로 모두 담는다(v4, 아래 "LaTeX 표기"). `Braille`는 두 표기 모두 사이트의 점자 그대로다.

#### 기호 표기 (v3 규칙 그대로)
기호 표기 행에는 수식 구분자 `$…$`를 쓰지 않는다.
- **평문 수식은 사이트 글자 그대로 둔다**: HTML에 일반 문자로 적힌 수식은 바꾸지 않는다. 예: `3+3+3 < 10`, `9÷3 = 3`, `1¼ cups`, `C = 2πr`, `It is 90° outside.`, `100x52`, `Pages 12-15`. 통화 `$`도 원문 그대로(`$5.00`).
- **글자가 없는 수식(MathML 그림 수식, HTML 첨자)만 TeX 본문으로 쓴다.** 출처는 `<annotation encoding="application/x-tex">`의 원저자 TeX이고, 없으면 3장 "수식 관련 추가 규칙"의 고정 규칙으로 MathML 구조를 바꾼다.
  - **기호는 문자로 쓴다**: 기호 하나에 해당하는 명령은 그 문자로 바꾼다. `\times`→`×`, `\div`→`÷`, `\cdot`→`·`, `\pm`→`±`, `\leq`→`≤`, `\neq`→`≠`, `\approx`→`≈`, `\infty`→`∞`, `\pi`→`π`, `^\circ`→`°`, `\angle`→`∠`, `\triangle`→`△`, `\bigcirc`→`◯`, `\cup`→`∪`, `\rightarrow`→`→`, `\lbrack`→`[` 등(`write.py`의 `TEX_CHARS`). 명령 뒤 구분용 공백은 지우고(`7\cdot 8`→`7·8`), 원문에서 앞뒤로 띄어 있던 자리는 띄어쓰기를 살린다(`A ∪ B`).
  - **첨자는 유니코드 첨자 문자로 쓴다**: 첨자 내용이 모두 바꿀 수 있는 글자일 때만 바꾼다(위첨자 `0-9 + - = ( ) n i`, 아래첨자 `0-9 + - = ( )`). 예: `9²`, `H₂O`, `C₆H₁₂O₆`, `Fe²⁺`, `πr²`. 바꿀 수 없으면(`x^{2+y}`, 중첩 첨자) TeX 그대로 둔다.
  - **프라임은 유니코드 `′ ″ ‴`로 쓴다**(사용자 결정 2026-12-09): 수식 항목의 `A^{'}`·`B^{''}`(MathML), 원저자 TeX의 `fʺ`, 글자 바로 뒤 ASCII `'`(`a' ∥ b`, 점자에 프라임 UEB `⠶`(3.15)·Nemeth `⠄`가 있을 때)를 `A′` `B″` `f″` `a′`로 쓴다(`write.primes`). LaTeX 표기는 표준 꼴 `A'` `B''`이다(`^{'}`는 위첨자가 겹친다). 숫자 뒤 피트·인치(`5' 6"`)와 소유격은 그대로다.
  - **구조는 TeX 그대로 둔다**: 분수·근호·윗줄 같은 구조(`\frac{1}{2}`, `\sqrt{x}`, `\overline{x}`)는 그대로다. 원문에 없는 다른 표기를 새로 만들지 않는다. 예: `x = \frac{- b ± \sqrt{b² - 4ac}}{2a}`.
  - **화면에 보이지 않는 TeX 표시는 걷어 낸다**(사용자 요청 2026-12-09 "영문에서 부자연스러운 문장", `write.tidy_symbol_tex`, 기호 표기만): 공백 명령 `\ `은 공백(연속 공백은 하나로), `\left(`·`\right)`는 괄호, `\mathrm{Δ}`는 글자, 함수 이름 `\log` `\sin` `\cos` `\tan` `\ln` 등은 이름 그대로, 첨자 앞 묶음 중괄호(`{log }₂16`, `{(ab)}ⁿ`)는 지운다. 예: `log₂16`, `a² + b² = c²`, `[5, ∞)`, `(ab)ⁿ=aⁿbⁿ`. LaTeX 표기 행은 원저자 TeX 그대로다.
  - 원저자 TeX 안의 연속 공백은 텍스트 추출 규칙대로 하나로 접는다(렌더링과 뜻이 같다). TeX 맨 앞·맨 끝의 공백 명령(`\ `)은 지운다.
- **공간 배치 수식**(세로셈, 나눗셈 배치, 그래프)은 영문 쌍이 없는 점자 줄 블록이므로 수집하지 않는다. 새로 만들지 않는다.

#### LaTeX 표기 (v4, 사용자 결정 2026-12-07)
수식 부분을 LaTeX 명령으로 쓰고 **`$…$`로 감싼다**. 문장 부분은 기호 표기와 같다. 열은 4개 그대로다. 통화 `$`가 든 기호 표기 행도 있으므로, 행이 어느 표기인지는 `$` 유무가 아니라 `engine_check.jsonl`의 `notation`으로 판단한다.

| 출처 | 기호 표기 | LaTeX 표기 |
|---|---|---|
| 평문 | `9÷3 = 3` | `$9\div3 = 3$` |
| 평문 | `It is 90° outside.` | `It is $90^\circ$ outside.` |
| 평문 | `1¼ cups` | `$1\frac{1}{4}$ cups` |
| 평문 | `C = 2πr` | `$C = 2\pi r$` |
| HTML 첨자 | `H₂O` | `$H_{2}O$` |
| MathML(원저자 TeX `7\cdot 8`) | `7·8` | `$7\cdot 8$` |

- **띄어쓰기는 원문(print) 띄어쓰기를 따른다**(UEB 11.2.2, 사용자 위임 결정 2026-12-08). LaTeX 표기에 원문에 없는 공백을 넣지 않는다. 명령 뒤에 글자가 바로 오면 TeX 문법상 필요한 공백 하나만 둔다(`2\pi r`). 이 공백은 출력되지 않으므로 원문 띄어쓰기를 바꾸지 않는다.
- **만드는 방법**:
  - MathML(원저자 TeX 주석 있음): 원저자 TeX를 기호로 바꾸기 **전** 값 그대로 쓴다(연속 공백 접기, 맨 앞·맨 끝 `\ ` 지우기만 한다). parsed.jsonl의 내부 수식 표지 `$…$` 안의 값이 이것이다.
  - MathML(주석 없음): 3장 `mathml_to_tex` 결과 그대로.
  - HTML 첨자: 첨자가 붙은 낱말 전체를 수식 부분으로 본다(3장). `9<sup>2</sup>` → `$9^{2}$`, `H<sub>2</sub>O` → `$H_{2}O$`.
  - 평문 수식: 사이트 글자에 **LaTeX 역대응표**를 적용한다. 역대응표는 기호 하나에 명령 하나만 둔다(`write.py`의 `TEX_CHARS`는 여러 명령이 한 기호로 모이므로 그대로 뒤집을 수 없다): `÷ \div`, `× \times`, `· \cdot`, `± \pm`, `≤ \leq`, `≥ \geq`, `≠ \neq`, `≈ \approx`, `∞ \infty`, `π \pi`, `° ^\circ`, `∠ \angle`, `△ \triangle`, `◯ \bigcirc`, `∪ \cup`, `∩ \cap`, `→ \rightarrow`, `− -`, 첨자 문자(`²` → `^{2}`, `₂` → `_{2}`), 분수 문자(`¼` → `\frac{1}{4}`, `½`, `¾`). `[` `…`처럼 평문에서도 쓰는 글자는 바꾸지 않는다. 수식 부분에 역대응표에 없는 기호가 있으면 LaTeX 행을 만들지 않는다(`latex_unsupported`).
  - **역대응표 추가**(사용자 요청 2026-12-09, 수식인데 LaTeX 행이 없던 항목): 관계·집합·기하 기호와 그리스 문자에 표준 LaTeX 명령 하나씩(`∙ \cdot`, `∓ \mp`, `≅ \cong`, `∥ \parallel`, `⊥`·`⟂ \perp`, `∈ \in`, `∉ \notin`, `⊂ \subset`, `∴ \therefore`, `← \leftarrow`, `↔ \leftrightarrow`, `□ \square`, `α \alpha` 등, `write.LATEX_REV`). 근호 `√`는 뒤 숫자·글자 묶음을 `\sqrt{…}`로(`√144` → `\sqrt{144}`), 혼자면 `\surd`. 수식 안 줄임표 `…`는 `\ldots`, 빈칸 `_`는 `\_`. 관계 기호도 양쪽 피연산자를 한 수식으로 잇고(`∠L ≅ ∠M` → `$\angle L \cong \angle M$`), `∠ M`처럼 띄어 쓴 앞 기호는 뒤 낱말까지 수식이다. 기호 하나뿐인 항목(`=`, `∥`, `α`)도 `$…$`로 쓴다. `¢`는 통화라 수식이 아니다.
  - **`$…$` 안은 표준 LaTeX만**(검증 2026-12-09): 원저자 TeX에 남은 유니코드 기호도 표준 명령으로 바꾼다(`◯` → `\bigcirc`, `fʺ` → `f''`, 결합 작살 `⃑` → `\rightharpoonup`). 표준 명령이 없는 문자(`ṃ`)가 있으면 LaTeX 행을 만들지 않는다. 평문의 중괄호는 집합이라 `\{ \}`로 쓰고 짝이 맞아야 한다. 원저자 TeX의 빈 칸 `\frac{}{5}`·`\sqrt{}`(빈칸 문제)는 그대로 둔다.
  - **사이트 점자가 확인한 연산 기호**(UEB 3.17): 점자에 `⠐⠤`(minus)가 있으면 숫자 사이 `-`를, `⠐⠦`(multiplication)가 있으면 숫자 사이 `x`를 연산 기호로 본다(`10-2` → `$10-2$`, `100x52` → `$100\times 52$`). 점자가 확인하지 않으면 붙임표·글자다(`Pages 12-15`).
- **수식 부분의 범위**: MathML은 그 요소 하나, HTML 첨자는 첨자가 붙은 낱말 전체다. 평문은 **수식 기호**(대응표의 기호, 첨자 문자, 분수 문자, 숫자·글자 사이의 `+ = < >`)가 든 낱말과 그 사이를 잇는 숫자·변수·연산자 낱말을 하나로 묶는다. 끝에 붙은 문장부호(`.` `,` `?`)는 `$` 밖에 둔다.
- **LaTeX 행이 없는 항목**:
  - 수식 기호가 없는 항목: `floor 18`, `Pages 12-15`(점자가 붙임표 `⠤`), 점자가 곱하기 `⠐⠦`로 확인하지 않은 `x`.
  - 수식과 통화 `$`가 함께 든 항목(`$5.00 × 3`): `$` 구분자와 헷갈린다(`latex_currency_conflict`). 수식 없이 통화만 있는 항목(`$500 prize`)은 수식 기호가 없는 항목이므로 `no_math`다.
  - 범위를 확실히 정할 수 없는 항목. 추측하지 않는다.
- **행 순서**: 기호 표기 grade 2 → 기호 표기 grade 1 → LaTeX 표기 grade 2 → LaTeX 표기 grade 1. grade 1은 기호 표기로 만들고 선별하며, LaTeX 표기 grade 1 행은 기호 표기 grade 1이 선별되었을 때만 같은 점자로 둔다(`status: kept_from_symbol`, 엔진 비교 수치는 기록만 한다).
- `site_grade: 1` 페이지의 수식 항목은 기호 표기 grade 1(`status: site`) → LaTeX 표기 grade 1(`status: kept_from_symbol`, 같은 사이트 점자) 순서다(grade 2 행 없음).
- 엔진으로 LaTeX 표기를 비교할 때는 `UEBConverter().text_to_braille(text, math_mode="ueb_technical")`를 쓴다. 이 옵션이 없으면 엔진이 `$`를 통화 기호로 바꾼다. Nemeth 항목은 `NemethConverter().convert`에 `$` 안의 TeX를 넣는다.

### 영문은 실제 영어만 (사용자 결정 2026-12-04, 12-07)
`Print`에는 실제 영단어와 영문만 들어간다. 점자 학습용으로 사이트가 덧붙인 표시는 빼거나 쓰지 않는다. **영문의 기호가 같은 행 점자에도 있으면 내용이고, 점자에 없으면 학습용 표시다.**
- 괄호 `()`, 대괄호 `[]`, 중괄호 `{}`는 대부분 실제 의미라 그대로 둔다. 예: `2(2+6)`, `buenos dias [good day]`, `{2, 4, 6, 8, 10}`, `iron(II)`, `f(x)`.
- **축약 위치 괄호만 지운다**: 축약되는 글자를 보여 주려고 단어 안에 넣은 소괄호이며 점자에 괄호 기호(UEB `⠐⠣ ⠐⠜`)가 없다. `(ch)ur(ch)` → `church`, `p(ar)k(ed)` → `parked`(`contraction_marks_removed`). 점자에 괄호 기호가 있거나 Nemeth 과정이면 지우지 않는다.
- **받아쓰기 낭독 표시를 지운다**: `dictation` Text Version의 `(comma)` 같은 표시는 점자에 괄호 기호가 없으면 앞 공백과 함께 지운다(`dictation_cue_removed`). 영문 `(` 수와 점자 `⠐⠣` 수가 같으면 모두 실제 괄호라 그대로 둔다(`for the Blind (APH) offers`). 영문 괄호가 더 많으면 사용자에게 확인한다.
- **약자 설명 줄은 영문으로 쓰지 않는다**: "실제 문장 → 약자 설명 줄(`The fst grade chn…`) → 점자" 순서면 **첫째 줄(실제 문장)과 셋째 줄(점자)을 쌍으로 쓴다**(사용자 확인 2026-12-09, 사이트 전체 11곳). 약자 표기인지 확정할 수 없으면 그 쌍을 버린다. 글자 순서로 확인되지 않는 약자(`xs` ↔ `its`)는 같은 페이지 shortform 표(`Word | Short Form | Braille`)가 그 짝을 보여 줄 때만 약자로 본다(사용자 요청 2026-12-09, Foundation 6b, UEB 10.9, `pages.shortform_map`).
- **서체는 태그로 표시한다**: 같은 행 점자에 서체 기호(UEB 굵게 `⠘`, 기울임 `⠨`, 밑줄 `⠸` + 글자 `⠆`/단어 `⠂`/구절 `⠶`)가 있으면 사이트 HTML의 서체 태그를 영문에 `<b>…</b>`, `<i>…</i>`, `<u>…</u>`로 남긴다. 점자에 그 서체 기호가 없으면 태그를 버린다(사이트의 강조용 굵은 글씨). 예: `<b>W</b>ee <b>W</b>illy` ↔ `⠘⠆⠠⠺⠑⠑⠀⠘⠆⠠⠺⠊⠇⠇⠽`, `Mom's cookies are the <u>best!</u>` ↔ `…⠸⠂⠃⠑⠌⠖`.
  - Nemeth 서체 기호(굵게 `⠸⠰` 글자·`⠸⠼` 숫자, 기울임 `⠨⠰`·`⠨⠼`, 여러 단어 굵게 `⠠⠄⠸ … ⠸⠠⠄`·기울임 `⠠⠄⠨ … ⠨⠠⠄`, Nemeth 2022 2장 서체 표)도 같다: `1<b>7</b>8` ↔ `⠼⠂⠸⠼⠶⠼⠦`, `<i>a</i>` ↔ `⠨⠰⠁`. 점자의 Nemeth 서체 기호 수(`⠨⠼`는 `#` 기호이기도 해서 영문의 `#` 수만큼 뺀다)와 영문 태그 수가 다르면 서체를 다 나타낼 수 없으므로 쌍을 버린다(사이트 강조 `span.brlemphasis` 등).
  - 밑줄 `<u>`가 있는데 점자에 UEB 밑줄 기호가 없으면(Nemeth 15 `5<u>89</u>` ↔ 밑줄 수식 기호) 영문에 나타낼 수 없으므로 쌍을 버린다.
  - 점자에 스크립트 서체 기호(UEB 9.2: `⠈` + 글자 `⠆`·단어 `⠂`·구절 `⠶`)가 있으면 `<b>` `<i>` `<u>`로 나타낼 수 없으므로 쌍을 버린다(사용자 결정 2026-12-08, Foundation practice/13). 수식의 `\mathbb`·`\mathcal` 명령은 영문에 나타난 것으로 본다.
  - 객관식(3장)의 영문 legend에도 본문과 같은 서체 규칙을 적용한다(태그를 남기거나 버리고, 나타낼 수 없으면 그 문항을 버린다).
- **Nemeth 전환 설명 표시를 지운다**: 영문의 `(code switch)`는 점자 전환 기호 `⠸⠩`·`⠸⠱`를 설명한 학습용 표시라 지운다(`code_switch_note_removed`).
- **단어 하나짜리 항목**: 점자 칸 수와 관계없이 수집한다(사용자 결정 2026-12-09, 이전의 1칸 제외 규칙 `excluded_single_cell_word`는 없앴다). 영단어 하나 ↔ 점자 1칸(`you`↔`⠽`, `but`↔`⠃`)은 단독 wordsign(UEB 10.1~10.3)이라 grade 2 행이 되고(`classify`가 판별, 병합본 검증 D7), 규칙 grade 1(`⠽⠕⠥`)은 엔진과 같을 때만 따로 들어간다.
- **축약 글자 묶음은 수집하지 않는다**: 단어가 아닌 글자 묶음(`ch`, `ance`, `ound`)과 그 표는 수집하지 않는다(3장 "표"). 단독 단어로 쓰이는 wordsign·shortform 단어 표(Foundation 2 #0 `but`↔`⠃`, 3a #0 `and`↔`⠯`, 5b `about`↔`⠁⠃` 등 3장 "wordsign 단어 표")는 `--word-table`로 지정해 수집한다(사용자 결정 2026-12-09).

### 과잉 작업 금지 (요청받지 않은 것은 만들지 않는다)
- 열, 메타데이터, 인덱스, 출처 URL 열을 추가하지 않는다. 열은 `Section`, `Print`, `Braille`, `Grade` 네 개뿐이다. 엔진 수치는 TSV가 아니라 `engine_check.jsonl`·`sentence_check.jsonl`에 둔다. 예외: 학습 데이터셋(6장)은 피드백 문서가 정한 8열(`id`, `block`, `code`, `Section`, `Print`, `Braille`, `Grade`, `notation`)이다. 그 밖의 열(정제 중간 열 `grade_orig`, `group_id`, `n_occurrences`, `other_sections` 포함)은 넣지 않는다.
- `outputs/4_th/{course}/Unit_{N}/`에는 `Chapter{N}.tsv` **하나만** 둔다. 요약 파일, README, JSON, 엑셀 같은 다른 형식은 만들지 않는다. 정확도 보고서는 `outputs/4_th/reports/` 아래 두 폴더에만 둔다(5장).
- 행을 정렬, 중복 제거, 필터링, 병합하지 않는다(grade 1 선별 기준으로 grade 1 행을 넣지 않는 것만 허용). 예외: 학습 데이터셋 정제의 중복 삭제(6장). 정제에서도 정렬은 하지 않는다.
- 여러 Unit을 하나로 합칠 때는 `scraper.merge`만 쓴다(사용자 요청 2026-12-07). 병합 파일은 버전 폴더마다 하나다: `outputs/1_st/데이터 병합_v1.csv`, `outputs/2_nd/데이터 병합_v2.csv`, `outputs/3_rd/데이터 병합_v3.csv`, `outputs/4_th/데이터 병합_v4.csv`. 병합본은 `scripts/validate_merged.py`로 검증한다. `outputs/5_th/`(v5)에는 병합본이 없고 6장 정제 파일 `braillebrain_clean_data.csv` 하나만 둔다.
- 2장에 정의된 파일과 4장의 실행 도구 외에 새 파일, 폴더, 설정, 라이브러리를 만들지 않는다(예: 진행 기록 `run_log.md`를 만들지 않는다). 필요해 보이면 먼저 사용자에게 제안한다.
- 코드는 지금 필요한 기능만큼만 작성한다.

### 검증
산출물 검증은 braille-validator가 맡는다(2장). 검사 항목은 `.claude/agents/braille-validator.md`에 정의되어 있다.

---

## 2. 멀티 에이전트 구성

작업은 **네 단계(phase)**로 나누고, 각 단계 안에서는 **Unit(Chapter) 단위**로 한다. 메인 에이전트가 하위 에이전트 6개를 **순서대로** 호출한다.

```
메인(오케스트레이터)
  [1. 수집]     ① braille-collector      : 동적 수집·캐시            → data/raw_v4/, data/interim_v4/{course}/unit{N}/fetch_log.jsonl
  [2. 가공]     ② braille-analyst        : 페이지 구조·파싱 계획      → data/interim_v4/{course}/unit{N}/plan.json
                ③ braille-parser         : 계획대로 추출             → data/interim_v4/{course}/unit{N}/parsed.jsonl
                ④ braille-writer         : 정제·문장 분리·grade 1 후보 → data/interim_v4/{course}/unit{N}/processed.jsonl, normalize_log.jsonl
  [3. 엔진 비교] ⑤ braille-engine-checker : 엔진 비교·grade 1 선별·TSV → data/interim_v4/{course}/unit{N}/engine_check.jsonl, sentence_check.jsonl, outputs/4_th/{course}/Unit_{N}/Chapter{N}.tsv
                ⑥ braille-validator      : 검증(읽기 전용)           → 메인에게 PASS/FAIL 보고서 반환
  [4. 합치기]   메인                     : 병합·검증·보고서 그래프    → outputs/4_th/데이터 병합_v4.csv, outputs/4_th/reports/
  [v5 정제]     메인                     : 학습 데이터셋 정제·검증    → outputs/5_th/braillebrain_clean_data.csv (6장)
```

하위 에이전트의 정의는 `.claude/agents/`에 있다. 하위 에이전트끼리는 대화 내용을 공유하지 않는다. **정보는 아래 파일과 메인의 호출 프롬프트로만 전달된다.**

### 실행 순서
- 하위 에이전트는 **한 번에 하나씩** 호출하고, 앞 단계의 보고를 받은 뒤에 다음 단계를 호출한다. 병렬 호출과 백그라운드 실행은 하지 않는다.
- **단계 순서를 지킨다**(사용자 결정 2026-12-07): 대상 Unit 모두를 1단계(수집)까지 끝낸 뒤 2단계(가공)를 시작하고, 모두 가공한 뒤 3단계(엔진 비교·검증)를 시작한다. 4단계는 모든 Unit이 ⑥ PASS일 때만 한다.
- 2단계와 3단계는 네트워크를 쓰지 않는다. 캐시에 없는 페이지가 필요하면 그 Unit을 1단계로 돌려보낸다.
- 단계 안에서는 Unit 하나를 그 단계의 마지막 에이전트까지 통과시킨 뒤 다음 Unit을 시작한다.
- 수집 대상 목록은 `docs/targets.csv`(`course,unit,url,title`)다. 사용자가 관리하며, 에이전트는 읽기만 한다.
- 처리 범위는 사용자가 정한다. 정하지 않았으면 먼저 묻는다.
- 새 버전을 시작할 때는 이전 버전의 `decisions.md`를 새 폴더로 복사해 두고, 이전 버전 폴더는 읽기만 한다. analyst는 `plan.json`을 처음부터 다시 쓰므로, 사용자 결정은 `decisions.md`에 적고 메인이 analyst 호출 옵션으로 넘겨야 반영된다(기록만 하고 옵션에 넣지 않아 데이터에 반영되지 않은 일이 있었다, 수정사항 M37).

### 메인 에이전트(이 세션)의 역할
- **Unit 단위의 분석·수집·기록·검증을 직접 하지 않는다.** 각 단계는 해당 하위 에이전트에게 맡긴다. 관문 확인을 위해 산출 파일을 읽고 행 수를 세는 일은 메인이 직접 한다.
- 예외: 4단계(합치기)의 병합(`merge.py`), 병합본 검증(`validate_merged.py`), 보고서 그래프(`plot_accuracy.py`), 학습 데이터셋 정제(6장)는 메인이 실행한다. 정제는 병합본 검증이 PASS일 때만 한다.
- 도구 코드(`src/scraper/`, `scripts/`)의 구현과 수정은 사용자가 요청했을 때 메인이 한다. 고친 뒤에는 `uv run pytest -q`가 통과해야 한다. 규칙을 코드로 옮길 때는 규정 근거표의 조항을 코드 주석에 적는다.
- 하위 에이전트를 호출할 때는 대상 Unit, 입력·출력 경로, 할 일과 하지 말 일, (다시 맡길 때) 이전 실패 내용과 바꿀 점을 프롬프트에 명시한다.
- analyst 호출 프롬프트에는 그 Unit의 `decisions.md`에 적힌 결정(`--skip`, `--exclude`, `--sentence-table`, `--word-table`)을 넣는다.
- 하위 에이전트의 보고는 첫 줄이 `STATUS: OK`, `STATUS: FAIL`, `STATUS: NEEDS_USER` 중 하나다. 보고가 없거나 형식이 다르면 `FAIL`로 본다.

### 관문(gate)과 예외 처리
| 단계 | 통과 조건 | 통과하지 못했을 때 |
|---|---|---|
| ① collector | `targets.csv`의 그 Unit 페이지가 모두 `fetch_log.jsonl`에 `ok` 또는 `cached`로 있고, 필요한 화면(4장 "캐시 규칙": 연습 페이지의 채점·보기별 화면, 받아쓰기의 채점 화면과 Text Version, 지문의 Answers)이 모두 캐시에 있음 | 차단(`BLOCKED`) → 4장 "차단되었을 때". 실행당 요청 한도(60회, 종료 코드 4)는 collector가 같은 호출 안에서 이어서 다시 실행한다(재시도 횟수에 넣지 않는다). 네트워크 오류(종료 코드 1)·화면 구조 다름 → 메인이 collector를 한 번 다시 호출하고, 또 실패하면 멈추고 보고 |
| ② analyst | `plan.json`이 있고 `status`가 `ready` | `needs_review` → **멈추고** `issues`를 사용자에게 보여 준다(아래 "사용자 결정 반영"). 캐시 없음 → 그 Unit을 collector로 돌려보낸다 |
| ③ parser | `parsed.jsonl`의 페이지별(`source_url`별) 항목 수가 `plan.json`의 `expected_count`와 모두 같음 | 계획과 HTML이 다르다는 보고 → analyst를 다시 실행. 그 밖의 이유 → 멈추고 보고 |
| ④ writer | `processed.jsonl`이 있고, 행 수 = `parsed.jsonl` 행 수 − 정책 제외 행 수 + `sentence_row_split` 로그 줄 수 − 나뉜 문단 수(사용자 결정으로 뺀 문장은 `sentence_row_split` 줄이 없으므로 따로 빼지 않는다). 수집할 항목이 0개인 Unit(`parsed.jsonl` 0행)은 파일 없이 정상 종료. 모든 항목이 정책 제외되면 `processed.jsonl`을 0행으로 쓴다 | 지문이 아닌 항목의 셀 안 문장 분리 위치를 맞출 수 없음(`NEEDS_USER`) → 멈추고 해당 항목을 사용자에게 보여 준다. 그 밖의 이유 → writer를 다시 실행 |
| ⑤ engine-checker | TSV가 있고, 아래 수가 모두 맞고, `engine_check.jsonl`에 TSV의 모든 행과 넣지 않은 grade 1 후보가 모두 있음(빠진 행 0). 항목이 0개인 Unit(`parsed.jsonl` 0행이거나 `processed.jsonl` 0행)은 TSV 없이 정상 종료 | 엔진을 불러올 수 없음 → 멈추고 보고(4장 "엔진"). 그 밖의 이유 → 다시 실행 |
| ⑥ validator | `결과: PASS`. 항목이 0개인 Unit은 TSV가 없는 것이 정상이다 | 보고서의 "FAIL 원인 추정"에 적힌 단계부터 다시 실행한다 |

⑤의 행 수(`processed.jsonl`의 `grade1_status`·`latex_status`와 `engine_check.jsonl`의 `notation`·`status`로 센다):
- 사이트 grade 1 항목 = `grade1_status`가 `site`인 항목 + `engine_check.jsonl`에서 기호 표기 grade 1 `status: site` 행이 있는 항목(`grade_basis`가 `site_page`·`engine_g1`·`rule_g1`)
- 기호 표기 grade 2 행 수 = `processed.jsonl` 중 사이트 grade 1 항목이 아닌 항목 수
- 기호 표기 grade 1 행 수 = 사이트 grade 1 항목 수 + `engine_check.jsonl`의 `notation`이 `text`·`symbol`이고 `status: kept`인 grade 1 수
- LaTeX 표기 grade 2 행 수 = `print_latex`가 있고 사이트 grade 1 항목이 아닌 항목 수
- LaTeX 표기 grade 1 행 수 = `print_latex`가 있으면서 기호 표기 grade 1 행이 있는 항목 수

- **재시도 한도**: Unit 하나에서 다시 실행하는 횟수는 모든 단계를 합쳐 **최대 2회**다. 넘으면 멈추고 사용자에게 보고한다.
- 같은 지시로 똑같이 다시 실행하지 않는다. 다시 실행된 단계는 자기 출력 파일을 **처음부터 다시 쓴다**.

### 사용자 결정 반영 (`needs_review`일 때)
analyst가 `needs_review`를 내면 사용자에게 아래 선택지를 제시하고 답을 받는다.
1. **새 유형으로 추가**: 사용자가 추출 규칙을 승인하면 메인이 3장 카탈로그에 추가하고, parser에게 추출 코드 추가를 맡긴 뒤 analyst를 다시 실행한다.
2. **이 페이지 제외**: analyst를 `--skip URL`로 다시 실행한다.
3. **이 항목만 제외**: 페이지의 다른 쌍은 맞고 한 쌍만 틀리면(사이트 오류 등) analyst를 `--exclude URL 점자`로 다시 실행해 그 쌍만 뺀다.
   - **지문 문장 하나만 틀리면 그 문장만 뺀다**(사용자 결정 2026-12-08): `reading`·`assessment` 페이지에서 `--exclude`의 점자가 문단 전체가 아니라 문단 안의 한 문장이면, analyst가 그 페이지의 `exclude_sentences`에 넣고(문단 쌍과 `expected_count`는 그대로), writer가 문장을 나눈 뒤 그 문장 행만 뺀다. 문장 분리 1순위가 안 되어 나누지 못한 문단이면 쓸 수 없다(writer가 FAIL).
   - 사이트 오류가 0장·규정집으로 분명하면(영문과 점자의 내용이 다름, 점자가 UEB 조항에 분명히 어긋남. 예: `Aren't`·`niacin`의 groupsign 누락 UEB 10.6.8) 메인이 사용자에게 묻지 않고 조항을 근거로 `decisions.md`에 적고 제외한다. 재시도 한도를 넘거나 규정으로 정해지지 않으면 묻는다.
4. **작업 중단**

사용자 결정과 날짜는 `data/interim_v4/{course}/unit{N}/decisions.md`에 메인이 기록한다. 다음 Unit에서도 같은 상황이면 이 기록을 근거로 사용자에게 다시 확인한다.

### 최종 보고 (Unit마다)
산출물 경로, 전체 행 수(grade 2 / grade 1)와 Section별 행 수, 정제로 바뀐 셀 수, grade 1 선별 결과(사유별 개수), 엔진 일치율(grade별 완전 일치율·평균 유사도), 지문 문장 분리 수, 검증 결과 요약(validator의 `NOTE` 의심 줄 포함), `skip`·`exclude`한 항목과 사용자 확인이 필요한 항목.

### 단계 간 전달 파일 (N = Unit 번호)
| 경로 | 작성자 | 내용 |
|---|---|---|
| `data/raw_v4/` | collector | 렌더링된 HTML 캐시. 파일 이름 규칙은 4장. v1~v3 캐시 `data/raw/`는 읽기만 한다 |
| `data/interim_v4/{course}/unit{N}/fetch_log.jsonl` | collector | 화면마다 한 줄: `{"url", "action", "file", "status", "time"}`. `action`은 `get`, `answers`, `choice{k}`, `reveal`. `status`는 `ok`(새로 받음), `cached`(캐시 있음), `error`(네트워크 오류), `blocked`(차단), `missing`(버튼·양식을 찾지 못함) |
| `data/interim_v4/{course}/unit{N}/plan.json` | analyst | 파싱 계획(형식은 analyst 정의 참고) |
| `data/interim_v4/{course}/unit{N}/parsed.jsonl` | parser | 한 줄에 항목 하나: `{"section", "print", "braille", "source_url", "type", "site_grade"}`. `source_url`·`site_grade`는 `plan.json`의 그 페이지 값이다. `print`에는 v3처럼 **내부 수식 표지**가 있다: MathML·HTML 첨자 수식은 `$…$`로 감싼 원저자 TeX(기호로 바꾸기 전), 사이트의 통화 `$`는 `\$`. writer가 이 표지로 기호 표기와 LaTeX 표기를 만든다 |
| `data/interim_v4/{course}/unit{N}/processed.jsonl` | writer | 정제·문장 분리를 마친 항목 하나에 한 줄: `{"section", "print", "print_latex", "latex_status", "braille", "grade1", "grade1_status", "source_url", "type", "site_grade", "split_from", "split"}`. `print`는 기호 표기(내부 표지 없음, 통화는 `$`), `print_latex`는 LaTeX 표기(수식이 없거나 만들 수 없으면 빈 값과 `latex_status`: `no_math`·`latex_unsupported`·`latex_currency_conflict`, 만들었으면 `ok`), `braille`은 사이트 점자, `grade1`은 규칙 후보(`grade1_status`: `candidate`, 못 만들면 빈 값과 `g1_unsupported`·`g1_unsplittable`, `site_grade: 1` 페이지는 `site`이고 `grade1`은 사이트 점자). `split_from`은 원래 `parsed.jsonl` 줄 번호(1부터, **모든 행**에 정수로), `split`은 지문 행이면 `split`(나눔)·`single`(원래 한 문장)·`unsplit`(나누지 못함), 다른 유형은 문장마다 나눈 행이면 `split`(사용자 결정 2026-12-09), 아니면 빈 값 |
| `data/interim_v4/{course}/unit{N}/normalize_log.jsonl` | writer | 정제로 바뀐 셀마다 한 줄: `{"line", "field", "before", "after", "reason"}`. `line`은 `processed.jsonl` 줄 번호(뺀 행은 `parsed.jsonl` 줄 번호). 정책으로 뺀 행은 `field`가 `row`. 지문 문장 분리는 **새로 생긴 행마다 한 줄**(`field: "print"`, `reason: sentence_row_split`, `line`은 그 행의 `processed.jsonl` 줄 번호, `before`는 정제를 마친 원래 문단 Print(기호 표기), `after`는 그 행의 Print). 나뉜 문단의 정제 변경(`print`·`braille`)은 그 문단 첫 행의 줄 번호로 적는다. 사용자 결정으로 뺀 지문 문장은 한 줄씩(`field: "sentence"`, `reason: user_excluded_sentence`, `line`은 원래 `parsed.jsonl` 줄 번호, `index`는 문단 안 순서(0부터), `before`는 그 문장 Print, `braille`은 그 문장 점자, `after`는 빈 값). validator(`B8-2`)는 나뉘지 않은 행은 `parsed` 값 + 로그로, 나뉜 문단은 행을 이은 값(뺀 문장은 `index` 자리에 다시 넣는다)이 원래 문단과 같은지로 확인한다. 따옴표 수(`B10`)도 뺀 문장 몫을 더해 센다 |
| `data/interim_v4/{course}/unit{N}/engine_check.jsonl` | engine-checker | TSV 행마다 한 줄 + TSV에 넣지 않은 grade 1 후보(`g1_unsupported` 포함)마다 한 줄(5장 "보고서 1") |
| `data/interim_v4/{course}/unit{N}/sentence_check.jsonl` | engine-checker | `reading`·`assessment` 행마다 한 줄(나눈 문장, 원래 한 문장, 나누지 못한 문단 모두, 5장 "보고서 2") |
| `data/interim_v4/{course}/unit{N}/decisions.md` | 메인 | 사용자 결정 기록 |
| `outputs/4_th/{course}/Unit_{N}/Chapter{N}.tsv` | engine-checker | 최종 산출물(1장 규격) |

### 공통 범위 제한
- 각 에이전트는 **자기 출력 경로에만 쓴다.** 다른 단계의 파일은 읽기만 한다.
- 맡은 단계가 아닌 작업을 하지 않는다.
- 새 라이브러리 설치, 프로젝트 구조 변경, 이 문서의 수정은 사용자 승인 후에만 한다.

---

## 3. 페이지 유형 카탈로그

대상 사이트는 `https://braillebrain.aphtech.org`이고, robots.txt는 전체 허용이다. 과정별 페이지 목록은 `docs/targets.csv`를 따른다.

| course | 목차 | Unit 이름 | 페이지 수 | 산출물 예 |
|---|---|---|---|---|
| `UEB_Foundation` | `/uebliterary` | 1~21 | 90 | `outputs/4_th/UEB_Foundation/Unit_1/Chapter1.tsv` |
| `UEB_Foundation_Assessments` | `/uebfa` | 학년: PPK, PK, K, 1~12 | 261 | `outputs/4_th/UEB_Foundation_Assessments/Unit_PPK/ChapterPPK.tsv` |
| `UEB_Advanced` | `/uebadvanced` | 1~13 | 25 | `outputs/4_th/UEB_Advanced/Unit_3/Chapter3.tsv` |
| `Nemeth` | `/nemeth` | 1~21 | 50 | `outputs/4_th/Nemeth/Unit_2/Chapter2.tsv` |

아래 표는 **확인된 유형만** 적은 것이다. 여기에 없는 유형은 추측해서 파싱하지 않는다.

| 유형 | URL 예 | 영문(Print) | 점자(Braille) | 기대 항목 수 |
|---|---|---|---|---|
| `lesson` | `/uebliterary/unit1` | ① 문단 쌍: 점자 문단 **바로 앞 형제**인 `<p>`(`.braille` 없음) 또는 `<math>`. ② 표(아래 "표") | ① 텍스트 전체가 점자인 `<p>`. ② 표의 점자 칸 | 아래 "본문 쌍 규칙"을 통과한 쌍 수 + 수집하는 표의 행 수 |
| `practice` | `/uebliterary/practice/1a` | ① 옮겨 쓰기 문제: 채점 결과의 `The correct answer is: …`. ② **영문↔점자 객관식·Yes/No**(아래 "객관식") | ① `label.braille`(`for="QuestionN"`). ② 정답 보기 점자 또는 문항 점자 | 옮겨 쓰기 문제 수 + 정답이 확인된 객관식 쌍 수 |
| `reading` | `/uebliterary/unit1reading`, `/uebfa/short01A` | `.colcontent p`(숨겨진 Answers) | `div.braille` | 아래 "지문 맞춤 규칙"으로 짝지은 수 |
| `assessment` | `/uebfa/practice/01_lp_assessment_a_fieldtrip` | `.colcontent p` | `div.braille` | `reading`과 같게 **지문만** 수집. 함께 있는 객관식은 영문 없이 점자만 있어 제외 |
| `dictation` | `/uebfa/audio/Dict_01_A` | Text Version 텍스트(`1. people~2. kids…`, 캐시 `reveal_`). 문항 번호 `N. `은 떼고, 번호가 1부터 차례로 맞아야 한다 | 채점 결과 `The correct answer is:` 뒤의 `div.braille`(캐시 `answers_`). **두 화면이 모두 필요하다** | `<audio>`의 개수 |
| `choice_only` | `/uebfa/practice/MC_01_A` | 수집하지 않음 | 수집하지 않음 | 0. 영문↔점자를 묻는 문항이 없는 객관식(점자 문장 빈칸 채우기 등). **항상 `skip`** |
| `no_pairs` | `/uebliterary/unit18b`(세로셈), `/uebliterary/unit20a`, `/nemeth/unit16a`, `/uebadvanced/unit12`(그래프) | 수집하지 않음 | 수집하지 않음 | 0. **항상 `skip`**, 사유를 notes에 |
| `writing` | `/uebliterary/unit3writing` | 수집하지 않음 | 수집하지 않음 | 0. 사이트에 점자 정답이 없다. **항상 `skip`** |
| `skip` | — | 수집하지 않음 | 수집하지 않음 | 0. 위 유형과 **사용자가 지시한 페이지에만** 쓴다 |

- **텍스트 추출**: 브라우저에 보이는 텍스트를 쓴다. HTML 소스의 개행, 들여쓰기, `<br>`은 공백 하나로 접는다. 파싱 전에 HTML5 문자 이름(`&xutri;` `&bigcirc;`)을 문자로 푼다(lxml이 풀지 못한다). 표지 문자 `&lt; &gt; &amp;`는 그대로 둔다.
- **Unit의 범위**: `targets.csv`에서 `course`와 `unit`이 같은 페이지들이 한 Unit이다. `h1`이 비어 있으면 `targets.csv`의 링크 제목을 Section으로 쓴다. 둘 다 없으면 `needs_review`.

#### 본문 쌍 규칙 (`lesson`)
- **단어 수 검사**: 영문과 점자의 단어 수가 다른 쌍은 제외한다(설명문, 기호 이름 `Capital Letter`↔`⠠`). 수식·숫자 기호가 든 영문은 띄어쓰기 규칙이 달라 검사하지 않는다(UEB 11.2.2, Nemeth: 연산 기호는 붙이고 비교 기호는 띄운다). 수식인지는 `pages.is_math_print`로 본다(사용자 결정 2026-12-09): 수식 표지 `$`, 수식 기호 문자(`∪ ∅ ° √ ∠ ≅ ½ ²` 등), 숫자와 연산 기호, 글자·숫자 사이의 `+ = < >`(`Na + O + H = NaOH`), 비 `5:4`. Nemeth 전환 기호(`⠸⠩`, `⠸⠱`, 문장부호가 붙은 `⠸⠱⠦`)는 세지 않는다. 점자 숫자 안의 숫자 공백(`⠐` + 숫자, UEB 6.6, 예: `⠼⠁⠚⠚⠐⠚⠚⠚`)은 영문의 띄어쓰기 한 칸으로 센다(사용자 결정 2026-12-08, Foundation 8).
- **줄이 나뉜 점자**: 한 문장의 점자가 화면 폭 때문에 2~3줄의 `<p>`로 나뉘면, 앞 영문에 영단어가 있고 줄을 `⠀`로 이은 점자와 단어 수가 같을 때 한 쌍으로 쓴다. 4줄 이상이거나 영단어가 없으면 세로셈 같은 배치로 보고 버린다.
- **한 `<p>` 안의 영문 줄 + 점자 줄**(사용자 결정 2026-12-08): `<p>` 안에서 `<br>` 하나를 사이에 두고 앞은 영문(점자 없음), 뒤는 점자뿐이면 영문 바로 뒤에 점자가 붙은 쌍으로 보고 위 검사를 똑같이 적용한다(Foundation 5a `Bob makes a pass; we score.<br>⠠⠃⠕⠃…`, 4 `|||||   |||<br>⠸⠸⠸⠸⠸⠀⠸⠸⠸`).
- **서체 구절 + 나머지 글**(사용자 결정 2026-12-09): 영문 `<p>`가 서체 태그 하나와 그 뒤의 글이고, 점자가 두 줄이며 첫 줄이 그 서체의 구절 전체(`⠨⠶ … ⠨⠄`, UEB 9.4)이면 서체 부분 ↔ 첫 줄, 나머지 글 ↔ 둘째 줄로 짝짓는다(Foundation 13a `<em>Love the life you live. …</em> Bob Marley`, `pages._passage_split`). 두 쌍이 모두 위 검사를 통과해야 한다.
- **영문 N개 → 점자 N개 블록**: 영문 `<p>` N개(N≥2) 바로 뒤에 점자 `<p>` 정확히 N개가 이어지면 i번째끼리 짝짓는다. 줄마다 단어 수가 모두 맞을 때만 쓰고, 하나라도 안 맞으면 블록 전체를 버린다(Foundation 19a `1. electric company` …, 11a `• first` …).
- **버리는 쌍**(골든):
  - 수식 바로 앞에 태그 없는 글이 붙은 영문(`Carbon-14: <math>`, `Plus/minus<br><math>`). 빈 태그와 `<br>`은 건너뛰고 본다.
  - 영문이 접속어 한 단어(`or`, `and`)인데 점자가 그 단어의 전사(`⠕⠗`, `⠯`)가 아닌 쌍(두 점자 예시 사이의 연결어).
  - 영문이 수식 하나뿐이고 TeX에 공백·관계 기호가 없는데 점자가 여러 단어인 쌍(`\overline{x}` ↔ `x̄ is the mean of x`).
  - 단어 수 검사를 하지 않는 쌍(수식·숫자 영문)인데 점자에 영문에 없는 대문자 단어(`⠠`로 시작)가 있는 쌍(`\frac{1}{x} = …` ↔ `Solve … for z`).
  - 영문에 취소선 `<del>`이 있는 쌍(tally mark의 다섯째 막대는 영문 글자로 나타낼 수 없다).
  - 영문에 밑줄 `<u>`가 있는데 점자에 UEB 밑줄 기호가 없는 쌍, Nemeth 서체를 영문 태그로 다 나타낼 수 없는 쌍(1장 "서체").
  - 대문자 검사: 수식 안의 대문자도 영문 대문자로 센다(TeX 명령 이름만 뺀다). `Set A = {…}`, `H₂O = water.`는 정상 쌍이다.
  - 약자 설명 줄인지 확정할 수 없는 쌍(1장).
- 제외 내역은 `excluded_pairs()`가 plan notes에 남긴다.

#### 표 (`lesson`, 사용자 결정 2026-12-07)
analyst는 **페이지의 모든 표를 하나씩 이어 읽고** 판단해 plan notes에 표마다 '문장 / 예시 단어 / 축약어·이름표'를 남긴다. `plan.json`의 `tables`에 표 번호와 이어 읽은 영문이 있다.
- **문장 표**: 영문 칸이 한 행에 나열되고 점자 칸이 한 행인 2행 표(또는 문장이 여러 행에 걸쳐 줄바꿈된 표)에서, 칸을 이어 읽으면 평서문·의문문·감탄문이 되는 표. **반드시 한 문장 1행으로 수집한다**(영문 칸은 공백, 점자 칸은 `⠀`로 잇고 문장부호 칸은 앞 칸에 붙인다). 끝 칸이 `. ? ! …`면 자동이고, 문장부호가 없으면 analyst가 `--sentence-table URL#번호`로 지정한다. 예: Foundation 2 #1~6(`as you like it`), 3a #1·#2(`the dogs go for rides with people and have lots of fun`), 6a #4·#5, 9a #1~3, 12a·12b #1~3.
- **예시 단어 표**: 축약이 든 실제 단어를 보여 주는 표. analyst가 `--word-table URL#번호`로 지정하면 칸마다 한 행으로 수집하고, 1장 "단어 하나짜리 항목"의 2칸 규칙을 적용한다. 예: Foundation 3a #3(`hand form off then…`), 6a #1, 7a #1, 15a #3, 17a #1, 17b #1.
- **수집하지 않는 표**: 글자 묶음 축약 표(`ch sh th wh ou st`, `in en`, `ance`), 문자로 적을 수 없는 이름표(`Capital Letter`, `Bold Italic Underline Script`, `Square Circle Triangle`, 각종 indicator). 지정하지 않으면 수집하지 않는다.
- **로마 숫자·숫자 표**(사용자 요청 2026-12-09): 로마 숫자 표(Foundation 19b #0~#2, Nemeth 9a #0~#2)와 Nemeth 숫자 표(1a #1 `⠼⠂ | 1`)도 `--word-table`로 지정해 칸마다 수집한다. 점자 행이 영문 행 위인 2행 표(`pages._braille_above_pairs`)와 행마다 `로마 숫자 | 점자`인 가로 표(`pages._roman_row_pairs`, 왼쪽 칸이 모두 로마 숫자일 때만, 기호 이름표와 구분)를 읽는다. 단독 `x`·`V`처럼 사이트 점자에 grade 1 기호 `⠰`가 붙은 것은 grade 2다(UEB 5.7.1, 비축약에는 필요 없다 UEB 2.5.5).
- **wordsign 단어 표**(사용자 결정 2026-12-09): 머리 행에 `Word`와 `Braille` 열이 있는 표(Foundation 2 #0 `Braille | Print | Word`)는 `Word` 칸 ↔ `Braille` 칸이 쌍이다(`Print`·`Shortform` 열은 영문이 아니라 쓰지 않는다). 머리 행이 없는 wordsign 표(3a #0 `and for of the with`)와 함께 `--word-table`로 지정한 표만 수집한다.
  - **지정한 단어 표 전체**(사용자 요청 2026-12-09, Foundation 5b First Two Letters 표가 빠져 있었다): 실제 단어 ↔ 사이트 점자가 짝인 표는 모두 지정한다. shortform 표 `Word | Shortform | Braille`(5b, 6b, 7b, 11b, 14b, 15b, UEB 10.9), 초성 축약 표 `단어 | 점자 | (dots 4-5) u`(9a, 12a, 12b, UEB 10.5, 셋째 칸 점 번호 설명은 쓰지 않는다, `pages._dots_word_pairs`), 머리 행 없는 wordsign 표(6a #3 `child shall this which out still`, 14a #0 `his was were be in enough`, UEB 10.1~10.3). Word 칸 끝의 각주 표시 `*`(5b `little *`)는 점자에 별표 `⠐⠔`(UEB 3.3)가 없으면 지운다. 같은 모양이어도 첫 칸이 글자 묶음인 표(17a `ance | ⠨⠑ | (dots 4-6) e`)는 지정하지 않는다.
  - **축약 위치 괄호 단어 표**(사용자 요청 2026-12-09, v1에는 있었다): Foundation 6a #2(`(ch)ur(ch)` ↔ `⠡⠥⠗⠡`), 7a #2(`p(ar)k(ed)` ↔ `⠏⠜⠅⠫`)도 `--word-table`로 지정한다. 실제 단어이고 점자에 괄호 기호가 없으므로 writer가 1장 규칙대로 괄호를 지워 `church`·`parked`로 쓴다(`contraction_marks_removed`).
- **기호 이름표**(사용자 결정 2026-12-09, 자동): `이름 | 점자` 표와 `이름: 점자` 문단(Foundation 3b `Period: ⠲`)에서 이름을 **문자 하나로 확정할 수 있는 것만** 그 문자로 적어 수집한다(`pages.symbol_name_pairs`·`symbol_name_paragraph`). ① 이름 칸에 사이트가 문자를 함께 보여 준 것(`Period (.)`, `Angle ∠`, `Right pointing arrow $\rightarrow$`), ② 이름만 있으면 고정표 `SYMBOL_NAMES`(Comma `,` Period `.` Question Mark `?` Exclamation Point `!` Semicolon `;` Colon `:` Apostrophe `'` Hyphen `-` Ampersand `&` Asterisk `*` Hashtag `#` Percent `%` Forward Slash `/` Cent `¢`), ③ 그리스 문자 칸 그 자체(`α`), ④ 연산 기호 이름 `Minus (-)` → `−`, `Multiplication (x)` → `×`(사용자 결정 2026-12-09, UEB 3.17: `⠐⠤` minus sign, `⠐⠦` multiplication sign. 사이트가 괄호에 적은 `-`·`x`는 붙임표·글자와 같은 ASCII 대용 글자라 뜻이 달라진다). 문자로 적을 수 없는 것(`Capital Letter`, `Capital Word`, indicator·terminator·prefix), 글자로 보이는 기호(`Numeric Indicator (#)`의 `#`은 ASCII 점자 표기), 문자가 여럿으로 갈리는 이름(Dash, 그냥 Ellipsis, Bullet, Ditto), 통화 기호 `$`(LaTeX 표기의 수식 구분자 `$`와 글자가 같다), 여러 글자·공백이 든 것(`Tally Mark ( ||||| )`, `( )`)은 버린다. ⑤ 방향 있는 따옴표·줄임표(사용자 결정 2026-12-09): `Opening/Closing Quotation Marks (")` → `“` `”`, `Opening/Closing Single Quotation Mark (')` → `‘` `’`(UEB 7.6, 사이트가 괄호에 보인 `"` `'`는 여닫음을 구분하지 못한다), `Ellipsis (3 periods)` → `...`(UEB 7.3, 사이트가 세 마침표라고 밝힌 것만). ⑦ 이름으로 문자 하나가 정해지는 것(사용자 결정 2026-12-09 ⑤ A안): 함수 이름 `Sine, sin` → `sin`(sin cos tan log ln sec csc cot), 점자가 그리스 문자 표시 `⠨`로 시작하는 그리스 문자 이름(`lambda` → `λ`. LaTeX 표기는 `\lambda`처럼 표준 명령 하나가 있는 글자만 만든다. `ε`(`\epsilon`·`\varepsilon`)·`ο`(명령 없음)는 기호 표기 행만), 점자가 도형 표시 `⠫`로 시작하는 도형 이름(`Square □`·`Circle ◯`·`Triangle △`·`Angle ∠`, `Acute Triangle`처럼 종류를 더한 이름은 버린다), 사이트가 이름 칸에 보인 문자(`Empty Set ∅`·`{ }`, `At sign @`, `Factorial !`, `Absolute Value |x|`, `Backslash \`, `Divide-by (÷)`, 수학 글자 `𝑒` `𝒾`). 점자가 규정과 맞는지 확인할 수 없는 것은 `--exclude`로 뺀다(Advanced 10 `{ }` ↔ `⠸⠣⠬⠸⠜`: 가운데 `⠬`가 공백이라는 근거가 규정집에 없다). 한 표 안에서 같은 문자가 다른 점자로 나오면 모두 버린다. 점자는 표의 칸 그대로다. ⑥ 여닫는 괄호 표(사용자 요청 2026-12-09, UEB 7.1): 머리 행이 `| Left or open | Right or close`이고 행이 `이름 문자 문자 | 여는 점자 | 닫는 점자`인 표(Foundation 10b `Parentheses ( ) | ⠐⠣ | ⠐⠜`)는 이름 칸의 두 문자를 차례로 여는·닫는 점자와 짝짓는다. 꺾쇠괄호는 사이트 표의 `‹ ›`(U+2039/203A) 대신 `< >`로 적는다(사용자 결정 2026-12-09, UEB 7.1 목록과 같은 페이지 본문 `<frown>`이 `< >`를 쓴다). 같은 점자 `⠈⠣`·`⠈⠜`가 비교 기호이기도 하므로(기술 지침 2.10) 괄호 표의 `< >`에는 LaTeX `$<$` 행을 만들지 않는다(`write._angle_bracket_item`). ⑧ 기호 소제목(사용자 요청 2026-12-09, UEB 3.1~3.3·7.2): `이름 문자 점자` 꼴의 소제목(h2~h4, Foundation 11a `Dash – ⠠⠤`)도 ①~⑦대로 읽는다. 같은 페이지 표에 이미 있는 쌍(`¢ & @ *`)은 다시 넣지 않고, 이름만 있는 `Bullet ⠸⠲`은 같은 페이지 예시가 `• first` ↔ `⠸⠲⠀⠋⠌`로 보여 줄 때만 `•`로 쓴다(`pages._heading_pairs`). 통화 `Dollar $ ⠈⠎`는 위 `$` 규칙대로 버린다.
- **칸 이름 문장 설명 표**(사용자 결정 2026-12-09, 자동): 설명 행(`cap. word | hey | excl. pt. | | cap. | can | …`)과 점자 행이 번갈아 있고 표 바로 앞에 영문 문단이 행 쌍 수만큼 있으면(Foundation 3b Example `HEY! Can you wait?`, `My feet hurt.`) 차례로 짝짓는다. 점자는 사이트 칸을 칸 이름대로 잇기만 한다: 대문자 기호 칸(`cap.`, `cap. word`)은 다음 칸 앞에 붙이고(UEB Section 8), 문장부호 칸(`excl. pt.`, `?`, `.`)은 앞 칸 뒤에 붙이고(UEB Section 7), 단어 사이는 `⠀`. 표의 단어 칸이 영문 문단의 단어와 순서대로 모두 같을 때만 쓴다(`pages.annotated_sentence_pairs`).
- Foundation Unit 1(알파벳·숫자 표)은 모든 표를 칸마다 수집한다.

#### 객관식 (`practice`, 사용자 결정 2026-12-07)
- 대상: **영문→점자를 묻는 문구**(사용자 결정 2026-12-08: 문구에 braille 또는 "transcribed correctly"가 있고 점자→영문 방향 `print transcription`·`print … that matches this braille`이 아닌 것. 예: "How would you braille the following sentence?", "Which sentence is brailled correctly for:", "Choose the braille sentence/phrase that matches this print …", "Choose the braille phrase that says:", "Choose the correct braille transcription for:") + 영문(legend) + 점자 보기들, 그리고 "Is this sentence brailled correctly for:" + 영문 + 점자(legend) + Yes/No 보기. 점자만 있는 문항, 짝짓기, 영문 보기는 대상이 아니다.
- 정답 확인: 모든 객관식을 보기 k로 골라 제출한 채점 화면을 보기마다 받는다. **정확히 한 보기만 `Correct`이고, 채점 화면에 그 보기가 실제로 체크된 문항만** 쓴다.
- **점자→영문 객관식**(사용자 결정 2026-12-09, `print_choice`): 점자 legend + 영문 보기이고 문구가 점자의 영문을 묻는 것("What does this/the following (braille) phrase/sentence/word/math problem say?", "Identify the following word.", "Choose the best/correct print transcription for:", "Choose the print sentence that matches this braille phrase."). 보기마다 제출해 **정확히 한 보기만 `Correct`**인 문항에서 정답 보기의 영문 ↔ legend 점자. 문법 지식을 묻는 문항("Where does the grade 1 indicator go…"), 정답 보기의 영문이 다른 보기와 글자로 같은 문항(분수선 모양·취소선 차이, Nemeth 6·12, Foundation 4)은 버린다. 단어 수가 맞아야 한다.
- 3지선다: 영문 ↔ 정답 보기의 점자. Yes/No: **정답이 Yes일 때만** 영문 ↔ 문항 점자(정답 No는 일부러 틀린 점자다). 문구 안에 영문이 콜론 없이 든 경우("Is this number brailled correctly for 1,345?")는 `for` 뒤부터 문구 끝 `?` 앞까지가 영문이다(사용자 결정 2026-12-08). 둘 다 단어 수가 맞아야 한다.
- v4: 보기별 제출은 **collector가 브라우저에서 보기를 실제로 클릭하고 제출 버튼을 눌러** 받는다(캐시 `answers_{경로}_choice{k}.html`). v2에서 POST 흉내로는 정답 확인이 정확하지 않았기 때문이다. analyst와 parser는 캐시만 쓴다.

#### 지문 맞춤 규칙 (`reading`, `assessment`)
먼저 출판 정보 줄(`Publisher:`, `Source:`, 웹 주소)을 빼고 아래 순서로 맞추고, 실패하면 모든 문단으로 다시 맞춘다(`Source: Wikipedia`는 점자에 있을 때가 있다). 처음으로 **방법이 딱 하나**인 것을 쓴다.
1. 건너뛰기 없이 단어 수 맞춤
2. 페이지 제목(h1)과 같은 첫 영문 문단만 빼고 맞춤(예: `PPK1`, `LIST 1A`)
3. 점자에 없는 영문 문단을 1개, 그다음 2개까지 건너뛰며 맞춤
4. **문장 끝 맞춤**: 앞쪽의 문장부호 없는 문단(제목, 저자)은 점자 덩어리 하나와 단어 수가 같으면 쌍, 아니면 점자에 없는 줄로 보고 건너뛴다. 나머지를 문장 끝으로 맞춘다. 단 건너뛴 줄의 단어 수만큼 점자 첫 문단이 길면 그 줄이 점자에 있는 것이므로(점자에만 제목이 붙은 쌍) 실패로 본다(Assessments 7 `short07F`, 12 `the_scarlet_letter`).
5. 그래도 안 되면, 제목을 빼고 영문이 **한 문단뿐인** 지문에 한해 그 문단과 남은 점자 전체를 쌍으로 삼는다. 점자가 제목과 본문이 한 덩어리라 제목을 떼어 낼 수 없으면 실패다.
- 모두 실패하면 `unknown`이다(영문과 점자의 내용 자체가 다른 경우).
- **줄 끝 붙임표 잇기**(사용자 결정 2026-12-14, `pages._join_hyphen_lines`): 점자 줄(`div.braille`)이 글자에 붙은 붙임표 `⠤`(UEB 7.2 hyphen)로 끝나면 화면 폭으로 단어가 나뉜 것이라 다음 줄과 공백 없이 잇는다(맞춤 전에 한다). 대시 `⠠⠤`(UEB 7.2)·빼기 `⠐⠤`(UEB 3.17)로 끝난 줄은 잇지 않는다. 예: Assessments 7 To Build a Fire `⠑⠜⠹⠤` / `⠃⠁⠝⠅` → `⠑⠜⠹⠤⠃⠁⠝⠅`(earth-bank).
- 맞춘 문단 쌍은 writer가 문장 하나 한 행으로 나눈다(1장 "지문은 문장 하나를 한 행으로"). parser는 문단 단위 그대로 둔다.

#### 수식 관련 추가 규칙
- TeX 주석이 없는 MathML은 고정 규칙으로 바꾼다(`pages.py`의 `mathml_to_tex`): `mfrac`→`\frac{}{}`, `msqrt`→`\sqrt{}`, `msup`→`^{}`, 맨 바깥 `mtext`→일반 텍스트. 대응표에 없는 요소나 기호(예: `mtable` 세로셈, `menclose`)가 있으면 그 쌍은 쓰지 않는다.
  - **대응표 보강**(사용자 결정 2026-12-09): `mroot`→`\sqrt[n]{}`, `mfenced`→`\left( … \right)`(괄호·구분자는 속성대로), `mover` 표시 `_ ‾ ¯ —`→`\overline`, `→ ← ↔ ⟷`→`\overrightarrow` 등, `^`→`\hat`(여러 글자면 `\widehat`), `⇀`→`\overset{\rightharpoonup}`, `⌒`→`\overset{\frown}`, `munder` 밑줄→`\underline`, `lim`·`∑`의 아래·위→`\lim_{}`·`\sum_{}^{}`, `mmultiscripts` 앞첨자→`{}^{23}_{11}Na`. 기호 `∡ ∝ ≡ ∀ ∃ ∴ ∵ ≅ ∦ ⊄ … ⟷ ∼ ρ ▵`과 보이지 않는 덧셈 U+2064(대분수)를 더했다. `<mi>`로 적힌 기호(`<mi>∠</mi>`)도 같은 표로 바꾼다. 원저자 TeX가 쓴 명령과 같은 꼴이다.
  - **유니코드 그대로 쓰는 기호**(사용자 결정 2026-12-09 ⑦: "있는 기호 그대로 유니코드상에 있으면 수집"): 표준 LaTeX 명령이 하나로 정해지지 않는 기호(`⨯` 벡터곱, `≉`, 도형 `⬜ 🔲 🟦 ☆ ⬠ ⬡ ⬢ ⬚ ▭ ◺`, 각 `⦜ ⦝ ⦦`, `℉`, `║`, ASCII `~`)는 그 유니코드 문자 그대로 기호 표기 행에 쓰고 LaTeX 표기 행은 만들지 않는다(`pages.AS_IS_SYMBOLS`, `~`는 LaTeX에서 공백이라 막는다). 차집합 `\`는 `\backslash`, 수식 안 통화 `$`는 `\$`(LaTeX 행은 `latex_currency_conflict`).
  - 계속 쓰지 않는 것: 자리 맞춤·취소선·세로셈(`mphantom`, `mpadded`, `menclose`, `mtable`, 연산 기호로 시작하는 밑줄 `+26` 위 가로줄)은 공간 배치다. 선 없이 쌓은 수(`mfrac linethickness="0"`)는 분수가 아니다: 원소 기호 앞이면 질량수·원자번호(`^{14}_{6}C` → `¹⁴₆C`)로 쓰고, 그 밖은 쌍을 쓰지 않는다.
- **HTML 첨자**: `<math>` 밖의 `<sub>`·`<sup>`는 첨자가 붙은 단어 하나를 수식으로 보고 `_{X}`·`^{X}`로 적은 뒤 1장 규칙대로 첨자 문자로 쓴다(`9<sup>2</sup>`→`9²`, `H<sub>2</sub>O`→`H₂O`, `Fe<sup>2+</sup>`→`Fe²⁺`). 단어에는 글자·숫자·`π`·`+ - − =`·괄호·`→`·`°`·첨자가 들 수 있다(사용자 결정 2026-12-09 ③ A안: `Al(OH)₃`, `Ni(NO₃)₂`, `2H₂+O₂→`, `⁻20°`). 끝의 문장부호·`'s`와 짝이 안 맞는 바깥 괄호는 `$` 밖에 둔다(`(5 x $4^{2}$)`). 첨자 뒤 띄어쓰기는 화면 그대로 살린다(`X<sup>2 </sup>+ Y` → `X² + Y`). 기호 표기와 LaTeX 표기 두 행을 모두 만든다. 그 밖의 문자(`/`, `%` 등)가 있거나 원문이 깨진 것(`Ṉ2`, `NaC2H:O;`)은 그 쌍을 쓰지 않는다. 숫자 뒤 서수 `<sup>st|nd|rd|th</sup>`와 기호뿐인 첨자(`®`)는 점자에 첨자 표시자가 없어 평문으로 합친다.
- Nemeth 점자도 사이트 값 그대로 저장한다.

---

## 4. 공통 수집 규칙과 실행 도구

### 요청 규칙 (collector만 네트워크를 쓴다. `crawl.py`가 구현)
사이트는 **Cloudflare 뒤에 있다.** 차단을 피하는 것이 수집 속도보다 우선이다.
- **Scrapy + scrapy-playwright(Chromium, 화면 없이)**로 브라우저 페이지 **하나만** 연다. Scrapy 동시 요청 1개(`CONCURRENT_REQUESTS = 1`), 타임아웃 30초.
- **요청 간격**: 페이지 이동, 클릭 후 제출(채점) 하나하나를 요청 1회로 센다. 요청 사이는 2~3.5초에서 무작위로 쉰다. 프로세스가 새로 시작될 때도 첫 요청 전에 쉰다.
- 한 번 실행에서 보낼 수 있는 요청은 **최대 60회**다. 한도에 닿으면 저장을 마치고 종료 코드 4로 끝낸다(다음 실행이 캐시를 보고 이어 받는다).
- 이미지·폰트·미디어 하위 요청은 막는다(사이트 부담을 줄인다). 오디오는 `<audio>` 태그 개수만 센다.
- 연결 오류, 타임아웃, 일시적인 5xx → 5초, 15초, 45초 간격으로 최대 3회 다시 시도한다. 그래도 실패하면 멈추고 보고한다(종료 코드 1).
- **차단 신호**(429·403, `#content` 없는 챌린지 화면, `Retry-After` 120초 초과) → 즉시 멈춘다(종료 코드 3). 챌린지를 풀거나 기다렸다 넘어가지 않는다.
- 419(CSRF 만료)나 제출 후 채점 화면이 안 뜸 → 문제 페이지를 새로 열어 한 번만 다시 제출한다.
- **정상 화면(`#content`가 있는 HTML)만 캐시한다.**
- **수식 렌더러를 막는다**: 사이트의 모든 페이지가 MathJax(`tex-mml-chtml.js`)로 `<math>`를 `<mjx-container>`로 바꾼다. 렌더링된 화면을 그대로 저장하면 원저자 TeX(`<annotation>`)와 `<math>` 태그가 사라져 수식 추출이 모두 멈춘다. 그래서 MathJax 스크립트 요청을 막고(`nemeth.js` 등 수식 표시 스크립트 포함), 버튼 클릭과 채점에 필요한 사이트 스크립트만 실행한 HTML(`page.content()`)을 저장한다. 수집을 시작하기 전에 몇 페이지를 v3 캐시(`data/raw/`)와 비교해 `<math>`·`<annotation>`이 같은지 확인한다.
- v3까지의 `fetch.py`(requests)는 v1~v3 재현용으로 두고 v4에서는 쓰지 않는다.

### 차단되었을 때 (종료 코드 3, `BLOCKED`)
- 메인은 **진행 중인 Unit과 남은 Unit을 모두 멈추고** 사용자에게 보고한다. 다시 시작하려면 사용자 승인이 필요하다.
- 간격을 줄이거나, 헤더나 IP를 바꾸는 식으로 차단을 우회하지 않는다.

### 캐시 규칙
- 폴더는 `data/raw_v4/`다. v1~v3 캐시 `data/raw/`는 읽기만 한다(비교용).
- 파일 이름: URL 경로의 `/`를 `_`로 바꾼다. 예: `/uebliterary/practice/1a` → `data/raw_v4/uebliterary_practice_1a.html`
- 채점 화면(v3와 같은 번호 규칙): 보기 번호 k는 **0부터** 센다(k=0이 첫 보기).
  - `answers_{URL 경로}.html`: 옮겨 쓰기 칸은 비우고 모든 객관식에 **마지막 보기**를 골라 제출한 화면. 연습·받아쓰기 페이지마다 하나 있다(옮겨 쓰기 정답과 받아쓰기 점자는 여기서 읽는다).
  - `answers_{URL 경로}_choice{k}.html`: 모든 객관식에 보기 k를 골라 제출한 화면. 영문↔점자 객관식이 있는 페이지에서 **마지막 보기를 뺀** k마다 하나(마지막 보기는 `answers_`와 같다).
- 펼친 화면: Answers·Text Version 버튼을 눌러 펼친 화면은 `reveal_{URL 경로}.html`(지문·받아쓰기 페이지).
- 캐시가 있으면 요청하지 않는다. 캐시를 지우고 새로 받는 것은 **사용자가 승인했을 때만** 한다.

### 엔진 (`ueb-braille`)
- https://github.com/orinu-ai/ueb_nameth_rbmt v5.10.1-beta. `01_공유 자료/ueb_nameth_rbmt`에 클론하고(프로젝트 기준 상대 경로 `../../01_공유 자료/ueb_nameth_rbmt`, 폴더 이동 2026-12-14) `pyproject.toml`의 `[tool.uv.sources]`로 연결되어 있다(editable). pip 환경은 `pip install -e "../../01_공유 자료/ueb_nameth_rbmt"`.
- 쓰는 API: `UEBConverter().text_to_braille(text, grade=1|2)`, `NemethConverter().convert(tex)`. 엔진은 단어 사이를 일반 공백으로 내므로 비교 전에 `⠀`로 바꾼다.
- 엔진 출력은 **비교에만** 쓴다. TSV에 엔진 출력을 넣지 않는다. 엔진 코드는 이 프로젝트에서 고치지 않는다(문제는 보고만 한다).
- 엔진을 불러올 수 없으면(폴더 없음, 버전 다름) engine-checker는 멈추고 보고한다.

### 실행 도구
수집 로직은 매번 새로 짜지 않는다. **고정된 스크립트를 실행**하고, 에이전트는 실행 결과를 해석하고 예외를 처리한다. 의존성은 uv로 관리한다. 패키지를 추가하려면 사용자 승인을 받는다(`playwright`·`scrapy`·`scrapy-playwright`·엔진은 승인되어 추가됨, `matplotlib`·`seaborn`은 v4 보고서용으로 승인됨 2026-12-07). Playwright 브라우저는 `uv run playwright install chromium`으로 한 번 설치한다.

v4 도구는 모두 구현되어 있다(2026-12-08). 도구를 고친 뒤에는 `uv run pytest -q`가 통과해야 v4 작업을 이어 간다.

| 도구 | 실행 명령 | 사용 에이전트 | 역할 |
|---|---|---|---|
| `src/scraper/crawl.py` | `uv run python -m scraper.crawl --course C --unit N` | collector | Scrapy + Playwright 동적 수집. 페이지 GET, 연습 채점(보기별 클릭 제출), Answers·Text Version 펼치기, `fetch_log.jsonl`. 0=완료, 4=요청 한도로 중단(이어서 실행), 1=네트워크 오류, 3=차단 |
| `src/scraper/fetch.py` | (모듈) | (v1~v3 전용) | requests 요청·캐시 규칙. v4에서는 쓰지 않는다 |
| `src/scraper/pages.py` | (모듈) | analyst, parser | 3장 카탈로그 구현: 유형 판별, 기대 항목 수, 유형별 추출 |
| `src/scraper/sentences.py` | (모듈) | analyst, parser, writer, engine-checker | 문장 끝 찾기와 맞춤 |
| `src/scraper/paths.py` | (모듈) | 모든 도구 | `targets.csv` 읽기, 경로(`ROOT`, `OUTPUTS` = `outputs/4_th/`, `INTERIM` = `data/interim_v4/`, `RAW` = `data/raw_v4/`). 캐시 전용 로더 `load`·`cache_file` |
| `src/scraper/analyze.py` | `uv run python -m scraper.analyze --course C --unit N [--skip URL ...] [--sentence-table URL#i ...] [--word-table URL#i ...] [--exclude URL BRAILLE ...]` | analyst | 캐시로 페이지 분류, `plan.json` 생성. 0=ready, 2=needs_review, 1=캐시 없음·잘못된 인자 |
| `src/scraper/parse.py` | `uv run python -m scraper.parse --course C --unit N` | parser | `plan.json`대로 추출, `parsed.jsonl` 생성. 0=성공, 1=실패 |
| `src/scraper/grade1.py` | (모듈) | writer | grade 1 고정 대응표와 변환 규칙(1장) |
| `src/scraper/write.py` | `uv run python -m scraper.write --course C --unit N` | writer | 정제, 문장 분리(지문은 행 분리), 수식 표기, grade 1 후보, `processed.jsonl`·`normalize_log.jsonl` 생성. 0=성공, 1=입력 없음·쓸 수 없는 셀, 2=사용자 확인 필요 |
| `src/scraper/engine_check.py` | `uv run python -m scraper.engine_check --course C --unit N` | engine-checker | 엔진 비교, grade 1 선별, `engine_check.jsonl`·`sentence_check.jsonl`·TSV 생성. 0=성공, 1=입력 없음·엔진 없음 |
| `src/scraper/merge.py` | `uv run python -m scraper.merge --src outputs/4_th --out "outputs/4_th/데이터 병합_v4.csv"` | 메인 | Unit별 TSV를 `targets.csv` 순서로 하나의 CSV로 합친다. 행을 고치거나 빼지 않는다(v4는 4열) |
| `src/scraper/clean.py` | `uv run python -m scraper.clean --merged "outputs/4_th/데이터 병합_v4.csv" --out outputs/5_th/braillebrain_clean_data.csv` | 메인 | v5 학습 데이터셋 정제(6장): block·code → 중복 삭제 → Grade `NA` → 점자 연속 공백 정리 → notation·id → 8열 쓰기. 6장 검증 항목을 모두 통과해야 파일을 쓰고 수치를 출력한다. 0=성공, 1=입력 오류·검증 실패. 검증 수정(6장)을 정제 전에 적용한다(`--no-corrections`로 끌 수 있다). `tests/test_clean.py`가 검증 수정 없는 결과를 정답 `data/answer/braillebrain_clean_data.csv`와 바이트 비교한다 |
| `scripts/plot_accuracy.py` | `uv run python scripts/plot_accuracy.py --interim data/interim_v4 --out outputs/4_th/reports` | 메인 | 보고서 1·2 그래프와 요약(5장) |
| `scripts/validate_merged.py` | `uv run python scripts/validate_merged.py --merged "outputs/4_th/데이터 병합_v4.csv" --src outputs/4_th` | 메인 | 병합본 검증: 형식, Unit별 파일과 같은지, 원본(`data/raw_v4`) 대조, 규칙 준수, grade 1 행 선별 상태. 행의 표기·grade는 Unit별 `engine_check.jsonl`로 정한다. 0=PASS, 1=FAIL, 2=검사 불가 |
| `scripts/validate_csv.py` | `uv run python scripts/validate_csv.py --course C --unit N` | validator | v4 검사 A·B(processed 항목마다 행 묶음을 다시 만들어 TSV와 맞춘다)와 참고 `NOTE`(`COUNT` 행 수, 엔진 유사도 하위 행, 의심 줄). 0=PASS, 1=FAIL, 2=검사 불가(입력 파일 없음). 출처 대조·누락(C)은 validator가 표본으로 직접 한다 |
| `scripts/rule_text.py` | `uv run python scripts/rule_text.py --book ueb\|tech\|tech2023\|nemeth --grep "검색어" [--context 400]` | 모든 에이전트·메인 | `docs/Rule/` 규정집 PDF 본문에서 검색어가 나오는 곳과 가장 가까운 조항 번호를 보여 준다(0장). 표준 라이브러리만 쓰고 파일을 만들지 않는다 |
| `tests/` | `uv run pytest -q` | 메인(코드 수정 후) | 네트워크 없이 확인한다(캐시 사용) |

- **Bash에서 사이트 경로를 인자로 넘길 때**(예: `--skip /uebliterary/unit3a`)는 명령 앞에 `MSYS_NO_PATHCONV=1`을 붙인다. Git Bash가 `/uebliterary/...`를 Windows 경로로 바꿔 버린다.
- **임시 확인 코드**는 `PYTHONIOENCODING=utf-8 uv run python -` 형태로 실행한다(`uv run` 없이 실행하면 bs4가 없고, cp949 콘솔에서는 점자 출력이 깨진다). 임시 파일은 만들지 않는다.
- 도구 코드를 고치는 것은 메인만 한다(2장). 고친 뒤에는 `uv run pytest -q`가 통과해야 한다.
- `fetch.py`, `crawl.py`의 요청 규칙 부분, `validate_csv.py`는 사용자 승인 없이 고치지 않는다(`validate_csv.py`의 v4 지원은 승인되어 반영됨 2026-12-08).

### 보류된 작업 (사용자가 요청할 때까지 만들지 않는다)
- 웹으로 영문 ↔ 점자 대응을 교차 확인하는 테스트 시뮬레이터
- 남은 TeX 구조(`\frac` 등)가 KaTeX로 렌더링되는지 검사하는 도구

---

## 5. 엔진 비교와 정확도 보고서 (v4, 사용자 결정 2026-12-07)

모든 행을 엔진과 비교해 수치를 남기고, 모든 Unit 수집이 끝나면 그래프로 확인한다. 보고서는 **두 개를 따로** 만든다.

### 공통 수치
- `exact`: 완전 일치 여부(엔진 공백을 `⠀`로 바꾼 뒤 비교)
- `similarity`: 1 − (칸 단위 편집 거리 ÷ 긴 쪽 칸 수), 0~1
- `len_braille`, `len_engine`: 칸 수(`⠀`와 셀 안 `\n` 제외)
- `words_match`: 점자 단어 수가 같은지
- `engine_version`: 엔진 버전

### 보고서 1: 엔진 변환 정확도 (`engine_check.jsonl`)
- 대상: **TSV의 모든 행**과 **TSV에 넣지 않은 모든 grade 1 후보**(`g1_unsupported`·`g1_unsplittable` 포함, 이때 `braille`은 빈 값이고 수치는 `null`).
  - grade 2 행: 사이트 점자 ↔ 엔진 grade 2. grade 1 후보: 규칙 결과 ↔ 엔진 grade 1. `site_grade: 1` 페이지의 grade 1 행: 사이트 점자 ↔ 엔진 grade 1.
  - Nemeth 항목(`course`가 `Nemeth`인 항목)은 문장 부분을 `UEBConverter`, 수식 부분을 `NemethConverter`로 비교해 `parts`에 부분별 수치를 함께 남긴다. 부분은 1장 "grade 1 생성 규칙"의 Nemeth 나누기(`⠸⠩ … ⠸⠱`)를 따르고, 전환 기호가 없는 항목은 전체를 수식 부분 하나로 본다.
- 한 줄: `{"line", "section", "print", "notation", "grade", "braille", "engine", "exact", "similarity", "len_braille", "len_engine", "words_match", "status", "parts", "item", "grade_basis", "engine_version"}`.
  - `item`: `processed.jsonl` 줄 번호(1부터). `grade_basis`: 그 항목의 사이트 점자 grade 판별 근거(1장 "Grade 행 규칙": `site_page`·`engine_g1`·`engine_g2`·`rule_g1`·`undetermined`).
  - `notation`: `text`(그 항목의 `latex_status`가 `no_math`인 기호 표기 행), `symbol`(그 밖의 기호 표기 행: `ok`·`latex_unsupported`·`latex_currency_conflict`), `latex`(LaTeX 표기 행).
  - `print`·`braille`·`engine`의 셀 안 줄바꿈은 실제 줄바꿈 문자(JSON `\n`)로 적는다(TSV의 두 글자 표기가 아니다).
  - 넣지 않은 grade 1 후보 기록(`line: null`)은 항목마다 하나이고 기호 표기로만 남긴다(`print`는 기호 표기 Print). LaTeX 표기에는 따로 남기지 않는다.
  - `line`: TSV 데이터 행 번호(헤더 다음 행이 1). TSV에 넣지 않은 grade 1 후보는 `null`.
  - `status`: grade 2 행은 `site`, grade 1 행은 `kept`·`kept_from_symbol`(LaTeX 표기 grade 1, `site_grade: 1` 항목의 LaTeX 표기 grade 1 포함)·`site`(사이트 점자를 grade 1로 판별한 항목의 기호 표기 grade 1), 넣지 않은 후보는 `g1_engine_mismatch`·`g1_unsupported`·`g1_unsplittable`. 엔진이 예외를 내면 `engine_error: true`를 더하고 수치는 `null`이다(행을 빼지 않는다).
  - `parts`: Nemeth 항목만 `[{"kind": "text"|"math", "braille", "engine", "exact", "similarity"}]`, 그 밖은 `null`.
- 수식 항목은 두 표기를 모두 비교한다. LaTeX 표기는 UEB 항목이면 `UEBConverter().text_to_braille(text, math_mode="ueb_technical")`, Nemeth 항목이면 `$` 안의 TeX를 `NemethConverter.convert`에 넣는다. 그래프는 표기별 일치율을 따로 보여 준다.
- 서체 태그(`<b>` `<i>` `<u>`)가 든 행은 엔진이 태그를 글자로 옮기므로 일치율이 낮다. 그래프에서 따로 묶어 보여 준다.
- 그래프(`outputs/4_th/reports/engine_accuracy/`): 과정·Unit·grade별 완전 일치율, 유사도 분포, 칸 수 비교, grade 1 선별 사유별 개수. 수치 요약은 같은 폴더 `summary.md` 하나.

### 보고서 2: 지문 문장 분리 정확도 (`sentence_check.jsonl`)
- 대상: `reading`, `assessment`의 모든 행(나눈 문장 `split`, 원래 한 문장 `single`, 나누지 못한 문단 `unsplit`). 기호 표기의 사이트 점자 행만 센다(grade 2 행, 사이트 점자를 grade 1로 판별한 항목은 그 grade 1 행).
- 한 줄: `{"line", "section", "paragraph", "sentence_index", "split", "print", "braille", "engine", "similarity", "len_braille", "len_engine", "len_ratio", "words_match", "en_sentences", "br_sentences", "engine_sentences", "engine_version"}`.
  - `line`은 TSV 데이터 행 번호, `paragraph`는 `processed.jsonl`의 `split_from`(원래 `parsed.jsonl` 줄 번호), `sentence_index`는 문단 안 순서(1부터).
  - 마지막 세 값은 그 문단의 영문·점자·엔진 결과 문장 수(같은 문장 끝 기준, `sentences.py`).
- 유사도가 낮은 문장은 경계가 어긋났을 가능성이 있어 engine-checker가 보고에 목록으로 남긴다. 빼는 기준값은 그래프를 본 뒤 사용자가 정한다(그 전에는 빼지 않는다).
- 그래프(`outputs/4_th/reports/sentence_split/`): 문장 유사도 분포, 칸 수 비율 분포, 문단별 문장 수 일치율, 과정·Unit별 요약. 수치 요약은 `summary.md` 하나.

### 보고서 만드는 때
- 4단계(합치기)에서 메인이 `scripts/plot_accuracy.py`로 만든다. Unit별 수치는 3단계에서 이미 쌓여 있으므로 엔진을 다시 돌리지 않는다.
- 보고서를 본 뒤 기준값(R5 유사도, 엔진이 다루지 못하는 행 묶기)을 사용자와 정해 `docs/개선사항.md`에 기록한다.

---

## 6. 학습 데이터셋 정제 (피드백 반영, 사용자 결정 2026-12-14)

근거 문서는 저장소 루트의 `braillebrain_clean_changes.md`(피드백)이고, **이 문서를 그대로 따른다**. 병합본 `outputs/4_th/데이터 병합_v4.csv`(원본, 피드백의 `__v4.csv`)를 정제해 학습용 묵자-점자 병렬 코퍼스 `outputs/5_th/braillebrain_clean_data.csv`(v5)를 만든다(`scraper.clean`). Unit별 TSV와 병합본은 바꾸지 않는다. 아래 규칙을 v4 병합본(9,371행)에 적용하면 피드백 문서의 수치가 모두 재현되고, 결과 파일이 피드백 최종 데이터셋 `data/answer/braillebrain_clean_data.csv`와 바이트 단위로 같았다(2026-12-14 확인). 그 뒤 줄 끝 붙임표 잇기로 병합본 한 행이 바뀌어 지금은 r04645 한 곳만 다르고, 최종 v5에는 아래 "검증 수정"을 더한다. `data/answer/`는 정답이므로 읽기만 한다.

### 파일 형식
| 항목 | 값 |
|---|---|
| 형식 | CSV(병합본과 같은 쉼표 구분, 필요한 셀만 따옴표) |
| 인코딩·줄바꿈 | `utf-8-sig`, 행 끝 CRLF |
| 열(8개, 순서 고정) | `id`, `block`, `code`, `Section`, `Print`, `Braille`, `Grade`, `notation` |

### 검증 수정 (사용자 결정 2026-12-14, `clean.correct`)
v5 검증에서 찾은 영문↔점자 불일치를 정제(처리 순서 1) **전에** 고친다. 병합본과 Unit TSV는 그대로 두고 정제 단계에서만 고친다. 고칠 행은 Print·Grade로 정확히 가리키고, 가리킨 행이 병합본에 없으면 오류로 멈춘다. 0장의 "점자를 만들지 않는다"·"Print를 고치지 않는다"보다 앞서는 사용자 지시다.
1. **점자에만 있는 출처 줄**: Braille이 `⠠⠎⠳⠗⠉⠑⠒⠀⠠⠺⠊⠅⠊⠏⠫⠊⠁⠀`(Source: Wikipedia)로 시작하고 Print가 `Source`로 시작하지 않으면 그 앞부분을 뗀다(6행).
2. **따옴표**: Print는 큰따옴표(사이트 원문 `&quot;`)인데 사이트 점자가 작은따옴표 `⠠⠦ … ⠠⠴`인 grade 2 6행(`clean.QUOTE_FIX`)은 영문 기준으로 `⠦ … ⠴`(UEB 7.6)로 바꾼다.
3. **사이트 원문 오류**: Foundation 16b `Measure ∠CED.`(점자는 ∠CDE)와 LaTeX 쌍을 같은 점자의 바른 예(Advanced 6 `Measure ∠CDE.`)대로 `CDE`로 고친다.
4. **오탈자**(고유명사·옛 철자·방언·인용 원문은 그대로): `incytokinesis` → `in cytokinesis`(grade 2 `⠔⠀⠉⠽⠞⠕⠅⠔⠑⠎⠊⠎`, grade 1 `⠊⠝⠀⠉⠽⠞⠕⠅⠊⠝⠑⠎⠊⠎`), `vesils` → `vessels`(`⠧⠑⠎⠎⠑⠇⠎`), `“Great Pestilence”'` → `“Great Pestilence”`(점자 `⠴⠄` → `⠴`), `India—" the roof of the world,"` → `India—“the roof of the world,”`(점자 그대로). 고친 점자는 엔진 grade 1·2 결과와 같다.
5. **띄어쓰기만 다른 같은 수식**: 같은 Braille·code에 공백만 다른 Print가 여럿이면 공백이 가장 적은(붙인) 표기로 모은다(`A = π r²`·`A = πr²` → `A=πr²`, `$C = 2\pi r$` → `$C=2\pi r$`). 공백을 지우지 않고 이미 있는 붙인 표기를 골라 LaTeX 명령 뒤 공백(`\pi r`)을 지킨다.
6. **띄어 쓴 줄임표**: Print의 `. . .` → `...`(UEB 7.3). 규칙 grade 1 점자 `⠲⠀⠲⠀⠲` → `⠲⠲⠲`. grade 2 사이트 점자는 그대로다.
- 그대로 두는 것: 글자와 wordsign이 같은 점자(Grade로 구분), 기호의 문자 코드 차이(`Δ`/`∆`, `-`/`−` 등), 사이트 점자가 규정과 어긋나 보이는 것(Nemeth `Sugar: C₆H₁₂O₆`의 terminator `⠸⠱` 없음, Nemeth 2022 Rule 4.2)은 보고만 한다.
- 검증 수정 뒤에 중복 삭제를 하므로 수정으로 같아진 행(위 3·5)은 처음 나온 행만 남는다.

### 처리 순서 (순서를 바꾸면 수치가 달라진다)
1. **블록·code 정하기**(원본 행마다)
   - `block`: 원본 행 순서를 따라가며, 아래 Section이 처음 나온 행부터 그 블록이다. 같은 단원 번호("Unit 1")가 여러 교재에 반복되므로 Section 이름만으로 정하지 않고 순서로 정한다.

     | block | 시작 Section |
     |---|---|
     | `UEB-Literary` | `Unit 1 The Braille Alphabet and Numbers [UEB § 1.1]` |
     | `Reading` | `Brain Boost Reading Workout 1` |
     | `UEB-Math` | `Unit 1 UEB Mode Review` |
     | `Nemeth` | `Unit 1 Intro to Nemeth Code` |

   - `code`(점자 체계): `Nemeth` 블록에서 Braille에 전환 기호 `⠸⠩` 또는 `⠸⠱`가 있으면 `UEB+Nemeth`, 없으면 `Nemeth`. 그 밖의 블록은 `UEB`.
2. **중복 삭제**: `Print`, `Braille`, `Grade`(원래 값), `code` 네 값이 모두 같은 행은 처음 나온 행 하나만 남긴다. Print·Braille이 같아도 Grade나 code가 다르면 다른 데이터로 남긴다. 남은 행의 순서는 원본 순서 그대로다(정렬·섞기 금지).
3. **Grade `NA`**: 아래 행의 Grade를 `NA`로 바꾼다. 그 밖은 원래 값(`1`·`2`)을 유지한다.
   - `Nemeth` 블록의 모든 행(축약 개념이 없는 수학 코드로 본다).
   - `UEB-Math` 블록에서 **두 글자 이상의 영어 단어가 없는** 행(순수 수식, Grade 1과 2의 점자가 같아 라벨에 정보가 없다). 판정: Print에서 LaTeX 명령(`\` + 영문자들, 예: `\frac`)을 지운 뒤 영문자가 두 글자 이상 이어지는 부분이 없으면 단어 없음이다. 단어가 있는 행은 축약이 실제로 쓰이므로 원래 Grade를 둔다(예: `\frac{distance}{rate} = time`).
4. **점자 연속 공백 정리**: Braille 안에 점자 공백 `⠀`(U+2800)가 두 칸 이상 이어진 곳을 한 칸으로 줄인다. 원인(줄 경계 들여쓰기, 수식 기호 뒤 이중 공백, 반복 기호 ditto 정렬 공백)과 관계없이 모두 줄인다. Print에는 정렬 정보가 없기 때문이다. 점자 셀과 단어 순서는 바꾸지 않는다. Print와 Section은 바꾸지 않는다(유니코드 정규화, `$` 제거 같은 변환도 하지 않는다).
5. **`notation`**(Print 표기 방식, 위에서부터 처음 맞는 것)
   - `latex`: Print 전체가 `$…$` 하나다(`$`로 시작하고 끝나며 `$`가 두 개뿐).
   - `latex_inline`: 그 밖에 `$`가 두 개 이상이다(문장 안 `$…$`, `$a$ or $b$`처럼 수식 여러 개).
   - `latex_bare`: `$` 구분자 없이 LaTeX 문법(`\` + 영문자, `^{`, `_{`)을 쓴다.
   - `plain`: 나머지(통화 `$` 하나만 있는 행 포함).
6. **`id`**: 정제 파일 안의 행 번호 `r00001`부터(다섯 자리).

### 검증 (정제 후 모두 맞아야 한다)
- 정제 파일의 각 행이 원본 행에 하나씩 대응하고, 대응하는 원본 행 번호가 처음부터 끝까지 증가한다(원본의 부분열).
- `Print`, `Section`은 대응 원본 행(검증 수정을 적용한 행)과 바이트 단위로 같다. `Braille`은 연속 공백을 줄인 행만 다르고, 다른 점은 공백 길이뿐이다.
- 중복(`Print`·`Braille`·`Grade`·`code` 기준) 0, Braille 연속 공백 0, Braille 앞뒤 공백 0, 연속 공백 정리로 새로 생긴 중복 0.
- Braille은 U+2800~U+28FF 문자만 쓴다. Grade는 `1`·`2`·`NA`만 쓴다.
- 수치를 보고한다: 행 수와 삭제 행 수(블록별, 같은 Section 안·다른 Section), Grade 변경 수(블록·변경별), 블록·code·notation 분포, 공백 정리 행의 `id`.
- v4 병합본 기준 기대값(피드백 문서): 9,371 → 9,152행(−219), Grade `1` 3,529 / `2` 4,253 / `NA` 1,370(Nemeth 2→NA 932, UEB-Math 2→NA 420, 1→NA 18), block UEB-Literary 1,602 / Reading 6,038 / UEB-Math 580 / Nemeth 932, code UEB 8,220 / Nemeth 802 / UEB+Nemeth 130, notation plain 8,306 / latex 575 / latex_inline 82 / latex_bare 189, 공백 정리 18행. 병합본이 바뀌면 수치도 바뀌므로 바뀐 이유를 보고한다. 위 값은 검증 수정 없는 값이다. 검증 수정을 더한 최종 v5(2026-12-14): 원본 85행 수정(Print 73칸, Braille 42칸), 9,371 → 9,144행(−227), Grade `1` 3,529 / `2` 4,251 / `NA` 1,364, block UEB-Literary 1,602 / Reading 6,038 / UEB-Math 575 / Nemeth 929, code UEB 8,215 / Nemeth 799 / UEB+Nemeth 130, notation plain 8,302 / latex 573 / latex_inline 81 / latex_bare 188, 공백 정리 18행.

### 일부러 손대지 않는 것 (학습 데이터 사용 시 주의)
- `$` 쌍둥이(같은 점자에 기호 표기·LaTeX 표기 행)는 지우지 않는다. 하나만 쓰려면 `notation`으로 거른다.
- Print·Braille은 같고 Grade나 code만 다른 행(v4 기준 57쌍, 예: `.` → `⠲`이 UEB Grade 1과 Nemeth 양쪽)은 남긴다.
- 같은 code·Grade·Print인데 Braille이 다른 행(v4 기준 4건: `$\triangle XYZ$`, `$\tan\theta = …$`, Nemeth `7`, Nemeth `!`)은 남긴다.
- Grade 1/2 쌍, `$` 쌍둥이, 여러 Section에 나오는 같은 Braille(v4 기준 82개)이 남아 있으므로, **학습/평가 세트는 무작위 행 단위가 아니라 묶음 단위로 나눈다**(같은 Print·Braille 묶음이 두 세트에 걸치지 않게).
