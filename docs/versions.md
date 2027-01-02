# 버전 목록
새 생각마다 번호와 카드 한 장. **전부 종이 설계다. 칩으로 만든 것은 없다.** 카드는 `model/cards.py write`가 계산 결과에서 만든다.

## 규칙 (2027-01-01, 사용자가 정함)
1. 카드 모양은 늘 같다: 이름과 번호와 날짜 / 새로 만든 것 한 줄과 그림 / 값(좋은, 나쁜, 1만 번의 가운데와 범위), 전기까지 넣은 값, 속도 / 앞보다 나아진 것과 나빠진 것 / 우리 것과 남의 것 / 확인 안 된 것과 무엇을 재면 되나 / 설계와 프로그램 링크.
2. 값이 더 비싸도 새 생각이 있으면 낸다. 숫자만 바뀐 것은 새 버전이 아니라 고침이다(웹의 Changes와 여기 카드의 값만 고친다).
3. 안 된 설계도 번호와 이유를 남긴다.
4. 숫자는 나온 그대로. \$10 / 50은 방향이고, 넘었는지는 카드에 한 줄로만.
5. 공개 저장소에 버전마다 릴리스 하나. 웹에는 목록(새 것이 맨 위)과 제일 새 카드.

번호 1~22는 2027-01-01에 한꺼번에 매겼다. 날짜는 그 설계를 적은 날이다. 옛 이름(1호~4호)과 버전 번호는 다르다.

<!-- list -->
| Version | Date | New | Cost of making | State |
|---|---|---|---|---|
| [22. The wave of 2 lines on 14 nm](versions/22.md) | 2027-01-01 | The wave gets a base of 14 nm, and bad parts are switched off. A new combination; the three parts were there before. | withdrawn; counted right: \$22.1 / \$318.5 | withdrawn |
| [21. Two kinds of layers](versions/21.md) | 2027-01-01 | Long lines with two states for what every word reads; short lines with four states for what is seldom called. | \$10.1 / \$50.4, middle \$53 | kept; being counted again |
| [20. Bad parts switched off](versions/20.md) | 2027-01-01 | One bad spot no longer throws away the chip. The model is written once, so we test before writing and leave the bad parts out. With lots, on 14 nm. | \$11.9 / \$47.7, middle \$51 | kept; being counted again |
| [19. Four states in a cell, with lots, on 14 nm](versions/19.md) | 2027-01-01 | Two bits in a cell that is written once, read through lots, on a newer base. | \$8.7 / \$60.7, middle \$60 | closed; being counted again |
| [18. A wave of 2 lines](versions/18.md) | 2027-01-01 | What is left of version 16: each line wakes just one other, then a real switch follows. | withdrawn; counted right: \$33.3 / \$244.2 | withdrawn |
| [17. Lines that draw lots](versions/17.md) | 2027-01-01 | Four lines get ready together. The quickest film wins, and its line says its own name. | \$13.0 / \$55.2, middle \$56 | kept; being counted again |
| [16. A wave through 64 lines](versions/16.md) | 2027-01-01 | A line that is on wakes the next one, so that 64 lines need one switch. | withdrawn | closed |
| [15. Design 1.0](versions/15.md) | 2027-01-01 | Lines of each layer are pressed, not drawn with light, on top of version 14. | \$14.2 / \$58.7, middle \$61 | kept; being counted again |
| [14. Switches in a film](versions/14.md) | 2027-01-01 | The switch at each line end moves out of the silicon into a film above it. Multipliers take inputs of 4 bits, twice. | \$20.0 / \$62.3, middle \$68 | kept; being counted again |
| [13. Contents pressed in the plant](versions/13.md) | 2026-12-31 | The chip never has to write: the model is pressed in, like a record. | \$33.0 / \$146.0 | closed |
| [12. Written once: a memory that is not flash](versions/12.md) | 2026-12-31 | AI weights do not change, so a cell may be written one time. 64 lines share one circuit, and the multipliers sit under the cells. | \$25.6 / \$85.1, middle \$90 | our base; being counted again |
| [11. A film as large as a table](versions/11.md) | 2026-12-31 | Press the lines on a cheap sheet, in place of a silicon wafer. | \$12 good / \$617 plain with everything | kept |
| [10. Bits by how often a place is read](versions/10.md) | 2026-12-31 | 1, 1.5 or 2 bits in a cell, by how often that place is read. | \$46 good / \$64 plain, 96 layers | kept |
| [9. Compute under the flash cells](versions/09.md) | 2026-12-31 | The weights never leave the chip; just results do. | whole machine \$53 good / \$103 plain, against \$60 / \$96 with the multipliers outside | kept |
| [8. No DRAM at all](versions/08.md) | 2026-12-31 | The conversation goes into flash too, next to the weights, with 4 MB of SRAM to collect new words. | part of version 7 | our base |
| [7. C8 for one person, places that change](versions/07.md) | 2026-12-31 | At each rewriting, places read most and places read least change, so that no spot wears out early. | \$54 good / \$75 plain | our base |
| [6. No. 4: three layers in one memory](versions/06.md) | 2026-12-31 | A middle layer of flash with short lines, drawn from statements that were proved before. | not counted alone; it failed on waiting and on life | closed |
| [5. No. 3: flash with a little DRAM in front](versions/05.md) | 2026-12-31 | Nothing of ours: this is the base line for ordinary computers. | not counted; it failed on waiting | closed |
| [4. Today's DRAM, used better](versions/04.md) | 2026-12-31 | Add inside the chip, and check the sums in place of storing check bits. | 1.5 to 2.3 times cheaper than HBM that uses the other tricks too | kept |
| [3. No. 2: one film that is memory and switch](versions/03.md) | 2026-12-31 | The film that stores the bit is also the switch of the cell. | 1.8 times above its line with good assumptions, 6.5 times with plain ones | closed |
| [2. No. 1: ladder wiring for weights and conversation](versions/02.md) | 2026-12-31 | Cells side by side between two pillars, so that a read does not disturb the others; ferroelectric cells for the conversation. | 2.2 times cheaper than HBM with plain assumptions, 8 chats; 9.6 times with good ones, 1 chat | closed |
| [1. C8: flash that is rewritten often](versions/01.md) | 2026-12-31 | Flash may forget after days, if the weights are written again in time. | \$0.106 to \$0.16 a gigabyte, chips alone | kept |
