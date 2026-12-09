# Unit 4 사용자 결정

## 2026-12-07 (analyst needs_review)
- ① 닫는 전환 기호에 문장부호가 붙은 `⠸⠱⠦`·`⠸⠱⠲`가 단어 수에서 빠지지 않아 정상 쌍 2개(`What is 75% of 30?`, `2x2x2x2 is not 2x4.`)가 버려짐.
  - 결정: **지금 수정**(Recommended). CLAUDE.md 3장 Nemeth 전환 기호 항목 보완, pages.py 수정 후 analyst부터 다시 실행.
- ② `Find the product.` 뒤 영문 번호 목록(`1. 5x5 =` … `4. 5x8 =`)과 점자가 따로 떨어진 배치.
  - 결정: **수집하지 않음**(Recommended). notes에 남긴다.

## 2026-12-09 (사용자 결정)
- `/nemeth/practice/4` 점자→영문 객관식 정답 `Complete the sequence. 10+1, 10+2, 10+?` ↔ `⠠⠉⠕⠍⠏⠇⠑⠞⠑⠀⠮⠀⠎⠑⠟⠥⠰⠑⠲⠀⠸⠩⠀⠼⠂⠴⠬⠂⠠⠀⠼⠂⠴⠬⠆⠠⠀⠼⠂⠴⠬⠿⠀⠸⠱`은 영문은 두 문장인데 점자 쪽 문장 경계(⠲ 뒤가 ⠸⠩)를 문장 분리 규칙으로 정할 수 없어(writer NEEDS_USER) 이 1건만 제외한다: `--exclude /nemeth/practice/4 <위 점자>`.
