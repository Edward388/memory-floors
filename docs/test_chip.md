# One test chip: can a memory written once be read for five years?
December 31, 2026. Nobody has drawn or ordered it. All money values of our design are calculated.

**Why.** We design a memory whose cells are written once, by breaking a thin film, and then just read. On paper it costs $26 with good and $89 with plain assumptions (January 1, 2027). Unknowns that need a chip to settle: how much current a cell 20 nm wide gives ($201 and not $89 if its resistance lies in the silicon and not in the broken spot), how much a half-chosen cell leaks at 0.3 V, cold and hot ($113 to $118 if heat makes it 3 to 10 times more), how small a switch can be that stands the writing voltage ($71), and how small a cell can be ($76). Each value is alone, all else plain. See `docs/ends.md`.

**Idea.** The thin oxide of the smallest transistors in any 28 nm plant is such a film. So a plain chip of 1 mm2, with no special layer, can show all of them.

| Draw | Measure | Pass | Fail |
|---|---|---|---|
| **1. Cells**, the same cell in 6 sizes, areas 40 to 1, 65,536 of each, with a circuit that picks one | voltage that breaks them in 1 and 10 us; current at 0.3, 1, 1.5, 2 V, at 25 and 85 C. From the last two voltages: the resistance behind the diode. Does it stay as the area falls (then the plain case is $97) or grow with it ($201)? | breaks at 3 to 4 V; 5 uA or more at 1 V, also in the small ones | under 1 uA at 1.5 V |
| **2. Switches**, 12 sizes, 0.05 to 1 um2: one, two in a row, thick oxide | leak while holding 3 to 8 V; current when on | one takes at most 0.16 um2 (0.08 is the best we can use), holds the voltage found in 1, passes 50 uA | over 0.25 um2 |
| **3. Unwritten cells**, the same kind | 1 V held for 210 and 2,100 s, at 25 and 85 C. 210 s = 21 billion reads of 10 ns = five years | under 1 in 1,000 changed after 210 s | more |
| **4. 64 lines** on one shared circuit | write one line, read the other 63. Then set a line, open its switch, watch its voltage at 85 C | no cell changes; the line moves less than 5% in 0.1 ms | a whole line changes, or it moves faster |
| **5. 3,000 cells** with diodes on one line | one chosen cell against the sum of the leaks, half-chosen cells at 0.3 V and at half the reading voltage, at 25 and 85 degrees | at least 3 times the sum | less |
| **6. Circuits that tell 0 from 1**, 4 sizes from 6 to 48 um2, each on a line with 3,000 cells | the smallest current and the smallest step each can tell, and the time it needs | 1 uA and 0.1 V in 26 ns with at most 24 um2 | slower, or larger |
| **7. Film switches**, laid on top of the finished chip or on a bare wafer: gate 0.05 to 0.2 um long, set 0, 0.05 or 0.1 um away from the drain | leak while holding 3 to 8 V, a million times; current when on; the same after an hour at 85 C | at most 0.5 um2 for a line (0.05 is the best we can use), holds the voltage found in 1, passes 50 uA | over 1 um2, or breaks |

**Order,** by how much each moves the cost when all unknown numbers move at once (`docs/shake.md`): 6, 2, 1, then 5, 3, 4. Our calculation (`model/breakfilm.py`) says that about 1.0 nm of oxide breaks at 3 V, and that 3 passes at 1 V with a spare factor of 1.4 in the plain case. If 3 fails, the small switch is of no use. **7 decides about the cheaper designs as a whole** (`docs/rescore.md`, `docs/dense.md`): all of them move the switches into a film. Larger film transistors held about 60 V ([2012](https://archive.vlsisymposium.org/12web/technology/tec_pdf/session14.htm)); one as small as ours is not measured. The plant of the plain chip does not lay such a film, so 7 needs a laboratory that does. No public price found; it is not in the sums.

| Cost | Public price | Note |
|---|---|---|
| Chip, 1 mm2, 28 nm, shared wafers | EUR 9,169 (EUR 7,969 inside the EU) | [2027 list](https://europractice-ic.com/schedules-prices-2027). Number of chips not stated. Who may order is for the seller to say |
| Ten packages with 100 leads | EUR 3,020 to 3,695 | [list](https://europractice-ic.com/services/packaging/asic-packaging/): EUR 520 once, EUR 250 each, EUR 375 to 675 more for small pads. Not needed with bare chips under needles |
| Needle station, 40 hours | $680 to 1,360 | $17 to 34 an hour (a university laboratory, 2024); [another](https://nanotech.osu.edu/user-fees) asks companies $248 a visit. The hours are our guess |
| Instruments, if there are none | $40,550 to 66,560 used | analyzer $15,600 to 41,610, pulse unit $24,950; asking prices |
| Design programs | not public | the list is for members; many universities have them |
| Wages | not counted | |
| **Sum, where instruments and programs exist** | **EUR 12,189 to 12,864, and $680 to 1,360** | |
| **Sum, if instruments are bought used** | **the same and $40,550 to 66,560** | programs and wages still missing |

**What it cannot show.** Stacked layers, crossings of 20 nm lines, a diode between metal layers, the price of drawing a layer. Transistor oxide is not our film. A pass means that the idea holds at this size, not that our memory works.

**What to send back.** Sizes, voltages, currents, how many cells changed and after how long, temperature. A failure is as useful as a success.

---
**한국어 요약.** 왜: 한 번 뚫어 새기고 읽기만 하는 메모리에서 모르는 것(반만 고른 칸의 누설, 스위치 크기, 칸 크기, 낮은 전압의 전류)을 칩 하나로 본다. 무엇을: 특별한 층 없는 28 nm 1 mm2에 칸 6가지, 스위치 12가지, 가리는 회로 4가지, 막 스위치(다른 실험실에서 위에 얹어야 하고 값은 못 찾음, 아래 합에 없음), 회로 하나를 나눠 쓰는 64줄, 3,000칸짜리 선. 합격: 3~4 V에 뚫림, 1 V에서 5 uA, 스위치 하나가 0.16 um2 안, 1 V를 210초(읽기 210억 번 = 5년) 걸어도 1,000개 중 1개 미만 변함. 총비용: 장비와 설계 프로그램이 있는 곳이면 약 1만 2,200~1만 2,900유로에 측정실 $680~1,360. 장비를 중고로 사면 $40,550~66,560 더. 설계 프로그램 값은 공개 안 됨, 인건비는 안 넣음. 주문과 연락은 하지 않았다.
