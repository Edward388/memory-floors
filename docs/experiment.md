> **Order of the experiments (decided December 31, 2026).** 1. Flash, 0.3 V lower: this page. It can be tried on a chip that is sold, and a machine of chips like those on sale depends on it. 2. Read one place of a sold resistance memory 21 billion times: about a day at 4 us a read. 3. One cell among 3,000 (second part below): it decides more money, but needs a test line that somebody must make. 4. Written-once cells: hold the read voltage on written and unwritten cells for 210 s, equal to 21 billion reads of 10 ns, then at two higher voltages. Fails if more than 1 in 1,000 changes.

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

# Second experiment: does one cell stand out among 3,000 on one line?
For the pressed film (`docs/two_paths.md`). Written December 31, 2026. Nobody here has done it. Calculated needs, not measured.

**Why.** Lines cross without a transistor at each cell. If half-chosen cells leak too much, lines must be short, each short line needs a transistor at its end, and that is most of the cost of the film. In our count, with all else poor, the film alone costs $103 at a ratio of 10,000 and $32 at 100,000. The best ratio we found on plastic is 1,000,000, in a field of 8 by 8 cells ([read in an extract](https://www.researchgate.net/publication/324840076_Low-Temperature-Processed_SiO_x_One_Diode-One_Resistor_Crossbar_Array_and_Its_Flexible_Memory_Application)), not on a long line.

| You need | Notes |
|---|---|
| Plate | glass to begin with, then plastic film (polyimide) |
| Metal | copper or aluminium with a thin barrier, or tungsten. No gold, no platinum: they would hide the real cost |
| Diode and memory | a silicon-oxide memory film and an oxide diode, or one film that does both. Any common material will do |
| Lines | 10 um wide, 10 um apart; 3,000 of them take 60 mm. An ordinary mask aligner is enough |
| Measuring | a source-meter that reads 1 pA, a second supply for the half voltage, a hot plate. Groups of top lines can be tied together, so few probes are needed |

**Steps**
1. One bottom line, the two films, 3,000 top lines. Tie the top lines in groups, but leave three alone: near the contact, in the middle, at the far end. Beside it, a short line with 100 crossings, and one single cell.
2. Single cell: current at the reading voltage V and at V/2, on and off. Their ratio is the promise.
3. Count shorts and breaks on the long line. If a group is shorted, cut it off and say so.
4. All cells off, one of the three on. V on its top line, V/2 on all others (both measured against the bottom line). Write down the current.
5. Switch that cell off. Measure again: this is the sum of the leaks.
6. **Hard case:** all other cells on. Repeat 4 and 5.
7. Do it for the three places, at 25 and 70 C, and after 10^6 reads.

**Result**
| Chosen cell on, divided by the sum of the leaks, hard case | Meaning |
|---|---|
| under 1 | **Failed.** The cell cannot be seen |
| 1 to 3 | Failed for us; shorter lines, and the film costs more than $103 |
| 3 or more | **Pass.** About 10,000 between a chosen and a half-chosen cell |
| 30 or more | About 100,000. The film alone at $32 with all else poor |

Also failed: more than 30% of the crossings shorted or broken, or the far cell below half of the near one.

**Time and cost.** Our guess: two to four weeks in a clean room. We found no public price.

**What it cannot show.** Speed, wear over 1.7 billion reads, lines of 0.1 um, and the slow wires that take the bits off the film. In the poor case those wires cost $491, more than everything else, so a pass here does not make the film cheap by itself.

**What to send back.** Materials and thickness, V, all currents, shorts, heat, and the single cell. A failure is as useful as a success.

---
**한국어 요약.** 준비물: 유리(다음은 플라스틱), 흔한 금속, 산화막 메모리와 다이오드, 폭 10 um 선 3,000개(60 mm). 순서: 아래 선 하나에 위 선 3,000개를 교차시키고, 한 칸만 켠 뒤 그 선에 읽기 전압, 나머지에 절반을 걸어 전류를 잰다. 그 칸을 끄고 다시 재면 새는 전류의 합이다. 제일 나쁜 경우는 나머지가 전부 켜진 때다. **합격: 그때도 고른 칸이 새는 합의 3배 이상**(비율 약 1만). 30배 이상이면 비율 약 10만이고 필름만 $32까지 내려간다. 통과해도 필름 밖으로 나가는 느린 선($491)이 남는다. 연락은 아무 데도 하지 않았다.

# Third experiment: one plain 28 nm chip for line ends, cell size and reading voltage
For the memory written once (`docs/ten.md`). Written December 31, 2026. Nobody has drawn or ordered it. Money values are calculated, poor case, each one alone: $139 today.

**Idea.** The thin oxide of the smallest transistors of any 28 nm plant is a film that can be broken through once. So a plain chip without any special layer holds our kind of cell. One square millimetre is enough: EUR 9,169 in the [2027 price list](https://europractice-ic.com/schedules-prices-2027) (28 nm, shared wafers, price outside the EU; who may order is for the seller to say). Board, package and wages are not in it.

| Draw | Measure | Pass | Fail | If it passes |
|---|---|---|---|---|
| Switches of 12 sizes, 0.05 to 1 um2: single, two in a row, thick oxide | leak while holding 3, 4, 5, 6, 8 V; current when on | two take at most 0.16 um2, hold the writing voltage, pass 50 uA | over 0.5 um2 for two | $101 |
| 64 lines on one shared circuit | write one line, read the 63 others | no cell changes | a whole line changes | our base is allowed |
| Oxide cells of 6 sizes, 65,536 of each | voltage and current to break; current at 0.5, 1, 1.5, 2 V | 5 uA at 1 V, the same in the smaller cells | under 1 uA at 1.5 V | $123 |
| The same, half as large as the smallest cell of the base | the same | as above | as above | $120 |
| The same, read voltage held | 210 s and 2,100 s at 25 and 85 C; 210 s is 21 billion reads of 10 ns | under 1 in 1,000 changed | more | 5 years of reading |
| 3,000 cells with diodes on one line | sum of leaks, one chosen cell | chosen at least 3 times the sum | less | long lines |

**Order.** Breaking voltage, then switches at that voltage, then held reading. If the film breaks at 3 V but reading at 1 V breaks unwritten cells, the small switch is of no use.

**What it cannot show.** Layers on top of each other, crossings of 20 nm lines, a diode between metal layers, the price of drawing a layer. Transistor oxide is not our film: a pass means the idea holds at this size, not that our cell works.

**The EUR 8,715 chip** (130 nm, one layer of resistance cells) can show the shared circuit, mending and the currents of resistance cells. It cannot show the size of a 28 nm switch or a film written once.

---
**한국어 요약.** 특별한 층 없는 28 nm 칩 1 mm2(9,169유로, 2027 가격표)에 스위치 12가지, 회로 하나를 나눠 쓰는 64줄, 산화막 칸 6가지 크기를 그린다. 제일 작은 트랜지스터의 얇은 산화막이 곧 한 번 뚫리는 막이다. 합격: 스위치 둘이 0.16 um2 안에서 새기는 전압을 견디고 50 uA를 흘림, 1 V에서 5 uA, 읽는 전압을 210초(읽기 210억 번) 걸어도 1,000개 중 1개 미만만 변함. 못 보는 것: 층 쌓기, 20 nm 선, 금속 사이 다이오드, 층 그리는 값. 연락은 아무 데도 하지 않았다.
