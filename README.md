# Crawl_data_set_1204 · 영문 ↔ 점자 병렬 코퍼스

> 점자 학습 사이트 [braillebrain.aphtech.org](https://braillebrain.aphtech.org)에서 **영문(Print)과 점자(Braille)가 1:1로 확인되는 쌍**만 모아, 언어 모델 학습용 골든 데이터셋을 만드는 프로젝트입니다.

```
welcome            →  ⠺⠑⠇⠉⠕⠍⠑
Can you call me?   →  ⠠⠉⠀⠽⠀⠉⠁⠇⠇⠀⠍⠑⠦
9÷3 = 3            →  ⠼⠊⠐⠌⠼⠉⠀⠐⠶⠀⠼⠉
```

| 최종 데이터셋 (v5) | 행 | 출처 교재 | 점자 체계 |
|---|---|---|---|
| [`outputs/5_th/braillebrain_clean_data.csv`](outputs/5_th/braillebrain_clean_data.csv) | **9,144** | UEB 기초 · 읽기 평가 · UEB 수학 · Nemeth | UEB, Nemeth |

---

## 목차
1. [이 데이터는 무엇인가](#1-이-데이터는-무엇인가)
2. [데이터 미리 보기](#2-데이터-미리-보기)
3. [어떻게 만들었나](#3-어떻게-만들었나)
4. [품질은 어떻게 확인했나](#4-품질은-어떻게-확인했나)
5. [버전 이력](#5-버전-이력)
6. [직접 실행하기](#6-직접-실행하기)
7. [폴더 구조](#7-폴더-구조)
8. [상세 기록](#8-상세-기록)

---

## 1. 이 데이터는 무엇인가

### 영문 한 문장 ↔ 점자 한 문장
점자는 6개의 점(⠿)으로 한 칸을 만들고, 칸을 이어 글을 씁니다. 이 데이터셋의 한 행은 **사이트가 직접 보여 준 영문과 그 점자**입니다. 점자를 번역기나 추측으로 만들지 않았습니다.

### Grade 2(축약)와 Grade 1(비축약)
영어 점자(UEB)는 자주 쓰는 단어와 글자 묶음을 짧게 줄여 씁니다(축약). 같은 문장이라도 두 가지 형태가 있습니다.

| | 영문 | 점자 | 칸 수 |
|---|---|---|---|
| **Grade 2** (축약, 사이트 점자) | Can you call me? | `⠠⠉⠀⠽⠀⠉⠁⠇⠇⠀⠍⠑⠦` | 10 |
| **Grade 1** (비축약, 한 글자씩) | Can you call me? | `⠠⠉⠁⠝⠀⠽⠕⠥⠀⠉⠁⠇⠇⠀⠍⠑⠦` | 14 |

칸 수는 띄어쓰기(`⠀`)를 뺀 값입니다.

`can` → `⠉`, `you` → `⠽`처럼 단어 하나가 한 칸이 됩니다. 데이터는 두 형태를 `Grade` 열로 구분합니다. Grade 1 행은 고정 규칙으로 만들고, 점자 엔진의 결과와 **글자 하나까지 같을 때만** 넣었습니다.

### 원칙
- **확인된 쌍만**: 영문 바로 뒤의 점자, 채점 화면에 공개된 정답, Answers 버튼의 정답처럼 사이트가 짝을 보여 준 것만 모읍니다.
- **애매하면 버린다**: 의심스러운 쌍 하나가 빠진 쌍 하나보다 해롭다고 봅니다.
- **규정집 근거**: 판단이 필요하면 `docs/Rule/`의 공식 규정집(UEB 2024, 기술 지침, Nemeth 2022) 조항으로 정합니다.

---

## 2. 데이터 미리 보기

`outputs/5_th/braillebrain_clean_data.csv`의 실제 행입니다.

| id | block | code | Grade | notation | Print | Braille |
|---|---|---|---|---|---|---|
| r00027 | UEB-Literary | UEB | 1 | plain | welcome | ⠺⠑⠇⠉⠕⠍⠑ |
| r00236 | UEB-Literary | UEB | 2 | plain | Can you call me? | ⠠⠉⠀⠽⠀⠉⠁⠇⠇⠀⠍⠑⠦ |
| r00237 | UEB-Literary | UEB | 1 | plain | Can you call me? | ⠠⠉⠁⠝⠀⠽⠕⠥⠀⠉⠁⠇⠇⠀⠍⠑⠦ |
| r01007 | UEB-Literary | UEB | 2 | plain | `<b>W</b>ee <b>W</b>illy <b>W</b>ilson` | ⠘⠆⠠⠺⠑⠑⠀⠘⠆⠠⠺⠊⠇⠇⠽⠀⠘⠆⠠⠺⠊⠇⠎⠕⠝ |
| r00313 | UEB-Literary | UEB | 2 | plain | 9÷3 = 3 | ⠼⠊⠐⠌⠼⠉⠀⠐⠶⠀⠼⠉ |
| r00314 | UEB-Literary | UEB | 2 | latex | `$9\div3 = 3$` | ⠼⠊⠐⠌⠼⠉⠀⠐⠶⠀⠼⠉ |
| r01605 | Reading | UEB | 2 | plain | My good friend, Randy, and I were partners. | ⠠⠍⠽⠀⠛⠙⠀⠋⠗⠂⠀⠠⠗⠯⠽⠂⠀⠯⠀⠠⠊⠀⠶⠀⠐⠏⠝⠻⠎⠲ |
| r07649 | UEB-Math | UEB | NA | latex | `$5c = c \times 5$` | ⠼⠑⠰⠉⠀⠐⠶⠀⠉⠐⠦⠼⠑ |
| r08385 | Nemeth | UEB+Nemeth | NA | plain | Find the sum of 56+32. | ⠠⠋⠔⠙⠀⠮⠀⠎⠥⠍⠀⠷⠀⠸⠩⠀⠼⠢⠖⠬⠒⠆⠀⠸⠱⠲ |

**읽는 포인트**
- **서체**: 점자에 굵게 기호(`⠘`)가 있으면 영문에도 `<b>` 태그로 남깁니다.
- **수식 두 표기**: 같은 점자에 기호 표기(`9÷3 = 3`)와 LaTeX 표기(`$9\div3 = 3$`) 행이 함께 있습니다.
- **Nemeth 전환**: 문장 부분은 UEB, `⠸⠩ … ⠸⠱` 사이의 수식은 Nemeth 코드입니다.

### 열 설명

| 열 | 값 | 의미 |
|---|---|---|
| `id` | `r00001`… | 행 번호 |
| `block` | UEB-Literary 1,602 · Reading 6,038 · UEB-Math 575 · Nemeth 929 | 출처 교재 묶음 |
| `code` | UEB 8,215 · Nemeth 799 · UEB+Nemeth 130 | 점자 체계 |
| `Section` | 예: `Unit 1 The Braille Alphabet and Numbers [UEB § 1.1]` | 사이트의 단원 제목 |
| `Print` | 영문 원문 | 대소문자·구두점·특수문자를 그대로 둡니다 |
| `Braille` | 유니코드 점자(U+2800~U+28FF) | 띄어쓰기는 점자 공백 `⠀` |
| `Grade` | `2` 4,251 · `1` 3,529 · `NA` 1,364 | 축약 여부. 수학 코드(Nemeth)와 단어 없는 순수 수식은 `NA` |
| `notation` | plain 8,302 · latex 573 · latex_inline 81 · latex_bare 188 | 영문 표기 방식 |

> **학습/평가 세트를 나눌 때**: Grade 1/2 쌍, 수식 두 표기, 여러 단원에 나오는 같은 점자가 함께 있습니다. 행을 무작위로 나누지 말고 같은 Print·Braille 묶음이 한쪽 세트에만 들어가도록 나누세요.

---

## 3. 어떻게 만들었나

Claude Code 하위 에이전트 6개가 Unit(단원)마다 차례로 일하고, 마지막에 하나로 합쳐 정제합니다.

```mermaid
flowchart LR
    S[(braillebrain<br/>사이트)] --> C
    subgraph P1[1. 수집]
        C[collector<br/>Scrapy + Playwright<br/>페이지 렌더링·채점 제출]
    end
    subgraph P2[2. 가공]
        A[analyst<br/>페이지 유형 분류] --> R[parser<br/>영문·점자 추출] --> W[writer<br/>정제·문장 분리<br/>grade 1 후보]
    end
    subgraph P3[3. 엔진 비교]
        E[engine-checker<br/>엔진과 비교<br/>grade 1 선별] --> V[validator<br/>검증 PASS/FAIL]
    end
    subgraph P4[4. 합치기 · v5 정제]
        M[병합본<br/>9,371행] --> CL[clean<br/>검증 수정·중복·Grade·공백 정리] --> O[(학습 데이터셋<br/>9,144행)]
    end
    C --> A
    W --> E
    V --> M
```

| 단계 | 하는 일 | 결과 |
|---|---|---|
| 1. 수집 | 사이트를 브라우저로 열어 저장합니다. 객관식은 보기마다 실제로 클릭·제출해 정답을 확인합니다. 차단되지 않게 요청 간격 2~3.5초, 한 번에 하나만 보냅니다 | `data/raw_v4/` HTML 캐시 |
| 2. 가공 | 페이지 유형(본문, 연습 문제, 지문, 받아쓰기…)을 나눠 영문·점자 쌍을 꺼내고, 문장마다 한 행으로 나눕니다 | `data/interim_v4/` 중간 파일 |
| 3. 엔진 비교 | 모든 행을 점자 엔진 `ueb-braille`과 비교해 수치를 남기고, grade 1 후보를 엔진과 같을 때만 고릅니다 | Unit별 TSV 67개 |
| 4. 합치기·정제 | Unit 파일을 합친 뒤, 피드백 기준으로 중복 삭제·Grade 정리·메타데이터 열 추가를 합니다 | 학습 데이터셋 CSV |

**사이트의 어떤 화면에서 쌍을 찾나**

| 화면 | 예 | 영문 | 점자 |
|---|---|---|---|
| 본문 | `/uebliterary/unit1` | 점자 문단 바로 앞 문단 | 점자 문단 |
| 연습 문제 | `/uebliterary/practice/1a` | 채점 결과의 `The correct answer is: …` | 문항 점자 |
| 객관식 | 같은 페이지 | 문항의 영문 | 보기별 제출에서 정답 하나만 `Correct`인 보기 |
| 읽기 지문 | `/uebliterary/unit1reading` | Answers 버튼 안 영문 | 지문 점자 |
| 받아쓰기 | `/uebfa/audio/Dict_01_A` | Text Version 버튼 안 영문 | 채점 화면의 정답 점자 |

---

## 4. 품질은 어떻게 확인했나

모든 행을 점자 엔진 [`ueb-braille`](https://github.com/orinu-ai/ueb_nameth_rbmt) v5.10.1-beta와 비교했습니다. 엔진은 **확인용**이고, 데이터에는 항상 사이트 점자가 들어갑니다. 엔진과 달라도 사이트 점자를 고치지 않습니다.

**엔진과 얼마나 같은가**: 대부분의 행이 유사도 1.0(완전 일치)에 몰려 있습니다.

<img src="outputs/4_th/reports/engine_accuracy/similarity_hist.png" width="600" alt="엔진 유사도 분포">

| 과정 | Grade 2 문장 완전 일치율 | Grade 1 문장 완전 일치율 |
|---|---|---|
| UEB 기초(Foundation) | 95.5% | 96.8% |
| 읽기 평가(Assessments) | 96.3% | 100.0% |
| UEB 수학(Advanced) | 50.0% | 90.2% |
| Nemeth | 49.6% | — |

수식과 Nemeth의 일치율이 낮은 것은 엔진이 기술 점자를 다 다루지 못하기 때문입니다. 엔진과 다른 항목은 [`제외_내역_엔진_불일치.md`](outputs/4_th/reports/제외_내역_엔진_불일치.md)에 엔진 개선 자료로 정리했습니다.

**Grade 1 행은 어떻게 골랐나**: 규칙으로 만든 grade 1이 엔진과 같을 때만 넣었습니다(`kept`). 수식처럼 규칙으로 만들 수 없는 항목은 넣지 않았습니다(`g1_unsupported`).

<img src="outputs/4_th/reports/engine_accuracy/grade1_selection.png" width="600" alt="grade 1 선별 결과">

**지문 문장 나누기는 맞았나**: 지문 문단을 문장 단위로 나눴을 때, 영문·점자·엔진 결과의 문장 수가 같은 비율입니다.

<img src="outputs/4_th/reports/sentence_split/sentence_count_match.png" width="600" alt="문장 수 일치율">

검증 단계도 따로 있습니다. Unit마다 validator가 규격·출처·선별 기준을 확인하고(`scripts/validate_csv.py`), 병합본은 원본 HTML과 다시 대조합니다(`scripts/validate_merged.py`). 전체 수치는 [`engine_accuracy/summary.md`](outputs/4_th/reports/engine_accuracy/summary.md)와 [`sentence_split/summary.md`](outputs/4_th/reports/sentence_split/summary.md)에 있습니다.

---

## 5. 버전 이력

```mermaid
timeline
    v1 1차 수집 : 2,579행 · Unit별 CSV
    v2 재수집 : 2,412행 · 수정사항 반영
    v3 : 2,426행 · 문제 Unit 9개 수정
    v4 동적 수집 : 9,371행 · Grade 열 · 엔진 비교 · 4개 과정
    v5 학습 데이터셋 : 9,144행 · 피드백 기준 정제 · 검증 수정 · 8열
```

| 버전 | 파일 | 행 | 핵심 변화 |
|---|---|---|---|
| v1 | `outputs/1_st/데이터 병합_v1.csv` | 2,579 | Unit별 CSV를 합친 첫 수집 |
| v2 | `outputs/2_nd/데이터 병합_v2.csv` | 2,412 | 수정사항 U1~U14, M1~M34 반영 |
| v3 | `outputs/3_rd/데이터 병합_v3.csv` | 2,426 | v2에서 문제가 된 9개 Unit만 고침 |
| v4 | `outputs/4_th/데이터 병합_v4.csv` | 9,371 | `Grade` 열, Playwright 동적 수집, 엔진 비교, 문장 하나 한 행, 수식 두 표기. 4개 과정 전체 |
| **v5** | **`outputs/5_th/braillebrain_clean_data.csv`** | **9,144** | v4를 학습용으로 정제(중복 227행 삭제, Grade `NA` 1,364행, 열 4개 추가, 점자 연속 공백 18행 정리)하고, 검증에서 찾은 영문↔점자 불일치를 고쳤습니다(원본 85행). 검증 수정을 빼면 피드백 최종 데이터셋 `data/answer/`와 한 곳만 다릅니다(줄 끝 붙임표 잇기) |

v5 정제 규칙의 근거는 피드백 문서 [`braillebrain_clean_changes.md`](braillebrain_clean_changes.md)이고, 규칙 전문은 [`.claude/CLAUDE.md`](.claude/CLAUDE.md) 6장에 있습니다.

---

## 6. 직접 실행하기

**설치**: 엔진 저장소와 이 프로젝트를 아래 구조로 받습니다. 엔진은 `pyproject.toml`에서 상대 경로로 연결됩니다.

```
private/
├── 01_공유 자료/ueb_nameth_rbmt/                 # 엔진
└── 02_적응 과제/01_점자 언어의 특수성에 대하여/   # 이 프로젝트
```

```bash
git clone https://github.com/orinu-ai/ueb_nameth_rbmt.git "01_공유 자료/ueb_nameth_rbmt"
git clone https://github.com/SeonghyunKim-orinu/Crawl_data_set_1204.git "02_적응 과제/01_점자 언어의 특수성에 대하여"
cd "02_적응 과제/01_점자 언어의 특수성에 대하여"
uv sync                                 # Python과 의존 패키지 설치
uv run playwright install chromium      # 수집할 때만 필요
uv run pytest -q                        # 306개 통과(네트워크 없음)
```

**v5 데이터셋 다시 만들기** (네트워크 없이 몇 초)

```bash
uv run python -m scraper.clean --merged "outputs/4_th/데이터 병합_v4.csv" --out outputs/5_th/braillebrain_clean_data.csv
```

**파이썬에서 읽기**

```python
import csv

with open("outputs/5_th/braillebrain_clean_data.csv", encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))

pairs = [(r["Print"], r["Braille"]) for r in rows if r["Grade"] == "2" and r["notation"] == "plain"]
print(pairs[0])
```

수집부터 다시 하는 방법(멀티 에이전트, 명령 하나씩)은 [8. 상세 기록](#8-상세-기록)에 있습니다.

---

## 7. 폴더 구조

```
.claude/CLAUDE.md, agents/    # 수집 규칙과 하위 에이전트 6개 정의
src/scraper/                  # 수집·가공·엔진 비교·병합·정제 코드
scripts/                      # 검증, 보고서 그래프, 규정집 검색
tests/                        # 네트워크 없이 도는 테스트
docs/                         # 수집 대상 목록, 규정집 PDF, 요구사항·수정 이력
data/raw_v4/                  # 사이트 HTML 캐시
data/interim_v4/              # Unit별 중간 파일과 사용자 결정 기록
data/answer/                  # 피드백 최종 데이터셋(v5 정답)
outputs/4_th/                 # v4 Unit별 TSV, 병합본, 정확도 보고서
outputs/5_th/                 # v5 학습 데이터셋
dashboard/                    # 병합본을 영문·점자 묶음으로 보는 HTML
```

---

## 8. 상세 기록

아래는 작업 기록입니다. 규칙 전체는 [`.claude/CLAUDE.md`](.claude/CLAUDE.md), v4 요구사항은 [`docs/개선사항.md`](docs/개선사항.md), 수집 중 찾은 문제와 사용자 결정은 [`docs/수정사항.md`](docs/수정사항.md)에 있습니다.

<details>
<summary><b>v4 과정별 행 수와 표기별 행 수</b></summary>

v4 Unit별 파일은 `outputs/4_th/{course}/Unit_{N}/Chapter{N}.tsv`입니다(67개). 영문·점자 쌍이 없는 Unit은 파일이 없습니다.

| 과정 | v3 | v4 | v4 grade 2 | v4 grade 1 |
|---|---|---|---|---|
| UEB_Foundation | 561 | 1,635 | 895 | 740 |
| UEB_Foundation_Assessments | 1,361 | 6,160 | 3,302 | 2,858 |
| UEB_Advanced | 194 | 617 | 576 | 41 |
| Nemeth | 310 | 959 | 959 | 0 |

v4 표기별 행 수(`engine_check.jsonl`의 `notation`): 수식 없는 문장 7,928, 수식 기호 표기 760, LaTeX 표기 683.

</details>

<details>
<summary><b>v3 → v4 변경 (2026-12-07)</b></summary>

- `Grade` 열: 사이트 점자의 grade를 항목마다 판별합니다(축약이 있으면 grade 2, UEB Section 10). grade 2 항목에는 규칙으로 만든 비축약 grade 1 행을 엔진과 완전히 같을 때만 덧붙입니다.
- 지문(`reading`, `assessment`)은 문장 하나를 한 행으로 나눕니다. 영문과 점자의 문장 끝이 순서대로 같을 때만 나누고, 아니면 문단 전체를 한 행으로 둡니다.
- 수식 항목은 기호 표기(`9÷3 = 3`)와 LaTeX 표기(`$9\div3 = 3$`)를 모두 담습니다. 점자는 같은 사이트 점자입니다.
- 객관식은 보기마다 실제로 클릭·제출한 채점 화면으로 정답을 확인합니다(Playwright).

</details>

<details>
<summary><b>2026-12-09 추가 수집 (34개 Unit 재가공, 7,959 → 8,361행)</b></summary>

- **문장 하나 한 행**: 문장이 둘 이상인 항목(예: `Can you call me? I will wait for you.`)을 셀 안 줄바꿈 대신 문장마다 행으로 나눴습니다(13개 Unit, 8,361 → 8,531행). 나누는 위치는 영문·점자의 문장 끝(UEB Section 7)이 같은 곳이고, 점자는 사이트 점자를 그 자리에서 자르기만 합니다.
- **점자 → 영문 객관식**: 점자 legend와 영문 보기 문항에서, 보기별 제출로 정답이 정확히 하나 확인된 48문항. 보기 글자가 겹치거나 문법 지식을 묻는 문항은 뺍니다.
- **단어 하나짜리 항목**: 점자 1칸 단어(`you` ↔ `⠽`, `but` ↔ `⠃`)도 수집합니다. 단독 wordsign이라 grade 2 행이 됩니다(UEB 10.1~10.3). 57행.
- **wordsign·shortform 단어 표**: Foundation 2 #0(`Word` ↔ `Braille` 열), 3a #0(`and for of the with`), shortform 표 5b(First Two Letters)·6b·7b·11b·14b·15b, 초성 축약 표 9a·12a·12b(`day` ↔ `⠐⠙`, 점 번호 설명 칸은 쓰지 않음), wordsign 표 6a #3·14a #0, 축약 위치 괄호 단어 표 6a #2·7a #2(`(ch)ur(ch)` → `church`, 괄호는 지움). `--word-table`로 지정합니다(단어 표 13개 131단어는 2026-12-09 추가).
- **로마 숫자·숫자 표**: Foundation 19b 로마 숫자 표 3개(`IV` ↔ `⠠⠠⠊⠧`), Nemeth 9a 로마 숫자 표 3개(`ii` ↔ `⠰⠊⠊`), Nemeth 1a 숫자 표(`1` ↔ `⠼⠂`)를 칸마다 수집합니다(46개).
- **기호 이름표**: 이름을 문자 하나로 확정할 수 있는 칸만 그 문자로 적습니다(`Period` → `.`, `Question Mark` → `?`, `Exclamation Point` → `!`, `Angle ∠`, 연산 기호 `Minus (-)` → `−`·`Multiplication (x)` → `×`, UEB 3.17). `Capital Letter`, `Capital Word`, indicator 같은 이름은 문자로 적을 수 없어 뺍니다.
- **칸 이름 문장 설명 표**: Foundation 3b Example(`HEY! Can you wait?`, `My feet hurt.`)의 설명 칸 표를 앞 영문 문단과 짝지어, 사이트 칸을 칸 이름대로 이어 한 문장으로 수집합니다.
- **수식은 grade 2로 통일**: 수식 항목(수식 표기가 있거나 Nemeth 전환이 든 항목)은 사이트 점자 grade 2 행만 둡니다(규칙 grade 1 없음).
- **LaTeX 표기 확대**: 관계·집합·기하 기호, 그리스 문자, 근호(`\sqrt{}`), 빈칸 `?`·`_`, 사이트 점자가 빼기 `⠐⠤`·곱하기 `⠐⠦`로 확인한 `-`·`x`(`10-2`, `100x52`)도 `$…$` LaTeX 행을 만듭니다(LaTeX 행 431 → 552, `$…$` 안은 표준 LaTeX 명령만).
- **기호 이름표 추가**: `Minus` → `−`, `Multiplication` → `×`(UEB 3.17), 여닫는 따옴표 `“ ” ‘ ’`(UEB 7.6), `Ellipsis (3 periods)` → `...`(UEB 7.3).
- **여닫는 따옴표 구분**: 영문의 곧은 `"`·`'`를 자리에 따라 `“ ”`·`‘ ’`로 적습니다(UEB 7.6). 단어 안의 아포스트로피(`Frost's`), 복수 소유격(`parents'`), 인치·피트 표시(`6'4"`), 반복 기호 `⠐⠂` 항목처럼 방향을 확정할 수 없으면 원문 그대로 둡니다. 점자는 사이트 값 그대로입니다.
- **축약 없는 점자는 grade 1**: 사이트 점자가 규칙 비축약 점자와 같으면 엔진 grade 2와 같아도 grade 1로 판별합니다(`‘` ↔ `⠠⠦`, `Room 24a`, `LHMDS`).
- **엔진 불일치 기록**: 엔진 결과가 기준 점자와 다른 항목을 [`outputs/4_th/reports/제외_내역_엔진_불일치.md`](outputs/4_th/reports/제외_내역_엔진_불일치.md)에 항목마다 이유와 함께 적었습니다(엔진 개선 자료).
- 아직 수집하지 않은 데이터와 그 이유: [`outputs/4_th/reports/제외_내역_UEB_Foundation.md`](outputs/4_th/reports/제외_내역_UEB_Foundation.md)의 "2026-12-09 갱신" 절.

**쓸 때 확인할 것**:
- 사이트 자체 불일치가 의심되는 행은 `validate_merged.py`의 `NOTE`로 나옵니다.
- 결정을 기다리는 항목이 있습니다. Nemeth `Decimal Point (.)` ↔ `⠨`, Nemeth practice/15. 목록은 위 제외 내역 문서 4절에 있습니다.

</details>

<details>
<summary><b>v4 → v5 변경 (피드백 반영, 2026-12-14)</b></summary>

- 검증 수정(원본 85행, 사용자 결정 2026-12-14): 점자에만 있던 `Source: Wikipedia` 6행, 영문과 다른 작은따옴표 점자 6행, 사이트 원문 오류 `∠CED` → `∠CDE`, 오탈자 4건(`incytokinesis`, `vesils`, `”'`, `" the roof`), 띄어쓰기만 다른 같은 수식을 붙인 표기로(`A = π r²` → `A=πr²`), 띄어 쓴 줄임표 `. . .` → `...`. 규칙은 `.claude/CLAUDE.md` 6장 "검증 수정".
- 수집 단계 수정: 지문 점자 줄이 붙임표 `⠤`로 끝나면 다음 줄과 공백 없이 잇습니다(`earth-bank`, Assessments 7 To Build a Fire).
- 중복 227행 삭제(검증 수정으로 같아진 8행 포함): `Print`·`Braille`·`Grade`·`code`가 모두 같으면 처음 나온 행만 남깁니다. 행 순서는 v4 그대로입니다.
- `Grade`를 `NA`로 바꾼 1,364행: Nemeth 블록 전체 929행, UEB-Math 블록에서 두 글자 이상 영어 단어가 없는 순수 수식 435행. 분포는 `1` 3,529 / `2` 4,251 / `NA` 1,364입니다.
- 메타데이터 열 추가: `id`(r00001…), `block`(UEB-Literary 1,602 / Reading 6,038 / UEB-Math 575 / Nemeth 929), `code`(UEB 8,215 / Nemeth 799 / UEB+Nemeth 130), `notation`(plain 8,302 / latex 573 / latex_inline 81 / latex_bare 188).
- 점자 연속 공백 18행을 한 칸으로 줄였습니다(점자 셀과 순서는 그대로).
- 학습/평가 세트는 묶음 단위로 나눕니다. Grade 1/2 쌍, `$` 쌍둥이, 여러 Section에 나오는 같은 점자가 남아 있기 때문입니다.

</details>

<details>
<summary><b>코드 파일 목록</b></summary>

```
.claude/
  CLAUDE.md              # 수집 규칙과 멀티 에이전트 운영 지침 (메인 세션이 따른다)
  agents/braille-*.md    # 하위 에이전트 6개 정의 (collector, analyst, parser, writer, engine-checker, validator)
  settings.json          # 파이프라인 명령 허용 목록
src/scraper/
  crawl.py        # ① Scrapy + Playwright 동적 수집, 보기별 클릭 제출, Answers·Text Version 펼치기
  pages.py        # 페이지 유형 판별과 유형별 추출(표, 객관식, 기호 이름표 등)
  sentences.py    # 문장 끝 찾기와 맞춤
  analyze.py      # ② 파싱 계획 plan.json
  parse.py        # ③ 추출 parsed.jsonl
  write.py        # ④ 정제, 문장 분리, 수식 두 표기, grade 1 후보 → processed.jsonl
  grade1.py       # grade 1(비축약) 고정 대응표와 변환 규칙
  engine_check.py # ⑤ 엔진 비교, grade 판별, grade 1 선별, TSV 기록
  merge.py        # Unit별 TSV를 하나의 CSV로 병합
  clean.py        # v5 학습 데이터셋 정제(중복 삭제, Grade NA, 연속 공백, 8열)
  paths.py        # 경로 규칙(v4: data/raw_v4, data/interim_v4, outputs/4_th)
  fetch.py        # v1~v3 전용 requests 수집(v4에서는 쓰지 않음)
scripts/
  validate_csv.py     # ⑥ Unit별 검증
  validate_merged.py  # 병합본 검증(형식, 병합 정합성, 원본 대조, 규칙 준수, grade 1 선별 상태)
  plot_accuracy.py    # 엔진 정확도·지문 문장 분리 보고서(그래프와 summary.md)
  rule_text.py        # 규정집 PDF 본문 검색(조항 번호와 문맥)
dashboard/
  build.py, template.html  # 병합본을 영문·점자 묶음으로 보는 HTML(index.html)을 만든다
tests/                   # 네트워크 없이 캐시로 확인하는 테스트
docs/
  targets.csv            # 수집 대상 페이지 목록 (course, unit, url, title)
  Rule/                  # 규정집 PDF (UEB 2024, 기술 지침 2014·2023, Nemeth 2022)
  개선사항.md            # v4 요구사항 원문
  수정사항.md            # 수집 중 찾은 문제, 사용자 결정, 버전별 반영 상태
  인수인계_v4.md         # v4 작업 인수인계(2026-12-08 시점 기록)
braillebrain_clean_changes.md  # v5 피드백 문서(정제 규칙의 근거)
sample/                  # 정답 예시 (읽기 전용)
data/raw/                # v1~v3 원본 HTML 캐시 (읽기 전용)
data/raw_v4/             # v4 렌더링 HTML 캐시(채점 화면 answers_*, 펼친 화면 reveal_* 포함)
data/interim_v4/         # v4 중간 파일: fetch_log, plan, parsed, processed, normalize_log, engine_check, sentence_check, decisions.md
data/answer/             # 피드백 최종 데이터셋(v5 정답, 읽기 전용)
outputs/4_th/            # v4 결과: Unit별 TSV, 병합본, reports/
outputs/5_th/            # v5 결과: braillebrain_clean_data.csv
data/interim*/, outputs/1_st~3_rd/  # 이전 버전 (보존용, 덮어쓰지 않는다)
pyproject.toml, uv.lock, .python-version  # uv 프로젝트 설정
requirements.txt         # uv 없이 pip로 설치할 때
```

| 패키지 | 용도 |
|---|---|
| `scrapy` + `scrapy-playwright` + `playwright` | 동적 수집. 브라우저 페이지 하나, 동시 요청 1개, 버튼 클릭·채점 제출 |
| `beautifulsoup4` + `lxml` | 받아 둔 HTML에서 영문·점자·수식(MathML)을 찾는다 |
| `ueb-braille` (엔진) | 비교 전용. 엔진 출력은 TSV에 넣지 않는다 |
| `matplotlib`, `seaborn` | 정확도 보고서 그래프 |
| `pytest` (dev) | 캐시만으로 도는 테스트 |

- [uv](https://docs.astral.sh/uv/)가 필요합니다. 패키지는 사용자 승인 후 `uv add`로만 추가합니다.
- uv를 쓸 수 없으면 `pip install -r requirements.txt`, `pip install -e "../../01_공유 자료/ueb_nameth_rbmt"`, `export PYTHONPATH=src` 뒤에 `uv run python …` 대신 `python …`으로 실행합니다.
- 멀티 에이전트로 실행하려면 [Claude Code](https://claude.com/claude-code)가 필요합니다.

</details>

<details>
<summary><b>수집부터 다시 실행하기</b></summary>

작업은 **수집 → 가공 → 엔진 비교 → 합치기** 순서이며, 앞 단계가 대상 Unit 모두에서 끝나야 다음 단계로 갑니다.

**A. Claude Code 멀티 에이전트 (권장)**: 프로젝트 루트에서 Claude Code 세션을 열고 범위를 지정해 요청합니다. 메인 세션이 `.claude/CLAUDE.md`를 읽고 하위 에이전트를 순서대로 호출합니다.

```
.claude/CLAUDE.md에 따라 UEB_Foundation Unit 1~21을 처리해 줘.
각 Unit의 data/interim_v4/{course}/unit{N}/decisions.md에 있는 결정을 analyst 옵션으로 넣고,
예외가 생기면 나에게 물어봐.
```

- analyst가 `needs_review`를 내면 선택지가 나옵니다: 새 유형 추가 / 페이지 제외(`--skip`) / 항목 하나만 제외(`--exclude`) / 중단. 결정은 `decisions.md`에 기록됩니다.

**B. 명령으로 직접 실행 (Unit 하나)**

```bash
C=UEB_Foundation; N=2
uv run python -m scraper.crawl        --course $C --unit $N   # 수집(네트워크)
MSYS_NO_PATHCONV=1 uv run python -m scraper.analyze --course $C --unit $N --word-table /uebliterary/unit2#0
uv run python -m scraper.parse        --course $C --unit $N
uv run python -m scraper.write        --course $C --unit $N
uv run python -m scraper.engine_check --course $C --unit $N
uv run python scripts/validate_csv.py --course $C --unit $N
```

| 단계 | 종료 코드 |
|---|---|
| crawl | 0 완료, 4 요청 한도(60회)로 중단(다시 실행하면 이어 받음), 1 네트워크 오류, 3 차단 |
| analyze | 0 ready, 2 사용자 확인 필요, 1 캐시 없음·잘못된 인자 |
| parse | 0 성공, 1 실패 |
| write | 0 성공, 1 입력 없음·쓸 수 없는 셀, 2 사용자 확인 필요 |
| engine_check | 0 성공, 1 입력 없음·엔진 없음 |
| clean | 0 성공, 1 입력 오류·검증 실패 |
| validate | 0 PASS, 1 FAIL, 2 검사 불가 |

analyze 옵션:
- `--skip URL`: 페이지 제외
- `--exclude URL 점자`: 그 페이지의 한 쌍만 제외(지문은 문장 하나만 뺄 수 있음)
- `--sentence-table URL#번호`: 칸을 이어 읽으면 문장이 되는 표를 한 문장으로 수집
- `--word-table URL#번호`: 예시 단어 표·wordsign 단어 표를 칸마다 수집

어떤 표를 어떻게 수집하는지는 `.claude/CLAUDE.md` 3장 "표"에 정리되어 있습니다.

**병합, 검증, 보고서, 정제**

```bash
# Unit별 TSV를 targets.csv 순서대로 CSV 하나로 (열 Section,Print,Braille,Grade, utf-8-sig)
uv run python -m scraper.merge --src outputs/4_th --out "outputs/4_th/데이터 병합_v4.csv"

# 병합본 검증: 형식, Unit별 파일과 같은지, 원본 HTML(data/raw_v4) 대조, 규칙 준수, grade 1 선별 상태
uv run python scripts/validate_merged.py --merged "outputs/4_th/데이터 병합_v4.csv" --src outputs/4_th

# 정확도 보고서: outputs/4_th/reports/engine_accuracy/, sentence_split/ (그래프와 summary.md)
uv run python scripts/plot_accuracy.py --interim data/interim_v4 --out outputs/4_th/reports

# 병합본을 브라우저로 보기: dashboard/index.html
uv run python dashboard/build.py

# v5 학습 데이터셋: 병합본 정제, 검증을 통과해야 파일을 쓰고 수치를 출력한다
uv run python -m scraper.clean --merged "outputs/4_th/데이터 병합_v4.csv" --out outputs/5_th/braillebrain_clean_data.csv
```

</details>

<details>
<summary><b>산출물 형식</b></summary>

v5 학습 데이터셋: `outputs/5_th/braillebrain_clean_data.csv`
- 쉼표 구분 CSV, `utf-8-sig`, 행 끝 CRLF, 헤더 `id,block,code,Section,Print,Braille,Grade,notation`
- `Grade`: `1`·`2`(v4 값), `NA`(Nemeth 블록, UEB-Math의 순수 수식)
- `notation`: `plain`, `latex`(행 전체가 `$…$`), `latex_inline`(문장 안 `$…$`), `latex_bare`(`$` 없이 LaTeX 문법)
- 같은 점자의 기호 표기·LaTeX 표기 행이 함께 있습니다. 하나만 쓰려면 `notation`으로 거릅니다.

v4 Unit별 파일: `outputs/4_th/{course}/Unit_{N}/Chapter{N}.tsv`
- 탭 구분, 따옴표 처리 없음(영문의 `"`가 원문 그대로), `utf-8-sig`, 행 끝 CRLF, 헤더 `Section	Print	Braille	Grade`
- `Grade`: `2` = 사이트 점자(축약 있음), `1` = 비축약 점자(사이트 점자이거나, 규칙으로 만들어 엔진과 완전히 같은 것)
- 한 행은 문장 하나입니다. 사이트의 한 항목에 문장이 여럿이면 문장마다 행을 나눕니다(한 단어짜리 문장 `Hey!`는 이웃 문장에 붙입니다). 셀 안 줄바꿈 표기(두 글자 `\n`)는 규격상 남아 있지만 지금 데이터에는 없습니다. 읽을 때는 `scraper.merge.decode_cell`을 씁니다.
- 수식 항목은 기호 표기 grade 2 → grade 1 → LaTeX 표기 grade 2 → grade 1 순서로 나옵니다. 서체는 `<b>` `<i>` `<u>` 태그입니다.
- 엔진 수치는 TSV가 아니라 `data/interim_v4/{course}/unit{N}/engine_check.jsonl`·`sentence_check.jsonl`에 있습니다.

```python
import csv
from scraper.merge import decode_cell

with open("outputs/4_th/UEB_Foundation/Unit_2/Chapter2.tsv", encoding="utf-8-sig", newline="") as f:
    rows = [[decode_cell(cell) for cell in row]
            for row in csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)]
header, data = rows[0], rows[1:]
```

</details>

<details>
<summary><b>주의 사항</b></summary>

- **사이트 요청 규칙**: 사이트는 Cloudflare 뒤에 있습니다. 요청은 한 번에 하나, 2~3.5초 간격, 실행당 최대 60회입니다. 429·403이나 챌린지 화면이 오면 즉시 멈춥니다(종료 코드 3). 간격을 줄이거나 헤더·IP를 바꿔 우회하지 않습니다. 캐시가 있으면 요청하지 않습니다.
- **MathJax 차단**: 수집할 때 MathJax 스크립트를 막아 `<math>`와 원저자 TeX(`<annotation>`)를 그대로 저장합니다.
- **줄바꿈 보존**: `.gitattributes`가 데이터 파일(`*.csv`, `*.tsv`, `*.json(l)`, `data/`, `sample/`)의 줄바꿈 변환을 막습니다. 이 설정을 지우지 마세요.
- **Windows(Git Bash)**: 사이트 경로를 인자로 넘길 때 `MSYS_NO_PATHCONV=1`을, 점자를 콘솔에 출력할 때 `PYTHONIOENCODING=utf-8`을 붙입니다.
- `sample/`과 이전 버전 폴더는 수정하지 않습니다. 코드를 고친 뒤에는 `uv run pytest -q`가 통과해야 합니다.

</details>
