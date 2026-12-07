# Unit 7 결정 기록

## 2026-12-07 (analyst needs_review → 기존 사용자 결정 적용)
- 상황: `<p>Plus/minus minus/plus<span class="brlemphasis"><br/></span><math>…</math></p>`에서 예시 이름 `Plus/minus minus/plus`가 Print에 들어가 오쌍(점자에 없음). '수식 앞의 태그 없는 글' 규칙(UEB_Advanced 2 사용자 결정 2026-12-07, M13)의 구현이 `<math>` **바로** 앞 텍스트만 봐서, 빈 span·`<br>`이 끼면 놓침.
- 판단(메인): 같은 사용자 결정의 적용 범위로 보고, 빈 태그·`<br>`을 건너뛰어 앞 텍스트를 보도록 구현을 보완한다. 기존 Unit 회귀 차이 0일 때만 적용하고, 차이가 있으면 멈추고 사용자에게 묻는다.
