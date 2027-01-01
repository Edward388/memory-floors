# Experiment 3, one page: does a small switch made in a film hold 4 V?
January 1, 2027. Nobody here has done it. All money values of our design are calculated.

**Why.** Our memory is written once: 3 to 4 V break a thin oxide. Each line needs a switch that stands this voltage. In silicon those switches are the widest part of the base. Each cheaper design we have moves them into a film on top ([design_1_0.md](design_1_0.md)). If the film fails, the middle of our target goes from $62 to $80, and 0.84% and not 5.5% of 10,000 draws come under $40. Long film transistors [held about 60 V](https://archive.vlsisymposium.org/12web/technology/tec_pdf/session14.htm) (2012, abstract). We found no measurement at our size.

| Make, on a silicon wafer with oxide | Sizes |
|---|---|
| Metal gate, drawn with an electron beam | 50, 100, 200 nm long |
| Aluminium or hafnium oxide over it | about 5 nm |
| Indium oxide, or indium gallium zinc oxide | 3 to 5 nm, 50 to 500 nm wide |
| Two metal contacts; the far one set away from the gate | 0, 50, 100 nm |
| Heat in all steps | under 400 C |
| Of each kind | 20 |

Indium oxide transistors 8 nm long were made this way, atom layer by atom layer, at 225 C ([2203.02869](https://arxiv.org/abs/2203.02869), [2012.12433](https://arxiv.org/abs/2012.12433)). They were tested at low voltage.

**Steps**
1. **On:** current at 1 V and at 4 V between the contacts.
2. **Off:** raise the voltage from 1 to 8 V. Leak at 1, 3 and 4 V; the voltage where it breaks.
3. **Wear:** gate off, 4 V for 10 us, 1,000,000 times. Repeat 1 and 2. In use a switch sees about 164,000 such pulses while its 64 lines are written (64 x 2,560 cells).
4. **Heat:** steps 1 to 3 at 25 and 85 C; then an hour at 85 C and again.

| | Pass | Fail |
|---|---|---|
| Current when on | 50 uA with at most 0.5 um2 of film for a line (0.05 is the best we can use) | needs over 1 um2 |
| Voltage | 4 V, a million times | breaks under 3 V |
| Leak at 1 V, 85 C | under 0.1 nA, so a resting line moves less than 5% in 0.1 ms | over 1 nA |

Between pass and fail: tell us the numbers, and we count again.

| Money, hours are our guess | University | Company |
|---|---|---|
| Electron beam, 20 h at [$72 / 210](https://labweave.co/blog/cleanroom-nanofabrication-cost) (read second hand) | $1,440 | $4,200 |
| Clean room, 40 h at [$56 / 130](https://wiki.nanofab.usc.edu/index.php/Nanofab_usage_fees) (search extract) | $2,240 | $5,200 |
| Two film machines, 10 h each at [$42 and $100](https://scif.ucmerced.edu/node/11) (search extract) | $1,420 | $1,420 |
| Needle station, 40 h at $17 / 34 | $680 | $1,360 |
| **Sum** | **$5,780** | **$12,180** |

Wafers, metals, etching, a pulse unit and wages are not in it.

**Time.** 6 to 10 weeks, our guess: 2 to draw and plan, 2 to 4 to make, 2 to 4 to measure.

**What it cannot show.** A wafer full of them, or a film on top of a finished chip. That comes after a pass.

**Send back:** sizes, films, all currents, how many of each 20 worked. A failure is as useful as a success. Address at the bottom of [yoonsulee.org/memory](https://yoonsulee.org/memory).

**한국어 요약.** 산화막을 깐 실리콘 위에 문 길이 50~200 nm인 산화물 막 트랜지스터를 만든다. 끈 채로 4 V를 백만 번 걸어도 안 뚫리고, 켜면 50 uA, 85도에서 1 V에 0.1 nA 아래로 새면 합격. 대학 약 $5,800, 회사 약 $12,200(시간은 짐작), 6~10주.
