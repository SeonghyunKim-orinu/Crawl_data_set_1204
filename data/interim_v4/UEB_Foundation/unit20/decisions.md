# Unit 20 사용자 결정

## 2026-12-07
- 상황: 두 페이지 모두 skip(unit20a no_pairs, practice/20 choice_only)이라 수집 항목 0개. writer·validator가 빈 입력을 처리하지 못함(수정사항.md M7).
- 결정: **CSV 없이 0행으로 기록하고 진행**(Recommended). parser만 실행해 0항목을 확인하고 writer·validator는 돌리지 않는다. 같은 경우(모든 페이지 skip인 Unit)는 같이 처리한다.
