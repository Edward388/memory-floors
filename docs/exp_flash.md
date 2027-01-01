# Experiment 1, one page: does a slightly lower voltage make 3D flash last twice as long while it is read?
January 1, 2027. Nobody here has done it. Background and the longer version: [experiment.md](experiment.md).

**Why.** Reading one layer of flash puts a "pass" voltage of about 6 V on all other layers and slowly disturbs them. Our machine (DeepSeek V3.2, one person, 20 words a second, $54 / $75 on paper, middle $105) reads the same cells for years. With plain assumptions it lasts 12 years if that voltage is 0.3 V lower, and 12% of our 10,000 draws last under five years. We found no measurement on 3D flash with 1 bit in a cell.

| What you need | Notes | Public price |
|---|---|---|
| 3 chips of 3D flash, bare package, that can also work with 1 bit in a cell | For example `MT29F1T08EELEEJ4` (176 layers, charge trap, like ours) or `MT29F512G08EEHAFJ4` (64 layers, floating gate). [A study with 50 chips](https://arxiv.org/abs/2605.05119) gave chips of these types raw commands, and they obeyed a shifted read level. Check the 1-bit mode in the data sheet | [$76.05](https://lcsc.com/product-detail/NAND-FLASH_Micron-Tech-MT29F1T08EELEEJ4-R-E_C19752520.html) and [$64.69](https://lcsc.com/product-detail/NAND-FLASH_Micron-Tech-MT29F512G08EEHAFJ4-3R-A_C19741034.html) for one, in a search extract; the second was out of stock |
| A board that sends raw commands | The same study built one from a BGA socket and a USB module, FT2232H. An SSD is not enough | module [$28](https://www.digikey.com/short/tth0bqft) to [$87](https://lcsc.com/product-detail/USB-Conversion-Modules_FTDI-FT2232H-MINI-MODULE_C17634560.html); socket and board: no price found |
| Hot plate, 25 and 70 C | | not looked up |

**Known parts: $222 to $315.** Socket, board, hot plate and wages are not in it.

**Steps**
1. Wear blocks with 0, 10,000 and 30,000 writes in 1-bit mode, three blocks each. Write random data, read once, count wrong bits.
2. Read **one layer** again and again. Its two neighbours feel about 0.4 V more than the far layers in 3D chips ([STRAW](https://arxiv.org/abs/2501.02517)). No special command is needed.
3. Stop after 10^4, 10^5, 10^6, 10^7 and 2 x 10^7 reads. Read each layer once and count wrong bits: in the neighbours, and in layers at least three away.
4. Keep one block that is never read, just as warm and as long. Take its wrong bits away.
5. Do it at 25 and 70 C.
6. If you can, also move the read level of the layer that is read, step by step. Its own cells then feel that level as a pass voltage ([Cai and others](https://arxiv.org/abs/1805.03283)). This gives the slope.

**Result.** g = reads until the far layers have a given number of added wrong bits / reads until the neighbours have as many. Use the blocks with 30,000 writes at 70 C.

| g | Meaning |
|---|---|
| **2.0 or more** | **Pass** (2.5 if the machine does not guess words ahead) |
| less | Fail: with plain assumptions the machine does not last five years |

**Time.** A trial on one chip: one day, one million reads. All of it: one to two weeks. 2 x 10^7 reads take 8 to 30 minutes at 25 to 90 us each.

**What it cannot show.** The maker may not raise the neighbours in 1-bit mode; then g is 1 and nothing is decided. Neighbours differ in other ways too. The true pass voltage needs a test mode of the maker.

**Send back:** chip, mode, heat, wear, reads, wrong bits of 0 and of 1, all layers. A failure is as useful as a success. Address at the bottom of [yoonsulee.org/memory](https://yoonsulee.org/memory).

**한국어 요약.** 파는 3D 낸드 칩 셋, 원래 명령을 보내는 보드, 열판. 한 층만 계속 읽고 바로 옆 층과 먼 층의 틀린 비트를 센다. 먼 층이 2배 이상 오래 가면 합격. 아는 부품값 $222~315, 하루면 맛보기, 전부 1~2주. 칩 값은 검색 발췌에서 봤다.
