# Crawl_data_set_1204

[braillebrain.aphtech.org](https://braillebrain.aphtech.org)에서 **영문(Print) ↔ 점자(Braille) 쌍**을 수집해 언어 모델 학습용 골든 데이터셋을 만드는 프로젝트입니다. Python(requests + BeautifulSoup4)으로 페이지를 파싱하고, Claude Code 멀티 에이전트(analyst → parser → writer → validator)가 Unit 단위로 수집·검증합니다.

- 수집 원칙: 사이트에서 1:1로 확인되는 쌍만 모읍니다. 점자를 만들거나 번역하지 않습니다.
- 규칙 전체: [`.claude/CLAUDE.md`](.claude/CLAUDE.md)
- 1차 수집에서 찾은 문제와 사용자 결정: [`수정사항.md`](수정사항.md)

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
scripts/validate_csv.py  # ③ 검증
tests/                   # 네트워크 없이 캐시로 확인하는 테스트
targets.csv              # 수집 대상 페이지 목록 (course, unit, url, title)
sample/                  # 정답 예시 (읽기 전용)
data/raw/                # 원본 HTML 캐시 (사이트에 다시 요청하지 않게 해 준다)
data/interim/, outputs/  # 1차 수집 결과 (CSV, 보존용)
data/interim_v2/         # 재수집 중간 파일. 지금은 사용자 결정 기록(decisions.md)만 있다
outputs_v2/              # 재수집 산출물 (TSV, 실행하면 생긴다)
```

## 준비

```bash
git clone https://github.com/SeonghyunKim-orinu/Crawl_data_set_1204.git
cd Crawl_data_set_1204
uv sync                 # Python 3.14와 의존 패키지 설치
uv run pytest -q        # 99개 통과해야 한다(네트워크 없음)
```

- [uv](https://docs.astral.sh/uv/)가 필요합니다. 패키지를 새로 추가하지 않습니다.
- **uv를 쓸 수 없으면** pip로 같은 버전을 설치합니다. Python 3.11.5 이상이 필요합니다(3.11~3.13에서 테스트 통과).
  ```bash
  python3 -m venv .venv && source .venv/bin/activate
  pip install -r requirements.txt
  export PYTHONPATH=src          # scraper 패키지를 찾게 한다
  python -m pytest -q            # 99개 통과 확인
  ```
  이후 이 문서의 `uv run python …` 명령은 `python …`으로 바꿔 실행합니다(예: `python -m scraper.analyze --course C --unit N`). `.claude/settings.json`의 명령 허용 목록은 `uv run` 기준이라 Claude Code가 실행 허가를 물을 수 있습니다.
- 멀티 에이전트로 실행하려면 [Claude Code](https://claude.com/claude-code)가 필요합니다.

## 실행 방법

### A. Claude Code 멀티 에이전트 (권장)
프로젝트 루트에서 Claude Code 새 세션을 열고, 처리할 범위를 지정해 요청합니다. 메인 세션이 `.claude/CLAUDE.md`를 읽고 Unit마다 analyst → parser → writer → validator를 순서대로 호출합니다.

```
.claude/CLAUDE.md에 따라 UEB_Foundation Unit 1~21을 재수집해 줘.
각 Unit의 data/interim_v2/{course}/unit{N}/decisions.md에 있는 결정을 analyst 옵션으로 넣고,
예외가 생기면 나에게 물어봐.
```

- 한 Unit을 검증 PASS까지 끝낸 뒤 다음 Unit으로 넘어갑니다.
- analyst가 `needs_review`를 내면 선택지가 나옵니다: 새 유형 추가 / 페이지 제외(`--skip`) / **항목 하나만 제외(`--exclude`)** / 중단. 결정은 `decisions.md`에 기록됩니다.
- 과정은 `UEB_Foundation` → `UEB_Foundation_Assessments` → `UEB_Advanced` → `Nemeth` 순서를 권합니다.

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

## 재수집 체크리스트

1. `outputs_v2/`가 비어 있는지 확인합니다. 1차 결과 `outputs/`는 덮어쓰지 않습니다.
2. 사용자 결정 기록은 이미 `data/interim_v2/**/decisions.md`(26개)에 복사되어 있습니다.
3. **네트워크 요청이 필요한 곳**: 원본 HTML은 `data/raw/`에 모두 있지만, 영문↔점자 객관식·Yes/No 문항이 있는 연습 페이지(약 39쪽)는 보기별 채점 제출이 새로 필요합니다. analyze 단계에서 자동으로 요청하고 `data/raw/answers_*_choice{k}.html`로 캐시합니다. 한 번 실행에 요청은 최대 60회입니다.
4. 재수집 중 사용자 결정이 필요한 항목은 [`수정사항.md`](수정사항.md) 끝 "반영 상태"에 있습니다(Nemeth 10a 문장 분리, Assessments 7 `short07F`, 12 `the_scarlet_letter`, 12 `Dict_12_A`).
5. Unit마다 validator의 `NOTE`(점자 단어가 영문보다 적은 줄, 사이트 불일치 의심)를 모아 눈으로 확인합니다.

## 산출물 형식

`outputs_v2/{course}/Unit_{N}/Chapter{N}.tsv`

- 탭 구분, 따옴표 처리 없음(영문의 `"`가 원문 그대로), `utf-8-sig`, 행 끝 CRLF
- 헤더 `Section	Print	Braille`
- 한 항목에 문장이 여럿이면 셀 안에 두 글자 `\n`으로 줄을 나눕니다. Print와 Braille의 줄 수는 같습니다.
- 수식: 평문 수식은 사이트 글자 그대로(`9÷3 = 3`, `C = 2πr`), 그림 수식은 기호·첨자를 문자로 쓴 TeX(`9²`, `H₂O`, `\frac{1}{2}`), 서체는 `<b>` `<i>` `<u>` 태그

읽는 예:
```python
import csv

with open("outputs_v2/UEB_Foundation/Unit_2/Chapter2.tsv", encoding="utf-8-sig", newline="") as f:
    rows = [[cell.replace("\\n", "\n") for cell in row]
            for row in csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)]
header, data = rows[0], rows[1:]
```

엑셀에서는 '데이터 → 텍스트/CSV에서 가져오기'로 엽니다.

### 하나의 CSV로 병합
Unit별 파일을 `targets.csv`의 과정·Unit 순서대로 이어 붙여 CSV 하나로 만듭니다(열 `Section,Print,Braille`, `utf-8-sig`, 셀 안 줄바꿈은 실제 줄바꿈).
```bash
uv run python -m scraper.merge                                    # 1차 결과 outputs/ → outputs/merged.csv
uv run python -m scraper.merge --src outputs_v2 --out outputs_v2/merged.csv   # 재수집 결과(TSV)
```

## 주의 사항

- **사이트 요청 규칙**: 요청은 한 번에 하나, 2~3.5초 간격입니다. 429·403이나 챌린지 페이지가 오면 즉시 멈춥니다(종료 코드 3). 간격을 줄이거나 헤더·IP를 바꿔 우회하지 않습니다. 캐시가 있으면 요청하지 않습니다.
- **줄바꿈 보존**: `.gitattributes`가 데이터 파일(`*.csv`, `*.tsv`, `*.json(l)`, `data/`, `sample/`)의 줄바꿈 변환을 막습니다. CSV는 행 끝 CRLF와 셀 안 LF를 구분해야 하므로 이 설정을 지우지 말고, 다른 도구로 줄바꿈을 바꾸지 않습니다.
- **Windows(Git Bash)**: 사이트 경로를 인자로 넘길 때 `MSYS_NO_PATHCONV=1`을 앞에 붙입니다(`/uebliterary/...`가 Windows 경로로 바뀌는 것을 막음). 점자를 콘솔에 출력할 때는 `PYTHONIOENCODING=utf-8`을 붙입니다. Linux·macOS에서는 필요 없습니다.
- `sample/`은 수정하지 않습니다. 코드를 고친 뒤에는 `uv run pytest -q`가 통과해야 합니다.
