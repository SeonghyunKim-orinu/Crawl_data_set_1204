# Unit 10 사용자 결정

## 2026-12-04
- 상황: latexify 변환 결과 ① `5 + 1 ½ =` → `$5 + 1$ $\frac{1}{2} =$`(대분수 분리), ② `2(2+6)` → `2($2+6$)`(괄호가 수식 밖).
- 결정: **지금은 그대로 진행하고, 전체 수집이 끝난 뒤 다른 알려진 문제와 함께 고쳐 해당 Unit을 다시 만든다.**

## 2026-12-08 객관식 범위 확대
- 영문→점자를 묻는 문구(문구에 braille, 점자→영문 방향 제외) + 영문 legend + 점자 보기인 객관식을 모두 대상으로 한다(사용자 결정). practice/10b에 3지 문항이 새로 대상이 되어 choice1을 다시 받는다.

## 2026-12-08 Yes/No 문구·영문 한 문단 (사용자 결정 대기)
- 상황: analyst(2단계 첫 실행)가 practice/10a Q2 `Typical sight is 20/20.`, Q5 `2¼ C nuts`, practice/10b Q1 `We have more then [sic] we can eat.`(모두 정답 Yes)가 빠지는 것을 찾아 plan status를 needs_review로 둠. 원인: v4 캐시에서 문구와 영문이 한 `<p>`에 있어 영문 자리에 문구까지 들어가 단어 수 검사에서 탈락.
- 메인 조치: pages.py `_choice_question`에서 "Is this … brailled/transcribed correctly for: 영문" 형태면 "for:" 뒤만 영문으로 쓰도록 고침(테스트 추가, 197 통과). 다른 Unit(1~9) practice 기대 수 변화 없음. 고친 뒤 기대 수: practice/10a 7→9, practice/10b 6→7.
- 이 Unit은 재시도 한도(2회)를 1단계에서 다 써서 analyst 재실행은 사용자 확인이 필요하다.
- 결정(2026-12-08 사용자): **재실행 1회 허용**. 고친 도구로 analyst부터 다시 실행해 3쌍을 넣는다(재시도 한도 예외 1회).

## 2026-12-09 괄호 표 수집(사용자 요청: "이 괄호들 기호가 빠졌어. Unit 10에 맞게 찾아서 넣어줘")
- /uebliterary/unit10b 표 #2 `| Left or open | Right or close` / `Parentheses ( ) | ⠐⠣ | ⠐⠜` / `Square bracket [ ]` / `Curly bracket { }` / `Angle bracket ‹ ›`: 이름 칸의 두 문자를 여는·닫는 점자와 짝지어 8쌍을 넣는다(UEB 7.1). 세 칸 표라 기존 기호 이름표 읽기(`이름 | 점자`)에 걸리지 않아 빠져 있었다(pages.symbol_name_pairs 보강).
- 꺾쇠괄호: (2026-12-09 사용자 결정으로 바꿈, 아래) 사이트 표의 글자 `‹ ›`(U+2039/203A)를 그대로 썼다. UEB 7.1 목록과 같은 페이지 본문 예시(`<frown>` ↔ `⠈⠣⠋⠗⠪⠝⠈⠜`)는 `< >`를 쓰므로, 사용자가 `< >`로 바꾸거나 빼라고 하면 따른다.

## 2026-12-09 꺾쇠괄호 `< >`로(사용자 결정: "꺾쇠괄호는 < >로 바꿔줘")
- 괄호 표의 `Angle bracket ‹ ›`를 `<` ↔ `⠈⠣`, `>` ↔ `⠈⠜`로 적는다(UEB 7.1 angle brackets, 같은 페이지 본문 `<frown>`). 점자는 그대로다.
