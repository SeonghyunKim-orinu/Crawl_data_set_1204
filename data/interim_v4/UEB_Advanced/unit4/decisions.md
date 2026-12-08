# Unit 4 결정 기록

## 2026-12-08 (v4 analyst needs_review → 메인이 기존 사용자 결정의 같은 경우로 처리)
- 상황: `/uebadvanced/practice/4a` Q5 Yes/No 문구가 "Is this math expression transcribed correctly? <br><math>…</math>"로, 영문(수식)이 문구 뒤 같은 <p>에 있다. 도구가 문구까지 영문으로 잡았다(1장 "영문은 실제 영어만" 위반).
- 판단: Foundation practice/8 Q9 사용자 결정(2026-12-08, 문구 안의 영문만 영문으로)과 같은 경우다. `pages._yesno_print`가 "…correctly?" 뒤를 영문으로 읽도록 보완. 회귀 확인: 바뀐 문항은 UEB_Advanced Yes/No 8개(4a Q5, 5a Q3·Q5, 6a Q3, 10a Q2·Q6·Q10, 11a Q7)뿐이고 Foundation·Nemeth는 차이 0. pytest 215 통과.
- Q7(⠰⠩⠰⠭⠐⠖⠰⠽⠰⠬ Correct): 기술 지침 2014 1.7.7이 기호·단어 grade 1 기호 중 선택을 허용하므로 사이트 오류 아님, 그대로 둔다.
- analyst 재실행(재시도 1회째), 옵션 없음.
