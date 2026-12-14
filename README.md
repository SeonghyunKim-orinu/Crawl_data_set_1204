# Crawl_data_set_1204

[braillebrain.aphtech.org](https://braillebrain.aphtech.org)에서 **영문(Print) ↔ 점자(Braille) 쌍**을 수집해 언어 모델 학습용 골든 데이터셋을 만드는 프로젝트입니다. 지금 차수는 **v5**입니다. v5는 v4 병합본을 피드백 기준으로 정제한 학습 데이터셋이고, 수집·가공·엔진 비교는 v4 그대로입니다. 페이지는 Scrapy + Playwright로 렌더링해 받고 BeautifulSoup4로 파싱하며, 모든 행을 점자 엔진 `ueb-braille`과 비교해 정확도를 기록합니다. Claude Code 멀티 에이전트 6개(collector → analyst → parser → writer → engine-checker → validator)가 Unit 단위로 처리합니다.

- 수집 원칙: 사이트에서 1:1로 확인되는 쌍만 모읍니다. 점자를 만들거나 번역하지 않습니다. 유일한 예외는 규칙으로 만든 grade 1 행이며, 엔진 grade 1 결과와 글자 하나까지 같을 때만 넣습니다.
- 애매한 규칙은 `docs/Rule/`의 규정집(UEB 2024, 기술 지침 2014·2023, Nemeth 2022) 조항으로 정합니다.
- 규칙 전체: [`.claude/CLAUDE.md`](.claude/CLAUDE.md)
- v4 요구사항: [`docs/개선사항.md`](docs/개선사항.md). 수집 중 찾은 문제와 사용자 결정: [`docs/수정사항.md`](docs/수정사항.md)
- v5 요구사항(피드백): [`braillebrain_clean_changes.md`](braillebrain_clean_changes.md). 규칙: CLAUDE.md 6장

## 현재 데이터

| 버전 | 파일 | 행 | 내용 |
|---|---|---|---|
| v1 (1차 수집) | `outputs/1_st/데이터 병합_v1.csv` | 2,579 | Unit별 CSV를 합친 것. 수정 전 규칙 |
| v2 (재수집) | `outputs/2_nd/데이터 병합_v2.csv` | 2,412 | 수정사항 U1~U14, M1~M34 반영 |
| v3 | `outputs/3_rd/데이터 병합_v3.csv` | 2,426 | v2에서 문제가 된 9개 Unit만 고친 것 |
| v4 | `outputs/4_th/데이터 병합_v4.csv` | 9,371 | `Grade` 열 추가(grade 2 5,732 / grade 1 3,639), 동적 수집, 엔진 비교, 문장 하나 한 행, 수식 두 표기. 병합본 검증 PASS |
| **v5 (최신)** | **`outputs/5_th/braillebrain_clean_data.csv`** | **9,152** | v4 병합본을 피드백 기준으로 정제한 학습 데이터셋(8열). 피드백 최종 데이터셋 `data/answer/braillebrain_clean_data.csv`와 바이트 단위로 같다 |

v4 Unit별 파일은 `outputs/4_th/{course}/Unit_{N}/Chapter{N}.tsv`입니다(67개). 영문·점자 쌍이 없는 Unit은 파일이 없습니다.

| 과정 | v3 | v4 | v4 grade 2 | v4 grade 1 |
|---|---|---|---|---|
| UEB_Foundation | 561 | 1,635 | 895 | 740 |
| UEB_Foundation_Assessments | 1,361 | 6,160 | 3,302 | 2,858 |
| UEB_Advanced | 194 | 617 | 576 | 41 |
| Nemeth | 310 | 959 | 959 | 0 |

v4 표기별 행 수(`engine_check.jsonl`의 `notation`): 수식 없는 문장 7,928, 수식 기호 표기 760, LaTeX 표기 683.

**v4 → v5** (피드백 반영, 사용자 결정 2026-12-14, CLAUDE.md 6장):
- 중복 219행 삭제: `Print`·`Braille`·`Grade`·`code`가 모두 같으면 처음 나온 행만 남깁니다. 행 순서는 v4 그대로입니다.
- `Grade`를 `NA`로 바꾼 1,370행: Nemeth 블록 전체 932행, UEB-Math 블록에서 두 글자 이상 영어 단어가 없는 순수 수식 438행. 분포는 `1` 3,529 / `2` 4,253 / `NA` 1,370입니다.
- 메타데이터 열 추가: `id`(r00001…), `block`(UEB-Literary 1,602 / Reading 6,038 / UEB-Math 580 / Nemeth 932), `code`(UEB 8,220 / Nemeth 802 / UEB+Nemeth 130), `notation`(plain 8,306 / latex 575 / latex_inline 82 / latex_bare 189).
- 점자 연속 공백 18행을 한 칸으로 줄였습니다(점자 셀과 순서는 그대로).
- 학습/평가 세트는 묶음 단위로 나눕니다. Grade 1/2 쌍, `$` 쌍둥이, 여러 Section에 나오는 같은 점자가 남아 있기 때문입니다.

**v3 → v4** (사용자 결정 2026-12-07):
- `Grade` 열: 사이트 점자의 grade를 항목마다 판별합니다(축약이 있으면 grade 2, UEB Section 10). grade 2 항목에는 규칙으로 만든 비축약 grade 1 행을 엔진과 완전히 같을 때만 덧붙입니다.
- 지문(`reading`, `assessment`)은 문장 하나를 한 행으로 나눕니다. 영문과 점자의 문장 끝이 순서대로 같을 때만 나누고, 아니면 문단 전체를 한 행으로 둡니다.
- 수식 항목은 기호 표기(`9÷3 = 3`)와 LaTeX 표기(`$9\div3 = 3$`)를 모두 담습니다. 점자는 같은 사이트 점자입니다.
- 객관식은 보기마다 실제로 클릭·제출한 채점 화면으로 정답을 확인합니다(Playwright).

**2026-12-09 추가 수집** (사용자 결정, 34개 Unit 재가공, 7,959 → 8,361행):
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

## 폴더 구조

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

## 준비

폴더 구조(엔진은 `pyproject.toml`의 상대 경로 `../../01_공유 자료/ueb_nameth_rbmt`로 연결된다):

```
private/
├── 01_공유 자료/ueb_nameth_rbmt/          # 엔진
└── 02_적응 과제/01_점자 언어의 특수성에 대하여/   # 이 프로젝트
```

```bash
git clone https://github.com/orinu-ai/ueb_nameth_rbmt.git "01_공유 자료/ueb_nameth_rbmt"   # 엔진 ueb-braille v5.10.1-beta
git clone https://github.com/SeonghyunKim-orinu/Crawl_data_set_1204.git "02_적응 과제/01_점자 언어의 특수성에 대하여"
cd "02_적응 과제/01_점자 언어의 특수성에 대하여"
uv sync                                 # Python과 의존 패키지 설치(엔진은 ../../01_공유 자료/ueb_nameth_rbmt를 editable로 연결)
uv run playwright install chromium      # 수집(crawl.py)에만 필요
uv run pytest -q                        # 306개 통과해야 한다(네트워크 없음)
```

- [uv](https://docs.astral.sh/uv/)가 필요합니다. 패키지는 사용자 승인 후 `uv add`로만 추가합니다.
- uv를 쓸 수 없으면 `pip install -r requirements.txt`, `pip install -e "../../01_공유 자료/ueb_nameth_rbmt"`, `export PYTHONPATH=src` 뒤에 `uv run python …` 대신 `python …`으로 실행합니다.
- 멀티 에이전트로 실행하려면 [Claude Code](https://claude.com/claude-code)가 필요합니다.

| 패키지 | 용도 |
|---|---|
| `scrapy` + `scrapy-playwright` + `playwright` | 동적 수집. 브라우저 페이지 하나, 동시 요청 1개, 버튼 클릭·채점 제출 |
| `beautifulsoup4` + `lxml` | 받아 둔 HTML에서 영문·점자·수식(MathML)을 찾는다 |
| `ueb-braille` (엔진) | 비교 전용. 엔진 출력은 TSV에 넣지 않는다 |
| `matplotlib`, `seaborn` | 정확도 보고서 그래프 |
| `pytest` (dev) | 캐시만으로 도는 테스트 |

## 실행 방법

작업은 **수집 → 가공 → 엔진 비교 → 합치기** 순서이며, 앞 단계가 대상 Unit 모두에서 끝나야 다음 단계로 갑니다.

### A. Claude Code 멀티 에이전트 (권장)
프로젝트 루트에서 Claude Code 세션을 열고 범위를 지정해 요청합니다. 메인 세션이 `.claude/CLAUDE.md`를 읽고 하위 에이전트를 순서대로 호출합니다.

```
.claude/CLAUDE.md에 따라 UEB_Foundation Unit 1~21을 처리해 줘.
각 Unit의 data/interim_v4/{course}/unit{N}/decisions.md에 있는 결정을 analyst 옵션으로 넣고,
예외가 생기면 나에게 물어봐.
```

- analyst가 `needs_review`를 내면 선택지가 나옵니다: 새 유형 추가 / 페이지 제외(`--skip`) / 항목 하나만 제외(`--exclude`) / 중단. 결정은 `decisions.md`에 기록됩니다.

### B. 명령으로 직접 실행 (Unit 하나)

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
| validate | 0 PASS, 1 FAIL, 2 검사 불가 |

analyze 옵션:
- `--skip URL`: 페이지 제외
- `--exclude URL 점자`: 그 페이지의 한 쌍만 제외(지문은 문장 하나만 뺄 수 있음)
- `--sentence-table URL#번호`: 칸을 이어 읽으면 문장이 되는 표를 한 문장으로 수집
- `--word-table URL#번호`: 예시 단어 표·wordsign 단어 표를 칸마다 수집

어떤 표를 어떻게 수집하는지는 `.claude/CLAUDE.md` 3장 "표"에 정리되어 있습니다.

## 병합, 검증, 보고서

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

## 산출물 형식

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

읽는 예:
```python
import csv
from scraper.merge import decode_cell

with open("outputs/4_th/UEB_Foundation/Unit_2/Chapter2.tsv", encoding="utf-8-sig", newline="") as f:
    rows = [[decode_cell(cell) for cell in row]
            for row in csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)]
header, data = rows[0], rows[1:]
```

## 주의 사항

- **사이트 요청 규칙**: 사이트는 Cloudflare 뒤에 있습니다. 요청은 한 번에 하나, 2~3.5초 간격, 실행당 최대 60회입니다. 429·403이나 챌린지 화면이 오면 즉시 멈춥니다(종료 코드 3). 간격을 줄이거나 헤더·IP를 바꿔 우회하지 않습니다. 캐시가 있으면 요청하지 않습니다.
- **MathJax 차단**: 수집할 때 MathJax 스크립트를 막아 `<math>`와 원저자 TeX(`<annotation>`)를 그대로 저장합니다.
- **줄바꿈 보존**: `.gitattributes`가 데이터 파일(`*.csv`, `*.tsv`, `*.json(l)`, `data/`, `sample/`)의 줄바꿈 변환을 막습니다. 이 설정을 지우지 마세요.
- **Windows(Git Bash)**: 사이트 경로를 인자로 넘길 때 `MSYS_NO_PATHCONV=1`을, 점자를 콘솔에 출력할 때 `PYTHONIOENCODING=utf-8`을 붙입니다.
- `sample/`과 이전 버전 폴더는 수정하지 않습니다. 코드를 고친 뒤에는 `uv run pytest -q`가 통과해야 합니다.
