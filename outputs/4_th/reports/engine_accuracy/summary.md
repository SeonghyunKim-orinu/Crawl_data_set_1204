# 보고서 1: 엔진 변환 정확도

엔진: 5.10.1-beta

## 과정·grade·표기별

| course | grade | notation | rows | exact | mean_sim | median_sim |
|---|---|---|---|---|---|---|
| Nemeth | 1 | latex | 8 | 100.0% | 1.0 | 1.0 |
| Nemeth | 1 | symbol | 8 | 100.0% | 1.0 | 1.0 |
| Nemeth | 2 | latex | 152 | 58.6% | 0.893 | 1.0 |
| Nemeth | 2 | symbol | 259 | 62.5% | 0.907 | 1.0 |
| Nemeth | 2 | text | 224 | 49.6% | 0.788 | 0.956 |
| UEB_Advanced | 1 | latex | 45 | 80.0% | 0.881 | 1.0 |
| UEB_Advanced | 1 | symbol | 63 | 100.0% | 1.0 | 1.0 |
| UEB_Advanced | 1 | text | 40 | 100.0% | 1.0 | 1.0 |
| UEB_Advanced | 2 | latex | 166 | 21.7% | 0.775 | 0.838 |
| UEB_Advanced | 2 | symbol | 175 | 16.0% | 0.692 | 0.75 |
| UEB_Advanced | 2 | text | 18 | 61.1% | 0.712 | 1.0 |
| UEB_Foundation | 1 | latex | 29 | 82.8% | 0.951 | 1.0 |
| UEB_Foundation | 1 | symbol | 48 | 100.0% | 1.0 | 1.0 |
| UEB_Foundation | 1 | text | 598 | 96.2% | 0.981 | 1.0 |
| UEB_Foundation | 2 | latex | 29 | 41.4% | 0.876 | 0.926 |
| UEB_Foundation | 2 | symbol | 42 | 50.0% | 0.94 | 0.971 |
| UEB_Foundation | 2 | text | 576 | 93.9% | 0.981 | 1.0 |
| UEB_Foundation_Assessments | 1 | text | 2812 | 100.0% | 1.0 | 1.0 |
| UEB_Foundation_Assessments | 2 | latex | 2 | 0.0% | 0.907 | 0.907 |
| UEB_Foundation_Assessments | 2 | symbol | 2 | 0.0% | 0.913 | 0.913 |
| UEB_Foundation_Assessments | 2 | text | 3235 | 95.9% | 0.998 | 1.0 |

## grade 1 선별(기호 표기, 항목 수)

| course | g1_engine_mismatch | g1_unsplittable | g1_unsupported | kept | site |
|---|---|---|---|---|---|
| Nemeth | 0 | 471 | 4 | 8 | 0 |
| UEB_Advanced | 10 | 0 | 178 | 5 | 98 |
| UEB_Foundation | 58 | 0 | 99 | 461 | 185 |
| UEB_Foundation_Assessments | 626 | 0 | 73 | 2538 | 274 |

## 서체 태그 행

서체 태그가 든 TSV 행 30개(엔진이 태그를 글자로 옮겨 일치율이 낮다. 그림에서 따로 묶었다).

엔진 예외(engine_error) 0건.
