# 보고서 1: 엔진 변환 정확도

엔진: 5.10.1-beta

## 과정·grade·표기별

| course | grade | notation | rows | exact | mean_sim | median_sim |
|---|---|---|---|---|---|---|
| Nemeth | 2 | latex | 228 | 68.0% | 0.914 | 1.0 |
| Nemeth | 2 | symbol | 269 | 62.5% | 0.903 | 1.0 |
| Nemeth | 2 | text | 251 | 48.6% | 0.785 | 0.929 |
| UEB_Advanced | 1 | text | 44 | 90.9% | 0.992 | 1.0 |
| UEB_Advanced | 2 | latex | 235 | 35.3% | 0.798 | 0.867 |
| UEB_Advanced | 2 | symbol | 237 | 35.4% | 0.765 | 0.818 |
| UEB_Advanced | 2 | text | 14 | 50.0% | 0.63 | 0.885 |
| UEB_Foundation | 1 | text | 745 | 96.8% | 0.984 | 1.0 |
| UEB_Foundation | 2 | latex | 87 | 60.9% | 0.881 | 1.0 |
| UEB_Foundation | 2 | symbol | 93 | 72.0% | 0.966 | 1.0 |
| UEB_Foundation | 2 | text | 709 | 95.6% | 0.986 | 1.0 |
| UEB_Foundation_Assessments | 1 | text | 2820 | 100.0% | 1.0 | 1.0 |
| UEB_Foundation_Assessments | 2 | latex | 2 | 0.0% | 0.952 | 0.952 |
| UEB_Foundation_Assessments | 2 | symbol | 2 | 0.0% | 0.913 | 0.913 |
| UEB_Foundation_Assessments | 2 | text | 3235 | 96.0% | 0.998 | 1.0 |

## grade 1 선별(기호 표기, 항목 수)

| course | g1_engine_mismatch | g1_unsplittable | g1_unsupported | kept | site |
|---|---|---|---|---|---|
| Nemeth | 0 | 210 | 310 | 0 | 0 |
| UEB_Advanced | 3 | 0 | 244 | 4 | 40 |
| UEB_Foundation | 61 | 0 | 147 | 594 | 151 |
| UEB_Foundation_Assessments | 628 | 0 | 63 | 2546 | 274 |

## 서체 태그 행

서체 태그가 든 TSV 행 30개(엔진이 태그를 글자로 옮겨 일치율이 낮다. 그림에서 따로 묶었다).

엔진 예외(engine_error) 0건.
