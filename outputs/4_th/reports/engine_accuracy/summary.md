# 보고서 1: 엔진 변환 정확도

엔진: 5.10.1-beta

## 과정·grade·표기별

| course | grade | notation | rows | exact | mean_sim | median_sim |
|---|---|---|---|---|---|---|
| Nemeth | 1 | latex | 8 | 100.0% | 1.0 | 1.0 |
| Nemeth | 1 | symbol | 8 | 100.0% | 1.0 | 1.0 |
| Nemeth | 2 | latex | 140 | 60.0% | 0.897 | 1.0 |
| Nemeth | 2 | symbol | 208 | 58.7% | 0.896 | 1.0 |
| Nemeth | 2 | text | 179 | 45.8% | 0.805 | 0.897 |
| UEB_Advanced | 1 | latex | 27 | 85.2% | 0.933 | 1.0 |
| UEB_Advanced | 1 | symbol | 27 | 100.0% | 1.0 | 1.0 |
| UEB_Advanced | 1 | text | 14 | 100.0% | 1.0 | 1.0 |
| UEB_Advanced | 2 | latex | 161 | 22.4% | 0.778 | 0.844 |
| UEB_Advanced | 2 | symbol | 168 | 16.7% | 0.698 | 0.75 |
| UEB_Advanced | 2 | text | 16 | 62.5% | 0.738 | 1.0 |
| UEB_Foundation | 1 | latex | 23 | 91.3% | 0.98 | 1.0 |
| UEB_Foundation | 1 | symbol | 30 | 100.0% | 1.0 | 1.0 |
| UEB_Foundation | 1 | text | 526 | 95.6% | 0.978 | 1.0 |
| UEB_Foundation | 2 | latex | 26 | 42.3% | 0.883 | 0.918 |
| UEB_Foundation | 2 | symbol | 38 | 52.6% | 0.944 | 1.0 |
| UEB_Foundation | 2 | text | 531 | 94.0% | 0.982 | 1.0 |
| UEB_Foundation_Assessments | 1 | text | 2708 | 100.0% | 1.0 | 1.0 |
| UEB_Foundation_Assessments | 2 | latex | 2 | 0.0% | 0.973 | 0.973 |
| UEB_Foundation_Assessments | 2 | symbol | 2 | 0.0% | 0.98 | 0.98 |
| UEB_Foundation_Assessments | 2 | text | 3117 | 95.8% | 0.998 | 1.0 |

## grade 1 선별(기호 표기, 항목 수)

| course | g1_engine_mismatch | g1_unsplittable | g1_unsupported | kept | site |
|---|---|---|---|---|---|
| Nemeth | 0 | 375 | 4 | 8 | 0 |
| UEB_Advanced | 9 | 0 | 170 | 5 | 36 |
| UEB_Foundation | 58 | 0 | 92 | 419 | 137 |
| UEB_Foundation_Assessments | 612 | 0 | 73 | 2434 | 274 |

## 서체 태그 행

서체 태그가 든 TSV 행 30개(엔진이 태그를 글자로 옮겨 일치율이 낮다. 그림에서 따로 묶었다).

엔진 예외(engine_error) 0건.
