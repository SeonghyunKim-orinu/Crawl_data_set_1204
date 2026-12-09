# Unit 13 사용자 결정

## 2026-12-07
- 상황: unit13a 첫 표의 `Bold`↔`⠘`, `Italic`↔`⠨`, `Underline`↔`⠸`, `Script`↔`⠈` 4행은 서체 표시자 기호의 이름표인데, 칸마다 한 단어라 단어 수 검사를 통과해 수집됨.
- 결정: **지금은 그대로 진행하고, 끝난 뒤 재수집 때 제거한다**(수정사항.md U2 표 비수집, M11).

## 2026-12-08 객관식 문구 "transcribed correctly" 포함
- "Which sentence/phrase/word is transcribed correctly for:", "Is this math problem/sentence transcribed correctly?"(Yes/No)도 영문→점자 객관식 대상(사용자 결정). 방향은 구조 검사로 보장, 정답 확인 기준은 그대로.

## 2026-12-08 객관식 서체 태그, 스크립트 서체
- 상황: analyst가 practice/13 객관식 영문에 서체 태그가 빠지는 도구 결함을 보고(Q1·Q5·Q7·Q8·Q9·Q12). 메인이 pages.py `_choice_print`로 lesson과 같은 서체 규칙을 객관식 영문에도 적용(Unit 1~12 practice 값 변화 없음 확인).
- 상황 2: Q6 `They wrote the title with script.` 점자에 스크립트 서체 기호 `⠈⠂`(UEB 9.2)가 있으나 영문 태그로 나타낼 수 없음.
- 결정(사용자): **이 쌍을 버린다**. 스크립트 서체 기호(`⠈⠆ ⠈⠂ ⠈⠶`)가 있고 영문에 mathbb·mathcal이 없는 쌍은 모든 Unit에서 버린다(pages.py `_lost_script`).

## 2026-12-08 서체 태그가 수식으로 잡힘
- 상황: writer가 서체 태그(`<i>Love`의 `i>L`)를 비교식으로 보고 LaTeX 행 14개를 잘못 만듦. 메인이 write.py에서 낱말 판정 때 서체 태그를 떼고, 태그가 걸친 수식 범위는 latex_unsupported로 고침(Unit 1~12 LaTeX 값 변화 없음, 테스트 201 통과).
- 결정(사용자): **writer 재실행 1회 허용**(재시도 한도 예외).

## 2026-12-08 사이트 오류 쌍 제외 (사용자 결정, 다시 실행 1회 추가 허용)
- /uebliterary/unit13a `<i>Love the life you live. Live the life you love.</i> Bob Marley` ↔ `…⠨⠄⠀⠠⠃⠕⠃⠀⠍⠜⠇⠑⠽`: `Marley`의 대문자 기호 ⠠가 없다(UEB Section 8). 사이트 오류(CLAUDE.md 0장)라 `--exclude /uebliterary/unit13a ⠨⠶⠠⠇⠕⠧⠑⠀⠮⠀⠇⠊⠋⠑⠀⠽⠀⠇⠊⠧⠑⠲⠀⠠⠇⠊⠧⠑⠀⠮⠀⠇⠊⠋⠑⠀⠽⠀⠇⠕⠧⠑⠲⠨⠄⠀⠠⠃⠕⠃⠀⠍⠜⠇⠑⠽`로 analyst를 다시 실행(사용자가 한도 밖 1회 허용).

## 2026-12-09 인용문만 수집(사용자 결정: "Quote only")
- /uebliterary/unit13a `<em>Love the life you live. Live the life you love.</em> Bob Marley`: 점자가 두 줄(서체 구절 `⠨⠶ … ⠨⠄` UEB 9.4 / `⠠⠃⠕⠃⠀⠍⠜⠇⠑⠽`)이므로 서체 부분 ↔ 첫 줄, 나머지 글 ↔ 둘째 줄로 나눠 짝짓는다(`pages._passage_split`).
- 인용문 `<i>Love the life you live. Live the life you love.</i>` ↔ `⠨⠶…⠨⠄`은 수집한다.
- `Bob Marley` ↔ `⠠⠃⠕⠃⠀⠍⠜⠇⠑⠽`은 `Marley`의 대문자 기호 `⠠`가 없어(UEB 8.3.1) 사이트 오류로 계속 뺀다: 위 `--exclude`를 `--exclude /uebliterary/unit13a ⠠⠃⠕⠃⠀⠍⠜⠇⠑⠽`로 바꾼다.
