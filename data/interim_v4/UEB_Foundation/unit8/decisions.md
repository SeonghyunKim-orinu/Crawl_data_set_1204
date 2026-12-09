
## 2026-12-08 객관식 문구 "transcribed correctly" 포함
- "Which sentence/phrase/word is transcribed correctly for:", "Is this math problem/sentence transcribed correctly?"(Yes/No)도 영문→점자 객관식 대상(사용자 결정). 방향은 구조 검사로 보장, 정답 확인 기준은 그대로.

## 2026-12-08 사이트 오류 쌍 제외 (사용자 결정)
- /uebliterary/unit8b `½ sandwich and a cup of soup` ↔ `⠼⠁⠌⠃⠀⠎⠯⠺⠊⠡⠀⠯⠀⠁⠀⠉⠥⠏⠀⠾⠀⠎⠳⠏`: 영문은 `of`인데 점자는 `with`(⠾, of는 ⠷)라 내용이 다르다(CLAUDE.md 0장 사이트 오류). analyst `--exclude /uebliterary/unit8b ⠼⠁⠌⠃⠀⠎⠯⠺⠊⠡⠀⠯⠀⠁⠀⠉⠥⠏⠀⠾⠀⠎⠳⠏`로 다시 실행(다시 실행 1회째).

## 2026-12-08 숫자 공백 쌍 수집 (사용자 결정)
- unit8b `My number is 432 567 4000`, `SS 009 88 0000`은 점자가 한 수 안의 공백을 숫자 공백 ⠐+숫자(UEB 6.6)로 적어 단어 수 검사에서 빠졌다. pages.same_word_count가 숫자 공백을 단어 경계로 세도록 고쳤다(전체 과정에서 이 두 쌍만 해당). analyst를 다시 실행(다시 실행 2회째, sandwich 제외 유지). unit8b 기대 4 → 6.

## 2026-12-08 빠졌던 쌍 추가(사용자 결정: "세 건 모두 pages.py 고쳐서 넣고 Unit 4·5·8 다시 돌려줘")
- `/uebliterary/practice/8` Q9 "Is this number brailled correctly for 1,345?" ↔ `⠼⠁⠂⠉⠙⠑`: 정답 Yes(두 채점 화면에서 확인). 문구에 콜론이 없어 질문 전체가 영문으로 잡히던 도구 한계를 고쳐 영문 `1,345`로 넣는다.
- pages.py 수정(한 `<p>` 영문+점자 배치 `_split_print_braille`, 콜론 없는 Yes/No 문구 `_yesno_print`), CLAUDE.md 3장 반영, pytest 212 통과. Foundation 전체에서 바뀌는 쌍은 Unit 4·5·8의 이 세 건뿐이다. analyst부터 다시 실행(사용자 지시로 재시도 한도와 별개).

## 2026-12-09 grade 1 기호가 든 항목의 규칙 grade 1 행 삭제(사용자 지시)
- 사용자: "Unit 8 문장들의 grade 1 표시는 그 문자·철자 하나를 강조하는 점자 표시라, grade 1으로 바꾸면 의미가 퇴색된다. 규정(UEB 5.1-5.3, 5.7, 6.1, 10.1, 10.9 등)을 확인하고 원칙에 어긋나면 grade 1을 없애라."
- 규정 확인: UEB 5.1.1(grade 1 기호는 글자가 축약·숫자 뜻으로 잘못 읽힐 때 grade 1 모드를 연다), 5.2.1(글자), 5.3.1(단어), 5.4(구절), 5.5(종료), 5.7.1(글자가 wordsign으로 읽히지 않게, 예 "X marks the spot.", s-p-e-l-l-i-n-g), 5.7.2(shortform으로 읽히지 않게, 예 CD), 10.1.1·10.9.1(단독 단어는 wordsign·shortform으로 쓴다), 2.5.5(비축약 점자는 grade 1 기호 없이 써도 된다 "may").
- 판단: 규칙 grade 1(기호 없음)이 2.5.5로 허용되기는 하지만, 사이트가 이 기호로 표시한 "글자로 읽으라"는 뜻이 사라진다. 사이트 점자의 grade 1 기호 수와 후보의 기호 수가 다르면 grade 1 후보를 만들지 않는다(`g1_unsupported`, write.grade1_indicators). 모든 과정에 같은 규칙을 적용한다.
- 이 Unit의 해당 항목: `a. b. c.`, `Go to room m-1`, `I spell it C-h-a-r-l-i-e`, `I always spell w-a-l-k near the dog.`, `X marks the spot.`, `Did you take my favorite CD?`, `Room C-1`. grade 2 행(사이트 점자)은 그대로 둔다.
