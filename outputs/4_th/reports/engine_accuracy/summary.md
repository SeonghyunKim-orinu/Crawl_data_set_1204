# 보고서 1: 엔진 변환 정확도

엔진: 5.10.1-beta

## 과정·grade·표기별

| course | grade | notation | rows | exact | mean_sim | median_sim |
|---|---|---|---|---|---|---|
| Nemeth | 2 | latex | 278 | 62.9% | 0.9 | 1.0 |
| Nemeth | 2 | symbol | 323 | 59.1% | 0.893 | 1.0 |
| Nemeth | 2 | text | 253 | 47.8% | 0.781 | 0.917 |
| UEB_Advanced | 1 | text | 34 | 88.2% | 0.99 | 1.0 |
| UEB_Advanced | 2 | latex | 271 | 32.8% | 0.782 | 0.848 |
| UEB_Advanced | 2 | symbol | 274 | 34.7% | 0.764 | 0.82 |
| UEB_Advanced | 2 | text | 15 | 53.3% | 0.655 | 1.0 |
| UEB_Foundation | 1 | text | 735 | 96.7% | 0.984 | 1.0 |
| UEB_Foundation | 2 | latex | 87 | 60.9% | 0.881 | 1.0 |
| UEB_Foundation | 2 | symbol | 93 | 72.0% | 0.966 | 1.0 |
| UEB_Foundation | 2 | text | 711 | 95.4% | 0.983 | 1.0 |
| UEB_Foundation_Assessments | 1 | text | 2813 | 100.0% | 1.0 | 1.0 |
| UEB_Foundation_Assessments | 2 | latex | 2 | 0.0% | 0.952 | 0.952 |
| UEB_Foundation_Assessments | 2 | symbol | 2 | 0.0% | 0.913 | 0.913 |
| UEB_Foundation_Assessments | 2 | text | 3235 | 96.0% | 0.998 | 1.0 |

## grade 1 선별(기호 표기, 항목 수)

| course | g1_engine_mismatch | g1_unsplittable | g1_unsupported | kept | site |
|---|---|---|---|---|---|
| Nemeth | 0 | 210 | 366 | 0 | 0 |
| UEB_Advanced | 1 | 0 | 287 | 1 | 33 |
| UEB_Foundation | 57 | 0 | 169 | 578 | 157 |
| UEB_Foundation_Assessments | 617 | 0 | 81 | 2539 | 274 |

## 서체 태그 행

서체 태그가 든 TSV 행 30개(엔진이 태그를 글자로 옮겨 일치율이 낮다. 그림에서 따로 묶었다).

엔진 예외(engine_error) 0건.
