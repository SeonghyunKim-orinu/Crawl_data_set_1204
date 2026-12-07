# Unit 11 사용자 결정

## 2026-12-04
- 상황: analyst `needs_review`. 아래 페이지는 사이트의 영문(Answers)과 점자 내용이 달라 지문 맞춤 규칙(문장 끝 맞춤 포함)으로 1:1 쌍을 확인할 수 없음.
- 결정: **이 페이지 제외**(선택지 2). analyst 재실행 시 `--skip`으로 제외한다.
  - `/uebfa/practice/11_lp_assessment_a_the_significance_of_plessy_v_ferguson`
  - `/uebfa/practice/11_lp_assessment_d_from_the_federalist_papers`
  - `/uebfa/practice/11_lp_assessment_e_tinker_v_des_moines`
  - `/uebfa/practice/11_lp_assessment_g_new_york_times_v_the_united_states`
  - `/uebfa/practice/11_lp_assessment_h_i_wandered_lonely_as_a_cloud`

## 2026-12-07 (writer NEEDS_USER)
- 상황: Dict_11_A `(APH)`, Dict_11_B `(1809-1865)`는 점자에도 괄호 `⠐⠣…⠐⠜`가 있는 실제 내용. 받아쓰기 낭독 표시 규칙(4학년 결정)이 이 경우 멈추게 되어 있었음.
- 결정: **점자에 괄호가 있으면 내용으로 두기**(Recommended). CLAUDE.md 1장 규칙 문구와 write.py 수정 후 writer부터 다시 실행.

## 2026-12-07 (validator 참고 사항)
- 상황: The Vikings 행 29 `…sports, paid visits to other Jarls…`의 `paid`가 사이트 점자에 없음. 지문 맞춤 4번이 단어 수 차이를 허용해 쌍으로 들어감.
- 결정: **끝난 뒤 재수집 때 검사 추가**(Recommended, 수정사항.md M17). 지금은 그대로 둔다.
