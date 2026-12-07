# 데이터 수집 결과 보고서

**작성일시**: 2026-12-07 08:04 UTC (업데이트)
**대상**: 전체 과정 (2차 수집)

---

## 1. 수집 현황 요약

| 항목 | 값 |
|------|-----|
| 과정 | UEB_Foundation |
| 완료 Unit | 20개 (Unit 1~19, 21) |
| Skip Unit | 1개 (Unit 20) |
| 총 수집 행 | **559행** |
| 검증 결과 | **전체 PASS** |
| 출력 형식 | TSV (탭 구분, utf-8-sig, CRLF) |
| 출력 경로 | `outputs_v2/UEB_Foundation/Unit_{N}/Chapter{N}.tsv` |

---

## 2. Unit별 상세 현황

| Unit | 행 수 | 검증 | 비고 |
|------|-------|------|------|
| 1 | 70 | PASS | 알파벳·숫자 |
| 2 | 22 | PASS | Alphabetic Wordsigns |
| 3 | 38 | PASS | Strong Contractions |
| 4 | 17 | PASS | Signs of Operation |
| 5 | 25 | PASS | Single-Cell Punctuation |
| 6 | 25 | PASS | Groupsigns (ch, sh, th, wh, ou, st) |
| 7 | 24 | PASS | Groupsigns (ar, ed, gh, ow, ing) |
| 8 | 13 | PASS | Modes |
| 9 | 15 | PASS | Dot 5 Indicator |
| 10 | 26 | PASS | Fractions, Grouping Signs |
| 11 | 38 | PASS | Two-Cell Punctuation |
| 12 | 19 | PASS | Dots 4-5, 4-5-6 Indicator |
| 13 | 16 | PASS | Typeform Modes |
| 14 | 28 | PASS | Lower Wordsigns |
| 15 | 51 | PASS | Lower Groupsigns |
| 16 | 21 | PASS | Shapes and Omissions |
| 17 | 70 | PASS | Final-Letter Groupsigns |
| 18 | 16 | PASS | Less Common Math Symbols |
| 19 | 22 | PASS | Less Common Punctuation, Roman Numerals |
| 20 | - | SKIP | 모든 페이지 skip (사용자 지시) |
| 21 | 3 | PASS | Brain Boost Reading |

---

## 3. 검증 항목 (braille-validator)

모든 Unit이 아래 검사를 통과했습니다:

- **A1**: BOM 존재
- **A2**: 헤더 `Section\tPrint\tBraille` (열 3개)
- **A3**: 빈 셀 없음
- **A4**: Braille 열에 U+2800~U+28FF 문자만 포함
- **A5**: 셀 앞뒤 공백/\r 없음
- **A6**: Print/Braille 줄 수 동일
- **A6-1**: CRLF 줄바꿈
- **A6-2**: Unit 폴더에 다른 파일 없음
- **A6-3**: Print에 내부 표지 문자 없음
- **B7**: TSV 행 수 = parsed 행 수 - 제외 행
- **B8**: TSV = parsed + 정제 로그
- **B9**: 페이지별 행 수·순서 = plan
- **B10**: 영문 따옴표 수 = 사이트 원문

---

## 4. 형식 변경 사항 (1차 → 2차 수집)

| 항목 | 1차 (outputs/) | 2차 (outputs_v2/) |
|------|----------------|-------------------|
| 형식 | CSV | **TSV** |
| 구분자 | 쉼표 `,` | 탭 `\t` |
| 따옴표 | `csv.QUOTE_MINIMAL` | `csv.QUOTE_NONE` |
| 셀 안 줄바꿈 | 실제 개행 | `\n` 두 글자 |
| 인코딩 | utf-8-sig | utf-8-sig (동일) |

**TSV 변경 이유**: 영문에 `"`가 원문 그대로 보이고, 엑셀에서 가져오기 용이

---

## 5. 제외된 항목

### Unit 20 (전체 skip)
- `/uebliterary/unit20a`: 사용자 지시로 제외
- `/uebliterary/practice/20`: 객관식만 있음 (영문-점자 쌍 비공개)

### 각 Unit에서 제외된 항목 유형
- `excluded_single_cell_word`: 단어 하나+점자 1칸 (글자/축약 구분 불가)
- `skip` 페이지: writing 페이지 (점자 정답 없음)
- 단어 수 불일치 쌍
- 축약어 자체 표, 기호·서체 이름표

---

## 6. 중간 파일 경로

```
data/interim_v2/UEB_Foundation/
├── unit1/
│   ├── plan.json          # 파싱 계획
│   ├── parsed.jsonl       # 파싱 결과
│   └── normalize_log.jsonl # 정제 로그
├── unit2/
│   └── ...
└── unit21/
    └── ...
```

---

## 7. 전체 과정 최종 현황 (08:08 완료)

| 과정 | 목표 Unit | 완료 | Skip | 진행률 | 수집 행 | 검증 |
|------|-----------|------|------|--------|---------|------|
| UEB_Foundation | 21 | 20 | 1 | **100%** | 559 | ✅ PASS |
| UEB_Foundation_Assessments | 15 | 15 | 0 | **100%** | 1,361 | ✅ PASS |
| UEB_Advanced | 13 | 12 | 1 | **100%** | 181 | ✅ PASS |
| Nemeth | 21 | 20 | 1 | **100%** | 311 | ✅ PASS |

## 🎉 전체 수집 완료: 2,412 행

### Skip된 Unit (1:1 쌍 없는 Spatial Math)
- UEB_Foundation Unit 20: Braille Specific Symbols
- UEB_Advanced Unit 12: Graphic Representations
- Nemeth Unit 16: Spatial Arrangement (곱셈/나눗셈 세로셈)

---

## 8. 규격 준수 확인

✅ **수집 원칙 준수**
- 사이트에서 영문과 점자가 1:1 쌍으로 확인된 것만 수집
- 점자를 직접 생성하지 않음
- 사이트 원문을 정확하게 옮김

✅ **산출물 규격 준수**
- 형식: TSV (탭 구분)
- 인코딩: utf-8-sig (BOM 포함)
- 줄바꿈: CRLF
- 헤더: `Section\tPrint\tBraille`
- 열: 3개 고정

✅ **데이터 정제 규칙 준수**
- Braille 안 일반 공백 → 점자 공백 (U+2800)
- 셀 앞뒤 공백 제거
- 문장 단위 줄바꿈 (`\n`)

---

---

## 9. Nemeth 상세 현황

| Unit | 행 수 | 검증 | 비고 |
|------|-------|------|------|
| 1 | 21 | PASS | Introduction to Nemeth |
| 2 | 18 | PASS | Signs of Operation |
| 3 | 27 | PASS | Punctuation, Group Symbols |
| 4 | 6 | PASS | Nemeth Code Switch |
| 5 | 7 | PASS | Spatial Arrangement |
| 6 | 20 | PASS | Simple Fractions |
| 7 | 11 | PASS | English Letter Indicator |
| 8 | 5 | PASS | Abbreviations |
| 9 | 24 | PASS | Roman Numerals, Greek Letters |
| 10 | 7 | PASS | Type Form Indicators |
| 11 | 23 | PASS | Level Change Indicators |
| 12 | 23 | PASS | Complex Fractions |
| 13 | 11 | PASS | Radicals |
| 14 | 25 | PASS | Shapes and Angles |
| 15 | 14 | PASS | Lines, Arrows, Modifiers |
| 16 | - | SKIP | Spatial Math (세로셈) |
| 17 | 7 | PASS | More Signs of Comparison |
| 18 | 20 | PASS | Set Notation |
| 19 | 7 | PASS | More Functions |
| 20 | 7 | PASS | Chemistry |
| 21 | 28 | PASS | Formatting, Formulas |

---

**보고서 작성**: Claude Code
**완료 시각**: 2026-12-07 08:08 UTC
