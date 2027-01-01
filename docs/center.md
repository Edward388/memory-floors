# 데이터센터: 여러 명이 같이 쓸 때 (2026-12-31)

## 관점을 바꿈 (2026-12-31): 데이터센터를 이기는 것은 목표에서 뺀다
사람들이 AI를 나눠 쓰는 것은 혼자 갖기에 메모리가 비싸서다. 혼자 갖는 값이 $29 / 142면 나눠 써서 아끼는 만드는 값도 그만큼을 못 넘는다. 진 표는 아래에 그대로 둔다. `model/own.py`, `results/own.txt`.

5년 동안 한 사람 몫, 기계 전체와 전기. 계산값, 만든 적 없음. 좋은 / 나쁜 가정.
| Memory | People | Served at the same moment | Making, for each person | Electricity of working, 5 years | Electricity of waiting, 5 years | All | All, if HBM is switched off when nobody asks |
|---|---|---|---|---|---|---|---|
| Ours | alone | 1 | $29 / $142 | $4.7 / $17 | $2.6 / $26 | $36 / $184 | **$36 / $184** |
| Ours | 8 share | 2 | $4.8 / $22 | $1.8 / $8.5 | $0.19 / $1.5 | $6.8 / $32 | **$6.8 / $32** |
| Ours | 64 share | 6 | $2.1 / $9.1 | $0.49 / $3.0 | $0.02 / $0.18 | $2.6 / $12 | **$2.6 / $12** |
| Ours | 384 share | 18 | $1.0 / $5.9 | $0.44 / $2.3 | $0.00 / $0.03 | $1.5 / $8.2 | **$1.5 / $8.2** |
| Ours | 1,024 share | 37 | $0.88 / $4.9 | $0.40 / $2.1 | $0.00 / $0.01 | $1.3 / $7.0 | **$1.3 / $7.0** |
| Ours | 4,096 share | 115 | $0.74 / $3.8 | $0.37 / $2.0 | $0.00 / $0.00 | $1.1 / $5.8 | **$1.1 / $5.8** |
| HBM | alone | 1 | $1,136 / $1,612 | $11 / $32 | $471 / $1,196 | $1,618 / $2,841 | **$1,150 / $1,670** |
| HBM | 8 share | 2 | $143 / $204 | $4.6 / $11 | $35 / $68 | $183 / $284 | **$148 / $217** |
| HBM | 64 share | 6 | $23 / $33 | $3.3 / $8.5 | $5.0 / $9.9 | $31 / $51 | **$26 / $41** |
| HBM | 384 share | 18 | $5.4 / $8.5 | $2.4 / $6.6 | $1.0 / $1.9 | $8.8 / $17 | **$7.9 / $15** |
| HBM | 1,024 share | 37 | $3.4 / $6.1 | $1.5 / $3.9 | $0.47 / $0.93 | $5.4 / $11 | **$4.9 / $9.9** |
| HBM | 4,096 share | 115 | $2.0 / $3.3 | $0.90 / $2.6 | $0.24 / $0.47 | $3.2 / $6.3 | **$2.9 / $5.8** |

**빌리는 값과:** MI300X 1개 1시간 $2.99(2026-12에 실제로 낸 값)이면 12 / 62시간. V3.2는 303 GB라 192 GB짜리 2개가 필요하고, 그러면 6 / 31시간. 우리 것은 만드는 값(전기 포함, 만든 적 없음)이고 빌리는 값에는 이익, 건물, 사람 일이 들어 있어 같은 범위가 아니다.

같은 사람 수끼리 우리가 몇 배 싼지(HBM은 놀 때 끔):
| How many times cheaper ours is, for each person | alone | 8 share | 64 share | 384 share | 1,024 share | 4,096 share | HBM is cheaper from |
|---|---|---|---|---|---|---|---|
| Ordinary use | 32 / 9.1 | 22 / 6.7 | 10 / 3.4 | 5.3 / 1.8 | 3.8 / 1.4 | 2.6 / 1.0 | not up to 32,768 / about 4,900 |
| Ten times the use | 19 / 5.6 | 11 / 3.1 | 6.3 / 1.7 | 3.8 / 1.0 | 3.1 / 0.9 | 2.8 / 1.0 | not up to 32,768 / about 430 |

64명이 나눠 쓰는 우리 것과 큰 HBM 기계:
| Ours | Ours, for each person | HBM, 384 share | HBM, 1,024 share | HBM, 4,096 share | HBM is cheaper when this many share it |
|---|---|---|---|---|---|
| alone | $36 / $184 | $7.9 / $15 | $4.9 / $9.9 | $2.9 / $5.8 | 41 / 11 |
| 64 share ours | $2.6 / $12 | $7.9 / $15 | $4.9 / $9.9 | $2.9 / $5.8 | about 8,200 / about 720 |


- **아직 안 이긴 것:** HBM을 41명(11명: 나쁜 가정) 넘게 나눠 쓰면 한 사람 몫이 우리 것을 혼자 갖는 값보다 싸다.
- **노는 시간:** 혼자면 99 % 넘게 논다. 우리는 꺼도 안 지워져서 0.5 / 2 W [E]. HBM은 켜 두면 약 90 W(실측 0.28 W/GB에서), 마지막 칸은 끄고 SSD에서 다시 채우는 경우(SSD 값은 뺌).
- **쓰는 양 [E]:** 하루 1만 토큰 쓰고 14만 토큰 읽음, 8시간 안에. 10배 쓰면 혼자 $65 / $349.
- **풀리는 양:** 384명이 나눠 쓰면 한 사람이 쓰는 HBM은 1.3 GB뿐이다. 한 사람이 옮겨 오면 그만큼만 풀린다.
- **데이터센터에 남는 일:** 학습, 수백 개를 한꺼번에 돌리는 일.

10배 쓸 때:
| Memory | People | Served at the same moment | Making, for each person | Electricity of working, 5 years | Electricity of waiting, 5 years | All | All, if HBM is switched off when nobody asks |
|---|---|---|---|---|---|---|---|
| Ours | alone | 1 | $28 / $238 | $35 / $88 | $2.4 / $24 | $65 / $351 | **$65 / $351** |
| Ours | 8 share | 7 | $14 / $78 | $4.8 / $30 | $0.18 / $1.4 | $19 / $110 | **$19 / $110** |
| Ours | 64 share | 26 | $4.8 / $48 | $4.3 / $22 | $0.02 / $0.16 | $9.1 / $71 | **$9.1 / $71** |
| Ours | 384 share | 109 | $3.0 / $33 | $3.7 / $20 | $0.00 / $0.02 | $6.7 / $53 | **$6.7 / $53** |
| Ours | 1,024 share | 260 | $2.8 / $29 | $3.6 / $19 | $0.00 / $0.01 | $6.4 / $48 | **$6.4 / $48** |
| Ours | 4,096 share | 945 | $2.5 / $26 | $3.5 / $19 | $0.00 / $0.00 | $5.9 / $44 | **$5.9 / $44** |
| HBM | alone | 1 | $1,136 / $1,612 | $108 / $320 | $441 / $1,121 | $1,685 / $3,053 | **$1,246 / $1,957** |
| HBM | 8 share | 7 | $179 / $262 | $31 / $82 | $40 / $79 | $250 / $422 | **$210 / $345** |
| HBM | 64 share | 26 | $39 / $73 | $18 / $44 | $6.5 / $13 | $63 / $131 | **$57 / $118** |
| HBM | 384 share | 109 | $16 / $28 | $9.2 / $26 | $2.5 / $4.8 | $28 / $58 | **$25 / $54** |
| HBM | 1,024 share | 260 | $13 / $22 | $7.0 / $22 | $1.9 / $3.6 | $22 / $48 | **$20 / $44** |
| HBM | 4,096 share | 945 | $11 / $18 | $5.9 / $24 | $1.5 / $2.9 | $18 / $45 | **$17 / $42** |
**하한의 어느 항: 계산 회로의 전기와 넓이(공정을 바꾼다). 대화 자리는 사람 수만큼 늘고 나눠 낼 수 없다.** 전부 계산값, 만든 것 없음, 좋은 / 나쁜 가정. `model/dc.py`, 모든 숫자 `results/dc.txt`. 혼자 쓰는 28 nm 기계와는 다른 설계다.

**목적:** AI에서 D램을 빼면 그 웨이퍼가 보통 램으로 돌아갈 수 있다. D램을 제일 많이 쓰는 곳은 데이터센터다.

## 고침 (같은 날)
처음 올린 표는 **대화 칸의 쓰기 수명을 안 셌다.** 나쁜 가정의 저항 칸(1만 번)은 쉬지 않고 쓰면 1년을 못 버틴다. 넣고 나니 "어느 크기든 1달러당 이긴다"는 나쁜 가정에서 틀렸다.

## 답
- **고친 것 (같은 날):** HBM은 28 nm와 5 nm 중 고르고 우리는 5 nm로만 세고 있었다. 양쪽이 똑같이 고르게 했다.
- **전기:** 5 nm 계산 칩을 메모리 위에 붙이면 50토큰에서 안 진다. 도움을 다 준 뒤 나쁜 가정의 짧은 대화는 1,024명에서 거의 비긴다(차이 1% 안팎, 빠진 회로를 넣기 전에는 간발로 졌다).
- **값:** 좋은 가정은 4,096명까지 안 진다. **나쁜 가정은 짧은 대화 1,024명, 긴 대화 128명, 긴 질문까지 읽으면 짧은 대화 512명, 긴 대화 64명부터 진다**(양쪽에 같은 도움). 대화 자리 값 때문이다.
- 최신 공정은 **7 nm면 충분**하다. HBM 쪽만 3 nm를 쓰면 7 nm는 나쁜 가정 128명부터 전기에서 진다.

## 조건
V3.2, 3.6비트. 값과 5년 전기의 합이 제일 작은 기계. HBM은 HBM4 속도를 HBM3E 값에 주고 계산 칩은 같은 공정, 같은 값. 비교는 28 nm와 같은 최신 공정 중 나은 쪽과. 공정별 값(추정은 E, 2차 자료는 S2):
| | 8비트 곱셈 하나, pJ | 1 mm²에 초당 | 웨이퍼 |
|---|---|---|---|
| 7 nm | 0.5 / 0.7 (E) | 1.0조 (E) | $10,000 (S2) |
| 5 nm | 0.4 (S2, B200: 1,000 W에 5 PFLOPS) | 1.7조 | $16,000 / 20,000 (S2) |
| 3 nm | 0.21 / 0.25 (S2, Rubin: 1,800 W에 17.5 / 16 PFLOPS) | 5.1 / 3.4조 (E) | $20,000 / 27,000 (S2) |

재어진 것과 맞춰 보기: GB200에서 R1이 65토큰일 때 1 W에 약 3.2토큰. 우리 HBM(5 nm, 8K, 50토큰)은 64~256명에서 4.5~13이라 **HBM 쪽에 후하다.**

## 384명에서 지는 이유 (28 nm 설계)
| Use | Machine | Multipliers, W | Reading weights, W | Conversations, W | Wires between chips, W | All, W | Cost of making | Of it: conversations |
|---|---|---|---|---|---|---|---|---|
| Short talks, 8K | Ours, all at 28 nm | 1,337 / 2,747 | 27 / 612 | 8 / 49 | 33 / 176 | 1,405 / 3,585 | $303 / $3,357 | $29 / $1,829 |
| Short talks, 8K | HBM with 5 nm | 614 / 1,260 | 624 / 705 | with the weights | 2 / 58 | 1,239 / 2,024 | $2,336 / $3,810 | - |
| Long talks, 128K | Ours, all at 28 nm | 2,419 / 4,970 | 56 / 612 | 45 / 184 | 14 / 241 | 2,534 / 6,007 | $942 / $31,249 | $472 / $29,076 |
| Long talks, 128K | HBM with 5 nm | 1,110 / 2,280 | 2,088 / 2,181 | with the weights | 11 / 202 | 3,208 / 4,663 | $15,526 / $23,078 | - |

**계산기가 1등**(94~95 / 77~83%). 나쁜 가정에서는 값에 두 번째 이유가 있다: 대화 자리.

## 세 구조, 1달러당 초당 토큰 (굵은 것: HBM보다 많음)
| Use | People | All at 28 nm, as it was | **a.** Processor glued on the memory | **b.** Processor beside it | **c.** Processor cards on cables | Flash | HBM, the better of 28 and 5 nm |
|---|---|---|---|---|---|---|---|
| Short talks, 8K | 1 | **1.2** / **0.29** | **1.7** / **0.28** | **0.74** / **0.24** | **0.33** / **0.10** | **0.57** / **0.20** | 0.04 / 0.03 |
| Short talks, 8K | 8 | **8.3** / **1.1** | **7.5** / **1.0** | **5.0** / **0.75** | **1.1** / 0.24 | **2.5** / **0.70** | 0.35 / 0.25 |
| Short talks, 8K | 64 | **39** / **4.1** | **30** / **3.8** | **22** / **2.8** | **3.1** / 0.81 | **6.2** / 1.5 | 2.5 / 1.7 |
| Short talks, 8K | 256 | **61** / **5.7** | **46** / **5.5** | **41** / **5.0** | **10** / 2.2 | **7.5** / 1.9 | 7.3 / 4.8 |
| Short talks, 8K | 384 | **63** / 5.7 | **48** / 5.7 | **43** / 5.5 | **14** / 2.7 | 7.4 / 1.9 | 8.8 / 5.8 |
| Short talks, 8K | 1,024 | **69** / 6.3 | **52** / 6.0 | **49** / 6.3 | **23** / 3.8 | 6.6 / 1.8 | 13 / 8.5 |
| Short talks, 8K | 4,096 | **73** / 6.6 | **54** / 6.4 | **52** / 6.7 | **34** / 4.7 | 6.2 / 1.6 | 17 / 10 |
| Long talks, 128K | 1 | **1.1** / **0.21** | **1.6** / **0.20** | **0.72** / **0.18** | **0.33** / **0.09** | **0.52** / **0.17** | 0.04 / 0.03 |
| Long talks, 128K | 8 | **6.5** / **0.42** | **5.9** / **0.41** | **4.3** / **0.36** | **1.0** / 0.18 | **1.9** / **0.49** | 0.29 / 0.20 |
| Long talks, 128K | 64 | **14** / 0.59 | **14** / 0.58 | **13** / 0.55 | **2.9** / 0.37 | **3.6** / **0.84** | 0.94 / 0.65 |
| Long talks, 128K | 256 | **20** / 0.61 | **17** / 0.61 | **17** / 0.61 | **7.6** / 0.52 | **4.3** / **1.0** | 1.2 / 0.86 |
| Long talks, 128K | 384 | **20** / 0.61 | **17** / 0.61 | **17** / 0.61 | **9.5** / 0.55 | **4.4** / **1.0** | 1.3 / 0.89 |
| Long talks, 128K | 1,024 | **21** / 0.62 | **17** / 0.61 | **19** / 0.62 | **13** / 0.58 | **4.2** / **1.0** | 1.3 / 0.93 |
| Long talks, 128K | 4,096 | **21** / 0.62 | **18** / 0.62 | **19** / 0.62 | **16** / 0.60 | **4.1** / **1.0** | 1.4 / 1.0 |
| Short talks, and 14 new words read for each word written | 1 | **1.0** / **0.26** | **1.3** / **0.25** | **0.65** / **0.21** | **0.31** / **0.10** | **0.48** / **0.17** | 0.04 / 0.03 |
| Short talks, and 14 new words read for each word written | 8 | **4.3** / **0.81** | **3.1** / **0.69** | **2.6** / **0.55** | **0.88** / 0.21 | **1.3** / **0.43** | 0.34 / 0.23 |
| Short talks, and 14 new words read for each word written | 64 | **7.2** / **1.8** | **4.5** / **1.3** | **4.1** / **1.2** | **2.0** / 0.59 | **2.0** / 0.58 | 1.9 / 1.2 |
| Short talks, and 14 new words read for each word written | 256 | **7.4** / 2.0 | **4.8** / 1.5 | **4.4** / 1.5 | 3.5 / 1.1 | 2.1 / 0.60 | 4.0 / 2.2 |
| Short talks, and 14 new words read for each word written | 384 | **7.4** / 2.1 | **4.8** / 1.5 | **4.4** / 1.5 | 3.8 / 1.2 | 2.1 / 0.61 | 4.4 / 2.3 |
| Short talks, and 14 new words read for each word written | 1,024 | **7.6** / 2.0 | 4.8 / 1.5 | 4.4 / 1.6 | 4.0 / 1.3 | 2.0 / 0.60 | 5.3 / 2.7 |
| Short talks, and 14 new words read for each word written | 4,096 | **7.7** / 1.8 | 4.8 / 1.6 | 4.5 / 1.6 | 4.2 / 1.3 | 2.0 / 0.60 | 5.7 / 2.8 |
| Long talks, and 14 new words read for each word written | 1 | **0.89** / **0.19** | **1.0** / **0.17** | **0.58** / **0.15** | **0.30** / **0.08** | **0.42** / **0.14** | 0.04 / 0.03 |
| Long talks, and 14 new words read for each word written | 8 | **2.9** / **0.40** | **2.0** / **0.30** | **1.8** / **0.28** | **0.77** / 0.15 | **1.0** / **0.31** | 0.27 / 0.19 |
| Long talks, and 14 new words read for each word written | 64 | **3.8** / 0.44 | **2.4** / 0.38 | **2.2** / 0.38 | **1.5** / 0.28 | **1.3** / 0.39 | 0.78 / 0.50 |
| Long talks, and 14 new words read for each word written | 256 | **3.8** / 0.46 | **2.5** / 0.40 | **2.3** / 0.40 | **2.1** / 0.36 | **1.4** / 0.40 | 1.0 / 0.61 |
| Long talks, and 14 new words read for each word written | 384 | **3.9** / 0.46 | **2.5** / 0.40 | **2.3** / 0.40 | **2.1** / 0.36 | **1.4** / 0.40 | 1.0 / 0.63 |
| Long talks, and 14 new words read for each word written | 1,024 | **3.9** / 0.45 | **2.5** / 0.40 | **2.4** / 0.40 | **2.2** / 0.36 | **1.4** / 0.40 | 1.0 / 0.65 |
| Long talks, and 14 new words read for each word written | 4,096 | **3.9** / 0.42 | **2.5** / 0.40 | **2.4** / 0.41 | **2.3** / 0.37 | **1.4** / 0.40 | 1.1 / 0.66 |

## 1 W당 초당 토큰
| Use | People | All at 28 nm, as it was | **a.** Processor glued on the memory | **b.** Processor beside it | **c.** Processor cards on cables | Flash | HBM, the better of 28 and 5 nm |
|---|---|---|---|---|---|---|---|
| Short talks, 8K | 1 | **8.3** / **2.5** | **6.0** / **3.1** | **6.8** / **2.2** | **1.5** / **0.62** | **1.0** / 0.25 | 0.40 / 0.38 |
| Short talks, 8K | 8 | **10** / **4.2** | **17** / **6.3** | **11** / **4.7** | **2.8** / 1.2 | **3.0** / 0.87 | 1.7 / 1.4 |
| Short talks, 8K | 64 | **13** / **4.9** | **24** / **8.1** | **19** / **8.4** | **7.2** / 3.1 | 5.3 / 1.6 | 5.6 / 4.5 |
| Short talks, 8K | 256 | **14** / 5.4 | **29** / **10** | **25** / **11** | **16** / 6.1 | 5.8 / 1.8 | 13 / 8.6 |
| Short talks, 8K | 384 | 14 / 5.4 | **29** / **11** | **26** / **11** | **18** / 6.8 | 5.9 / 1.8 | 15 / 9.5 |
| Short talks, 8K | 1,024 | 14 / 5.6 | **30** / **11** | **28** / **12** | **22** / 7.4 | 6.0 / 1.7 | 20 / 11 |
| Short talks, 8K | 4,096 | 14 / 5.7 | **30** / **12** | **28** / **10** | **25** / 5.6 | 5.9 / 1.4 | 23 / 9.5 |
| Long talks, 128K | 1 | **5.6** / **1.9** | **5.2** / **2.6** | **4.9** / **1.7** | **1.4** / **0.57** | **0.93** / 0.24 | 0.39 / 0.37 |
| Long talks, 128K | 8 | **6.5** / **2.8** | **12** / **4.6** | **6.6** / **3.0** | **2.4** / 1.0 | **2.4** / 0.71 | 1.4 / 1.2 |
| Long talks, 128K | 64 | **7.5** / **3.0** | **15** / **5.4** | **9.0** / **4.1** | **5.0** / 2.2 | **3.6** / 1.1 | 3.6 / 2.8 |
| Long talks, 128K | 256 | **7.6** / 3.1 | **16** / **6.3** | **10** / **4.7** | **8.2** / 3.5 | 3.9 / 1.2 | 5.6 / 4.0 |
| Long talks, 128K | 384 | **7.6** / 3.2 | **16** / **6.5** | **10** / **4.8** | **8.8** / 3.7 | 3.9 / 1.2 | 6.0 / 4.1 |
| Long talks, 128K | 1,024 | **7.6** / 3.2 | **16** / **6.6** | **11** / **4.8** | **9.7** / 3.9 | 3.9 / 1.2 | 6.5 / 4.1 |
| Long talks, 128K | 4,096 | **7.6** / **3.2** | **16** / **6.8** | **11** / **4.4** | **10** / **3.3** | 3.9 / 1.0 | 6.7 / 3.2 |
| Short talks, and 14 new words read for each word written | 1 | **1.0** / **0.44** | **1.7** / **0.86** | **1.7** / **0.77** | **0.92** / **0.40** | **0.69** / 0.21 | 0.34 / 0.29 |
| Short talks, and 14 new words read for each word written | 8 | **1.0** / 0.48 | **2.1** / **1.0** | **1.9** / **0.94** | **1.3** / 0.59 | **1.3** / 0.50 | 1.0 / 0.65 |
| Short talks, and 14 new words read for each word written | 64 | 1.0 / 0.48 | **2.1** / **1.0** | **2.1** / **1.0** | **1.8** / 0.85 | 1.6 / 0.68 | 1.7 / 0.93 |
| Short talks, and 14 new words read for each word written | 256 | 1.0 / 0.48 | **2.2** / **1.1** | **2.2** / **1.1** | **2.0** / 1.0 | 1.7 / 0.70 | 2.0 / 1.0 |
| Short talks, and 14 new words read for each word written | 384 | 1.0 / 0.48 | **2.2** / **1.1** | **2.2** / **1.0** | **2.1** / 1.0 | 1.7 / 0.69 | 2.0 / 1.0 |
| Short talks, and 14 new words read for each word written | 1,024 | 1.0 / 0.48 | **2.2** / **1.1** | **2.2** / **1.0** | **2.1** / 1.0 | 1.7 / 0.67 | 2.1 / 1.0 |
| Short talks, and 14 new words read for each word written | 4,096 | 1.0 / 0.47 | **2.2** / **1.1** | **2.1** / **0.85** | **2.1** / 0.83 | 1.7 / 0.55 | 2.1 / 0.84 |
| Long talks, and 14 new words read for each word written | 1 | **0.54** / **0.26** | **1.0** / **0.52** | **1.0** / **0.47** | **0.67** / **0.30** | **0.54** / 0.18 | 0.30 / 0.24 |
| Long talks, and 14 new words read for each word written | 8 | 0.55 / 0.26 | **1.2** / **0.57** | **1.1** / **0.53** | **0.84** / 0.40 | **0.84** / 0.34 | 0.68 / 0.42 |
| Long talks, and 14 new words read for each word written | 64 | 0.55 / 0.27 | **1.2** / **0.58** | **1.1** / **0.56** | **1.0** / 0.50 | **1.0** / 0.41 | 1.0 / 0.53 |
| Long talks, and 14 new words read for each word written | 256 | 0.55 / 0.27 | **1.2** / **0.59** | **1.2** / **0.56** | **1.1** / 0.55 | 1.0 / 0.42 | 1.1 / 0.55 |
| Long talks, and 14 new words read for each word written | 384 | 0.55 / 0.27 | **1.2** / **0.59** | **1.2** / **0.56** | **1.1** / 0.55 | 1.0 / 0.41 | 1.1 / 0.55 |
| Long talks, and 14 new words read for each word written | 1,024 | 0.55 / 0.27 | **1.2** / **0.59** | **1.2** / **0.54** | **1.1** / **0.53** | 1.0 / 0.40 | 1.1 / 0.53 |
| Long talks, and 14 new words read for each word written | 4,096 | 0.55 / 0.26 | **1.2** / **0.59** | **1.1** / **0.46** | **1.1** / **0.45** | 1.0 / 0.33 | 1.1 / 0.45 |

- **a가 제일 낫다.** b는 비슷하고 계산기의 열이 칸에서 떨어진다. 384명, 8K에서 오가는 양은 9.4 / 11 TB/s, 그 전기는 41 / 98 W.
- c는 선과 카드 값 때문에 사람이 적으면 비싸다. 모든 카드에 모든 가중치를 보내는 것은 선이 못 견뎌서, 카드마다 모델의 일부를 맡는다.

## 한 사람 속도별 (a, 5 nm)
| Words a second for each person | Use | Loses on words for $1 | Loses on words for 1 W | Loses on making and 5 years of electricity |
|---|---|---|---|---|
| 20 | Short talks, 8K | not up to 4,096 / by 1,024 | not up to 4,096 / not up to 4,096 | not up to 4,096 / not up to 4,096 |
| 20 | Long talks, 128K | not up to 4,096 / not up to 4,096 | not up to 4,096 / not up to 4,096 | not up to 4,096 / not up to 4,096 |
| 50 | Short talks, 8K | not up to 4,096 / by 512 | not up to 4,096 / not up to 4,096 | not up to 4,096 / not up to 4,096 |
| 50 | Long talks, 128K | not up to 4,096 / by 64 | not up to 4,096 / not up to 4,096 | not up to 4,096 / not up to 4,096 |
| 100 | Short talks, 8K | not up to 4,096 / by 256 | not up to 4,096 / by 256 | not up to 4,096 / by 256 |
| 100 | Long talks, 128K | not up to 4,096 / by 64 | not up to 4,096 / by 4,096 | not up to 4,096 / by 4,096 |
| 250 | Short talks, 8K | not up to 4,096 / by 256 | not up to 4,096 / by 256 | not up to 4,096 / by 256 |
| 250 | Long talks, 128K | not up to 4,096 / by 32 | not up to 4,096 / by 2,048 | not up to 4,096 / by 128 |

## 공정별 (a, 50토큰)
| Processor of ours | Use | Loses on words for $1 | Loses on words for 1 W | On words for 1 W, if HBM has 3 nm |
|---|---|---|---|---|
| 7 nm | Short talks, 8K | not up to 4,096 / by 512 | not up to 4,096 / not up to 4,096 | by 1,024 / by 128 |
| 7 nm | Long talks, 128K | not up to 4,096 / by 64 | not up to 4,096 / not up to 4,096 | not up to 4,096 / by 128 |
| 7 nm | Short talks, and 14 new words read for each word written | by 512 / by 128 | not up to 4,096 / not up to 4,096 | by 32 / by 8 |
| 7 nm | Long talks, and 14 new words read for each word written | not up to 4,096 / by 32 | not up to 4,096 / not up to 4,096 | by 32 / by 8 |
| 5 nm | Short talks, 8K | not up to 4,096 / by 384 | not up to 4,096 / not up to 4,096 | by 2,048 / by 256 |
| 5 nm | Long talks, 128K | not up to 4,096 / by 64 | not up to 4,096 / not up to 4,096 | not up to 4,096 / not up to 4,096 |
| 5 nm | Short talks, and 14 new words read for each word written | by 1,024 / by 128 | not up to 4,096 / not up to 4,096 | by 64 / by 32 |
| 5 nm | Long talks, and 14 new words read for each word written | not up to 4,096 / by 32 | not up to 4,096 / not up to 4,096 | by 32 / by 8 |
| 3 nm | Short talks, 8K | not up to 4,096 / by 512 | not up to 4,096 / not up to 4,096 | not up to 4,096 / not up to 4,096 |
| 3 nm | Long talks, 128K | not up to 4,096 / by 64 | not up to 4,096 / not up to 4,096 | not up to 4,096 / not up to 4,096 |
| 3 nm | Short talks, and 14 new words read for each word written | not up to 4,096 / by 256 | not up to 4,096 / not up to 4,096 | not up to 4,096 / not up to 4,096 |
| 3 nm | Long talks, and 14 new words read for each word written | not up to 4,096 / by 64 | not up to 4,096 / not up to 4,096 | not up to 4,096 / not up to 4,096 |

만들 수 있는 곳: TSMC, 삼성, 인텔, 그리고 7 nm는 SMIC까지 아는 대로 적은 것이고 원문 확인은 남았다. "세 곳 이상" 조건을 깨거나 겨우 맞춘다. 메모리 판은 이 공장이 필요 없다.

## 대화 자리가 5년 가나
| Use | Writes to each place in 5 years | Life in resistance cells, years | Life where it lives now, years | Lives in | Cost of that, 384 people |
|---|---|---|---|---|---|
| Short talks, 8K | 0.99 million | 5 / 0.05 | 12 / 11 | ferroelectric / ferroelectric | $29 / $1,829 |
| Long talks, 128K | 0.06 million | 81 / 0.81 | 12 / 11 | ferroelectric / ferroelectric | $472 / $29,076 |
| Short talks, and 14 new words read for each word written | 15 million | 0.34 / 0.0034 | 12 / 11 | ferroelectric / ferroelectric | $29 / $1,829 |
| Long talks, and 14 new words read for each word written | 0.93 million | 5.4 / 0.054 | 12 / 11 | ferroelectric / ferroelectric | $472 / $29,076 |

사람이 늘어도 자리마다의 쓰기 횟수는 같다(자리가 같이 느니까). 강유전체는 읽을 때도 닳는 것으로 셌고, 배열에서 잰 1e10번을 썼다. 그런데 **기둥 하나에 세로로 쌓은 축전기는 3층까지만 찾았고 우리는 64 / 8층으로 봤다.** 나쁜 가정 384명에서 대화 자리가 값의 55%(8K) / 93%(128K). 128K에서 HBM과 비기려면 1.5배 싸져야 한다($29,076 -> $19,160).

혼자 쓰는 기계의 $142(대화는 저항 칸)도 나쁜 가정이면 하루 약 70만 토큰까지만 5년 간다. 한 사람이면 충분하다.

## 가장 약한 것
- 가중치 칸을 5년에 약 42억 번 읽는다. 그만큼 읽은 시험은 못 찾았다.
- 이런 메모리에 계산 칩을 붙인 것을 못 찾았다. 붙이는 값과 0.6 W/mm²의 열이 칸에 주는 영향은 추정.
- 모델을 바꾸면 한 번 쓰는 칸은 새로 사야 한다. 그 값은 안 넣었다.

## 대화 자리, 도움을 다 넣고 (2026-12-31)
`model/people.py`, `results/people.txt`. 하한의 항: 사람마다 꼭 담아야 하는 비트. **결론: 나쁜 가정은 안 고쳐진다.** 짧은 대화가 512명에서 1,024명으로, 긴 대화가 64명에서 128명으로 밀릴 뿐이다. HBM도 똑같이 도움을 받기 때문이다. 짧은 대화는 1,024명에서 전기가 거의 비긴다.

**빠졌던 것:** 위 표의 "사람"은 같은 순간에 답을 받는 사람이다. 쉬는 사람의 대화는 양쪽 다 안 셌다. 모델이 쓰는 시간은 열린 대화 시간의 14.5%(쉼을 1시간에서 자름) / 3.3%(전부, [TraceLab](https://arxiv.org/abs/2606.30560)), 사용자 320만 명 기록에서는 중앙값 13.7%([원문](https://www.microsoft.com/en-us/research/wp-content/uploads/2026/08/ghcp_traces-6.pdf)).

### 무엇이 큰가
| 384 people, the conversations alone | Held | Ferroelectric: holding | Ferroelectric: reading circuits | Resistance: holding | Resistance: more cells, so that writing lasts 5 years | The same in HBM |
|---|---|---|---|---|---|---|
| Short talks, good | 245 GB | $29 | $0 | $16 | $0 | $841 |
| Short talks, poor | 245 GB | $1,813 | $5 | $325 | $32,023 | $1,182 |
| Long talks, good | 3,925 GB | $472 | $0 | $262 | $0 | $13,460 |
| Long talks, poor | 3,925 GB | $29,016 | $19 | $5,212 | $27,136 | $18,911 |

거의 다 **담는 양**이다. 나쁜 가정에서 1 GB에 강유전체 $7.41, HBM $4.82, 저항 $1.33. 저항은 5년 쓰기 때문에 칸을 6~99배 둬야 한다.

### 하나씩 더하기 (답 받는 사람 384명)
| 384 people being answered, 50 words a second | Short talks, ours | Short talks, HBM | Long talks, ours | Long talks, HBM | Ours loses on cost, short | Ours loses on cost, long |
|---|---|---|---|---|---|---|
| As before: just the people being answered | $398 / $3,366 | $2,179 / $3,298 | $1,131 / $31,545 | $14,994 / $21,558 | not up to 4,096 / by 512 | not up to 4,096 / by 64 |
| All open conversations in the fast memory | $572 / $56,507 | $7,142 / $38,093 | $2,466 / $296,963 | $94,798 / $580,112 | not up to 4,096 / by 32 | not up to 4,096 / not up to 4,096 |
| Those at rest in ordinary flash | $645 / $4,828 | $2,547 / $4,538 | $3,835 / $48,377 | $19,614 / $36,231 | not up to 4,096 / by 512 | not up to 4,096 / by 64 |
| and one copy of the part that is the same | $607 / $4,371 | $2,389 / $4,216 | $3,388 / $41,957 | $17,010 / $31,446 | not up to 4,096 / by 512 | not up to 4,096 / by 64 |
| **and 8 bits a number, not 16** | $511 / $3,272 | $1,944 / $3,348 | $2,297 / $26,181 | $10,766 / $19,791 | not up to 4,096 / by 1,024 | not up to 4,096 / by 128 |
| and just keys and lately used words in the fast memory | $511 / $3,272 | $1,944 / $3,348 | $2,297 / $26,181 | $5,639 / $19,791 | not up to 4,096 / by 1,024 | not up to 4,096 / by 128 |
| Not shown on this model: 4 bits | $447 / $2,625 | $1,639 / $2,770 | $1,617 / $16,349 | $6,977 / $12,658 | not up to 4,096 / by 1,024 | not up to 4,096 / by 128 |

- 쉬는 대화: 보통 낸드(1비트와 3비트 중 싼 쪽). 128K를 불러오는 데 14~21 ms(기다리는 사람이 없을 때). 낸드 칩 수는 쓰기 수명이 정한다. 불러올 때마다 빠른 칸을 다시 쓰므로 저항 칸은 못 견딘다.
- 도구가 도는 동안 붙들고 있는 몫 1.15 / 1.22배를 넣었다.
- 같은 앞부분 14%: 위 기록의 시스템 지시문 몫. 모두에게 같다는 것은 [E]. 같은 문서를 나눠 쓰는 측정은 못 찾았다.
- 8비트: [V3.1에서 잼](https://arxiv.org/abs/2602.10718). 대부분 2점 안, 제일 큰 손해는 AIME-25의 87.92 -> 85.42. V3.2와 긴 글은 안 쟀다.
- 4비트: [작은 모델 넷에서만 잼](https://arxiv.org/abs/2609.36760) 0.1~2.3점 손해. 결론에 안 넣었다.

### 몇 명부터 지나 (8비트까지 넣고)
| Use | Loses on cost, before | Now | Loses on electricity, before | Now |
|---|---|---|---|---|
| Short talks, 8K | not up to 4,096 / by 512 | not up to 4,096 / by 1,024 | not up to 4,096 / not up to 4,096 | not up to 4,096 / not up to 4,096 |
| Long talks, 128K | not up to 4,096 / by 64 | not up to 4,096 / by 128 | not up to 4,096 / not up to 4,096 | not up to 4,096 / not up to 4,096 |
| Short talks, and 14 new words read for each word written | not up to 4,096 / by 512 | not up to 4,096 / by 512 | not up to 4,096 / not up to 4,096 | not up to 4,096 / not up to 4,096 |
| Long talks, and 14 new words read for each word written | not up to 4,096 / by 64 | not up to 4,096 / by 64 | not up to 4,096 / not up to 4,096 | not up to 4,096 / not up to 4,096 |

### 비기려면 (조건이지 우리 값이 아니다)
| Layers, poor case | $ for 1 GB | Our machine, long talks, 384 people | Loses on cost, short | Loses on cost, long |
|---|---|---|---|---|
| 8 | $7.41 | $26,181 | by 1,024 | by 128 |
| 12 | $6.19 | $23,162 | by 1,024 | by 256 |
| 16 | $4.73 | $19,553 | by 2,048 | not up to 4,096 |
| 24 | $3.27 | $15,950 | not up to 4,096 | not up to 4,096 |
| 32 | $3.27 | $15,950 | not up to 4,096 | not up to 4,096 |
| 64 | $3.27 | $15,950 | not up to 4,096 | not up to 4,096 |

### 24층을 무엇이 막나 (`model/ferlayers.py`, `results/ferlayers.txt`)
**우리 계산에서는 막는 것이 없다. 없는 것은 시험이다.** 나쁜 가정의 기본값은 8층 그대로 둔다.
| Layers | $ for 1 GB, poor case | Volts between 0 and 1 (0.10 needed) | Pulses on a cell that was not chosen, 5 years | Write it again every | Depth of the hole against its width |
|---|---|---|---|---|---|
| 8 | $7.41 | 0.18 | 30 billion | 88 minutes | 6 times |
| 12 | $6.19 | 0.16 | 47 billion | 56 minutes | 9 times |
| 16 | $4.73 | 0.14 | 64 billion | 41 minutes | 12 times |
| 24 | $3.27 | 0.11 | 98 billion | 27 minutes | 18 times |
| 32 | $3.27 | 0.10 (too little) | 132 billion | 20 minutes | 25 times |
| 64 | $3.27 | 0.06 (too little) | 269 billion | 10 minutes | 49 times |

- **신호:** 층마다 같은 기둥에 전하가 붙어 0과 1의 차이가 준다. 24층은 겨우 되고 32층은 안 된다.
- **안 고른 칸을 끊으면** 층이 늘어도 신호가 안 준다. 나쁜 가정 $/GB: 스위치 값 없이 24층 2.67, 64층 1.21. **칸마다 막 스위치를 다는 값을 넣으면** 24층 2.72, 64층 **1.27**(칸 넓이 2배, 층값 1.5배, 둘 다 [E]). 조금만 느는 까닭은 밑의 기둥 트랜지스터가 이미 칸보다 넓어서다. 스위치를 밑의 실리콘에 칸마다 만들어야 하면 층을 쌓는 이득이 거의 없다.
- **64층, 스위치 포함, 나쁜 가정:** 값은 네 쓰임 모두 4,096명까지 안 진다. 전기는 짧은 대화가 1,024명에서 거의 비긴다. 24층이면 짧은 대화 + 긴 질문 읽기가 값에서 2,048명부터 진다. 조건이지 우리 값이 아니다.
- [축전기 64개를 한 트랜지스터에 단 것](https://www.osti.gov/pages/biblio/3029551-towards-scalable-integration-nc-feram-hundreds-layer-stacking)은 만들어졌고 64개 모두 0과 1이 갈렸다(원문 읽음). 그런데 쌓은 것이 아니라 옆으로 놓은 것이고, 끊는 저항이 1조 옴 이상이어야 한다.
- **옆 칸 흔들림:** 쓰는 전압의 1/3로 100만 번에 전하 6.5% 손해([원문](https://arxiv.org/abs/2604.15131), 읽음). 우리는 5년에 980억 번. 27분마다 다시 쓰면 잰 범위 안이고 수명은 거의 안 쓴다. 그 약한 펄스 자체로 닳는지는 모른다.
- **구멍:** 폭의 18배. 오늘 낸드보다 얕다.
- **만들어진 것:** 세로 기둥 하나에 축전기 [3층](https://pure.psu.edu/en/publications/first-demonstration-of-vertical-2t-nc-feram-hybrid-cell-and-its-s/), 다른 강유전체 소자 [4층](https://advanced.onlinelibrary.wiley.com/doi/10.1002/aelm.202400438) (둘 다 검색 요약). 차례로 쌓은 32 Gb 칩은 2층. 8층 강유전체 다이오드는 그림 설명만 보였고 원문이 사람 확인 화면에 막혀 못 읽었다.
- **가르는 실험:** 24층 기둥 하나. 한 층을 100억 번 읽고, 100만 번마다 전부 다시 쓴다. 맨 위와 맨 아래 층이 0.1 V 이상이면 합격.

## 긴 질문: 왜 졌나, 그리고 기계 둘로 나누기 (2026-12-31)
`model/twojobs.py`, `results/twojobs.txt`. 하한의 항: 낱말마다의 곱셈. 나눠도 이 항은 안 바뀌고 가중치 한 벌이 더 든다.

**128명에서 진 이유는 비교가 불공평해서였다.** 칩이 더 많이 들어서도, 쉬는 시간이 많아서도, 붙이는 값($6~114) 때문도 아니다. HBM은 싼 28 nm를 골랐고 우리는 5 nm로 묶여 있었다.
| 128 people, short talks, 14 words read for each written | Memory | Processors | Gluing | Flash for conversations at rest | Cost of making | Watts | Making and 5 years of electricity |
|---|---|---|---|---|---|---|---|
| Ours, 5 nm (as it was counted) | $53 / 804 | $1,305 / 3,371 | $6 / 37 | $624 / 2,750 | **$1,988 / 6,963** | 2,957 / 6,141 | $11,320 / 44,644 |
| Ours, 28 nm | $53 / 804 | $799 / 1,836 | $19 / 115 | $624 / 2,750 | **$1,494 / 5,505** | 6,408 / 13,054 | $21,715 / 85,610 |
| HBM, 5 nm | $1,246 / 1,754 | $1,369 / 3,513 | - | $624 / 2,750 | **$3,239 / 8,018** | 3,428 / 6,435 | $14,058 / 47,502 |
| HBM, 28 nm (the one that beat us) | $1,246 / 1,754 | $808 / 1,848 | - | $624 / 2,750 | **$2,678 / 6,353** | 6,881 / 13,453 | $24,392 / 88,901 |

| Use | What is allowed | Loses on cost of making | Loses on electricity | Loses on making and 5 years of electricity |
|---|---|---|---|---|
| Short talks, 8K | Before: ours held to 5 nm, HBM free to choose | not up to 4,096 / by 512 | not up to 4,096 / not up to 4,096 | not up to 4,096 / by 1,024 |
| Short talks, 8K | Both free to choose 28 or 5 nm | not up to 4,096 / by 1,024 | not up to 4,096 / not up to 4,096 | not up to 4,096 / by 1,024 |
| Long talks, 128K | Before: ours held to 5 nm, HBM free to choose | not up to 4,096 / by 64 | not up to 4,096 / not up to 4,096 | not up to 4,096 / not up to 4,096 |
| Long talks, 128K | Both free to choose 28 or 5 nm | not up to 4,096 / by 128 | not up to 4,096 / not up to 4,096 | not up to 4,096 / not up to 4,096 |
| Short talks, and 14 new words read for each word written | Before: ours held to 5 nm, HBM free to choose | by 512 / by 128 | not up to 4,096 / not up to 4,096 | not up to 4,096 / not up to 4,096 |
| Short talks, and 14 new words read for each word written | Both free to choose 28 or 5 nm | not up to 4,096 / by 512 | not up to 4,096 / not up to 4,096 | not up to 4,096 / not up to 4,096 |
| Short talks, and 14 new words read for each word written | Both may also split reading from writing | not up to 4,096 / by 512 | not up to 4,096 / not up to 4,096 | not up to 4,096 / not up to 4,096 |
| Long talks, and 14 new words read for each word written | Before: ours held to 5 nm, HBM free to choose | not up to 4,096 / by 64 | not up to 4,096 / not up to 4,096 | not up to 4,096 / not up to 4,096 |
| Long talks, and 14 new words read for each word written | Both free to choose 28 or 5 nm | not up to 4,096 / by 64 | not up to 4,096 / not up to 4,096 | not up to 4,096 / not up to 4,096 |
| Long talks, and 14 new words read for each word written | Both may also split reading from writing | not up to 4,096 / by 64 | not up to 4,096 / not up to 4,096 | not up to 4,096 / not up to 4,096 |

**나누기는 도움이 안 된다.** 가중치 한 벌과 선이 더해지기만 한다. HBM의 읽는 기계에는 더 싼 DDR5를 쓰게 해줬다. 넘기는 대화는 128명에 4 GB/s로 적다. 넣은 가정: 질문을 0.37초씩 모아 읽는다 [E]. 안 넣은 것: 긴 질문이 답을 막는 것을 없애는 이득(양쪽 다).
| Use | People | Memory of the machine | One machine | Two machines | Of it: second copy of the weights | Words sent over, GB a second |
|---|---|---|---|---|---|---|
| Short talks, and 14 new words read for each word written | 128 | Ours | $1,988 / $6,963 | $2,075 / $7,289 | $24 / $158 | 4 / 4 |
| Short talks, and 14 new words read for each word written | 128 | HBM | $3,239 / $8,018 | $3,506 / $8,385 | $206 / $206 | 4 / 4 |
| Short talks, and 14 new words read for each word written | 1,024 | Ours | $15,572 / $53,441 | $15,655 / $53,768 | $24 / $158 | 29 / 29 |
| Short talks, and 14 new words read for each word written | 1,024 | HBM | $17,923 / $52,488 | $18,190 / $52,864 | $206 / $206 | 29 / 29 |
| Long talks, and 14 new words read for each word written | 128 | Ours | $3,150 / $15,499 | $3,234 / $15,826 | $24 / $158 | 4 / 4 |
| Long talks, and 14 new words read for each word written | 128 | HBM | $6,796 / $14,675 | $7,066 / $15,043 | $206 / $206 | 4 / 4 |
| Long talks, and 14 new words read for each word written | 1,024 | Ours | $24,867 / $121,722 | $24,954 / $122,040 | $24 / $158 | 29 / 29 |
| Long talks, and 14 new words read for each word written | 1,024 | HBM | $46,777 / $105,594 | $47,047 / $105,962 | $206 / $206 | 29 / 29 |

**데이터센터는 여기서 마무리.** 좋은 가정은 4,096명까지 이기고, 나쁜 가정은 쓰임에 따라 64~1,024명부터 값에서 진다. 다시 여는 조건: 층이 많은 강유전체 메모리를 잰 값.

## 웨이퍼가 얼마나 풀리나 (물량만, 값 예측 아님)
AI 추론이 HBM을 하나도 안 쓸 때. HBM 몫은 TrendForce(2026년 22%, 2027년 30%는 전망). HBM을 추론과 학습으로 나눈 자료는 **못 찾아서** AI 계산의 추론 몫(38~67%)과 같다고 가정했다.
| 추론의 몫 | 2026년: 풀리는 웨이퍼 | 보통 D램 증가 | 2027년 전망: 풀리는 웨이퍼 | 보통 D램 증가 |
|---|---|---|---|---|
| 38% | 8.4% | 10.7% (3.9 EB) | 11.4% | 16.3% |
| 50% | 11.0% | 14.1% (5.1 EB) | 15.0% | 21.4% |
| 67% | 14.7% | 18.9% (6.9 EB) | 20.1% | 28.7% |

EB는 2026년 전체 D램 40 EB(TrendForce 2025년 12월 추정)에서. 풀린 줄이 전부 보통 D램을 같은 수율로 찍는다고 봤다. AI 서버의 보통 D램은 안 셌다.

## 학습은 D램이 남는다
학습은 모든 숫자를 계속 고쳐 쓴다. 가중치를 한 번만 쓰는 칸은 못 하고, 저항 칸과 낸드는 쓰기 수명이 모자라고 느리다. **지금 설계로 학습의 D램은 못 뺀다.** 위 표에서도 학습 몫은 뺐다.

출처: [InferenceMAX](https://inferencex.semianalysis.com/compare/deepseek-r1-gb200-vs-h200), [TrendForce HBM 몫](https://finance.biggo.com/news/R2qLh54BYH_ypPqOvy4R), [TrendForce 40 EB](https://www.trendforce.com/news/2025/12/26/news-ai-reportedly-to-consume-20-of-global-dram-wafer-capacity-in-2026), [Deloitte 추론 몫](https://www.deloitte.com/us/en/insights/industry/technology/technology-media-and-telecom-predictions/2026/compute-power-ai.html), [60억 요청 보고](https://www.positioniseverything.net/what-six-billion-llm-requests-reveal-about-a-year-of-production-serving/), [UCIe](https://www.wevolver.com/article/ucie-how-the-universal-chiplet-interconnect-express-standard-works), [웨이퍼 값](https://www.trendforce.com/news/2025/10/08/news-tsmc-2nm-reportedly-up-10-20-far-below-rumored-50-3-7nm-to-rise-single-digit-in-2026/), [Rubin](https://www.tomshardware.com/tech-industry/semiconductors/nvidia-enterprise-roadmap-rubin-rubin-ultra-feynman-and-silicon-photonics)
