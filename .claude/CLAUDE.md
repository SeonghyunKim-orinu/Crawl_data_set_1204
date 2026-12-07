# 프로젝트 지침

이 프로젝트는 웹사이트에서 **영문(Print)과 점자(Braille) 대응 데이터**를 수집해 TSV로 저장한다.
수집 도구는 Python + BeautifulSoup4를 기본으로 한다.

## 0. 수집 원칙 (최우선, 다른 모든 규칙보다 앞선다)
이 데이터는 **언어 모델 학습용 골든 데이터셋**이다. 양보다 정확성이 우선이다.
- **사이트에서 영문과 점자가 1:1 쌍으로 확인되는 것만 수집한다.** 확인 근거의 예는 다음과 같다.
  - 본문에서 영문 바로 뒤에 점자가 붙어 있다.
  - 채점 결과에 정답(`The correct answer is: …`)이 공개되거나, 보기별로 제출했을 때 한 보기만 `Correct`다.
  - Answers 버튼이나 Text Version 버튼에 정답이 들어 있다.
- **점자를 만들거나 번역하지 않는다.** 영문을 점자로, 점자를 영문으로 옮긴 값은 단 한 건도 넣지 않는다(번역기, 자체 변환, 추측 모두 금지).
- **사이트 원문을 정확하게 옮기고, 쌍이 되는 문장은 빠뜨리지 않는다**(사용자 결정 2026-12-07). 원문에 없는 글자(따옴표 등)를 넣지 않는다.
- 쌍을 확인할 수 없는 항목은 버린다. 예: 정답이 공개되지 않는 객관식, 영문 없이 점자만 있는 배치, 영문과 점자의 내용이 다른 사이트 오류.
- 쌍이 맞는지 애매하면 **수집하지 않고 멈춘다**(`needs_review`). 의심스러운 쌍 하나가 빠진 쌍 하나보다 해롭다.

---

## 1. 산출물 규격 (고정, 임의 변경 금지)

### 파일 형식 (사용자 결정 2026-12-07)
| 항목 | 값 |
|---|---|
| 형식 | TSV (탭 구분). 따옴표 처리를 하지 않아(`csv.QUOTE_NONE`) 영문의 `"`가 원문 그대로 보인다 |
| 인코딩 | `utf-8-sig` (BOM 포함 UTF-8) |
| 줄바꿈 | 행 끝은 CRLF. **셀 안 문장 줄바꿈은 두 글자 `\n`으로 적는다**(한 행이 한 줄이다) |
| 헤더 | 첫 행은 반드시 `Section	Print	Braille` |
| 파일 단위 | Unit 하나에 파일 하나: `outputs/3_rd/{course}/Unit_{N}/Chapter{N}.tsv` (예: `outputs/3_rd/UEB_Foundation/Unit_1/Chapter1.tsv`). 이전 차수 `outputs/1_st/`(v1, CSV)와 `outputs/2_nd/`(v2)는 보존하고 덮어쓰지 않는다. 버전 폴더는 `paths.py`의 `OUTPUTS`·`INTERIM`이 정한다 |

저장 코드는 `write.py`에 있다(셀에 탭이나 원래 `\n` 글자가 있으면 오류로 멈춘다). 엑셀은 '데이터 → 텍스트/CSV에서 가져오기'로 연다.

### 열 정의 (3개 고정, 추가/삭제/순서 변경 금지)
| 열 | 내용 | 규칙 |
|---|---|---|
| `Section` | 데이터가 속한 단원/섹션 제목 | 사이트에 표시된 제목을 그대로 쓴다. 예: `Unit 1 The Braille Alphabet and Numbers [UEB § 1.1]`. 빈 값 금지 |
| `Print` | 영문 원문 | 사이트 원문 그대로 둔다. 대소문자, 구두점, 특수문자(`é`, `÷`, `π`, `…` 등)를 보존한다. 빈 값 금지 |
| `Braille` | `Print`에 대응하는 유니코드 점자 | U+2800~U+28FF 문자만 쓴다. 띄어쓰기는 점자 공백 `⠀`(U+2800)이다. 빈 값 금지 |

### 데이터 정제 규칙
- `Braille` 안의 탭과 일반 공백은 오류로 본다. 점자 공백 `⠀` 바로 옆의 일반 공백은 HTML 줄바꿈이 접힌 것이라 지우고(`⠀⠀` 방지), 나머지는 `⠀`로 바꾼다.
- 모든 셀의 앞뒤 공백을 지운다. `Braille` 셀 앞뒤의 점자 공백 `⠀`(들여쓰기)도 지운다. 문장 안의 `⠀`(같음표를 윗줄 단어 아래에 맞춘 연속 공백 포함)은 사이트 값 그대로 둔다.
- **문장 단위 줄바꿈**: 한 항목에 문장이 두 개 이상 있으면 **문장이 끝나는 곳마다** 셀 안 줄바꿈(`\n`)을 넣는다.
  - 기준은 **문장의 끝**이다. HTML 줄바꿈이나 화면 폭 때문에 줄이 바뀐 것으로는 나누지 않는다.
  - 문장 끝: 영문 단어가 `.` `!` `?`(뒤에 닫는 따옴표나 괄호가 붙을 수 있음)로 끝나고, 다음 단어가 대문자나 숫자로 시작하는 곳이다. `Mr.` `Dr.` `e.g.` 같은 약어와 한 글자 이니셜은 문장 끝이 아니다.
  - **한 단어짜리 문장은 따로 떼지 않는다**(`Hey!`, `Wow!`, `P.S.`). 뒤 문장에 붙이고, 마지막 조각이면 앞 문장에 붙인다. 예: `Hey! The score is a tie!`는 한 줄, `…saw the recipe. P.S. He also sold…`는 `…saw the recipe.` / `P.S. He also sold…`.
  - 점자는 **점자 쪽의 문장 끝으로** 나눈다(`sentences.py`). 점자 문장 끝은 단어가 `⠲`(.) `⠖`(!) `⠦`(?)로 끝나고(뒤에 `⠠⠄`, `⠴`가 붙을 수 있음), 다음 단어가 `⠠`나 `⠼`로 시작하는 곳이다.
    - 1순위: 영문과 점자의 문장 끝 개수와 종류가 순서대로 모두 같을 때 짝지어 나눈다.
    - 2순위: 단어 수가 같으면 같은 단어 위치에서 나누고, 나눈 자리의 점자가 문장부호로 끝나는지 확인한다.
    - 둘 다 안 되면 나누지 않고 사용자에게 확인한다(writer `NEEDS_USER`). 점자를 고쳐서 맞추지 않는다. 사이트 점자의 문장 사이 공백이 빠진 경우(`⠐⠜⠲⠠⠭`)도 이렇게 멈춘다.
  - `Print`와 `Braille`의 줄 수는 항상 같아야 한다.
- 중복 행은 임의로 삭제하지 않는다. 발견하면 보고만 한다.

### 정답 예시 (few-shot) — 산출물은 반드시 이 형태로만 만든다
파일을 텍스트로 열었을 때 보이는 그대로다(칸 사이는 탭). **이 밖의 것은 추가하지 않는다.**
```tsv
Section	Print	Braille
Unit 1 The Braille Alphabet and Numbers [UEB § 1.1]	welcome	⠺⠑⠇⠉⠕⠍⠑
Unit 1 The Braille Alphabet and Numbers [UEB § 1.1]	floor 18	⠋⠇⠕⠕⠗⠀⠼⠁⠓
Unit 1 Braille Alphabet Practice	a duck says quack	⠁⠀⠙⠥⠉⠅⠀⠎⠁⠽⠎⠀⠟⠥⠁⠉⠅
Unit 3 Practice	Can you call me?\nI will wait for you.	⠠⠉⠀⠽⠀⠉⠁⠇⠇⠀⠍⠑⠦\n⠠⠊⠀⠺⠀⠺⠁⠊⠞⠀⠿⠀⠽⠲
Unit 5 More Single-Cell Punctuation [UEB § 7.4]	"Hey, that is not fair!" he yelled.	⠦⠠⠓⠑⠽⠂⠀⠞⠀⠊⠎⠀⠝⠀⠋⠁⠊⠗⠖⠴⠀⠓⠑⠀⠽⠑⠇⠇⠫⠲
```
- 한 행은 항목(문장) 하나다. Section은 그 항목이 나온 페이지의 제목이다.
- 행 순서는 사이트에 나오는 순서 그대로다(Unit 안에서 페이지를 따라간 순서).
- 아래 두 항목은 나누지 않고 한 줄 그대로 둔다: `Hey! The score is a tie!`(한 단어 감탄사), `Mr. Goodman paid your bill.`(약어).

### 참고 파일 (`sample/` 폴더, 읽기 전용)
- `sample/Chapter1.csv`: 예전 CSV 규격으로 만든 Unit 1 정답 예시다. 형식(쉼표·따옴표)은 지금 규격과 다르지만 **값**(영문·점자·Section)은 기준이다. 테스트가 값으로 비교한다.
- `sample/예상 산출물.csv`: 사용자가 손으로 만든 초기 예시다. Section 이름을 대략 파악하는 데만 쓴다. Section 번호 오류, 빈 Section, Braille 속 탭·공백, 제각각인 여러 줄 형식이 있으니 따라 하지 않는다.
- `sample/` 안의 파일은 **수정, 이동, 삭제하지 않는다.**

### 금지 사항
- **점자를 직접 생성하지 않는다.** `Braille` 값은 반드시 웹사이트에서 수집한 값이어야 한다.
- 수집한 `Print` 원문을 고치지 않는다(맞춤법 교정, 대소문자 변경 등 금지). 이 문서가 정한 표시 정리(축약 괄호, 낭독 표시, 수식 표기)만 한다.

### 수식 표기 (사용자 결정 2026-12-07, 모든 과정 공통)
수식 구분자 `$…$`는 쓰지 않는다. `Braille`는 사이트의 점자 그대로다.
- **평문 수식은 사이트 글자 그대로 둔다**: HTML에 일반 문자로 적힌 수식은 바꾸지 않는다. 예: `3+3+3 < 10`, `9÷3 = 3`, `1¼ cups`, `C = 2πr`, `It is 90° outside.`, `100x52`, `Pages 12-15`. 통화 `$`도 원문 그대로(`$5.00`).
- **글자가 없는 수식(MathML 그림 수식, HTML 첨자)만 TeX 본문으로 쓴다.** 출처는 `<annotation encoding="application/x-tex">`의 원저자 TeX이고, 없으면 3장 "수식 관련 추가 규칙"의 고정 규칙으로 MathML 구조를 바꾼다.
  - **기호는 문자로 쓴다**: 기호 하나에 해당하는 명령은 그 문자로 바꾼다. `\times`→`×`, `\div`→`÷`, `\cdot`→`·`, `\pm`→`±`, `\leq`→`≤`, `\neq`→`≠`, `\approx`→`≈`, `\infty`→`∞`, `\pi`→`π`, `^\circ`→`°`, `\angle`→`∠`, `\triangle`→`△`, `\bigcirc`→`◯`, `\cup`→`∪`, `\rightarrow`→`→`, `\lbrack`→`[` 등(`write.py`의 `TEX_CHARS`). 명령 뒤 구분용 공백은 지우고(`7\cdot 8`→`7·8`), 원문에서 앞뒤로 띄어 있던 자리는 띄어쓰기를 살린다(`A ∪ B`).
  - **첨자는 유니코드 첨자 문자로 쓴다**: 첨자 내용이 모두 바꿀 수 있는 글자일 때만 바꾼다(위첨자 `0-9 + - = ( ) n i`, 아래첨자 `0-9 + - = ( )`). 예: `9²`, `H₂O`, `C₆H₁₂O₆`, `Fe²⁺`, `πr²`. 바꿀 수 없으면(`x^{2+y}`, 중첩 첨자) TeX 그대로 둔다.
  - **구조는 TeX 그대로 둔다**: 분수·근호·윗줄 같은 구조(`\frac{1}{2}`, `\sqrt{x}`, `\overline{x}`)와 함수 이름(`\sin`, `\log`), 공백 명령(`\ `)은 그대로다. 원문에 없는 다른 표기를 새로 만들지 않는다. 예: `x\ = \ \frac{- b ± \sqrt{b² - 4ac}}{2a}`.
  - 원저자 TeX 안의 연속 공백은 텍스트 추출 규칙대로 하나로 접는다(렌더링과 뜻이 같다). TeX 맨 앞·맨 끝의 공백 명령(`\ `)은 지운다.
- **공간 배치 수식**(세로셈, 나눗셈 배치, 그래프)은 영문 쌍이 없는 점자 줄 블록이므로 수집하지 않는다. 새로 만들지 않는다.

### 영문은 실제 영어만 (사용자 결정 2026-12-04, 12-07)
`Print`에는 실제 영단어와 영문만 들어간다. 점자 학습용으로 사이트가 덧붙인 표시는 빼거나 쓰지 않는다. **영문의 기호가 같은 행 점자에도 있으면 내용이고, 점자에 없으면 학습용 표시다.**
- 괄호 `()`, 대괄호 `[]`, 중괄호 `{}`는 대부분 실제 의미라 그대로 둔다. 예: `2(2+6)`, `buenos dias [good day]`, `{2, 4, 6, 8, 10}`, `iron(II)`, `f(x)`.
- **축약 위치 괄호만 지운다**: 축약되는 글자를 보여 주려고 단어 안에 넣은 소괄호이며 점자에 괄호 기호(UEB `⠐⠣ ⠐⠜`)가 없다. `(ch)ur(ch)` → `church`, `p(ar)k(ed)` → `parked`(`contraction_marks_removed`). 점자에 괄호 기호가 있거나 Nemeth 과정이면 지우지 않는다.
- **받아쓰기 낭독 표시를 지운다**: `dictation` Text Version의 `(comma)` 같은 표시는 점자에 괄호 기호가 없으면 앞 공백과 함께 지운다(`dictation_cue_removed`). 영문 `(` 수와 점자 `⠐⠣` 수가 같으면 모두 실제 괄호라 그대로 둔다(`for the Blind (APH) offers`). 영문 괄호가 더 많으면 사용자에게 확인한다.
- **약자 설명 줄은 영문으로 쓰지 않는다**: "실제 문장 → 약자 설명 줄(`The fst grade chn…`) → 점자" 순서면 실제 문장을 영문으로 쓴다. 약자 표기인지 확정할 수 없으면(예: `xs` ↔ `its`) 그 쌍을 버린다.
- **서체는 태그로 표시한다**: 같은 행 점자에 서체 기호(UEB 굵게 `⠘`, 기울임 `⠨`, 밑줄 `⠸` + 글자 `⠆`/단어 `⠂`/구절 `⠶`)가 있으면 사이트 HTML의 서체 태그를 영문에 `<b>…</b>`, `<i>…</i>`, `<u>…</u>`로 남긴다. 점자에 그 서체 기호가 없으면 태그를 버린다(사이트의 강조용 굵은 글씨). 예: `<b>W</b>ee <b>W</b>illy` ↔ `⠘⠆⠠⠺⠑⠑⠀⠘⠆⠠⠺⠊⠇⠇⠽`, `Mom's cookies are the <u>best!</u>` ↔ `…⠸⠂⠃⠑⠌⠖`.
  - Nemeth 서체 기호(굵게 `⠸⠰` 글자·`⠸⠼` 숫자, 기울임 `⠨⠰`·`⠨⠼`)도 같다: `1<b>7</b>8` ↔ `⠼⠂⠸⠼⠶⠼⠦`, `<i>a</i>` ↔ `⠨⠰⠁`. 점자의 Nemeth 서체 기호 수(`⠨⠼`는 `#` 기호이기도 해서 영문의 `#` 수만큼 뺀다)와 영문 태그 수가 다르면 서체를 다 나타낼 수 없으므로 쌍을 버린다(사이트 강조 `span.brlemphasis` 등).
  - 밑줄 `<u>`가 있는데 점자에 UEB 밑줄 기호가 없으면(Nemeth 15 `5<u>89</u>` ↔ 밑줄 수식 기호) 영문에 나타낼 수 없으므로 쌍을 버린다.
- **Nemeth 전환 설명 표시를 지운다**: 영문의 `(code switch)`는 점자 전환 기호 `⠸⠩`·`⠸⠱`를 설명한 학습용 표시라 지운다(`code_switch_note_removed`).
- **단어 하나짜리 항목**: 영문이 단어 하나면 점자가 **2칸 이상일 때만** 수집한다(`crops`↔`⠉⠗⠕⠏⠎`, `chance`↔`⠡⠨⠑`). 1칸이면 글자와 축약을 구분할 수 없어 수집하지 않는다(`you`↔`⠽`, `people`↔`⠏`, `excluded_single_cell_word`). 알파벳 글자 하나(`a`↔`⠁`)는 예외로 수집한다. 숫자·수식은 단어가 아니므로 해당하지 않는다.
- **축약어 자체는 수집하지 않는다**: 축약 기호를 나열한 표(`and for of the with`, Unit 2 b~z 표)와 글자 묶음(`ch`, `ance`)은 수집하지 않는다(3장 "표").

### 과잉 작업 금지 (요청받지 않은 것은 만들지 않는다)
- 열, 메타데이터, 인덱스, 출처 URL 열을 추가하지 않는다. 열은 `Section`, `Print`, `Braille` 세 개뿐이다.
- `outputs/3_rd/{course}/Unit_{N}/`에는 `Chapter{N}.tsv` **하나만** 둔다. 요약 파일, README, JSON, 엑셀 같은 다른 형식은 만들지 않는다.
- 행을 정렬, 중복 제거, 필터링, 병합하지 않는다.
- 여러 Unit을 하나로 합칠 때는 `scraper.merge`만 쓴다(사용자 요청 2026-12-07). 병합 파일은 버전 폴더마다 하나다: `outputs/1_st/데이터 병합_v1.csv`, `outputs/2_nd/데이터 병합_v2.csv`, `outputs/3_rd/데이터 병합_v3.csv`. 병합본은 `scripts/validate_merged.py`로 검증한다.
- 2장에 정의된 파일과 4장의 실행 도구 외에 새 파일, 폴더, 설정, 라이브러리를 만들지 않는다(예: 진행 기록 `run_log.md`를 만들지 않는다). 필요해 보이면 먼저 사용자에게 제안한다.
- 코드는 지금 필요한 기능만큼만 작성한다.

### 검증
산출물 검증은 braille-validator가 맡는다(2장). 검사 항목은 `.claude/agents/braille-validator.md`에 정의되어 있다.

---

## 2. 멀티 에이전트 구성

작업은 **Unit(Chapter) 단위**로 한다. 메인 에이전트가 하위 에이전트 4개를 **순서대로** 호출한다.

```
메인(오케스트레이터)
  ├─⓪ braille-analyst   : 페이지 구조 파악·파싱 계획  → data/interim_v3/{course}/unit{N}/plan.json
  ├─① braille-parser    : 계획대로 수집·파싱          → data/interim_v3/{course}/unit{N}/parsed.jsonl
  ├─② braille-writer    : 정제·TSV 기록               → outputs/3_rd/{course}/Unit_{N}/Chapter{N}.tsv, data/interim_v3/{course}/unit{N}/normalize_log.jsonl
  └─③ braille-validator : 검증(읽기 전용)             → 메인에게 PASS/FAIL 보고서 반환
```

하위 에이전트의 정의는 `.claude/agents/`에 있다. 하위 에이전트끼리는 대화 내용을 공유하지 않는다. **정보는 아래 파일과 메인의 호출 프롬프트로만 전달된다.**

### 실행 순서
- 하위 에이전트는 **한 번에 하나씩** 호출하고, 앞 단계의 보고를 받은 뒤에 다음 단계를 호출한다. 병렬 호출과 백그라운드 실행은 하지 않는다.
- 여러 Unit을 처리할 때도 **한 Unit을 ③ PASS까지 끝낸 뒤** 다음 Unit을 시작한다.
- 수집 대상 목록은 `docs/targets.csv`(`course,unit,url,title`)다. 사용자가 관리하며, 에이전트는 읽기만 한다.
- 처리 범위는 사용자가 정한다. 정하지 않았으면 먼저 묻는다.
- 새 버전을 시작할 때는 이전 버전의 중간 파일(`plan.json`의 옵션과 `decisions.md`)을 새 폴더로 복사해 두고, 이전 버전 폴더는 읽기만 한다. 사용자 결정은 반드시 `decisions.md`와 analyst 옵션(`plan.json`)에 남긴다(기록만 하고 옵션에 넣지 않아 데이터에 반영되지 않은 일이 있었다, 수정사항 M37).

### 메인 에이전트(이 세션)의 역할
- **분석·수집·기록·검증을 직접 하지 않는다.** 각 단계는 해당 하위 에이전트에게 맡긴다. 관문 확인을 위해 산출 파일을 읽고 행 수를 세는 일은 메인이 직접 한다.
- 하위 에이전트를 호출할 때는 대상 Unit, 입력·출력 경로, 할 일과 하지 말 일, (다시 맡길 때) 이전 실패 내용과 바꿀 점을 프롬프트에 명시한다.
- analyst 호출 프롬프트에는 그 Unit의 `decisions.md`에 적힌 결정(`--skip`, `--exclude`, `--sentence-table`, `--word-table`)을 넣는다.
- 하위 에이전트의 보고는 첫 줄이 `STATUS: OK`, `STATUS: FAIL`, `STATUS: NEEDS_USER` 중 하나다. 보고가 없거나 형식이 다르면 `FAIL`로 본다.

### 관문(gate)과 예외 처리
| 단계 | 통과 조건 | 통과하지 못했을 때 |
|---|---|---|
| ⓪ analyst | `plan.json`이 있고 `status`가 `ready` | `needs_review` → **멈추고** `issues`를 사용자에게 보여 준다(아래 "사용자 결정 반영"). 차단(`BLOCKED`) → 4장 "차단되었을 때". 네트워크 오류 → 멈추고 보고 |
| ① parser | `parsed.jsonl`의 페이지별(`source_url`별) 항목 수가 `plan.json`의 `expected_count`와 모두 같음 | 차단 → 4장. 계획과 HTML이 다르다는 보고 → analyst를 다시 실행. 일시적인 네트워크 오류 → parser를 다시 실행. 그 밖의 이유 → 멈추고 보고 |
| ② writer | TSV가 있고, 출력 행 수가 `parsed.jsonl` 행 수에서 정책으로 제외한 행(`excluded_single_cell_word`)을 뺀 수와 같음. 수집할 항목이 0개인 Unit은 TSV 없이 정상 종료 | 문장 분리 위치를 맞출 수 없음(`NEEDS_USER`) → 멈추고 해당 항목을 사용자에게 보여 준다. 그 밖의 이유 → writer를 다시 실행 |
| ③ validator | `결과: PASS` | 보고서의 "FAIL 원인 추정"에 적힌 단계부터 다시 실행한다 |

- **재시도 한도**: Unit 하나에서 다시 실행하는 횟수는 모든 단계를 합쳐 **최대 2회**다. 넘으면 멈추고 사용자에게 보고한다.
- 같은 지시로 똑같이 다시 실행하지 않는다. 다시 실행된 단계는 자기 출력 파일을 **처음부터 다시 쓴다**.

### 사용자 결정 반영 (`needs_review`일 때)
analyst가 `needs_review`를 내면 사용자에게 아래 선택지를 제시하고 답을 받는다.
1. **새 유형으로 추가**: 사용자가 추출 규칙을 승인하면 메인이 3장 카탈로그에 추가하고, parser에게 추출 코드 추가를 맡긴 뒤 analyst를 다시 실행한다.
2. **이 페이지 제외**: analyst를 `--skip URL`로 다시 실행한다.
3. **이 항목만 제외**: 페이지의 다른 쌍은 맞고 한 쌍만 틀리면(사이트 오류 등) analyst를 `--exclude URL 점자`로 다시 실행해 그 쌍만 뺀다.
4. **작업 중단**

사용자 결정과 날짜는 `data/interim_v3/{course}/unit{N}/decisions.md`에 메인이 기록한다. 다음 Unit에서도 같은 상황이면 이 기록을 근거로 사용자에게 다시 확인한다.

### 최종 보고 (Unit마다)
산출물 경로, 전체 행 수와 Section별 행 수, 정제로 바뀐 셀 수, 검증 결과 요약(validator의 `NOTE` 의심 줄 포함), `skip`·`exclude`한 항목과 사용자 확인이 필요한 항목.

### 단계 간 전달 파일 (N = Unit 번호)
| 경로 | 작성자 | 내용 |
|---|---|---|
| `data/raw/` | analyst(GET, 객관식 보기별 채점 POST), parser(연습 채점 POST) | 원본 HTML 캐시. 파일 이름 규칙은 4장 |
| `data/interim_v3/{course}/unit{N}/plan.json` | analyst | 파싱 계획(형식은 analyst 정의 참고) |
| `data/interim_v3/{course}/unit{N}/parsed.jsonl` | parser | 한 줄에 항목 하나: `{"section", "print", "braille", "source_url"}`. `source_url`은 `plan.json`의 `url`과 같은 값이다 |
| `data/interim_v3/{course}/unit{N}/normalize_log.jsonl` | writer | 정제로 바뀐 셀마다 한 줄: `{"line", "field", "before", "after", "reason"}`. 정책으로 뺀 행은 `field`가 `row`다 |
| `data/interim_v3/{course}/unit{N}/decisions.md` | 메인 | 사용자 결정 기록 |
| `outputs/3_rd/{course}/Unit_{N}/Chapter{N}.tsv` | writer | 최종 산출물(1장 규격) |

### 공통 범위 제한
- 각 에이전트는 **자기 출력 경로에만 쓴다.** 다른 단계의 파일은 읽기만 한다.
- 맡은 단계가 아닌 작업을 하지 않는다.
- 새 라이브러리 설치, 프로젝트 구조 변경, 이 문서의 수정은 사용자 승인 후에만 한다.

---

## 3. 페이지 유형 카탈로그

대상 사이트는 `https://braillebrain.aphtech.org`이고, robots.txt는 전체 허용이다. 과정별 페이지 목록은 `docs/targets.csv`를 따른다.

| course | 목차 | Unit 이름 | 페이지 수 | 산출물 예 |
|---|---|---|---|---|
| `UEB_Foundation` | `/uebliterary` | 1~21 | 90 | `outputs/3_rd/UEB_Foundation/Unit_1/Chapter1.tsv` |
| `UEB_Foundation_Assessments` | `/uebfa` | 학년: PPK, PK, K, 1~12 | 261 | `outputs/3_rd/UEB_Foundation_Assessments/Unit_PPK/ChapterPPK.tsv` |
| `UEB_Advanced` | `/uebadvanced` | 1~13 | 25 | `outputs/3_rd/UEB_Advanced/Unit_3/Chapter3.tsv` |
| `Nemeth` | `/nemeth` | 1~21 | 50 | `outputs/3_rd/Nemeth/Unit_2/Chapter2.tsv` |

아래 표는 **확인된 유형만** 적은 것이다. 여기에 없는 유형은 추측해서 파싱하지 않는다.

| 유형 | URL 예 | 영문(Print) | 점자(Braille) | 기대 항목 수 |
|---|---|---|---|---|
| `lesson` | `/uebliterary/unit1` | ① 문단 쌍: 점자 문단 **바로 앞 형제**인 `<p>`(`.braille` 없음) 또는 `<math>`. ② 표(아래 "표") | ① 텍스트 전체가 점자인 `<p>`. ② 표의 점자 칸 | 아래 "본문 쌍 규칙"을 통과한 쌍 수 + 수집하는 표의 행 수 |
| `practice` | `/uebliterary/practice/1a` | ① 옮겨 쓰기 문제: 채점 결과의 `The correct answer is: …`. ② **영문↔점자 객관식·Yes/No**(아래 "객관식") | ① `label.braille`(`for="QuestionN"`). ② 정답 보기 점자 또는 문항 점자 | 옮겨 쓰기 문제 수 + 정답이 확인된 객관식 쌍 수 |
| `reading` | `/uebliterary/unit1reading`, `/uebfa/short01A` | `.colcontent p`(숨겨진 Answers) | `div.braille` | 아래 "지문 맞춤 규칙"으로 짝지은 수 |
| `assessment` | `/uebfa/practice/01_lp_assessment_a_fieldtrip` | `.colcontent p` | `div.braille` | `reading`과 같게 **지문만** 수집. 함께 있는 객관식은 영문 없이 점자만 있어 제외 |
| `dictation` | `/uebfa/audio/Dict_01_A` | Text Version 텍스트(`1. people~2. kids…`). 문항 번호 `N. `은 떼고, 번호가 1부터 차례로 맞아야 한다 | 채점 결과 `The correct answer is:` 뒤의 `div.braille` | `<audio>`의 개수 |
| `choice_only` | `/uebfa/practice/MC_01_A` | 수집하지 않음 | 수집하지 않음 | 0. 영문↔점자를 묻는 문항이 없는 객관식(점자 문장 빈칸 채우기 등). **항상 `skip`** |
| `no_pairs` | `/uebliterary/unit18b`(세로셈), `/uebliterary/unit20a`, `/nemeth/unit16a`, `/uebadvanced/unit12`(그래프) | 수집하지 않음 | 수집하지 않음 | 0. **항상 `skip`**, 사유를 notes에 |
| `writing` | `/uebliterary/unit3writing` | 수집하지 않음 | 수집하지 않음 | 0. 사이트에 점자 정답이 없다. **항상 `skip`** |
| `skip` | — | 수집하지 않음 | 수집하지 않음 | 0. 위 유형과 **사용자가 지시한 페이지에만** 쓴다 |

- **텍스트 추출**: 브라우저에 보이는 텍스트를 쓴다. HTML 소스의 개행, 들여쓰기, `<br>`은 공백 하나로 접는다. 파싱 전에 HTML5 문자 이름(`&xutri;` `&bigcirc;`)을 문자로 푼다(lxml이 풀지 못한다). 표지 문자 `&lt; &gt; &amp;`는 그대로 둔다.
- **Unit의 범위**: `targets.csv`에서 `course`와 `unit`이 같은 페이지들이 한 Unit이다. `h1`이 비어 있으면 `targets.csv`의 링크 제목을 Section으로 쓴다. 둘 다 없으면 `needs_review`.

#### 본문 쌍 규칙 (`lesson`)
- **단어 수 검사**: 영문과 점자의 단어 수가 다른 쌍은 제외한다(설명문, 기호 이름 `Capital Letter`↔`⠠`). 수식·숫자 기호가 든 영문은 띄어쓰기 규칙이 달라 검사하지 않는다. Nemeth 전환 기호(`⠸⠩`, `⠸⠱`, 문장부호가 붙은 `⠸⠱⠦`)는 세지 않는다.
- **줄이 나뉜 점자**: 한 문장의 점자가 화면 폭 때문에 2~3줄의 `<p>`로 나뉘면, 앞 영문에 영단어가 있고 줄을 `⠀`로 이은 점자와 단어 수가 같을 때 한 쌍으로 쓴다. 4줄 이상이거나 영단어가 없으면 세로셈 같은 배치로 보고 버린다.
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
- **수집하지 않는 표**: 축약어 자체를 나열한 표(`and for of the with`, `ch sh th wh ou st`, `in en`), 축약 위치 괄호 표(`(ch)ur(ch)`), 기호·서체·도형 이름표(`Bold Italic Underline Script`, `Square Circle Triangle`), 로마 숫자표. 지정하지 않으면 수집하지 않는다.
- Foundation Unit 1(알파벳·숫자 표)은 모든 표를 칸마다 수집한다.

#### 객관식 (`practice`, 사용자 결정 2026-12-07)
- 대상: "How would you braille the following sentence?"/"Which sentence is brailled correctly for:" + 영문(legend) + 점자 보기들, 그리고 "Is this sentence brailled correctly for:" + 영문 + 점자(legend) + Yes/No 보기. 점자만 있는 문항, 짝짓기, 영문 보기는 대상이 아니다.
- 정답 확인: 모든 객관식을 보기 k로 골라 제출한 채점 페이지를 보기마다 받는다(`fetch.submit_choice`, 마지막 보기는 `submit_practice`와 같다). **정확히 한 보기만 `Correct`이고, 채점 페이지에 그 보기가 실제로 체크된 문항만** 쓴다.
- 3지선다: 영문 ↔ 정답 보기의 점자. Yes/No: **정답이 Yes일 때만** 영문 ↔ 문항 점자(정답 No는 일부러 틀린 점자다). 둘 다 단어 수가 맞아야 한다.
- 보기별 제출은 analyst가 기대 항목 수를 셀 때 한다(캐시 `answers_{경로}_choice{k}.html`). parser는 캐시를 쓴다.

#### 지문 맞춤 규칙 (`reading`, `assessment`)
먼저 출판 정보 줄(`Publisher:`, `Source:`, 웹 주소)을 빼고 아래 순서로 맞추고, 실패하면 모든 문단으로 다시 맞춘다(`Source: Wikipedia`는 점자에 있을 때가 있다). 처음으로 **방법이 딱 하나**인 것을 쓴다.
1. 건너뛰기 없이 단어 수 맞춤
2. 페이지 제목(h1)과 같은 첫 영문 문단만 빼고 맞춤(예: `PPK1`, `LIST 1A`)
3. 점자에 없는 영문 문단을 1개, 그다음 2개까지 건너뛰며 맞춤
4. **문장 끝 맞춤**: 앞쪽의 문장부호 없는 문단(제목, 저자)은 점자 덩어리 하나와 단어 수가 같으면 쌍, 아니면 점자에 없는 줄로 보고 건너뛴다. 나머지를 문장 끝으로 맞춘다. 단 건너뛴 줄의 단어 수만큼 점자 첫 문단이 길면 그 줄이 점자에 있는 것이므로(점자에만 제목이 붙은 쌍) 실패로 본다(Assessments 7 `short07F`, 12 `the_scarlet_letter`).
5. 그래도 안 되면, 제목을 빼고 영문이 **한 문단뿐인** 지문에 한해 그 문단과 남은 점자 전체를 쌍으로 삼는다. 점자가 제목과 본문이 한 덩어리라 제목을 떼어 낼 수 없으면 실패다.
- 모두 실패하면 `unknown`이다(영문과 점자의 내용 자체가 다른 경우).

#### 수식 관련 추가 규칙
- TeX 주석이 없는 MathML은 고정 규칙으로 바꾼다(`pages.py`의 `mathml_to_tex`): `mfrac`→`\frac{}{}`, `msqrt`→`\sqrt{}`, `msup`→`^{}`, 맨 바깥 `mtext`→일반 텍스트. 대응표에 없는 요소나 기호(예: `mtable` 세로셈, `menclose`)가 있으면 그 쌍은 쓰지 않는다. 선 없이 쌓은 수(`mfrac linethickness="0"`)는 분수가 아니다: 원소 기호 앞이면 질량수·원자번호(`^{14}_{6}C` → `¹⁴₆C`)로 쓰고, 그 밖은 쌍을 쓰지 않는다.
- **HTML 첨자**: `<math>` 밖의 `<sub>`·`<sup>`는 첨자가 붙은 단어 하나를 수식으로 보고 `_{X}`·`^{X}`로 적은 뒤 1장 규칙대로 첨자 문자로 쓴다(`9<sup>2</sup>`→`9²`, `H<sub>2</sub>O`→`H₂O`, `Fe<sup>2+</sup>`→`Fe²⁺`). 단어 안에 글자·숫자·`π`·`+ - −`·첨자 말고 다른 것이 있으면(`x-y²`, `Al(OH)₃`) 그 쌍은 쓰지 않는다. 숫자 뒤 서수 `<sup>st|nd|rd|th</sup>`와 기호뿐인 첨자(`®`)는 점자에 첨자 표시자가 없어 평문으로 합친다.
- Nemeth 점자도 사이트 값 그대로 저장한다.

---

## 4. 공통 수집 규칙과 실행 도구

### 요청 규칙 (analyst와 parser 공통, `fetch.py`가 구현)
사이트는 **Cloudflare 뒤에 있다.** 차단을 피하는 것이 수집 속도보다 우선이다.
- 요청은 `requests` 세션 하나로 한 번에 하나씩만 보낸다. 브라우저 형식 헤더, 타임아웃 30초.
- **요청 간격**은 2~3.5초 사이에서 무작위로 정한다. 프로세스가 새로 시작될 때도 첫 요청 전에 쉰다.
- 한 번 실행에서 보낼 수 있는 요청은 **최대 60회**다.
- 연결 오류, 타임아웃, 일시적인 5xx → 5초, 15초, 45초 간격으로 최대 3회 다시 시도한다. 그래도 실패하면 멈추고 보고한다(종료 코드 1).
- **차단 신호**(429·403, `#content` 없는 챌린지 페이지, `Retry-After` 120초 초과) → 즉시 멈춘다(종료 코드 3).
- 419(CSRF 만료) → 문제 페이지를 새로 받아 한 번만 다시 제출한다.
- **정상 페이지(`#content`가 있는 HTML)만 캐시한다.**

### 차단되었을 때 (종료 코드 3, `BLOCKED`)
- 메인은 **진행 중인 Unit과 남은 Unit을 모두 멈추고** 사용자에게 보고한다. 다시 시작하려면 사용자 승인이 필요하다.
- 간격을 줄이거나, 헤더나 IP를 바꾸는 식으로 차단을 우회하지 않는다.

### 캐시 규칙
- 파일 이름: URL 경로의 `/`를 `_`로 바꾼다. 예: `/uebliterary/practice/1a` → `data/raw/uebliterary_practice_1a.html`
- 연습 문제 채점 결과: `data/raw/answers_{URL 경로}.html`(모든 객관식에 마지막 보기를 고른 제출과 같다). 보기 k로 제출한 결과: `answers_{URL 경로}_choice{k}.html`.
- 캐시가 있으면 요청하지 않는다. 캐시를 지우고 새로 받는 것은 **사용자가 승인했을 때만** 한다.

### 실행 도구
수집 로직은 매번 새로 짜지 않는다. **고정된 스크립트를 실행**하고, 에이전트는 실행 결과를 해석하고 예외를 처리한다. 의존성은 uv로 관리한다. 패키지를 추가하려면 사용자 승인을 받는다. 동적 크롤링용 `playwright`·`scrapy`·`scrapy-playwright`는 사용자 승인으로 추가되어 있지만(2026-12-07) 아직 이 파이프라인의 도구는 쓰지 않는다. 쓰게 되더라도 위 요청 규칙(한 번에 하나, 2~3.5초 간격, 차단 시 중단)과 0장 수집 원칙이 그대로 적용된다.

| 도구 | 실행 명령 | 사용 에이전트 | 역할 |
|---|---|---|---|
| `src/scraper/fetch.py` | (모듈) | analyst, parser | 요청·캐시 규칙, 채점 제출(`submit_practice`, `submit_choice`) |
| `src/scraper/pages.py` | (모듈) | analyst, parser | 3장 카탈로그 구현: 유형 판별, 기대 항목 수, 유형별 추출 |
| `src/scraper/sentences.py` | (모듈) | analyst, parser, writer | 문장 끝 찾기와 맞춤 |
| `src/scraper/paths.py` | (모듈) | 모든 도구 | `targets.csv` 읽기, 경로(`outputs/3_rd/`, `data/interim_v3/`) |
| `src/scraper/analyze.py` | `uv run python -m scraper.analyze --course C --unit N [--skip URL ...] [--sentence-table URL#i ...] [--word-table URL#i ...] [--exclude URL BRAILLE ...]` | analyst | 페이지 순회, `plan.json` 생성. 0=ready, 2=needs_review, 1=네트워크 오류·잘못된 인자, 3=차단 |
| `src/scraper/parse.py` | `uv run python -m scraper.parse --course C --unit N` | parser | `plan.json`대로 추출, `parsed.jsonl` 생성. 0=성공, 1=실패, 3=차단 |
| `src/scraper/write.py` | `uv run python -m scraper.write --course C --unit N` | writer | 정제, 문장 분리, 수식 표기, `normalize_log.jsonl`과 TSV 생성. 0=성공, 1=입력 없음·TSV로 쓸 수 없는 셀, 2=사용자 확인 필요 |
| `src/scraper/merge.py` | `uv run python -m scraper.merge --src outputs/3_rd --out "outputs/3_rd/데이터 병합_v3.csv"` | 메인(사용자 요청 시) | Unit별 CSV·TSV를 `targets.csv` 순서로 하나의 CSV로 합친다. 행을 고치거나 빼지 않는다 |
| `scripts/validate_merged.py` | `uv run python scripts/validate_merged.py --merged "outputs/3_rd/데이터 병합_v3.csv" --src outputs/3_rd` | 메인 | 병합본 검증: 형식, Unit별 파일과 같은지, 원본(`data/raw`) 대조, 규칙 준수. 0=PASS, 1=FAIL, 2=검사 불가 |
| `scripts/validate_csv.py` | `uv run python scripts/validate_csv.py --course C --unit N` | validator | 검사 A·B와 의심 줄 `NOTE`. 0=PASS, 1=FAIL, 2=검사 불가 |
| `tests/` | `uv run pytest -q` | 메인(코드 수정 후) | 네트워크 없이 확인한다(캐시 사용) |

- **Bash에서 사이트 경로를 인자로 넘길 때**(예: `--skip /uebliterary/unit3a`)는 명령 앞에 `MSYS_NO_PATHCONV=1`을 붙인다. Git Bash가 `/uebliterary/...`를 Windows 경로로 바꿔 버린다.
- **임시 확인 코드**는 `PYTHONIOENCODING=utf-8 uv run python -` 형태로 실행한다(`uv run` 없이 실행하면 bs4가 없고, cp949 콘솔에서는 점자 출력이 깨진다). 임시 파일은 만들지 않는다.
- 도구 코드를 고치는 것은 메인이 지시했을 때만 한다. 고친 뒤에는 `uv run pytest -q`가 통과해야 한다.
- `fetch.py`와 `validate_csv.py`는 사용자 승인 없이 고치지 않는다.

### 보류된 작업 (사용자가 요청할 때까지 만들지 않는다)
- 웹으로 영문 ↔ 점자 대응을 교차 확인하는 테스트 시뮬레이터
- 남은 TeX 구조(`\frac` 등)가 KaTeX로 렌더링되는지 검사하는 도구
