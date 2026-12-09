# Unit 10 사용자 결정

## 2026-12-07 (analyst needs_review)
- 상황: `/nemeth/unit10a` #9 Print `3,457; 3 = ?, 4 = ?` ↔ 점자에 영문에 없는 `Find the place value of the numbers.`(⠠⠋⠔⠙⠀⠮⠀⠏⠇⠁⠉⠑⠀⠧⠁⠇⠥⠑⠀⠷⠀⠮⠀⠝⠥⠍⠃⠻⠎⠲)가 붙음.
- 결정: **이 쌍만 --exclude, 이후 같은 유형은 자동 적용**(Recommended). 남은 Nemeth Unit에서 점자에만/영문에만 글이 있는 쌍은 묻지 않고 --exclude 후 기록한다.

## 2026-12-08 (writer NEEDS_USER)
- 상황: `/nemeth/unit10a` #11 Print `How many hours in one week? 1 d. = 24 hrs. 7x24 = ?` ↔ 영문 단어 14개, 점자 단어 18개로 단어 수 불일치.
- 결정: **제외**(CLAUDE.md 0장 "쌍이 맞는지 애매하면 수집하지 않고 멈춘다"). `--exclude /nemeth/unit10a ⠠⠓⠪⠀⠸⠍⠀⠓⠳⠗⠎⠀⠔⠀⠐⠕⠀⠺⠑⠑⠅⠦⠀⠸⠩⠀⠠⠄⠨⠀⠼⠂⠀⠙⠲⠀⠨⠅⠀⠼⠆⠲⠀⠓⠗⠎⠲⠀⠼⠶⠈⠡⠆⠲⠀⠨⠅⠀⠿⠀⠨⠠⠄⠀⠸⠱`
