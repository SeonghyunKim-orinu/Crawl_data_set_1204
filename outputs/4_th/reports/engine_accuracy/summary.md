# 보고서 1: 엔진 변환 정확도

엔진: 5.10.1-beta

## 과정·grade·표기별

| course | grade | notation | rows | exact | mean_sim | median_sim |
|---|---|---|---|---|---|---|
| Nemeth | 2 | latex | 229 | 67.7% | 0.915 | 1.0 |
| Nemeth | 2 | symbol | 269 | 62.5% | 0.904 | 1.0 |
| Nemeth | 2 | text | 217 | 48.8% | 0.78 | 0.933 |
| UEB_Advanced | 1 | text | 40 | 100.0% | 1.0 | 1.0 |
| UEB_Advanced | 2 | latex | 236 | 35.2% | 0.794 | 0.868 |
| UEB_Advanced | 2 | symbol | 237 | 35.4% | 0.765 | 0.818 |
| UEB_Advanced | 2 | text | 18 | 61.1% | 0.712 | 1.0 |
| UEB_Foundation | 1 | text | 602 | 96.2% | 0.981 | 1.0 |
| UEB_Foundation | 2 | latex | 87 | 60.9% | 0.881 | 1.0 |
| UEB_Foundation | 2 | symbol | 93 | 72.0% | 0.966 | 1.0 |
| UEB_Foundation | 2 | text | 575 | 94.6% | 0.982 | 1.0 |
| UEB_Foundation_Assessments | 1 | text | 2812 | 100.0% | 1.0 | 1.0 |
| UEB_Foundation_Assessments | 2 | latex | 2 | 0.0% | 0.952 | 0.952 |
| UEB_Foundation_Assessments | 2 | symbol | 2 | 0.0% | 0.913 | 0.913 |
| UEB_Foundation_Assessments | 2 | text | 3235 | 95.9% | 0.998 | 1.0 |

## grade 1 선별(기호 표기, 항목 수)

| course | g1_engine_mismatch | g1_unsplittable | g1_unsupported | kept | site |
|---|---|---|---|---|---|
| Nemeth | 0 | 176 | 310 | 0 | 0 |
| UEB_Advanced | 7 | 0 | 244 | 4 | 36 |
| UEB_Foundation | 58 | 0 | 149 | 461 | 141 |
| UEB_Foundation_Assessments | 626 | 0 | 73 | 2538 | 274 |

## 서체 태그 행

서체 태그가 든 TSV 행 30개(엔진이 태그를 글자로 옮겨 일치율이 낮다. 그림에서 따로 묶었다).

엔진 예외(engine_error) 0건.
