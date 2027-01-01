# One experiment: does a lower pass voltage make reads disturb 3D flash less, with 1 bit in a cell?
> **Changed on December 31, 2026: start at 0.3 V below the normal pass voltage, not at 3.8 V.** For one user at 20 words a second that is enough (need: 1.7 times less disturbance, 2.0 without guessing ahead). Three ways, in this order:
> - **A. No special command.** In 3D chips the two layers beside the read one get about 0.4 V more than the rest (STRAW). Read one layer up to 2 x 10^7 times in 1-bit mode; compare wrong bits in its neighbours and in far layers. g = life far / life near. **Pass: g of 2.0 or more; 2.5 without guessing ahead. Less: failed at the poor end.** Doubts: the maker may not raise the neighbours in 1-bit mode, and neighbours differ in other ways.
> - **B. The steps below,** at every read level the chip allows, to get the slope.
> - **C. The maker's test mode,** for the point itself.
>
> **The higher voltage is harder, not easier, to reach by B:** 0.3 V below the pass voltage is further from the read levels than 3.8 V. Cai's flat chips reached 94 to 100% of the pass voltage by read-retry. For 3D chips, [MCFlash](https://arxiv.org/abs/2605.05119) says the range open to users is narrow.

**Start here, in one day, with one chip and a board that sends raw commands:** put a block in 1-bit mode, write random data, read one layer 1,000,000 times, and count wrong bits in the two layers beside it and in two layers far away, every 100,000 reads. Write down the chip, the mode, the temperature and all counts, also when nothing happens. This is a trial of way A. It does not decide pass or fail; it shows whether your board and counts work. The full test needs up to 20,000,000 reads, three blocks for each wear level and the time-alone block below.

One page for a lab with a chip and a test board. Nobody here has done it. Written December 31, 2026. Korean summary at the end.

**Also worth one more block:** write it the careful way (the same data, about twice the write time, in smaller steps to a higher level), and read it as often. On 160 chips such pages showed no wrong bit in 4.83 x 10^11 ([2209.05566](https://arxiv.org/abs/2209.05566)), but reads by the million were not tested. If they stay below about 7 wrong bits in a million, a far smaller mending circuit is enough.

**Why.** Reading one layer puts a "pass" voltage (about 6 V) on all the others, and that slowly disturbs them. A cell with 1 bit should work at about 3.8 V. We found no measurement of the disturbance at different pass voltages on 3D flash with 1 bit. Our memory for one user of a 671B model depends on it.

**What you need**
| Item | Notes |
|---|---|
| Chip | 3D flash with 3 bits in a cell that can also be used with 1 bit ("pSLC" or "SLC mode"). Bare package, with its full data sheet. Three chips or more; two makers would be better |
| Board | One that sends raw commands to the chip: an FPGA board with a socket, or a flash tester. **An SSD is not enough**: its controller hides the reads and moves data |
| Heat | Hot plate or chamber, 25 and 70 C |
| Commands | Erase, write in 1-bit mode, read, and the **read level offset** (read-retry, usually a "set feature" command). The codes differ by maker and may need an agreement with the maker |

**Do you need a secret command from the maker?** To change the real pass voltage of the whole block: yes, or a test mode. Chips that are sold have no interface for it. To start: no. Cai and others (2015, flat flash, 2 bits) said the same and worked around it. A read level also goes to a layer, so they moved the *read level* of one layer and read that layer N times. Its cells then feel that level as a pass voltage ([arXiv 1805.03283](https://arxiv.org/abs/1805.03283), sections 3 and 4).
Other work did not turn the pass voltage: [1807.05140](https://arxiv.org/abs/1807.05140) read 3D chips up to 900,000 times at the normal voltage; [STRAW](https://arxiv.org/abs/2501.02517) compared near and far layers.
**Main doubt:** the read level may not reach 3.8 V. In 3-bit mode the highest read level plus its offset may come close; we could not confirm this for any chip. If it stops lower or higher, measure what you can and report the offset.

**Steps**
1. Wear blocks with 0, 10,000 and 30,000 write-and-erase cycles in 1-bit mode. Three blocks for each.
2. Write random data with 1 bit. Read once at the normal level, count wrong bits. This is the start value.
3. **Test:** pick a layer X. Set its read level to V. Read X again and again. X feels V.
4. **Normal case, in another block:** read a layer at least three away from X. X feels the real pass voltage of the chip.
5. **Time alone, in a third block:** do not read. Same heat, same time.
6. Stop after 10^4, 10^5, 10^6, 10^7 and 2 x 10^7 reads. Put the read level back to normal, read X once, count wrong bits; if you can, sweep the level to see how far the erased cells moved.
7. Repeat for V from the highest you can set down to 3.8 V, in steps of 0.2 V, each time on freshly written data. If the data sheet gives no volts, use its offset steps and say so.
8. **Does it still conduct?** This trick cannot show fully whether a whole string conducts at a low pass voltage. But with V on X, cells of X that read as "off" would block the string. Count them before the reads.

**Time.** One read takes about 25 to 52 us, so 2 x 10^7 reads take 8 to 17 minutes. Six voltages, 2 temperatures, 3 wear levels and 3 blocks are 108 runs, or 15 to 31 hours on one chip, without the two controls. Wearing a block 30,000 times takes some hours (our estimate). Plan one to two weeks with set-up. We found no public price for a board of this kind.

**Result.** Let G = reads at V / reads at the normal pass voltage, for the same number of added wrong bits (take away the unread block). Use the block with 30,000 cycles at 70 C.
| G at 3.8 V | Meaning, with our poor assumptions, for 5 years |
|---|---|
| under 1.7 | **Failed.** Even one user at 20 words a second wears it out |
| 1.7 to 4.2 | One user, 20 words a second (2.0 without guessing ahead) |
| 4.2 to 16 | One user, 50 words a second |
| over 16 | Also models that read all weights for every word, 20 times a second, without guessing ahead |

Also failed: more than 1 string in 10,000 blocked at 3.8 V, or over 5 wrong bits in 1,000 before the reads.
The normal case should fail near 10^6 reads (our assumption for worn cells). If it lasts longer, go on until it fails, or G is only a lower bound.

**What to send back.** Maker and type of chip, layers, V or offset, wear, heat, number of reads, wrong bits for 0 and 1 apart, and all three cases. A plain table is enough. **A failure is as useful as a success**, and we will publish either with your name or without, as you wish. The address is at the bottom of [yoonsulee.org/memory](https://yoonsulee.org/memory).

**What this cannot show.** One layer stands for all. The real pass voltage also changes the current in the string and the noise. So a good result here is a reason to ask a maker for the real test, not a proof.

Numbers: `model/volts.py`, `model/passv.py`. All of ours are calculated.

---
**한국어 요약.** 준비물: 1비트 모드가 되는 3D 낸드 생칩, 칩에 직접 명령하는 보드, 25도와 70도. 통과 전압 자체는 제조사 명령이 있어야 바꾸지만, 한 층의 *읽기 전압*을 옮겨 그 층을 N번 읽으면 흉내 낼 수 있다(Cai 2015). 보통 통과 전압을 받은 층, 안 읽은 층과 나란히 비교한다. 세팅까지 1-2주. 3.8 V에서 덜 닳는 배수 G: 1.7 미만이면 실패, 1.7 이상 20토큰, 4.2 이상 50토큰, 16 이상이면 매번 다 읽는 모델까지. 제일 큰 의문은 읽기 전압이 3.8 V까지 올라가는가이다. **바뀐 것:** 3.8 V가 아니라 지금보다 0.3 V 낮은 데서 시작한다. 먼저 특별한 명령 없이 이웃 층과 먼 층의 수명을 비교한다(2.0배 이상이면 통과). 0.3 V 낮춤은 읽기 전압으로 닿기가 3.8 V보다 더 어렵다. 연락은 아무 데도 하지 않았다.
