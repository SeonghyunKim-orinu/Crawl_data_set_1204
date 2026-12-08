# Unit 12 결정 기록

## 2026-12-08 (v4 analyst needs_review → 메인이 3장 카탈로그로 결정, 사용자 확인 없음)
- 상황: `/uebadvanced/practice/12a`가 practice로 분류됐지만 기대 항목 수 0. 10문항 모두 영문 원문↔점자 쌍이 아니다(참/거짓, 영문 보기, 설명뿐인 문구 "13 tally marks", 공간 배치 점자: 표·인수 나무·수직선·ten frame·쌓은 분수).
- 판단: 3장 `choice_only`(영문↔점자를 묻는 문항이 없는 객관식)·`no_pairs`(공간 배치)에 해당하며 카탈로그상 "항상 skip". `/uebadvanced/unit12`는 도구가 이미 no_pairs로 skip.
- 실행: `--skip /uebadvanced/practice/12a` (재시도 1회째). 이 Unit은 수집 항목 0개가 된다.
