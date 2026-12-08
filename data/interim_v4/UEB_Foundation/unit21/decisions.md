# Unit 21 결정 기록

## 2026-12-08 지문 문장 4개 제외(문장 단위 --exclude, 재시도 1회째)
영문(Answers)과 점자의 내용이 다른 사이트 오류(0장 "영문과 점자의 내용이 다른 사이트 오류는 버린다"). 페이지는 읽기 유창성 연습이며 일부러 틀리게 쓴 교정 문제가 아니다(안내문 확인). Unit 9 문장 단위 제외 결정(사용자 결정 2026-12-08)과 같이 그 문장만 뺀다. 사이트 점자는 고치지 않는다.
- `/uebliterary/unit21a` `…of the first sentence by tomorrow."` ↔ `…⠎⠑⠉⠰⠝⠀⠃⠽⠀⠞⠍⠲⠴`: 점자는 "section".
- `/uebliterary/unit21b` `I decided that I would rather make a video production of historical characters…` ↔ `…⠏⠗⠕⠙⠥⠉⠰⠝⠀⠾⠀…`: 점자는 "with"(⠾, UEB 10.3), 영문은 "of".
- `/uebliterary/unit21b` `I took many tries, …` ↔ `⠠⠭⠀⠞⠕⠕⠅…`: 점자는 "It"(⠭, UEB 10.1), 영문은 "I".
- `/uebliterary/unit21c` `My spirits were lost; …` ↔ `…⠇⠪⠆…`: 점자는 "low;"(⠪ ow, UEB 10.4), 영문은 "lost;".

## 2026-12-08 validate_csv.py B10 수정(사용자 승인)
- 뺀 문장(`user_excluded_sentence`)의 따옴표를 원래 문단의 따옴표 수에 더해 센다(B8-2와 같은 처리). unit21a는 따옴표가 뺀 문장 안에만 있어 B10이 FAIL이었다. 테스트 추가, pytest 209 통과.
