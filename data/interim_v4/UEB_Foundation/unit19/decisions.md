
## 2026-12-08 반복 기호 항목의 grade 1 후보 제외(재시도 1회째, writer부터)
- `2. phone "`, `3. water "`: 사이트 점자는 `"`를 반복 기호(ditto) `⠐⠂`로 적었다(UEB 3.12.1, 부록 3). 규칙 grade 1 후보는 `"`를 따옴표 `⠦`로 옮겨 사이트가 확인한 뜻과 다르다.
- 2026-12-08 사용자 결정(Unit 4: 사이트 점자의 연산·비교 기호와 다르게 옮긴 grade 1 후보는 만들지 않는다)을 같은 원리로 반복 기호에 적용: `write.py`의 `OPERATION_SIGNS`에 `⠐⠂` 추가(pytest 208 통과). grade 2 행(사이트 점자)은 그대로 둔다. v4 processed 중 `⠐⠂`가 있는 Unit은 이 Unit뿐이다.

## 2026-12-09 로마 숫자 표 수집(--word-table)
- 사용자 요청: 로마 숫자 표와 Nemeth 숫자 표도 수집한다.
- analyze 옵션: `--word-table /uebliterary/unit19b#0 /uebliterary/unit19b#1 /uebliterary/unit19b#2`
