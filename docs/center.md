# 데이터센터: 여러 명이 같이 쓸 때 (2026-12-31)
**하한의 어느 항: 계산 회로의 전기와 넓이(공정을 바꾼다). 대화 자리는 사람 수만큼 늘고 나눠 낼 수 없다.** 전부 계산값, 만든 것 없음, 좋은 / 나쁜 가정. `model/dc.py`, 모든 숫자 `results/dc.txt`. 혼자 쓰는 28 nm 기계와는 다른 설계다.

**목적:** AI에서 D램을 빼면 그 웨이퍼가 보통 램으로 돌아갈 수 있다. D램을 제일 많이 쓰는 곳은 데이터센터다.

## 고침 (같은 날)
처음 올린 표는 **대화 칸의 쓰기 수명을 안 셌다.** 나쁜 가정의 저항 칸(1만 번)은 쉬지 않고 쓰면 1년을 못 버틴다. 넣고 나니 "어느 크기든 1달러당 이긴다"는 나쁜 가정에서 틀렸다.

## 답
- **전기:** 5 nm 계산 칩을 메모리 위에 붙이면 50토큰에서 4,096명까지 HBM에 안 진다.
- **값:** 좋은 가정은 4,096명까지 안 진다. 단 짧은 대화에 새 글 14배를 읽으면 1,024명부터 진다. **나쁜 가정은 긴 대화 64명, 짧은 대화 384명부터 진다.** 대화 자리 값 때문이다.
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
| Short talks, 8K | Ours, all at 28 nm | 1,337 / 2,747 | 27 / 612 | 8 / 49 | 32 / 163 | 1,404 / 3,571 | $297 / $3,324 | $29 / $1,829 |
| Short talks, 8K | HBM with 5 nm | 614 / 1,260 | 624 / 705 | with the weights | 2 / 58 | 1,239 / 2,024 | $2,329 / $3,766 | - |
| Long talks, 128K | Ours, all at 28 nm | 2,419 / 4,970 | 56 / 612 | 45 / 184 | 13 / 228 | 2,533 / 5,994 | $922 / $31,147 | $472 / $29,076 |
| Long talks, 128K | HBM with 5 nm | 1,110 / 2,280 | 2,088 / 2,181 | with the weights | 11 / 202 | 3,208 / 4,663 | $15,498 / $22,932 | - |

**계산기가 1등**(94~95 / 77~83%). 나쁜 가정에서는 값에 두 번째 이유가 있다: 대화 자리.

## 세 구조, 1달러당 초당 토큰 (굵은 것: HBM보다 많음)
| Use | People | All at 28 nm, as it was | **a.** Processor glued on the memory | **b.** Processor beside it | **c.** Processor cards on cables | Flash | HBM, the better of 28 and 5 nm |
|---|---|---|---|---|---|---|---|
| Short talks, 8K | 1 | **1.2** / **0.29** | **1.7** / **0.28** | **0.74** / **0.24** | **0.33** / **0.10** | **0.57** / **0.20** | 0.04 / 0.03 |
| Short talks, 8K | 8 | **8.3** / **1.1** | **7.5** / **1.0** | **5.0** / **0.75** | **1.1** / 0.24 | **2.5** / **0.71** | 0.35 / 0.25 |
| Short talks, 8K | 64 | **40** / **4.1** | **31** / **3.8** | **23** / **2.8** | **3.1** / 0.82 | **6.3** / 1.6 | 2.5 / 1.7 |
| Short talks, 8K | 256 | **62** / **5.8** | **47** / **5.6** | **42** / **5.0** | **10** / 2.2 | **7.6** / 2.0 | 7.3 / 4.9 |
| Short talks, 8K | 384 | **65** / 5.8 | **49** / 5.8 | **44** / 5.6 | **14** / 2.7 | 7.4 / 2.0 | 8.8 / 5.9 |
| Short talks, 8K | 1,024 | **70** / 6.4 | **53** / 6.1 | **50** / 6.3 | **23** / 3.9 | 6.7 / 1.8 | 13 / 8.6 |
| Short talks, 8K | 4,096 | **74** / 6.7 | **55** / 6.5 | **53** / 6.8 | **34** / 4.8 | 6.3 / 1.7 | 17 / 11 |
| Long talks, 128K | 1 | **1.1** / **0.21** | **1.6** / **0.20** | **0.72** / **0.18** | **0.33** / **0.09** | **0.52** / **0.17** | 0.04 / 0.03 |
| Long talks, 128K | 8 | **6.5** / **0.42** | **5.9** / **0.41** | **4.3** / **0.36** | **1.0** / 0.18 | **1.9** / **0.50** | 0.29 / 0.20 |
| Long talks, 128K | 64 | **14** / 0.59 | **14** / 0.58 | **13** / 0.55 | **3.0** / 0.37 | **3.6** / **0.85** | 0.94 / 0.66 |
| Long talks, 128K | 256 | **21** / 0.61 | **17** / 0.61 | **18** / 0.61 | **7.7** / 0.53 | **4.3** / **1.0** | 1.2 / 0.86 |
| Long talks, 128K | 384 | **21** / 0.62 | **17** / 0.61 | **18** / 0.61 | **9.6** / 0.55 | **4.5** / **1.0** | 1.3 / 0.89 |
| Long talks, 128K | 1,024 | **21** / 0.62 | **18** / 0.62 | **19** / 0.62 | **13** / 0.59 | **4.2** / **1.0** | 1.3 / 0.94 |
| Long talks, 128K | 4,096 | **22** / 0.62 | **18** / 0.62 | **20** / 0.63 | **16** / 0.60 | **4.2** / **1.0** | 1.4 / 1.0 |
| Short talks, and 14 new words read for each word written | 1 | **1.0** / **0.26** | **1.3** / **0.25** | **0.65** / **0.21** | **0.31** / **0.10** | **0.48** / **0.17** | 0.04 / 0.03 |
| Short talks, and 14 new words read for each word written | 8 | **4.3** / **0.81** | **3.1** / **0.69** | **2.6** / **0.56** | **0.88** / 0.21 | **1.4** / **0.43** | 0.34 / 0.23 |
| Short talks, and 14 new words read for each word written | 64 | **7.2** / **1.8** | **4.5** / **1.3** | **4.1** / **1.2** | **2.0** / 0.59 | **2.0** / 0.58 | 1.9 / 1.2 |
| Short talks, and 14 new words read for each word written | 256 | **7.4** / 2.0 | **4.8** / 1.5 | **4.4** / 1.5 | 3.5 / 1.1 | 2.1 / 0.61 | 4.0 / 2.2 |
| Short talks, and 14 new words read for each word written | 384 | **7.4** / 2.1 | **4.8** / 1.5 | **4.4** / 1.5 | 3.8 / 1.2 | 2.1 / 0.61 | 4.4 / 2.3 |
| Short talks, and 14 new words read for each word written | 1,024 | **7.6** / 2.1 | 4.8 / 1.5 | 4.5 / 1.6 | 4.1 / 1.3 | 2.0 / 0.61 | 5.3 / 2.7 |
| Short talks, and 14 new words read for each word written | 4,096 | **7.7** / 1.8 | 4.8 / 1.6 | 4.5 / 1.6 | 4.2 / 1.3 | 2.0 / 0.60 | 5.8 / 2.8 |
| Long talks, and 14 new words read for each word written | 1 | **0.89** / **0.19** | **1.0** / **0.17** | **0.58** / **0.15** | **0.30** / **0.08** | **0.42** / **0.14** | 0.04 / 0.03 |
| Long talks, and 14 new words read for each word written | 8 | **2.9** / **0.40** | **2.0** / **0.30** | **1.8** / **0.28** | **0.77** / 0.15 | **1.0** / **0.31** | 0.27 / 0.19 |
| Long talks, and 14 new words read for each word written | 64 | **3.8** / 0.45 | **2.4** / 0.39 | **2.2** / 0.38 | **1.5** / 0.28 | **1.3** / 0.39 | 0.78 / 0.50 |
| Long talks, and 14 new words read for each word written | 256 | **3.8** / 0.46 | **2.5** / 0.40 | **2.3** / 0.40 | **2.1** / 0.36 | **1.4** / 0.41 | 1.0 / 0.61 |
| Long talks, and 14 new words read for each word written | 384 | **3.9** / 0.46 | **2.5** / 0.40 | **2.3** / 0.40 | **2.1** / 0.36 | **1.4** / 0.41 | 1.0 / 0.63 |
| Long talks, and 14 new words read for each word written | 1,024 | **3.9** / 0.46 | **2.5** / 0.40 | **2.4** / 0.41 | **2.2** / 0.37 | **1.4** / 0.41 | 1.1 / 0.65 |
| Long talks, and 14 new words read for each word written | 4,096 | **3.9** / 0.42 | **2.5** / 0.40 | **2.4** / 0.41 | **2.3** / 0.37 | **1.4** / 0.41 | 1.1 / 0.66 |

## 1 W당 초당 토큰
| Use | People | All at 28 nm, as it was | **a.** Processor glued on the memory | **b.** Processor beside it | **c.** Processor cards on cables | Flash | HBM, the better of 28 and 5 nm |
|---|---|---|---|---|---|---|---|
| Short talks, 8K | 1 | **8.3** / **2.5** | **6.0** / **3.1** | **6.8** / **2.2** | **1.5** / **0.62** | **1.0** / 0.25 | 0.40 / 0.38 |
| Short talks, 8K | 8 | **10** / **4.2** | **17** / **6.3** | **11** / **4.7** | **2.8** / 1.2 | **3.0** / 0.87 | 1.7 / 1.4 |
| Short talks, 8K | 64 | **13** / **4.9** | **24** / **8.1** | **19** / **8.4** | **7.2** / 3.1 | 5.3 / 1.6 | 5.6 / 4.5 |
| Short talks, 8K | 256 | **14** / 5.4 | **29** / **10** | **25** / **11** | **16** / 6.1 | 5.8 / 1.8 | 13 / 8.6 |
| Short talks, 8K | 384 | 14 / 5.4 | **29** / **11** | **26** / **11** | **18** / 6.8 | 5.9 / 1.8 | 15 / 9.5 |
| Short talks, 8K | 1,024 | 14 / 5.6 | **30** / **11** | **28** / **12** | **22** / 7.4 | 6.0 / 1.7 | 20 / 11 |
| Short talks, 8K | 4,096 | 14 / 5.7 | **30** / **12** | **28** / **10** | **25** / 5.6 | 5.9 / 1.4 | 23 / 9.6 |
| Long talks, 128K | 1 | **5.6** / **1.9** | **5.2** / **2.6** | **4.9** / **1.7** | **1.4** / **0.57** | **0.93** / 0.24 | 0.39 / 0.37 |
| Long talks, 128K | 8 | **6.5** / **2.8** | **12** / **4.6** | **6.6** / **3.0** | **2.4** / 1.0 | **2.4** / 0.71 | 1.4 / 1.2 |
| Long talks, 128K | 64 | **7.5** / **3.0** | **15** / **5.4** | **9.0** / **4.1** | **5.0** / 2.2 | **3.6** / 1.1 | 3.6 / 2.8 |
| Long talks, 128K | 256 | **7.6** / 3.2 | **16** / **6.3** | **10** / **4.7** | **8.2** / 3.5 | 3.9 / 1.2 | 5.6 / 4.0 |
| Long talks, 128K | 384 | **7.6** / 3.2 | **16** / **6.5** | **10** / **4.8** | **8.8** / 3.7 | 3.9 / 1.2 | 6.0 / 4.1 |
| Long talks, 128K | 1,024 | **7.6** / 3.2 | **16** / **6.6** | **11** / **4.8** | **9.7** / 3.9 | 3.9 / 1.2 | 6.5 / 4.1 |
| Long talks, 128K | 4,096 | **7.6** / **3.2** | **16** / **6.8** | **11** / **4.5** | **10** / **3.3** | 3.9 / 1.0 | 6.7 / 3.2 |
| Short talks, and 14 new words read for each word written | 1 | **1.0** / **0.44** | **1.7** / **0.86** | **1.7** / **0.77** | **0.92** / **0.40** | **0.69** / 0.21 | 0.34 / 0.29 |
| Short talks, and 14 new words read for each word written | 8 | **1.0** / 0.48 | **2.1** / **1.0** | **1.9** / **0.94** | **1.3** / 0.59 | **1.3** / 0.50 | 1.0 / 0.65 |
| Short talks, and 14 new words read for each word written | 64 | 1.0 / 0.48 | **2.1** / **1.0** | **2.1** / **1.0** | **1.8** / 0.85 | 1.6 / 0.68 | 1.7 / 0.93 |
| Short talks, and 14 new words read for each word written | 256 | 1.0 / 0.48 | **2.2** / **1.1** | **2.2** / **1.1** | **2.0** / 1.0 | 1.7 / 0.70 | 2.0 / 1.0 |
| Short talks, and 14 new words read for each word written | 384 | 1.0 / 0.48 | **2.2** / **1.1** | **2.2** / **1.0** | **2.1** / 1.0 | 1.7 / 0.69 | 2.0 / 1.0 |
| Short talks, and 14 new words read for each word written | 1,024 | 1.0 / 0.48 | **2.2** / **1.1** | **2.2** / **1.0** | **2.1** / 1.0 | 1.7 / 0.67 | 2.1 / 1.0 |
| Short talks, and 14 new words read for each word written | 4,096 | 1.0 / 0.47 | **2.2** / **1.1** | **2.1** / **0.85** | **2.1** / 0.84 | 1.7 / 0.55 | 2.1 / 0.84 |
| Long talks, and 14 new words read for each word written | 1 | **0.54** / **0.26** | **1.0** / **0.52** | **1.0** / **0.47** | **0.67** / **0.30** | **0.54** / 0.18 | 0.30 / 0.24 |
| Long talks, and 14 new words read for each word written | 8 | 0.55 / 0.26 | **1.2** / **0.57** | **1.1** / **0.53** | **0.84** / 0.40 | **0.84** / 0.34 | 0.68 / 0.42 |
| Long talks, and 14 new words read for each word written | 64 | 0.55 / 0.27 | **1.2** / **0.58** | **1.1** / **0.56** | **1.0** / 0.50 | **1.0** / 0.41 | 1.0 / 0.53 |
| Long talks, and 14 new words read for each word written | 256 | 0.55 / 0.27 | **1.2** / **0.59** | **1.2** / **0.56** | **1.1** / 0.55 | 1.0 / 0.42 | 1.1 / 0.55 |
| Long talks, and 14 new words read for each word written | 384 | 0.55 / 0.27 | **1.2** / **0.59** | **1.2** / **0.56** | **1.1** / 0.55 | 1.0 / 0.41 | 1.1 / 0.55 |
| Long talks, and 14 new words read for each word written | 1,024 | 0.55 / 0.27 | **1.2** / **0.59** | **1.2** / **0.54** | **1.1** / **0.53** | 1.0 / 0.40 | 1.1 / 0.53 |
| Long talks, and 14 new words read for each word written | 4,096 | 0.55 / 0.26 | **1.2** / **0.59** | **1.1** / **0.46** | **1.1** / **0.46** | 1.0 / 0.33 | 1.1 / 0.45 |

- **a가 제일 낫다.** b는 비슷하고 계산기의 열이 칸에서 떨어진다. 384명, 8K에서 오가는 양은 9.4 / 11 TB/s, 그 전기는 41 / 98 W.
- c는 선과 카드 값 때문에 사람이 적으면 비싸다. 모든 카드에 모든 가중치를 보내는 것은 선이 못 견뎌서, 카드마다 모델의 일부를 맡는다.

## 한 사람 속도별 (a, 5 nm)
| Words a second for each person | Use | Loses on words for $1 | Loses on words for 1 W | Loses on making and 5 years of electricity |
|---|---|---|---|---|
| 20 | Short talks, 8K | not up to 4,096 / by 1,024 | not up to 4,096 / not up to 4,096 | not up to 4,096 / not up to 4,096 |
| 20 | Long talks, 128K | not up to 4,096 / not up to 4,096 | not up to 4,096 / not up to 4,096 | not up to 4,096 / not up to 4,096 |
| 50 | Short talks, 8K | not up to 4,096 / by 384 | not up to 4,096 / not up to 4,096 | not up to 4,096 / by 1,024 |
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

혼자 쓰는 기계의 $139(대화는 저항 칸)도 나쁜 가정이면 하루 약 70만 토큰까지만 5년 간다. 한 사람이면 충분하다.

## 가장 약한 것
- 가중치 칸을 5년에 약 42억 번 읽는다. 그만큼 읽은 시험은 못 찾았다.
- 이런 메모리에 계산 칩을 붙인 것을 못 찾았다. 붙이는 값과 0.6 W/mm²의 열이 칸에 주는 영향은 추정.
- 모델을 바꾸면 한 번 쓰는 칸은 새로 사야 한다. 그 값은 안 넣었다.

## 대화 자리, 도움을 다 넣고 (2026-12-31)
`model/people.py`, `results/people.txt`. 하한의 항: 사람마다 꼭 담아야 하는 비트. **결론: 나쁜 가정은 안 고쳐진다.** 짧은 대화가 384명에서 512명으로 밀리고 긴 대화는 64명 그대로다. HBM도 똑같이 도움을 받기 때문이다. 짧은 대화는 1,024명부터 전기도 진다.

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
| As before: just the people being answered | $391 / $3,310 | $2,176 / $3,277 | $1,100 / $31,393 | $14,975 / $21,477 | not up to 4,096 / by 384 | not up to 4,096 / by 64 |
| All open conversations in the fast memory | $565 / $56,451 | $7,138 / $38,063 | $2,435 / $296,815 | $94,781 / $580,031 | not up to 4,096 / by 32 | not up to 4,096 / not up to 4,096 |
| Those at rest in ordinary flash | $638 / $4,772 | $2,543 / $4,518 | $3,804 / $48,225 | $19,598 / $36,160 | not up to 4,096 / by 384 | not up to 4,096 / by 64 |
| and one copy of the part that is the same | $600 / $4,315 | $2,385 / $4,196 | $3,357 / $41,805 | $16,990 / $31,365 | not up to 4,096 / by 384 | not up to 4,096 / by 64 |
| **and 8 bits a number, not 16** | $504 / $3,222 | $1,939 / $3,318 | $2,266 / $26,028 | $10,750 / $19,719 | not up to 4,096 / by 512 | not up to 4,096 / by 64 |
| and just keys and lately used words in the fast memory | $504 / $3,222 | $1,939 / $3,318 | $2,266 / $26,028 | $5,609 / $19,719 | not up to 4,096 / by 512 | not up to 4,096 / by 64 |
| Not shown on this model: 4 bits | $440 / $2,572 | $1,635 / $2,740 | $1,586 / $16,197 | $6,957 / $12,577 | not up to 4,096 / by 512 | not up to 4,096 / by 128 |

- 쉬는 대화: 보통 낸드(1비트와 3비트 중 싼 쪽). 128K를 불러오는 데 14~21 ms(기다리는 사람이 없을 때). 낸드 칩 수는 쓰기 수명이 정한다. 불러올 때마다 빠른 칸을 다시 쓰므로 저항 칸은 못 견딘다.
- 도구가 도는 동안 붙들고 있는 몫 1.15 / 1.22배를 넣었다.
- 같은 앞부분 14%: 위 기록의 시스템 지시문 몫. 모두에게 같다는 것은 [E]. 같은 문서를 나눠 쓰는 측정은 못 찾았다.
- 8비트: [V3.1에서 잼](https://arxiv.org/abs/2602.10718). 대부분 2점 안, 제일 큰 손해는 AIME-25의 87.92 -> 85.42. V3.2와 긴 글은 안 쟀다.
- 4비트: [작은 모델 넷에서만 잼](https://arxiv.org/abs/2609.36760) 0.1~2.3점 손해. 결론에 안 넣었다.

### 몇 명부터 지나 (8비트까지 넣고)
| Use | Loses on cost, before | Now | Loses on electricity, before | Now |
|---|---|---|---|---|
| Short talks, 8K | not up to 4,096 / by 384 | not up to 4,096 / by 512 | not up to 4,096 / not up to 4,096 | not up to 4,096 / by 1,024 |
| Long talks, 128K | not up to 4,096 / by 64 | not up to 4,096 / by 64 | not up to 4,096 / not up to 4,096 | not up to 4,096 / not up to 4,096 |
| Short talks, and 14 new words read for each word written | by 1,024 / by 128 | by 512 / by 128 | not up to 4,096 / not up to 4,096 | not up to 4,096 / not up to 4,096 |
| Long talks, and 14 new words read for each word written | not up to 4,096 / by 32 | not up to 4,096 / by 64 | not up to 4,096 / not up to 4,096 | not up to 4,096 / not up to 4,096 |

### 비기려면 (조건이지 우리 값이 아니다)
| Layers, poor case | $ for 1 GB | Our machine, long talks, 384 people | Loses on cost, short | Loses on cost, long |
|---|---|---|---|---|
| 8 | $7.41 | $26,028 | by 512 | by 64 |
| 12 | $6.19 | $23,009 | by 512 | by 128 |
| 16 | $4.73 | $19,400 | by 1,024 | by 512 |
| 24 | $3.27 | $15,797 | by 1,024 | not up to 4,096 |
| 32 | $3.27 | $15,797 | by 1,024 | not up to 4,096 |
| 64 | $3.27 | $15,797 | by 1,024 | not up to 4,096 |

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
- **64층, 스위치 포함, 나쁜 가정에서 HBM에 지기 시작하는 사람 수(값):** 짧은 대화 4,096명, 긴 대화 안 짐, 짧은 대화 + 긴 질문 읽기 128명, 긴 대화 + 긴 질문 읽기 안 짐(4,096명까지). **셋 다 이기는 것은 아니다.** 조건이지 우리 값이 아니다.
- [축전기 64개를 한 트랜지스터에 단 것](https://www.osti.gov/pages/biblio/3029551-towards-scalable-integration-nc-feram-hundreds-layer-stacking)은 만들어졌고 64개 모두 0과 1이 갈렸다(원문 읽음). 그런데 쌓은 것이 아니라 옆으로 놓은 것이고, 끊는 저항이 1조 옴 이상이어야 한다.
- **옆 칸 흔들림:** 쓰는 전압의 1/3로 100만 번에 전하 6.5% 손해([원문](https://arxiv.org/abs/2604.15131), 읽음). 우리는 5년에 980억 번. 27분마다 다시 쓰면 잰 범위 안이고 수명은 거의 안 쓴다. 그 약한 펄스 자체로 닳는지는 모른다.
- **구멍:** 폭의 18배. 오늘 낸드보다 얕다.
- **만들어진 것:** 세로 기둥 하나에 축전기 [3층](https://pure.psu.edu/en/publications/first-demonstration-of-vertical-2t-nc-feram-hybrid-cell-and-its-s/), 다른 강유전체 소자 [4층](https://advanced.onlinelibrary.wiley.com/doi/10.1002/aelm.202400438) (둘 다 검색 요약). 차례로 쌓은 32 Gb 칩은 2층. 8층 강유전체 다이오드는 그림 설명만 보였고 원문이 사람 확인 화면에 막혀 못 읽었다.
- **가르는 실험:** 24층 기둥 하나. 한 층을 100억 번 읽고, 100만 번마다 전부 다시 쓴다. 맨 위와 맨 아래 층이 0.1 V 이상이면 합격.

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
