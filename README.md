# Crawl_data_set_1204

[braillebrain.aphtech.org](https://braillebrain.aphtech.org)에서 **영문(Print) ↔ 점자(Braille) 쌍**을 수집해 언어 모델 학습용 골든 데이터셋을 만드는 프로젝트입니다. Python(requests + BeautifulSoup4)으로 페이지를 파싱하고, Claude Code 멀티 에이전트(analyst → parser → writer → validator)가 Unit 단위로 수집·검증합니다.

- 수집 원칙: 사이트에서 1:1로 확인되는 쌍만 모읍니다. 점자를 만들거나 번역하지 않습니다.
- 규칙 전체: [`.claude/CLAUDE.md`](.claude/CLAUDE.md)
- 수집 중 찾은 문제, 사용자 결정, 남은 개선 사항: [`docs/수정사항.md`](docs/수정사항.md)

## 현재 데이터

| 버전 | 파일 | 행 | 내용 |
|---|---|---|---|
| v1 (1차 수집) | `outputs/1_st/데이터 병합_v1.csv` | 2,579 | Unit별 CSV 67개를 합친 것. 수정 전 규칙(`$…$` LaTeX, 점자 1칸 단어·축약어 표 포함) |
| v2 (재수집) | `outputs/2_nd/데이터 병합_v2.csv` | 2,412 | Unit별 TSV 67개. 수정사항 U1~U14, M1~M34 반영 |
| **v3 (최신)** | **`outputs/3_rd/데이터 병합_v3.csv`** | **2,426** | v2에서 문제가 된 9개 Unit만 고친 것(M33~M36). 나머지 58개 Unit은 v2와 같다. 병합본 검증 PASS |

Unit별 파일은 `outputs/3_rd/{course}/Unit_{N}/Chapter{N}.tsv`입니다. Foundation 20, Advanced 12, Nemeth 16은 영문·점자 쌍이 없는 Unit이라 파일이 없습니다.

| 과정 | v1 | v2 | v3 |
|---|---|---|---|
| UEB_Foundation | 683 | 559 | 561 |
| UEB_Foundation_Assessments | 1,397 | 1,361 | 1,361 |
| UEB_Advanced | 193 | 181 | 194 |
| Nemeth | 306 | 311 | 310 |

**v1 → v2**: `$…$`와 LaTeX 명령을 없애고 평문 수식은 사이트 글자 그대로, 그림 수식은 기호·첨자를 문자로(`$5 + 1$ $\frac{1}{2} =$` → `5 + 1 ½ =`, `$2_{3}$` → `2₃`). 점자 1칸 단어·축약어 표·오쌍을 빼고, 단어별 칸의 문장 표, 객관식 정답, 줄이 나뉜 점자, 도형 기호 쌍을 더했습니다.

**v2 → v3** (9개 Unit, 빠진 행 20·새 행 34):
- 대문자 검사 오탐으로 빠졌던 정상 쌍 21개를 되살렸습니다(`Set A = \{1, 2, 3, 4\}`, `H₂O = water.`, `R → P` 등).
- Nemeth 서체를 태그로 표시했습니다(`1<b>7</b>8` ↔ `⠼⠂⠸⠼⠶⠼⠦`). 태그로 다 나타낼 수 없는 쌍은 뺐습니다.
- 뜻이 달라지던 행을 고치거나 뺐습니다: Nemeth 15 `589`×3·`xyz`(밑줄 위치) 제외, Nemeth 20 `Carbon-14: \frac{14}{6}C` → `Carbon-14: ¹⁴₆C`, `(code switch)` 표시 제거.

**쓸 때 확인할 것**: 사이트 자체 불일치가 의심되는 행이 있습니다. Assessments 7 `The Yak…` 등 3행과 11 `The thralls…`는 `validate_merged.py`의 `NOTE`로 나오고, Nemeth 20 `Fe²⁺+e¹⁻`(점자에 1이 없음)·`NaHCO³`(점자에 위첨자 기호 없음)는 [`docs/수정사항.md`](docs/수정사항.md) 끝에 있습니다. 같은 영문·점자 쌍이 반복되는 것이 25개 있습니다(사이트가 같은 예시를 다시 보여 줌).

## 폴더 구조

```
.claude/
  CLAUDE.md              # 수집 규칙과 멀티 에이전트 운영 지침 (메인 세션이 따른다)
  agents/braille-*.md    # 하위 에이전트 정의 (analyst, parser, writer, validator)
  settings.json          # 파이프라인 명령 허용 목록
src/scraper/
  fetch.py      # 요청·캐시(요청 간격 2~3.5초, 차단 시 멈춤), 채점 제출
  pages.py      # 페이지 유형 판별과 유형별 추출
  sentences.py  # 문장 끝 찾기와 맞춤
  analyze.py    # ⓪ 파싱 계획 plan.json
  parse.py      # ① 추출 parsed.jsonl
  write.py      # ② 정제·TSV 기록
  paths.py      # 경로 규칙
  merge.py      # Unit별 산출물을 하나의 CSV로 병합
scripts/
  validate_csv.py     # ③ Unit별 검증
  validate_merged.py  # 병합본 검증(형식, 병합 정합성, 원본 대조, 규칙 준수)
tests/                   # 네트워크 없이 캐시로 확인하는 테스트
docs/
  targets.csv            # 수집 대상 페이지 목록 (course, unit, url, title)
  수정사항.md            # 수집 중 찾은 문제, 사용자 결정, 버전별 반영 상태
  COLLECTION_REPORT_20261207.md  # 2차 수집 결과 보고서(리눅스 세션)
pyproject.toml, uv.lock, .python-version  # uv 프로젝트 설정·패키지 목록(루트에 있어야 uv가 찾는다)
requirements.txt         # uv 없이 pip로 설치할 때(uv.lock과 같은 버전, uv export로 만든다)
sample/                  # 정답 예시 (읽기 전용)
data/raw/                # 원본 HTML 캐시 (객관식 보기별 채점 결과 포함)
data/interim/, outputs/1_st/   # v1: 1차 수집 중간 파일과 결과 (보존용)
data/interim_v2/, outputs/2_nd/  # v2: 재수집 중간 파일(plan·parsed·log·decisions)과 결과 (보존용)
data/interim_v3/, outputs/3_rd/  # v3(최신): 지금 코드가 읽고 쓰는 폴더(src/scraper/paths.py)
```

## 준비

```bash
git clone https://github.com/SeonghyunKim-orinu/Crawl_data_set_1204.git
cd Crawl_data_set_1204
uv sync                 # Python 3.14와 의존 패키지 설치
uv run pytest -q        # 107개 통과해야 한다(네트워크 없음)
```

- [uv](https://docs.astral.sh/uv/)가 필요합니다. 패키지는 사용자 승인 후 `uv add`로만 추가하고, `requirements.txt`를 `uv export`로 다시 만듭니다.
- **uv를 쓸 수 없으면** pip로 같은 버전을 설치합니다. Python 3.11.5 이상이 필요합니다(3.11~3.13에서 테스트 통과).
  ```bash
  python3 -m venv .venv && source .venv/bin/activate
  pip install -r requirements.txt
  export PYTHONPATH=src          # scraper 패키지를 찾게 한다
  python -m pytest -q            # 107개 통과 확인
  ```
  이후 이 문서의 `uv run python …` 명령은 `python …`으로 바꿔 실행합니다. `.claude/settings.json`의 명령 허용 목록은 `uv run` 기준이라 Claude Code가 실행 허가를 물을 수 있습니다.
- 멀티 에이전트로 실행하려면 [Claude Code](https://claude.com/claude-code)가 필요합니다.

### 패키지

| 패키지 | 용도 | 지금 코드에서 |
|---|---|---|
| `requests` | HTTP 요청(GET, 채점 제출 POST). 세션 하나로 요청 간격·재시도·차단 감지를 지킨다 | 사용(`fetch.py`) |
| `beautifulsoup4` + `lxml` | 받아 둔 HTML을 파싱해 영문·점자·수식(MathML)을 찾는다 | 사용(`pages.py`) |
| `pytest` (dev) | 캐시만으로 도는 테스트 | 사용(`tests/`) |
| **`playwright`** | 실제 브라우저(Chromium·Firefox·WebKit)를 코드로 띄워 조작하는 **동적 크롤링** 도구. 자바스크립트로 그려지는 내용, 버튼 클릭 뒤에 나타나는 내용(Answers, 채점 결과), 로그인 없이 볼 수 있는 상호작용 페이지를 브라우저가 본 그대로 가져온다. requests는 서버가 보낸 HTML만 받으므로 이런 내용은 못 본다 | 추가만 함(동적 수집 준비) |
| **`scrapy`** | 대량 크롤링 **프레임워크**. 요청 대기열, 동시성·요청 간격(`DOWNLOAD_DELAY`, AutoThrottle), 재시도, robots.txt 준수, 결과 파이프라인을 한데 묶는다. 페이지를 "Spider" 클래스로 정의해 링크를 따라가며 수집한다. 기본은 정적 HTML만 받는다 | 추가만 함 |
| **`scrapy-playwright`** | scrapy의 다운로드 처리기를 Playwright로 바꿔 주는 **연결 플러그인**. 요청에 `meta={"playwright": True}`를 붙이면 그 페이지만 브라우저로 열어 자바스크립트를 실행한 결과를 scrapy가 받는다. scrapy의 대기열·간격·파이프라인과 Playwright의 동적 렌더링을 함께 쓸 수 있다 | 추가만 함 |

Playwright는 패키지와 별개로 **브라우저 실행 파일**이 필요합니다(사용자 폴더에 내려받음, 크롬 기준 약 150MB).
```bash
uv run playwright install chromium          # 브라우저 내려받기
uv run playwright install-deps chromium     # Linux만: 브라우저가 쓰는 시스템 라이브러리 설치(관리자 권한)
```

동적 수집에도 **사이트 요청 규칙(아래 "주의 사항")이 그대로 적용됩니다**: 한 번에 페이지 하나, 2~3.5초 간격, 429·403·챌린지 페이지면 즉시 중단, 차단 우회 금지. scrapy를 쓸 때는 `CONCURRENT_REQUESTS = 1`, `DOWNLOAD_DELAY`(무작위 2~3.5초), `ROBOTSTXT_OBEY = True`로 맞춥니다. 수집 원칙(사이트에서 1:1로 확인되는 쌍만, 점자를 만들거나 번역하지 않음)도 같습니다.

## 실행 방법

### A. Claude Code 멀티 에이전트 (권장)
프로젝트 루트에서 Claude Code 새 세션을 열고, 처리할 범위를 지정해 요청합니다. 메인 세션이 `.claude/CLAUDE.md`를 읽고 Unit마다 analyst → parser → writer → validator를 순서대로 호출합니다.

```
.claude/CLAUDE.md에 따라 UEB_Foundation Unit 1~21을 재수집해 줘.
각 Unit의 data/interim_v3/{course}/unit{N}/decisions.md에 있는 결정을 analyst 옵션으로 넣고,
예외가 생기면 나에게 물어봐.
```

- 한 Unit을 검증 PASS까지 끝낸 뒤 다음 Unit으로 넘어갑니다.
- analyst가 `needs_review`를 내면 선택지가 나옵니다: 새 유형 추가 / 페이지 제외(`--skip`) / **항목 하나만 제외(`--exclude`)** / 중단. 결정은 `decisions.md`에 기록됩니다.
- 과정은 `UEB_Foundation` → `UEB_Foundation_Assessments` → `UEB_Advanced` → `Nemeth` 순서를 권합니다.
- 지금 코드는 `outputs/3_rd/`·`data/interim_v3/`에 씁니다. 다시 수집하면 v3 파일을 덮어쓰므로, 보존하려면 `paths.py`의 `OUTPUTS`·`INTERIM`을 새 버전 폴더로 바꾸고 이전 폴더를 복사해 시작하세요.

### B. 명령으로 직접 실행 (Unit 하나)

```bash
C=UEB_Foundation; N=2
uv run python -m scraper.analyze --course $C --unit $N --sentence-table /uebliterary/unit2#1 /uebliterary/unit2#2
uv run python -m scraper.parse   --course $C --unit $N
uv run python -m scraper.write   --course $C --unit $N
uv run python scripts/validate_csv.py --course $C --unit $N
```

| 단계 | 종료 코드 |
|---|---|
| analyze | 0 ready, 2 사용자 확인 필요, 1 네트워크 오류·잘못된 인자, 3 차단 |
| parse | 0 성공, 1 실패, 3 차단 |
| write | 0 성공, 1 입력 없음, 2 사용자 확인 필요 |
| validate | 0 PASS, 1 FAIL, 2 검사 불가 |

analyze 옵션:
- `--skip URL`: 페이지 제외
- `--exclude URL 점자`: 그 페이지의 한 쌍만 제외(여러 번 쓸 수 있음)
- `--sentence-table URL#번호`: 단어별 칸을 이어 읽으면 문장이 되는 표(문장부호 없는 경우)를 한 문장으로 수집
- `--word-table URL#번호`: 축약이 든 실제 단어 예시 표를 칸마다 수집

어떤 표가 문장 표·예시 단어 표인지는 `.claude/CLAUDE.md` 3장 "표"에 정리되어 있습니다.

## 병합과 병합본 검증

```bash
# Unit별 파일을 targets.csv의 과정·Unit 순서대로 이어 CSV 하나로 (열 Section,Print,Braille, utf-8-sig, 셀 안 줄바꿈은 실제 줄바꿈)
uv run python -m scraper.merge --src outputs/3_rd --out "outputs/3_rd/데이터 병합_v3.csv"

# 병합본 검증: 형식, Unit별 파일과 같은지, 모든 행이 원본 HTML(data/raw)에 있는지, 규칙 준수
uv run python scripts/validate_merged.py --merged "outputs/3_rd/데이터 병합_v3.csv" --src outputs/3_rd
```
이전 버전도 같은 명령에 `--src outputs/2_nd`(또는 `outputs/1_st`)와 해당 파일 이름을 주면 됩니다. `validate_merged.py`는 0=PASS, 1=FAIL, 2=검사 불가로 끝나고, 참고 사항(중복 쌍, 사이트 불일치 의심 줄)은 `NOTE`로 출력합니다. 병합본은 엑셀에서 바로 열립니다.

## 산출물 형식

Unit별 파일: `outputs/3_rd/{course}/Unit_{N}/Chapter{N}.tsv`
- 탭 구분, 따옴표 처리 없음(영문의 `"`가 원문 그대로), `utf-8-sig`, 행 끝 CRLF, 헤더 `Section	Print	Braille`
- 한 항목에 문장이 여럿이면 셀 안에 두 글자 `\n`으로 줄을 나눕니다. Print와 Braille의 줄 수는 같습니다.
- 수식: 평문 수식은 사이트 글자 그대로(`9÷3 = 3`, `C = 2πr`), 그림 수식은 기호·첨자를 문자로 쓴 TeX(`9²`, `H₂O`, `\frac{1}{2}`), 서체는 `<b>` `<i>` `<u>` 태그(UEB·Nemeth)
- `.tsv`가 다른 앱(예: ChatGPT)으로 열리면 연결 프로그램 설정 문제입니다. 편집기로 열거나 병합본 CSV를 보세요.

읽는 예:
```python
import csv

with open("outputs/3_rd/UEB_Foundation/Unit_2/Chapter2.tsv", encoding="utf-8-sig", newline="") as f:
    rows = [[cell.replace("\\n", "\n") for cell in row]
            for row in csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)]
header, data = rows[0], rows[1:]
```

## 주의 사항

- **사이트 요청 규칙**: 요청은 한 번에 하나, 2~3.5초 간격입니다. 429·403이나 챌린지 페이지가 오면 즉시 멈춥니다(종료 코드 3). 간격을 줄이거나 헤더·IP를 바꿔 우회하지 않습니다. 캐시가 있으면 요청하지 않습니다.
- **줄바꿈 보존**: `.gitattributes`가 데이터 파일(`*.csv`, `*.tsv`, `*.json(l)`, `data/`, `sample/`)의 줄바꿈 변환을 막습니다. CSV는 행 끝 CRLF와 셀 안 LF를 구분해야 하므로 이 설정을 지우지 말고, 다른 도구로 줄바꿈을 바꾸지 않습니다.
- **Windows(Git Bash)**: 사이트 경로를 인자로 넘길 때 `MSYS_NO_PATHCONV=1`을 앞에 붙입니다. 점자를 콘솔에 출력할 때는 `PYTHONIOENCODING=utf-8`을 붙입니다. Linux·macOS에서는 필요 없습니다.
- `sample/`은 수정하지 않습니다. 코드를 고친 뒤에는 `uv run pytest -q`가 통과해야 합니다.
