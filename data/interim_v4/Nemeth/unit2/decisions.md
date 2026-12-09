# Unit 2 사용자 결정

## 2026-12-07 (analyst needs_review)
- 상황: `/nemeth/unit2b` 예시 #12 `1′ = ____″` ↔ `⠼⠂⠄⠀⠨⠅⠀⠤⠤⠤⠤⠄⠄⠻⠃⠗`. 점자 끝 `⠻⠃⠗`에 대응하는 영문이 없음(사이트 오류로 보임, HTML 문자 참조 `&#x283B`의 `;` 누락). 단어 수가 우연히 같아 자동 검사를 통과.
- 결정: **unit2b 페이지 제외**(Recommended). analyst를 `--skip /nemeth/unit2b`로 다시 실행. 항목 단위 제외는 수정사항.md M18로 재수집 때 반영.

## 2026-12-08 (v4 적용)
- 위 결정의 기록대로 항목 단위 제외(M18, `--exclude`)가 생겼으므로 unit2b 페이지 전체 skip 대신 그 쌍만 뺀다: `--exclude /nemeth/unit2b ⠼⠂⠄⠀⠨⠅⠀⠤⠤⠤⠤⠄⠄⠻⠃⠗`. unit2b 나머지 11쌍은 수집.

## 2026-12-09 연산 기호 이름표 (사용자 결정, Foundation 4와 같은 규칙)
- `/nemeth/unit2a` 표의 `Minus (-)` ↔ `⠤`, `Multiplication (x)` ↔ `⠈⠡`(Nemeth 기호)를 `−`·`×`로 적어 수집한다(pages.OPERATION_NAMES).
