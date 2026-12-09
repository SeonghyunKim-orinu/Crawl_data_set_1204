# Unit 12 Decisions

## 2026-12-08: 페이지/항목 제외

1. `/uebfa/practice/12_lp_assessment_e_the_scarlet_letter`
   - `--skip`으로 제외
   - 사유: 점자가 화면 폭으로 나뉘어 맞춤 불가

2. `/uebfa/audio/Dict_12_B` 의 항목 하나
   - `--exclude`로 제외
   - 점자: `⠠⠸⠮⠀⠩⠁⠏⠑⠎⠀⠗⠁⠝⠛⠑...`
   - 사유: 사이트 오류 - 점자 중간에 일반 공백(ASCII space)이 섞여 있어 문장 분리 불가

## 2026-12-09 받아쓰기 항목 제외(사이트 오류, 사용자 결정 A안: "조금이라도 문제가 있으면 빼줘")
- /uebfa/audio/Dict_12_A 158번 항목(`STEM careers include … Education in the United States is placing more of an emphasis on these areas than in the past.`): 사이트 정답 점자가 셋째 문장 `⠠⠫⠥⠉⠁⠰⠝⠀⠔⠀⠮⠀⠠⠥⠝⠊⠞⠫`("Education in the United")에서 끊겼다(0장 내용 불일치). 문장 하나만 빼는 규칙은 지문(reading·assessment)에만 있으므로 규칙대로 항목 전체(3문장)를 `--exclude`로 뺀다.

## 2026-12-09 grade 2가 grade 1보다 짧지 않은 항목 제외(사용자 규칙: "grade2는 grade1보다 항상 짧아야 해", 병합본 검증 D10)
- /uebfa/practice/12_lp_assessment_c_mitosis 첫 문장 `Mitosis is the process, …`: 점자 문장 앞에 영문에 없는 `Source: Wikipedia`(`⠠⠎⠳⠗⠉⠑⠒⠀⠠⠺⠊⠅⠊⠏⠫⠊⠁`)가 붙어 grade 1보다 길다(0장 내용 불일치). 그 문장만 뺀다(지문 문장 제외).
