# Unit 6 사용자 결정

## 2026-12-07
- 상황: writer가 `Because of the 3/4 meter`를 `$3/4$`로 바꿈. 점자는 사선 `⠼⠉⠸⠌⠼⠙`. 원인은 write.py의 분수선 판정이 같은 줄 어디든 `⠌`(UEB st 축약 등)가 있으면 분수로 보는 것.
- 결정: **지금 고치고 진행**(Recommended). UEB는 숫자 사이의 `⠌`(⠼숫자⠌숫자)만 분수선으로 보도록 write.py를 고치고, 테스트·pytest·기존 CSV 회귀 확인 후 writer부터 다시 실행한다.
