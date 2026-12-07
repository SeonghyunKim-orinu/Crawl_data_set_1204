# Unit 12 사용자 결정

## 2026-12-07 (analyst needs_review)
- 상황: `/uebfa/practice/12_lp_assessment_e_the_scarlet_letter`가 short07F와 같은 유형(수정사항.md M16): 4번 맞춤에서 영문 제목·저자·장 제목 3문단을 건너뛰고, 점자 첫 덩어리에는 그 11단어가 붙은 채 본문과 쌍이 됨.
- 결정: **이 페이지 제외, 수정은 끝난 뒤**(Recommended). `--skip`으로 제외하고 analyst를 다시 실행한다.

## 2026-12-07 (writer NEEDS_USER)
- 상황: `/uebfa/audio/Dict_12_B` 5번의 사이트 점자에 `…meter (0.000000001 m). It can…` 문장 사이 공백이 없음(`⠐⠜⠲⠠⠭`). 문장 단위 줄바꿈 위치를 점자와 맞출 수 없음(쌍 내용은 맞음).
- 결정: **이 페이지(Dict_12_B) 제외**(Recommended). analyst를 `--skip`(Scarlet Letter, Dict_12_B)으로 다시 실행. 항목 단위 처리는 수정사항.md M18로 재수집 때 반영.

## 2026-12-07 (validator FAIL)
- 상황: `/uebfa/audio/Dict_12_A` 5번의 사이트 정답 점자가 마지막 문장 중간(`Education in the United`)에서 끊김. 영문 3번째 줄(18단어)과 점자(4단어)가 1:1이 아님. Unit 12 재시도 한도(2회) 소진.
- 결정: **한도 초과 승인, Dict_12_A 제외**(Recommended). analyst를 `--skip`(Scarlet Letter, Dict_12_B, Dict_12_A)으로 다시 실행(재시도 3회째). 받아쓰기 항목별 단어 수 검사는 수정사항.md M19로 재수집 때 반영. 메인 점검: 이미 만든 받아쓰기 항목 중 단어 수 차이 2 이상은 이것과 Assessments 7 #117(대시 띄어쓰기 차이, 정상)뿐.
