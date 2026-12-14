# Unit 7 Decisions

## 2026-12-08: 페이지 제외

다음 페이지를 `--skip`으로 제외:

1. `/uebfa/practice/07_lp_assessment_d_so_many_strings`
   - 사유: 점자가 화면 폭 때문에 52줄로 나뉘어 영문 문단(6개)과 맞춤 불가
   - CLAUDE.md 3장 "지문 맞춤 규칙" 모든 방법 실패 → unknown

2. `/uebfa/short07F`
   - 사유: 영문 2개(제목 "College Application", 본문), 점자 1개(제목+본문 합쳐짐)
   - 점자에 제목이 붙어 있어 분리 불가 (CLAUDE.md 3장 4번 규칙 위반)

## 2026-12-09 지문 문장 하나 제외(사이트 오류, CLAUDE.md 0장 "영문과 점자의 내용이 다른 사이트 오류", 2장 3번 지문 문장 제외)
- /uebfa/short07E (Opposites Attract) `What do you say, would you let me take you out on a date this Friday night?”` ↔ `…⠹⠀⠠⠋⠗⠊⠐⠙⠦⠴`: 점자에 `night`가 없다. 병합본 검증 NOTE(점자 단어가 영문보다 1개 적음)로 찾았다. 이 문장만 `--exclude`로 뺀다.

## 2026-12-14 줄 끝 붙임표 잇기(사용자 결정, 도구 수정)
- /uebfa/practice/07_lp_assessment_c_to_build_a_fire: 점자 줄이 `⠑⠜⠹⠤`(earth-, UEB 7.2 hyphen)로 끝나고 다음 줄이 `⠃⠁⠝⠅`로 시작한다. 화면 폭으로 나뉜 한 단어라 `pages._join_hyphen_lines`가 공백 없이 잇는다. analyst→parser→writer→engine-checker→validator를 다시 실행했고(옵션은 위 결정 그대로), TSV는 213행 하나만 바뀌었다(validator PASS, 엔진 grade 2 완전 일치로 바뀜).
