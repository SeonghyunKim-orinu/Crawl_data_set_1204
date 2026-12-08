# 보고서 1: 엔진 변환 정확도

엔진: 5.10.1-beta

## 과정·grade·표기별

| course | grade | notation | rows | exact | mean_sim | median_sim |
|---|---|---|---|---|---|---|
| UEB_Foundation | 1 | latex | 23 | 91.3% | 0.98 | 1.0 |
| UEB_Foundation | 1 | symbol | 30 | 100.0% | 1.0 | 1.0 |
| UEB_Foundation | 1 | text | 526 | 95.6% | 0.978 | 1.0 |
| UEB_Foundation | 2 | latex | 28 | 46.4% | 0.892 | 0.93 |
| UEB_Foundation | 2 | symbol | 38 | 52.6% | 0.944 | 1.0 |
| UEB_Foundation | 2 | text | 531 | 94.0% | 0.982 | 1.0 |

## grade 1 선별(기호 표기, 항목 수)

| course | g1_engine_mismatch | g1_unsupported | kept | site |
|---|---|---|---|---|
| UEB_Foundation | 58 | 92 | 419 | 137 |

## 서체 태그 행

서체 태그가 든 TSV 행 16개(엔진이 태그를 글자로 옮겨 일치율이 낮다. 그림에서 따로 묶었다).

엔진 예외(engine_error) 0건.
