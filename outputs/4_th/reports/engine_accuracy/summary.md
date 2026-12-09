# 보고서 1: 엔진 변환 정확도

엔진: 5.10.1-beta

## 과정·grade·표기별

| course | grade | notation | rows | exact | mean_sim | median_sim |
|---|---|---|---|---|---|---|
| Nemeth | 2 | latex | 316 | 67.7% | 0.918 | 1.0 |
| Nemeth | 2 | symbol | 379 | 61.7% | 0.9 | 1.0 |
| Nemeth | 2 | text | 264 | 49.6% | 0.787 | 0.956 |
| UEB_Advanced | 1 | text | 41 | 90.2% | 0.991 | 1.0 |
| UEB_Advanced | 2 | latex | 275 | 35.3% | 0.796 | 0.868 |
| UEB_Advanced | 2 | symbol | 283 | 35.0% | 0.764 | 0.818 |
| UEB_Advanced | 2 | text | 18 | 50.0% | 0.603 | 0.885 |
| UEB_Foundation | 1 | text | 741 | 96.8% | 0.984 | 1.0 |
| UEB_Foundation | 2 | latex | 90 | 61.1% | 0.883 | 1.0 |
| UEB_Foundation | 2 | symbol | 96 | 72.9% | 0.967 | 1.0 |
| UEB_Foundation | 2 | text | 710 | 95.5% | 0.985 | 1.0 |
| UEB_Foundation_Assessments | 1 | text | 2808 | 100.0% | 1.0 | 1.0 |
| UEB_Foundation_Assessments | 2 | latex | 2 | 0.0% | 0.952 | 0.952 |
| UEB_Foundation_Assessments | 2 | symbol | 2 | 0.0% | 0.913 | 0.913 |
| UEB_Foundation_Assessments | 2 | text | 3227 | 96.1% | 0.998 | 1.0 |

## grade 1 선별(기호 표기, 항목 수)

| course | g1_engine_mismatch | g1_unsplittable | g1_unsupported | kept | site |
|---|---|---|---|---|---|
| Nemeth | 0 | 221 | 422 | 0 | 0 |
| UEB_Advanced | 1 | 0 | 298 | 2 | 39 |
| UEB_Foundation | 57 | 0 | 171 | 578 | 163 |
| UEB_Foundation_Assessments | 614 | 0 | 81 | 2534 | 274 |

## 서체 태그 행

서체 태그가 든 TSV 행 34개(엔진이 태그를 글자로 옮겨 일치율이 낮다. 그림에서 따로 묶었다).

엔진 예외(engine_error) 0건.
