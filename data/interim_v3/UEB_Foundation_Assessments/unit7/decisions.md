# Unit 7 사용자 결정

## 2026-12-04
- 상황: analyst `needs_review`. 아래 페이지는 사이트의 영문(Answers)과 점자 내용이 달라 지문 맞춤 규칙(문장 끝 맞춤 포함)으로 1:1 쌍을 확인할 수 없음.
- 결정: **이 페이지 제외**(선택지 2). analyst 재실행 시 `--skip`으로 제외한다.
  - `/uebfa/practice/07_lp_assessment_d_so_many_strings`

## 2026-12-07 (analyst needs_review)
- 상황: `07_lp_assessment_b_the_nose`에서 지문 맞춤 2번(제목 빼기)이 먼저 성공해 `Publisher: www.gutenberg.org` ↔ `⠠⠮⠀⠠⠝⠕⠎⠑`(The Nose) 오쌍이 생김. 3번(Publisher 건너뛰기)도 같은 개수로 맞음.
- 결정: **2·3번이 서로 다른 문단을 빼면 모호로 보고 4번으로 넘어간다**(Recommended, 새 규칙). CLAUDE.md 3장 지문 맞춤 규칙에 추가, parser가 pages.py 수정·회귀 확인 후 analyst부터 다시 실행. 어떤 방법도 맞지 않으면 이 페이지는 제외.
- 적용 결과: 규칙 구현 후 The Nose는 4번(문장 끝 맞춤)도 실패(본문 문장 끝 영문 50개 vs 점자 77개). 위 결정("어떤 방법도 맞지 않으면 이 페이지는 제외")에 따라 `/uebfa/practice/07_lp_assessment_b_the_nose`도 `--skip`으로 제외한다.
- 규칙 세부(메인 보완): 3번이 맞춤을 딱 하나 낼 때만 충돌로 본다(wordlistppkA처럼 3번 방법이 여럿이면 2번 결과 유지). 기존 132페이지 회귀 차이 0.

## 2026-12-07 (analyst 재실행 needs_review)
- 상황: `/uebfa/short07F`에서 지문 맞춤 5번이 제목 없는 영문 본문과, 앞에 제목 점자(`⠠⠉⠕⠇⠇⠑⠛⠑⠀⠠⠁⠏⠏⠇⠊⠉⠁⠰⠝`)가 붙은 점자 전체를 쌍으로 만듦.
- 결정: **이 페이지 제외, 5번 수정은 끝난 뒤**(Recommended). `--skip /uebfa/short07F`. 5번 맞춤 수정은 수정사항.md M16으로 재수집 때 반영. 이미 만든 Unit의 reading·assessment 쌍 중 점자가 영문보다 2단어 이상 긴 쌍은 0건(메인 점검).
