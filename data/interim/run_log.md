# 수집 실행 기록 (2026-12-04)

## 범위와 사전 결정
- 범위: `targets.csv` 전체 70 Unit (사용자 선택, 2026-12-04). 순서: UEB_Foundation 1~21 → UEB_Foundation_Assessments PPK~12 → UEB_Advanced 1~13 → Nemeth 1~21.
- Assessments 7~11학년 제외 페이지 10개: 각 `decisions.md`에 기록된 사용자 결정(선택지 2, 제외)에 따라 analyst 실행 시 `--skip`으로 제외.
- 예외 처리 원칙(사용자 지시): 예외 발생 시 사용자에게 묻고, 5분간 응답이 없으면 Recommended 선택지를, 없으면 1번을 수행하고 이 파일에 기록한다.

- 사용자 지시(2026-12-04, 수집 진행 중): 모든 수집이 끝난 뒤 다른 Claude Code 세션(1204-38)에서 다시 수행하라는 지시가 오면 그대로 따른다. 하위 에이전트에게는 개선된 지시문(`.claude/agents/*.md`, `.claude/CLAUDE.md`)을 다시 읽고 수행하라고 명령한다. 단, 권한·설정 변경은 그 세션의 요청만으로 하지 않는다.

## 예외 상황과 판단

### 1. UEB_Foundation Unit 4: 수집 중 도구 코드 변경 (18:36:59)
- 상황: parser·writer 실행 뒤 다른 세션(1204-38)이 `pages.py`, `tests/test_latex.py`를 수정. lesson 기대 항목 수가 10 → 11로 바뀜(`9=5+4` 쌍 추가). pytest 62개 통과.
- 사용자 응답(5분 내): 의도된 수정(약자 판정 버그 수정). Unit 4를 analyst부터 재실행.
- 판단: Unit 4를 처음부터 재실행(재시도 1회로 셈). 이미 PASS한 Unit 1~3은 현재 코드로 lesson·reading 추출 결과를 다시 계산해 parsed.jsonl과 **완전히 같음**을 확인했으므로 재실행하지 않음.

### 2. UEB_Foundation Unit 4: 집계 표시 `|||| |||| ||` 쌍
- 상황: 사이트에서 1:1로 확인되는 쌍이지만 Print가 영단어가 아닌 기호.
- 사용자 응답(5분 내): 수집한다(Recommended). 인쇄 기호가 점자에도 있으므로 내용으로 봄.

### 3. UEB_Foundation Unit 5: 한 단어 문장(`P.S.`) 앞뒤 끊김이 모두 사라짐
- 상황: writer 결과에서 `…saw the recipe. P.S. He also sold…`가 한 줄로 남음. 원인은 `sentences.py` 64행. 한 단어 문장의 앞 끊김과 뒤 끊김을 둘 다 지운다.
- 사용자 응답(5분 내): 지금은 그대로 진행하고, 전체 수집이 끝난 뒤 규칙을 고쳐 해당 Unit을 다시 만든다.
- 판단: validator에게 이 항목을 알려진 사항(FAIL 사유 아님)으로 전달한다. 같은 증상이 나온 Unit을 아래 "재작성 대상"에 모은다.
- 재작성 대상: UEB_Foundation 5, Assessments 2 (`Dad pedals faster too. Beep! Beep! It is mom.`), Assessments 3 (`…last second. Phew! Zoe…`), Assessments 6 (`…Celsius. Brrrrrrr! The warmest…`)

### 4. UEB_Foundation Unit 5: 점자 공백 뒤 줄바꿈이 이중 점자 공백 `⠀⠀`이 됨
- 상황: practice/5b Q4 원본 `…⠑⠊⠀<br>⠼⠁⠒…`. 줄바꿈이 일반 공백으로 접히고, writer가 그것을 다시 `⠀`로 바꿔 `⠀⠀`이 됨(validator D 참고 사항).
- 사용자 응답(5분 내): 지금은 그대로 진행하고, 끝난 뒤 3번 건과 함께 고쳐 해당 Unit을 다시 만든다.
- 판단: 각 Unit의 writer 관문에서 메인이 `⠀⠀`이 있는 행을 세어 재작성 대상에 모은다.
- 재작성 대상(⠀⠀): UEB_Foundation 5, Assessments 3 (Applesauce 2행), Assessments 10 (12행), Assessments 12 (5행), Advanced 10 (1행)

### 5. UEB_Foundation Unit 10: 평문 수식 LaTeX 변환 모양 오류
- 상황: ① `5 + 1 ½ =` → `$5 + 1$ $\frac{1}{2} =$`(대분수 공백 때문에 두 수식으로 갈림), ② `2(2+6)` → `2($2+6$)`(숫자 옆 괄호가 수식 밖).
- 사용자 응답(5분 내): 끝난 뒤 함께 고침(Recommended).
- 판단: 그대로 진행. writer 관문에서 `$…$ $…$` 연속 수식과 `($`·`$)` 형태를 찾아 재작성 대상에 모은다.
- 재작성 대상(수식): UEB_Foundation 10, 16, 18, Assessments 9 (`CD4+ T` → `$CD4+ T$`, M10), Advanced 4 (`√$64 = 8$`, M10), Nemeth 2 (단항 음수 분리 `-$5-5$ = -10`, M10), Nemeth 3 (괄호 밖 수식 조각, M5·M10), Nemeth 7 (en dash·괄호 밖 조각), Nemeth 8 (단위 L이 변수로 감싸짐 `1 $L = 1,000$ g`), Nemeth 9 (로마 숫자 한 글자가 변수로 감싸짐), Nemeth 11 (첨자 수식과 평문 수식이 따로 감싸짐 `$4^{4}$ = 64`, `$2 \times 2 =$ $2^{2}$`, `24 + $^{-}17$ =`), Nemeth 13 (`√144` 미변환, `√$64 = 8$`), Nemeth 14 (`∠ $30^\circ$-∠ $15^\circ$` 쪼개짐, M14), Nemeth 17 (`5∓$4 = y$`, `2*2*$2 = ?$`, `$E = F$ ∴ $F = E$`), Nemeth 18 (`{x | $x<5$}`, `{$2+2$, $2+3$, $2+4$}`, ∴ 쪼개짐), Nemeth 19 (`$Log_{2}$ $16 = 4$`, `1*2*3*$4 = 24$`, `tan $61^\circ = 1.804$`), Nemeth 20 (`$E =$ $mc^{2}$`, `4.184 $J = 1$ cal`, `C = λν` 미변환)

### 6. UEB_Foundation Unit 11: Print의 통화 기호 `$`
- 상황: `$0.57`, `4 apples @ $.35`, reading `$5.00` 2회(점자 ⠈⠎)가 수식 구분자 `$…$`와 겹침.
- 사용자 응답(2026-12-07): 끝난 뒤 `\$`로 이스케이프(Recommended). 수정사항.md M6과 같은 내용.
- 재작성 대상(통화 $): UEB_Foundation 11, 15, Assessments 8, 9, Nemeth 1, Nemeth 3, Nemeth 17

### 7. UEB_Foundation Unit 13: 서체 표시자 이름표 4행
- 상황: `Bold`↔`⠘` 등 4행이 단어 수 검사를 통과해 수집됨(validator D 지적).
- 사용자 응답(5분 내): 끝난 뒤 재수집 때 제거(Recommended). 수정사항.md에 M11로 추가.
- 재작성 대상(이름표): UEB_Foundation 13

### 8. UEB_Foundation Unit 16: analyst needs_review (3건)
- ① `<sub>`·`<sup>`가 평문으로 합쳐져 뜻이 사라짐(`9²`→`92`, `H₂O`→`H2O` 등 5쌍) → 사용자 응답(5분 내): 지금 LaTeX 첨자 규칙 추가(Recommended). CLAUDE.md 3장에 'HTML 첨자' 규칙 추가, parser에게 코드 추가 지시, analyst부터 재실행.
- ② 도형 이름표 3칸 → 끝난 뒤 재수집 때 제거(Recommended). 수정사항.md M14.
- ③ MathML 도형 기호 미지원으로 4쌍 제외 → 끝난 뒤 기호표 확장 때 함께(Recommended). 수정사항.md M15.

### 9. HTML 첨자 규칙 세부 보완 (Unit 16 결정의 후속, 메인 판단)
- 서수 `1<sup>st</sup>`: 회귀 비교에서 Unit 8의 `1st 2nd 3rd 4th`가 `$1^{st}$…`로 바뀌는 것을 발견. 점자 `⠼⠁⠎⠞`에 첨자 표시자가 없으므로(규칙의 근거와 반대) 평문 유지로 보완.
- 기호 첨자 `Mo's<sup>®</sup>`: Unit 19a에서 이 쌍이 새 규칙 때문에 버려지는 것을 발견. 점자 `⠘⠗`에 첨자 표시자가 없으므로 평문으로 합치도록 보완.
- 두 보완 모두 CLAUDE.md 3장 'HTML 첨자'에 적고, parser가 코드·테스트 추가(pytest 71 통과), Unit 1~18 회귀 차이 0.
- 수정사항.md 번호가 다른 세션에서 바뀜: 메인이 추가한 M12·M13 → M14·M15(기록 갱신 완료).

### 10. UEB_Foundation Unit 20: 모든 페이지 skip(0항목)
- 상황: unit20a no_pairs, practice/20 choice_only. writer·validator가 빈 Unit을 처리하지 못함(수정사항.md M7).
- 사용자 응답(5분 내): CSV 없이 0행으로 기록하고 진행(Recommended). 이후 같은 경우(모든 페이지 skip)도 같이 처리한다.

### 11. Assessments 4학년: 받아쓰기 낭독 표시 `(comma)` (analyst needs_review)
- 상황: Dict_04_A 5번 Text Version에 `found, (comma) they`처럼 낭독용 표시가 있음.
- 사용자 응답(5분 내): 점자에 없으면 지우는 규칙 추가(Recommended). CLAUDE.md 1장에 규칙 추가, writer에게 write.py 구현 지시, analyst부터 재실행.

### 12. Assessments 6학년: 분수선 판정 오류(`3/4 meter` → `$3/4$`)
- 상황: 점자가 사선 `⠸⠌`인데 같은 줄의 `⠌`(st 축약)를 분수선으로 오인.
- 사용자 응답(5분 내): 지금 고치고 진행(Recommended). writer에게 write.py 수정 지시 → writer부터 재실행. 기존 Unit 회귀 확인.

### 13. Assessments 7학년 The Nose: 지문 맞춤 2번이 오쌍을 만듦 (analyst needs_review)
- 상황: 2번(제목 빼기)이 `Publisher: www.gutenberg.org` ↔ 제목 점자를 짝지음. 3번(Publisher 건너뛰기)도 맞아 실제로는 방법이 둘.
- 사용자 응답(5분 내): 2·3번이 서로 다른 문단을 빼면 모호로 보고 4번으로(Recommended). CLAUDE.md 3장에 규칙 추가, parser가 pages.py 수정, 기존 Unit 회귀 확인 후 analyst부터 재실행.

- 적용: 문구 그대로 구현하자 wordlistppkA/B(모두 한 단어)가 None으로 회귀 → 메인이 '3번이 맞춤을 딱 하나 낼 때만 충돌'로 보완(CLAUDE.md 반영, 결정 범위 안의 세부). 회귀 차이 0, pytest 78 통과.
- The Nose는 4번도 실패(문장 끝 영문 50 vs 점자 77) → 사용자 결정대로 이 페이지 제외(`--skip`).

### 14. Assessments 7학년 short07F: 지문 맞춤 5번이 점자에만 제목이 있는 쌍을 만듦 (analyst 재실행 needs_review)
- 사용자 응답(5분 내): 이 페이지 제외, 5번 수정은 끝난 뒤(Recommended). 수정사항.md M16. 이미 만든 Unit에는 같은 증상 0건(메인 점검).
- 판단: analyst를 3개 페이지 skip(d, b, short07F)으로 재실행 — Unit 7 재시도 2회째(한도). 이후 실패하면 전체 중단.

### 15. Assessments 11학년 받아쓰기: 실제 괄호에서 writer가 멈춤 (NEEDS_USER)
- 상황: `(APH)`, `(1809-1865)`는 점자에도 `⠐⠣…⠐⠜`가 있는 실제 내용인데, 11번 결정으로 넣은 규칙이 '점자에 괄호가 있으면 멈춤'이었음.
- 사용자 응답(5분 내): 점자에 괄호 있으면 내용으로 두기(Recommended). CLAUDE.md 1장 문구 수정, writer에게 write.py 수정 지시 후 11학년 writer부터 재실행.

### 16. Assessments 11학년 The Vikings: 사이트 영문에만 있는 단어(`paid`)
- 사용자 응답(5분 내): 끝난 뒤 재수집 때 검사 추가(Recommended). 수정사항.md M17.
- 메인 점검: 수식 없는 줄 중 영문·점자 단어 수가 다른 줄은 Assessments 7에 31줄, 11에 1줄(그 외 Unit 0줄). 7학년 validator가 '줄 314개 불일치 0'이라고 보고한 것은 부정확했다(띄어쓰기 기준 차이로 보임).
- 재작성 대상(M17): Assessments 7, 11

### 17. Assessments 12학년 The Scarlet Letter: M16 유형 재발 (analyst needs_review)
- 사용자 응답(5분 내): 이 페이지 제외, 수정은 끝난 뒤(Recommended). analyst를 --skip으로 재실행(재시도 1회).

### 18. Assessments 12학년 Dict_12_B: 사이트 점자에 문장 사이 공백 없음 (writer NEEDS_USER)
- 사용자 응답(5분 내): 이 페이지 제외(Recommended). 수정사항.md M18. analyst를 2개 페이지 skip으로 재실행(재시도 2회째, 한도).

### 19. Assessments 12학년 Dict_12_A: 사이트 정답 점자가 문장 중간에서 끊김 (validator FAIL, 재시도 한도 소진)
- 사용자 응답(5분 내): 한도 초과 승인, Dict_12_A 제외(Recommended). 수정사항.md M19. analyst를 3개 페이지 skip으로 재실행(재시도 3회째, 사용자 승인).
- 메인 점검: 다른 받아쓰기 항목에는 같은 문제 없음(Assessments 7 #117은 대시 띄어쓰기 차이로 정상).

### 20. UEB_Advanced 2: M13(수식 앞 태그 없는 글) 오쌍 수집, 위첨자 마이너스 평문화 (analyst needs_review)
- ① 사용자 응답(5분 내): 지금 수정, 그런 쌍은 버림(Recommended). ② 수학 기호(+ - −)는 기호 첨자 예외에서 빼기(Recommended).
- 판단: CLAUDE.md 3장에 두 규칙 반영, parser에게 pages.py 수정·테스트·회귀 확인 지시, analyst부터 재실행.

### 21. UEB_Advanced 3: 접속어 `or` ↔ 분수 점자 오쌍 (analyst needs_review)
- 사용자 응답(5분 내): 접속어 한 단어 문단은 쌍에서 제외(Recommended). CLAUDE.md 3장 추가, parser가 pages.py 수정, analyst부터 재실행. 메인 점검: 기존 Unit에 영문이 접속어 한 단어뿐인 쌍은 0건.

### 22. UEB_Advanced 3: TeX 안 연속 공백이 하나로 접힘 (validator FAIL 1행)
- 사용자 응답(5분 내): 허용(PASS), 규칙에 명시(Recommended). CLAUDE.md 1장 수식 표기에 한 줄 추가. 도구 변경 없음.

### 23. UEB_Advanced 7: 예시 이름 + `<br>` + 수식 오쌍 (analyst needs_review)
- 상황: `Plus/minus minus/plus<span><br/></span><math>` — M13 규칙 구현이 빈 span·`<br>`을 사이에 둔 앞 글을 놓침.
- 판단(메인, 사용자에게 다시 묻지 않음): 20번 사용자 결정(M13, 그런 쌍은 버림)의 적용 범위로 보고 구현만 보완. 기존 Unit 회귀 차이 0을 조건으로 함.

### 24. UEB_Advanced 8: 단일 수식 ↔ 점자 설명문 오쌍, TeX 끝 공백 명령 깨짐 (analyst needs_review)
- ① `$\overline{x}$` ↔ `x̄ is the mean of x`: 사용자 응답(5분 내) 좁은 범위 검사 추가(Recommended).
- ② TeX 끝 `\ `가 `\$`로 깨짐(M8): 사용자 응답(5분 내) 지금 수정(Recommended).
- 판단: CLAUDE.md 3장에 두 규칙 추가, parser에게 pages.py 수정·회귀 확인 지시. ①은 회귀 0일 때만, ②로 바뀌는 기존 Unit은 재작성 대상으로 보고.

### 25. Nemeth 1: 하이픈·빼기가 같은 `⠤`라 범위가 수식으로 바뀜
- 상황: `Pages 12-15` → `Pages $12-15$`, `1-100` → `$1-100$`.
- 사용자 응답(5분 내): 끝난 뒤 U11 재수집 때 해결(Recommended). 이후 Nemeth Unit에서 같은 현상은 묻지 않고 재작성 대상으로 모은다.
- 재작성 대상(Nemeth `-`): Nemeth 1

### 26. Nemeth 2 unit2b: 사이트 점자에만 있는 `⠻⠃⠗` (analyst needs_review)
- 사용자 응답(5분 내): unit2b 페이지 제외(Recommended). 정상 11쌍도 함께 빠짐. 항목 단위 제외는 M18(재수집).

### 27. Nemeth 4: 닫는 전환 기호+문장부호 토큰, 번호 목록 배치 (analyst needs_review)
- ① `⠸⠱⠦`·`⠸⠱⠲`가 단어 수에서 빠지지 않아 정상 2쌍 손실 → 사용자 응답(5분 내) 지금 수정(Recommended). CLAUDE.md 3장 Nemeth 항목 보완, parser가 pages.py 수정·회귀 확인.
- ② 영문 번호 목록과 점자가 따로 떨어진 배치 → 수집하지 않음(Recommended).

### 28. 공유 도구 코드 변경으로 이미 만든 Unit과 현재 추출 결과가 달라짐 (Nemeth 4 회귀 확인 중 발견)
- 상황: 현재 pages.py로 추출하면 UEB_Foundation 10(`$2\sqrt{25}$` 1쌍), 16(`△XYZ` 2쌍)에서 이전 parsed.jsonl에 없던 쌍이 나옴. 이번 Nemeth 4 수정 때문은 아님(되돌려도 같음). 기호표(`△`, 보이지 않는 곱하기) 쪽 변경으로 M15 대상 쌍이 되살아난 것으로 보임.
- 판단(메인): 사용자 결정 ③(M15, 끝난 뒤 기호표 확장 때 함께)과 같은 방향이므로 따로 묻지 않고, 전체 수집 후 재작성 대상으로 기록.
- 재작성 대상(코드 변경 반영): UEB_Foundation 10, 16

### 29. Nemeth 5b·UEB_Foundation 4: 취소선 `<del>`이 영문에서 빠진 집계 표시 (analyst needs_review)
- 사용자 응답(5분 내): 둘 다 제외(Recommended). Nemeth unit5b skip. UEB_Foundation 4 집계 쌍은 2번 결정을 바꿔 재수집 때 제외(수정사항.md M20).
- 재작성 대상(취소선): UEB_Foundation 4

### 30. Nemeth 7: 점자에만 "Solve … for z"가 있는 쌍, 항목 단위 제외 장치 (analyst needs_review)
- 사용자 응답(5분 내): 항목 단위 제외 장치 추가(Recommended). CLAUDE.md 2장·4장에 `--exclude URL 점자` 추가, parser에게 analyze.py·parse.py 구현 지시. 이미 페이지째 뺀 곳(Dict_12_B, Dict_12_A, Nemeth 2b, short07F, Scarlet Letter 등)은 재수집 때 적용 검토.

### 31. Nemeth 9: 점자에만 "The Golden Ratio is", 점자 행이 위에 있는 로마 숫자 표 (analyst needs_review)
- ① 사용자 응답(5분 내): 이 쌍만 --exclude(Recommended). ② 수집하지 않음(Recommended).

### 32. Nemeth 10: 점자에만 "Find the place value of the numbers." (analyst needs_review)
- 사용자 응답(5분 내): 이 쌍만 --exclude, **이후 같은 유형(점자에만/영문에만 글이 있는 쌍)은 묻지 않고 자동 적용**(Recommended).

### 33. Nemeth 12a: 보이지 않는 연산자(U+2064·U+2062)가 든 MathML 3쌍이 조용히 빠짐 (analyst notes)
- 상황: 혼합수 `1½`, `5q/r`, `3(1/x)` 분수 3쌍은 영문·점자가 맞지만 `mathml_to_tex` 기호표에 U+2064/U+2062가 없어 제외된다. needs_review는 아니고 plan notes에만 기록됐다.
- 판단: M12·M15와 같은 "정상 쌍이 빠지는" 기호표 보완 유형이고, 빠진 쌍은 골든 데이터를 오염시키지 않으므로 사용자에게 묻지 않고 수정사항.md에 M32로 올려 재수집 때 반영한다. 이번 수집은 3쌍으로 진행.

### 34. Nemeth 15a: 밑줄 `<u>`이 영문에서 빠진 4쌍, 표 머리글 번호 ↔ 구성요소 점자 5쌍 (analyst 자체 --exclude)
- 상황: 밑줄이 빠지면 영문이 `589`·`xyz`로 같아지지만 점자는 밑줄 위치에 따라 다르다. 표 머리글 번호 1~5는 점자 칸(⠐, ⠠⠑⠠⠋, ⠣, ⠫⠕, ⠻)과 뜻이 대응하지 않는다.
- 판단: 사용자에게 묻지 않음. 32번(한쪽에만 있는 글은 자동 제외)과 29번(취소선 쌍은 수집하지 않음)의 취지와 같고, 빼는 방향이라 골든 데이터를 오염시키지 않는다. analyst의 --exclude 9건을 받아들이고 밑줄 유형은 수정사항.md M33으로 올린다.

### 35. Nemeth 20a: 사이트 영문 표기 오류로 점자와 어긋난 쌍 3개, 영문에만 "(code switch)" 표시 1개 (analyst 자체 --exclude)
- 상황: ① `NaHCO<sup>3</sup>`인데 점자 `⠠⠝⠁⠠⠓⠠⠉⠠⠕⠒`는 아래 첨자(위 첨자 기호 ⠘ 없음). ② `H+H+O = H<sub>2</sub>0`, `Water: H<sub>2</sub>0`은 영문이 숫자 0인데 점자는 대문자 O(`⠠⠕`). ③ 영문에만 학습용 표시 "(code switch)"(span.brlemphasis)가 있다.
- 판단: 사용자에게 묻지 않음. ③은 32번(한쪽에만 있는 글) 그대로. ①②는 영문 원문을 고칠 수 없고(Print 수정 금지) 쌍이 뜻에서 어긋나므로 0장 원칙(애매하면 수집하지 않음)에 따라 뺀다. 빼는 방향이라 골든 데이터를 오염시키지 않는다. 재수집 때 ③은 "(code switch)" 표시만 지우면 쌍이 될 수 있어 참고로 남긴다.
- 추가(Nemeth 21b): 사이트 점자 `$y=mx+b$` ↔ `⠽⠀⠿⠀⠍⠭⠬⠃`(`=` 자리가 ⠿, 다른 쌍은 `⠨⠅`)도 같은 사유로 analyst가 --exclude.
- 추가(parser 단계): 동위원소 2쌍 `Carbon-14: $\frac{14}{6}C$`, `Synthetic Uranium: …` — 원본 `<mfrac linethickness="0">`(선 없이 쌓은 수)를 도구가 분수로 바꿔 영문 뜻이 달라진다. 메인 판단으로 --exclude에 추가(analyst부터 재실행, 재시도 1회), 수정사항.md M34로 올림.

### 참고: 하위 에이전트 보고의 부정확성
- Unit 4 analyst는 `9 = 5+4`를 포함하고 집계 표시를 제외했다고 보고했으나 실제 plan은 반대였다. 메인이 관문에서 parsed.jsonl을 직접 확인해 발견했다. 이후 관문에서 보고 대신 파일 내용을 기준으로 확인한다.

## Unit별 결과

| course | unit | 행 수 | 정제 셀 수 | 검증 | 재시도 | 비고 |
|---|---|---|---|---|---|---|
| UEB_Foundation | 1 | 70 | 0 | PASS (C: 70/70 전수 대조) | 0 | sample/Chapter1.csv 34행 모두 포함 |
| UEB_Foundation | 2 | 48 | 1 (ascii_space_to_braille_space: <br> 줄 경계, 원본 확인) | PASS (C: 48/48) | 0 | |
| UEB_Foundation | 3 | 61 | 0 | PASS (C: 61/61) | 0 | writing skip. 중복 보고: and/for/of/the/with 각 2행(표 단어+단독 단어). practice Q7(점자 보기 선택, 정답 비공개)은 규칙대로 제외 |
| UEB_Foundation | 4 | 14 | 14 (math_to_latex 13, edge_braille_space 1) | PASS (C: 14/14) | 1 (코드 변경 후 analyst부터) | 집계 표시 쌍 수집(사용자 결정). 첫 집계 예시는 영문·점자가 한 <p>에 있어 카탈로그상 제외. normalize_log line 4 reason이 두 사유를 합쳐 기록(write.py 표기 문제, 데이터 영향 없음) |
| UEB_Foundation | 5 | 25 | 3셀 (ascii_space_to_braille_space 3, sentence_split 2) | PASS (C: 25/25) | 0 | writing skip. 알려진 사항: reading P.S. 한 줄(3번), practice Q4 ⠀⠀(4번) → 종료 후 재작성 |
| UEB_Foundation | 6 | 55 | 8 (contraction_marks_removed 6, ascii_space 2[reading], sentence_split 2) | PASS (C: 55/55) | 0 | writing skip. unit6b 약자 줄 쌍 1건 제외(xs↔its). 문장 표는 칸 단위라 '.'↔⠲, '?'↔⠦ 행 포함(카탈로그 규칙, 최종 보고에서 사용자 판단 요청). 중복 4쌍 보고 |
| UEB_Foundation | 7 | 33 | 7 (contraction_marks_removed 5, ascii_space 1셀[reading], sentence_split 2) | PASS (C: 33/33) | 0 | writing skip. unit7b h1 비어 목차 제목 사용. 점자가 <p> 2개로 나뉜 예문 2쌍 보수적 제외 |
| UEB_Foundation | 8 | 13 | 1 (math_to_latex 1) | PASS (C: 13/13) | 0 | 8b 전화번호·SS 번호 2쌍 단어 수 불일치 제외. pi 50자리는 점자 3문단 블록이라 제외(plan notes에 기록 없음) |
| UEB_Foundation | 9 | 37 | 3 (edge_braille_space 1, ascii_space 1셀[11곳 모두 <br> 단어 경계], sentence_split 2) | PASS (C: 37/37) | 0 | writing skip. dot-5 설명표(3열) 제외 |
| UEB_Foundation | 10 | 20 | 3 (math_to_latex 3) | PASS (C: 20/20) | 0 | practice/10a 객관식만 skip. 알려진 사항: 수식 모양 2건(5번). 누락 가능 쌍(보수적 제외): 2√25(InvisibleTimes, −√25와 처리 불일치), 'Choose a side {…}'(점자 <p> 2개) |
| UEB_Foundation | 11 | 29 | 2 (ascii_space+sentence_split, reading 1행) | PASS (C: 29/29; A6-3은 통화 $ 3행만 걸림 → 알려진 사항 6번) | 0 | writing skip. 글머리표 목록 3건 제외. practice/11a 옮겨 쓰기 1건뿐 |
| UEB_Foundation | 12 | 44 | 2 (ascii_space+sentence_split, reading) | PASS (C: 44/44) | 0 | writing skip. practice/12 채점 POST 1회(새 캐시). 표 구두점 칸 '.'↔⠲ 중복 1건 |
| UEB_Foundation | 13 | 14 | 0 | PASS (C: 14/14) | 0 | practice/13 채점 POST 1회. 알려진 사항 7번(Bold 등 이름표 4행). 점자 <p> 분할 예문 6건 보수적 제외 |
| UEB_Foundation | 14 | 33 | 2 (ascii_space+sentence_split, reading) | PASS (C: 33/33) | 0 | writing skip. practice 14a·14b 채점 POST. 점자 <p> 분할 예문 1건 제외 |
| UEB_Foundation | 15 | 61 | 2 (ascii_space+sentence_split, reading) | PASS (C: 61/61; A6-3은 통화 $500만 걸림 → 알려진 사항 6번) | 0 | writing skip. 낱자 groupsign 칸 10개 포함(U1·U2로 재수집 때 제거 예정) |
| UEB_Foundation | 16 | 19 | 4 (math_to_latex 4) | PASS (C: 19/19) | 1 (needs_review → HTML 첨자 규칙 추가 후 analyst부터) | practice 16a·16b 객관식만 skip. 첨자 5행 LaTeX. 알려진 사항: 도형 이름표(M14), 도형 기호 4쌍 제외(M15), 수식 모양(M9·M10) |
| UEB_Foundation | 17 | 70 | 2 (ascii_space+sentence_split, reading) | PASS (C: 70/70) | 0 | writing skip. practice/17 채점 POST |
| UEB_Foundation | 18 | 10 | 3 (math_to_latex 3) | PASS (C: 10/10) | 0 | practice/18 객관식만, unit18b 세로셈(no_pairs) skip. 알려진 사항: ±·∥·⊥·≅·∠·: 미변환(M9·M10·M15) |
| UEB_Foundation | 19 | 24 | 0 | PASS (C: 24/24) | 1 (첨자 기호 예외 보완 후 analyst 재실행) | practice/19 채점 POST. Mo's® 쌍 복구 |
| UEB_Foundation | 20 | 0 (CSV 없음) | - | 해당 없음(빈 Unit, 사용자 결정 10번) | 0 | unit20a no_pairs, practice/20 choice_only. parse 0항목 확인 |
| UEB_Foundation | 21 | 3 | 6 (ascii_space+sentence_split, 지문 3) | PASS (C: 3/3, 모든 줄) | 0 | Brain Boost. 21d writing skip. 21c Section은 목차 제목 |
| UEB_Foundation_Assessments | PPK | 40 | 0 | PASS (C: 40/40) | 0 | 지문 맞춤 2번 방법(제목 제외). 단어 목록 30행(U1 대상) |
| UEB_Foundation_Assessments | PK | 42 | 12 (sentence_split+ascii_space, 6행) | PASS (C: 42/42) | 0 | short 6(제목 쌍 포함), wordlist 2(제목 제외) |
| UEB_Foundation_Assessments | K | 42 | 12 (sentence_split+ascii_space, 6행) | PASS (C: 42/42) | 0 | short 6, wordlist 2 |
| UEB_Foundation_Assessments | 1 | 88 | 65 (edge 53, ascii_space 56, sentence_split 60) | PASS (C: 88/88) | 0 | assessment 8(지문만), short 6, wordlist 2, dictation 2, MC 2 skip |
| UEB_Foundation_Assessments | 2 | 73 | 38 (ascii_space 38, edge 26, sentence_split 38) | PASS (C: 73/73) | 0 | dictation 채점 POST 2. 알려진 사항 3번(M2) 1행 |
| UEB_Foundation_Assessments | 3 | 84 | 45 (ascii_space 44, edge 27, sentence_split 40) | PASS (C: 84/84) | 0 | dictation 채점 POST 2. 1/3 cup은 사선이라 평문. 알려진 사항 M2 1행, ⠀⠀ 2행 |
| UEB_Foundation_Assessments | 4 | 76 | 53 (ascii_space 53, edge 31, sentence_split 46, dictation_cue_removed 1셀) | PASS (C: 76/76) | 1 (needs_review → 낭독 표시 규칙 추가 후 analyst부터) | dictation 채점 POST 2 |
| UEB_Foundation_Assessments | 5 | 94 | 94 (ascii_space 90, edge 63, sentence_split 88) | PASS (C: 94/94) | 0 | dictation 채점 POST 2 |
| UEB_Foundation_Assessments | 6 | 90 | 83 (ascii_space 83, edge 57, sentence_split 74) | PASS (C: 90/90) | 1 (분수선 판정 수정 후 writer부터) | dictation 채점 POST 2. 알려진 사항 M2 1행 |
| UEB_Foundation_Assessments | 7 | 119 | 123 (sentence_split 96, ascii_space 62, edge 56) | PASS (C: 119/119, 줄 314개 전수) | 2 (The Nose 규칙 추가 후, short07F 제외 후 analyst 재실행) | skip: d(12-04 결정), b The Nose·short07F(12-07 결정), MC 2 |
| UEB_Foundation_Assessments | 8 | 158 | 180 (edge 150, ascii_space 112, sentence_split 98) | PASS (C: 158/158; A6-3은 통화 $500만 → 알려진 사항 6번) | 0 | skip: wordlist08B(12-04 결정), MC 2. e·f·g는 Publisher 줄 건너뜀(3번) |
| UEB_Foundation_Assessments | 9 | 110 | 123 (ascii_space 112, sentence_split 106, edge 92, math_to_latex 2셀) | PASS* (C: 110/110; validator는 A6-3 통화 $798만으로 FAIL 표기 → 사용자 결정 6번에 따라 알려진 사항으로 통과 처리) | 0 | skip: c·f(12-04 결정), MC 2. 알려진 사항: CD4+ T 수식(M10) |
| UEB_Foundation_Assessments | 10 | 141 | 143 (ascii_space 115, edge 111, sentence_split 86) | PASS (C: 141/141) | 0 | skip: g(12-04 결정), MC 2. 알려진 사항 M1 12행 |
| UEB_Foundation_Assessments | 11 | 83 | 78 (sentence_split 68, ascii_space 59, edge 31) | PASS (C: 83/83) | 1 (괄호 규칙 수정 후 writer부터) | skip: a·d·e·g·h(12-04 결정), MC 2. 알려진 사항 M17 1줄 |
| UEB_Foundation_Assessments | 12 | 157 | 152 (edge 140, ascii_space 113, sentence_split 78) | PASS (C: 157/157, 줄별 단어 수 차이 0) | 3 (Scarlet Letter·Dict_12_B·Dict_12_A 제외, 3회째는 사용자 한도 초과 승인) | skip: e Scarlet Letter(M16), Dict_12_B(M18), Dict_12_A(M19), MC 2. 알려진 사항 M1 5행 |
| UEB_Advanced | 1 | 13 | 0 | PASS (C: 13/13, TeX 원문 대조) | 0 | practice/1a 객관식만 skip. 취소선 분수 쌍·이름표 표 3개 제외 |
| UEB_Advanced | 2 | 13 | 0 | PASS (C: 13/13) | 1 (M13·위첨자 부호 규칙 수정 후 analyst부터) | practice/2a skip. Carbon-14 쌍 제외(M13), x^{2+y}z·^{-}5+^{-}3 수집 |
| UEB_Advanced | 3 | 11 | 2 (math_to_latex 2) | PASS* (C: 11/11; TeX 연속 공백 접힘 1행은 사용자 결정 22번으로 허용) | 1 (접속어 규칙 추가 후 analyst부터) | practice/3a skip. or 오쌍 제외, Run-overs 2건 제외 |
| UEB_Advanced | 4 | 15 | 1 (math_to_latex 1) | PASS (C: 15/15) | 0 | practice/4a skip. 알려진 사항: √ 미변환(M10) |
| UEB_Advanced | 5 | 9 | 0 | PASS (C: 9/9) | 0 | practice/5a skip. 알려진 사항: 평문 도형 기호(M10), TeX 내 ◯ 유니코드(KaTeX 렌더링 미확인) |
| UEB_Advanced | 6 | 18 | 0 | PASS (C: 18/18) | 0 | practice/6a skip. 주석 없는 MathML 3쌍(∡ ⦝ ⇀)·이름표 등 제외. 알려진 사항: 평문 기호(M9·M10·M15) |
| UEB_Advanced | 7 | 9 | 0 | PASS (C: 9/9) | 1 (M13 구현 보완 후 analyst부터) | practice/7a skip. 주석 없는 MathML 13개·기호표 3개·Plus/minus 이름 쌍 제외 |
| UEB_Advanced | 8 | 15 | 0 | PASS (C: 15/15) | 1 (단일 수식 검사·TeX 앞뒤 공백 명령 수정 후 analyst부터) | practice/8a skip. x̄ 설명 쌍·munder/munderover 제외. 참고: TeX 내 ṃ ⃑ ◯ KaTeX 렌더링 미확인 |
| UEB_Advanced | 9 | 29 | 0 | PASS (C: 29/29) | 0 | practice/9a skip. 보수적 손실: x\cos{} 쌍(단일 수식 검사), tan 61° 쌍(점자 p 미인식). 참고: ʺ KaTeX 미확인 |
| UEB_Advanced | 10 | 20 | 0 | PASS (C: 20/20) | 0 | practice/10a skip. 주석 없는 MathML 8건(∴ ∵ ∀ ∃ ⊄ 등) 제외. 알려진 사항: $ 조각 분리(M10), M1 1행 |
| UEB_Advanced | 11 | 19 | 0 | PASS (C: 19/19) | 0 | practice/11a skip. Sulfate(M13)·Na+O+H·결합 그림 제외 |
| UEB_Advanced | 12 | 0 (CSV 없음) | - | 해당 없음(빈 Unit, 사용자 결정 10번) | 0 | unit12 그래프 no_pairs, practice/12a choice_only |
| UEB_Advanced | 13 | 22 | 0 | PASS (C: 22/22) | 0 | 점자 3줄로 나뉜 공식 2건 제외 |
| Nemeth | 1 | 21 | 2 (math_to_latex 2) | PASS* (C: 21/21; A6-3은 통화 $5·$12.50만 → 알려진 사항 6번) | 0 | practice 4(채점 POST). 알려진 사항: 범위 수식화(25번) |
| Nemeth | 2 | 18 | 18 (math_to_latex 18) | PASS (C: 18/18) | 1 (unit2b 제외 후 analyst부터) | skip: unit2b(사이트 오류, 26번). 알려진 사항: 단항 음수 분리(M10) |
| Nemeth | 3 | 27 | 7 (math_to_latex 7) | PASS* (C: 27/27; A6-3은 통화 $2!·$25?만) | 0 | practice/3a skip, 3b 채점 POST. 계산 단계 블록 제외. 알려진 사항: 괄호 밖 수식(M5·M10) |
| Nemeth | 4 | 5 | 3 (math_to_latex 3) | PASS (C: 5/5) | 1 (전환 기호+문장부호 수정 후 analyst부터) | practice/4 skip. 번호 목록 배치·줄바꿈 점자 2건·이름표 2개 제외 |
| Nemeth | 5 | 1 | 1 (math_to_latex 1) | PASS (C: 1/1) | 1 (unit5b 제외 후 analyst부터) | skip: unit5b(취소선, 29번), practice/5. 공간 배치 블록 다수 제외 |
| Nemeth | 6 | 5 | 0 | PASS (C: 5/5) | 0 | practice/6 skip. 변환 규칙 밖 MathML 6건·<br> 3건(M18) 제외. 참고: bevelled 분수도 \frac로 변환(점자는 사선 ⠸⠌) |
| Nemeth | 7 | 34 | 11 (math_to_latex 11) | PASS (C: 34/34) | 1 (항목 단위 제외 장치 추가 후 analyst부터) | #24 Solve…for z 쌍만 exclude(30번). practice/7 채점 POST. 알려진 사항: 수식 모양(M5·M10) |
| Nemeth | 8 | 21 | 2 (math_to_latex 2) | PASS (C: 21/21) | 0 | h1 비어 Section은 목차 제목(validator 오판 확인). 점자 2줄 쌍 1건(M17) 제외. 알려진 사항: 단위 L 수식화(M10) |
| Nemeth | 9 | 21 | 3 (math_to_latex 3) | PASS (C: 21/21) | 1 (Golden Ratio 쌍 --exclude 후 analyst부터) | 로마 숫자 표 3개(점자 위 배치) 비수집(31번). practice/9 채점 POST |
| Nemeth | 10 | 15 | 2 (math_to_latex 1, ascii_space 1) | PASS (C: 15/15) | 1 (#9 --exclude 후 analyst부터) | practice/10 skip. 이후 점자에만 글 쌍은 자동 --exclude(32번). 참고: 서체 표시 누락(U13) |
| Nemeth | 11 | 23 | 3 (math_to_latex 3) | PASS (C: 23/23) | 0 | practice/11 skip(choice_only). exclude 없음. 괄호·°가 붙은 첨자 단어 5쌍 미수집(M12 유형). 수식 모양 재작성 대상. 탤리 `||||| ||||| ||.`는 원문에 `<del>` 없음, 정상 쌍 |
| Nemeth | 12 | 3 | 0 | PASS (C: 3/3) | 0 | 12b skip(no_pairs, runover), practice/12 skip(choice_only). U+2064·U+2062 MathML 3쌍 미수집(M32, 33번) |
| Nemeth | 13 | 8 | 1 (math_to_latex 1) | PASS (C: 8/8) | 0 | practice/13 skip(choice_only). exclude 없음. mroot 5쌍·`√(a-b) + √(a+b)` 미수집(M18). √ 수식 모양 재작성 대상 |
| Nemeth | 14 | 6 | 1 (math_to_latex 1) | PASS (C: 6/6) | 0 | practice/14 skip(choice_only). exclude 없음. 도형 기호 MathML 쌍 약 11개 미수집(M15 유형), 영문 없는 점자 예시 제외. 수식 모양 재작성 대상 |
| Nemeth | 15 | 8 | 0 | PASS (C: 8/8) | 0 | practice/15 skip(choice_only). --exclude 9(밑줄 `<u>` 4쌍 M33, 표 머리글 번호 5쌍, 34번). `Ṉ₂` sub 쌍 미수집 |
| Nemeth | 16 | 0 (CSV 없음) | - | 해당 없음(빈 Unit, 사용자 결정 10번) | 0 | unit16a 곱셈 배치·unit16b 나눗셈 배치 no_pairs, practice/16 choice_only |
| Nemeth | 17 | 27 | 7 (math_to_latex 7) | PASS* (C: 27/27; A6-3은 통화 `$25.`·`$1.08.`·`$10`만 → 알려진 사항 6번) | 0 | practice/17 skip(choice_only). 단어 수 차이 9쌍 미수집(M18). 수식 쪼개짐(∓ ∴ *) 재작성 대상. validator: plan의 "h1 비어 있음" 메모는 부정확(첫 h1 존재), Section 값은 같음 |
| Nemeth | 18 | 19 | 3 (math_to_latex 3) | PASS (C: 19/19; 쌍 인접은 메인이 19쌍 직접 확인) | 0 | practice/18 skip(choice_only). `B ∪ D = { }`·`= ∅` 단어 수 차이 미수집(M18). 집합 기호 평문·수식 쪼개짐 재작성 대상 |
| Nemeth | 19 | 16 | 4 (math_to_latex 4) | PASS (C: 16/16) | 0 | practice/19 skip(choice_only). 단어 수 차이 3쌍(M18), `2<sup>4 </sup>= 16` 첨자 안 공백(M12에 추가), 절댓값 `\|x\| = \|-x\|` MathML 미수집. 수식 쪼개짐 재작성 대상 |
| Nemeth | 20 | 15 | 2 (math_to_latex 2) | PASS (C: 15/15) | 1 (동위원소 2쌍 M34 --exclude 후 analyst부터) | practice/20 skip(choice_only). --exclude 6(35번: 사이트 표기 오류 3, "(code switch)" 1; M34 동위원소 2). M12 자동 제외 5쌍(괄호·화살표 화학식). 수식 쪼개짐 재작성 대상 |
| Nemeth | 21 | 13 | 0 | PASS (C: 13/13) | 0 | unit21a skip(no_pairs, ⠿ 자리표시 서식 예시). --exclude 1(`y=mx+b` 점자 표기 오류, 35번). 괄호가 든 MathML 공식 10개 미수집(M18①) |
