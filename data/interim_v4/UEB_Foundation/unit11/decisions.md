# Unit 11 사용자 결정

## 2026-12-07
- 상황: Print에 통화 기호 `$`(`$0.57`, `$6.39`, `4 apples @ $.35`, reading `$5.00` 2회, 점자 ⠈⠎)가 있어 수식 구분자 `$…$`와 겹침.
- 결정: **끝난 뒤 `\$`로 이스케이프**(Recommended). 지금은 원문 그대로 두고, 전체 수집 후 수정·재작성한다(수정사항.md M6).

## 2026-12-08 사이트 오류 쌍 제외 (규정 근거, 기존 사용자 결정과 같은 처리)
- /uebliterary/unit11a `jojo@hemail.cam` ↔ `⠚⠕⠚⠕⠈⠁⠓⠑⠍⠁⠊⠇⠠⠉⠁⠍`: 영문 `.`(dot)이 점자에서 대문자 기호 ⠠로 적혀 있다. UEB 7.1(full stop (period, dot) = ⠲)·10.12.3(이메일 주소)에 따르면 ⠲여야 하므로 사이트 오류(CLAUDE.md 0장 "영문과 점자의 내용이 다른 사이트 오류"는 버린다). 사용자 지시(2026-12-08: 규정집으로 정해지면 묻지 않고 진행)와 앞선 사이트 오류 결정(Unit 8·9·18 모두 제외)에 따라 `--exclude /uebliterary/unit11a ⠚⠕⠚⠕⠈⠁⠓⠑⠍⠁⠊⠇⠠⠉⠁⠍`로 analyst를 다시 실행(다시 실행 1회째).

## 2026-12-09 단어 표 추가 수집(--word-table)
- 사용자 요청: Foundation 5b First Two Letters 표가 수집되지 않았으니 추가하고, 같은 유형의 빠진 표도 확인해 수집한다.
- analyze 옵션 추가: `--word-table /uebliterary/unit11b#0` (기존 옵션 `--sentence-table`·`--exclude`·`--word-table`은 plan.json 그대로 유지)
- 근거: 표가 실제 단어와 사이트 점자를 직접 짝지어 보여 준다(0장). shortform UEB 10.9, 초성 축약 UEB 10.5, wordsign UEB 10.1~10.3.

## 2026-12-09 기호 소제목 수집(사용자 요청: "Unit 11과 UEB 규정 3.1-3.3을 확인해서 누락된 기호가 있으면 이를 같이 수집해줘")
- /uebliterary/unit11a 소제목 `Dash – ⠠⠤`, `Bullet ⠸⠲`을 쌍으로 더한다(UEB 7.2 dash, 3.x bullet). Bullet은 같은 페이지 예시 `• first` ↔ `⠸⠲⠀⠋⠌`가 `•`임을 보여 준다.
- 소제목 `Cent ¢ ⠈⠉`, `At Sign @ ⠈⠁`, `Ampersand & ⠈⠯`, `Asterisk ⠐⠔`는 같은 페이지 표에서 이미 모은 쌍이라 다시 넣지 않는다.
- `Dollar $ ⠈⠎`는 넣지 않는다: 통화 `$`는 LaTeX 표기의 수식 구분자와 글자가 같다(CLAUDE.md 3장 기호 이름표).
- UEB 3.3의 dagger `†`·double dagger `‡`는 사이트 어디에도 없다.

## 2026-12-09 지문 문장 제외(사용자 지시 "조금이라도 문제가 있으면 빼줘", 영문 부자연스러운 문장 검출)
- /uebliterary/unit11reading 문장 `"We can buy ourselves two slices of pizza.` ↔ `⠦⠠⠺⠑⠀⠉⠀⠃⠥⠽⠀⠳⠗⠧⠎⠀⠞⠺⠕⠀⠎⠇⠊⠉⠑⠎⠀⠷⠀⠏⠊⠵⠵⠁⠲`을 뺀다(`--exclude`, 문장 하나만 `exclude_sentences`).
- 근거: 여는 따옴표(영문 `"`, 점자 `⠦` UEB 7.6)만 있고 닫는 따옴표가 영문·점자 모두 없다. 다음 문장 `The cashier gave them back…`은 인용이 아니므로 인용이 이어지는 것도 아니다. 사이트 원문 오류라 고치지 않고 뺀다.
- 2026-12-09 사용자 결정: 이 문장을 뺀 뒤 남은 문단 문장들의 큰따옴표 짝이 모두 맞으므로 여는 “·닫는 ”로 바꾼다(UEB 7.6, `write.requote`). 점자는 바꾸지 않는다.
