# Floors for memory, and a memory without DRAM
Calculations and proofs behind https://yoonsulee.org/memory

**Read this before you use a number.**
- **January 1, 2027: our new memory at 250 words a second cannot be made the way we wrote it, and its cost is being counted again.** We asked for a review whose single task was to find reasons why it would fail. It found no law of physics against it, but these do not fit together. **Heat:** the silicon diodes whose currents we use were made at 600 C or more, and the film switches and copper lines cannot take that. **Voltage:** with plain assumptions we read at 1.5 V, and a film that stands this for five years needs about 4.5 V to write, not the 3 to 4 V we planned. **Lots:** in our simulation a line stayed on with a hundred times less current than such films were measured to need, so versions 17, 20 and 21 do not work as drawn. The cost we showed, $26 / $85, is also too low: about $28 / $101 once the cells on both sides of a line and the room for vertical wires are counted, and more after the repairs. The flash machine at 20 words a second is not touched.
- **Calculated, not built.** No chip has been made. Many inputs are our own estimates: in the programs `E` is an estimate, `S` was read in a source, `S2` in a second-hand report, `D` was worked out from one of these.
- **Our cost may be too low, by 2.7 to 4 times if one outside figure holds for us.** An analyst is reported to put HBF, a different product with similar flash chips, at $0.64 a gigabyte. Ours comes to $0.17 with good and $0.24 with plain assumptions; the whole memory for one person, without DRAM and with 160 layers of flash, to $54 and $75 with DeepSeek V3.2 (processor not included; with it $60 and $96). Answers at 3.6 bits a weight were not tested for this model. By our own split, most of the gap is stacking, base chip, packaging and test, which our flat design leaves out or makes cheaper. Nobody has shown that such a flat package works at this speed and cost. See `model/hbfsplit.py` and `model/package.py`.
- **The life of our design rests on an experiment that we have not found anywhere:** see `docs/experiment.md`.
- **Others were before us.** HyPAIC (SK hynix, arXiv 2611.04144) has the same structure: one person, a model of a trillion weights, weights in flash. FLINT, PACER, FlashAccel, HBFWeave and SSD-LLaMA also keep weights in flash. HBF itself comes from Sandisk and SK hynix. KVNAND (arXiv 2512.03608) keeps the conversation in flash, for models of up to 70 billion weights. The sources of the theory are at the end.
- **What we add:** the cost of making such a memory, counted piece by piece; its life in years from the wear by reading; a version without DRAM for a model of 671 billion weights; floors that follow from named assumptions, checked in Lean; and small programs in which anyone can change the numbers. We did not find these in the works above. That does not mean that nobody has done them.

A floor follows from named assumptions. It is not a law of nature and not a value that can be reached.

## Where does it end?
The model is DeepSeek V3.2, 303 GB, for one person. Cost of making, good / plain assumptions. Each row asks for less than the one above it. Nothing here was built, and a floor is not a value that can be reached. `model/endpage.py`.

| Layer | Cost | What stands in the way | How we know |
|---|---|---|---|
| HBM today, 250 words a second | $1,123 / $1,581 | nine stacks just to hold the model | counted, wafer cost guessed |
| Our flash machine, 20 words | $54 / $75 (middle $105; 9 of 10: $64 to $184; worst $301) | price of cells, circuits that read | counted, guessed |
| Our new memory today, 250 words | $26 / $85 (middle $90; 9 of 10: $56 to $154; worst $314) | layers and wafers, multipliers, line ends | counted, guessed |
| Design 1.0, the one we aim at | $14 / $59 (middle $61; 9 of 10: $39 to $98; worst $188) | four things nobody has confirmed | counted, guessed |
| The end of this way: any number of layers, all else free | $6.0 / $15 | each layer must be laid down and printed | proved (`lean/Floor.lean`) from a guessed price of a layer |
| Material alone, cells of today | $0.0032 / $0.0039 | atoms must be there | counted |
| The wall of physics | about a billionth of a dollar | a bit leaves by heat or through its wall | proved (`lean/OneWall.lean`, `lean/Tower.lean`) for a square wall |

**The far end, if every assumption is the good one:** $11 to $14. None of 10,000 draws came that low.

**Scoreboard** (`model/cross.py`, `docs/cross.md`): the goal is under $10 good and under $50 plain, making alone. Until January 1, 2027 it was $10 / $40. No design is under both. One was, on paper, at $9.1 / $48.3, and broke in our own two checks: $9.1 / $60.7 if the circuit that tells 0 from 1 does not shrink, and 32% of the draws under $50.

**What must be true:** a small fast circuit that tells 0 from 1, a film switch that holds 3 to 4 V, enough current in a very small cell, printed layers cheaper than exposed ones, and an oxide that stands five years of reading. What each costs if false: `model/design1.py`.

**Ways that did not work,** with reasons: `docs/third_chip.md` (ideas), `docs/rule.md` (weights made from a seed: at most a quarter of a bit for each weight, $1.7 / $2.8, `model/slackcost.py`), `docs/dense.md`, and the page.

**Electricity** stands beside the cost of making in `model/twice.py` and `model/twiceflash.py`: with five years of it the flash machine is $54 / $82 if a question is read in one go, $63 / $167 word by word.

**Counted again on January 1, 2027.** We now try every number of layers, not a few. That took our design today from $26 / $89 to $26 / $85. The way of counting changed; the design did not get better.

**Withdrawn on January 1, 2027: versions 18 and 22, waves of 2 lines.** We had let all layers share one starting switch. Then nothing tells which layer a cell is in, so the wiring cannot work. Counted right, version 22 costs $22.1 / $318.5 to make, not $11.0 / $44.7, and version 18 costs $33.3 / $244.2, not $11.6 / $54.8. Files in `results/` and `model/` that count these waves still hold the old numbers; they are being counted again.

**All versions, newest on top:** `docs/versions.md`, one card for each of 22 designs, closed and withdrawn ones too. All are designs on paper.

## Three experiments, one page each
`docs/exp_flash.md`, `docs/test_chip.md`, `docs/exp_film.md`: what to make, what to measure, when it passes, money and time.

`docs/experiment.md`: does a lower pass voltage make reads disturb 3D flash less? Our design depends on it and nobody we know of has measured it. `docs/test_chip.md`: one page for a small test chip of a memory written once. `model/own.py`: one person owning the whole machine against sharing one, electricity included. `docs/center.md` (Korean) and `model/dc.py`: many users at once against HBM. With a 5 nm processor glued on the memory at the good end it loses nowhere up to 4,096 users on paper, but at the plain end it loses on cost from 128 to 1,024 users, depending on the use, because of the place for the conversations. `docs/rram_pc.md` (Korean) and `model/rram_pc.py`: resistance memory for ordinary computers, calculated from counts of nine programs. Closed: $0.140 / 0.82 a gigabyte against a line of $0.068, with what would have to be measured to open it again.

## Design 1.0
`docs/design_1_0.md` (Korean, with pictures) and `model/design1.py`: what we have, the design we aim at ($14 / $59, middle $61, 9 of 10: $39 to $98, worst $188), and what must be true for it. It rests on four things nobody has confirmed, and it does not reach the goal.

## A third chip, from a new principle (January 1, 2027)
`docs/third_chip.md` (Korean, with a picture), `model/third.py`, `model/lots1.py` and `docs/wave_sim.md`: 31 ideas that each remove a piece of the cost, with the reason for each one that is closed. The one drawn in full lets lines draw lots and say their own name afterwards. On paper, with five years of electricity: middle $65.8 against $71.1 for the design we aimed at, 1.0% of the draws under $40 against 0.63%. The saving is gone if self-sorted lines cost as much as drawn ones. We found nobody who has shown it running. An earlier drawing, a wave through 64 lines, does not run as drawn in our own simulation; a wave of 2 lines does, but its cost was counted wrong and is withdrawn. The record is kept. Circuit simulation: `cc -O3 -o lots_t measure/wave/lots_t.c -lm`, then `python3 measure/wave/lots_scan.py ./lots_t`. `docs/rule.md` and `measure/pages/rule.py`: a test of how few bits of a model must be kept if the rest comes from a rule.

## Distance to the floor
    python3 share/distance.py          # DRAM, HBM, flash and our design
    python3 share/distance.py 0.05     # your memory: cost of making a gigabyte, $
    python3 share/distance.py --machine 75 --weights 0.671   # second ruler: $ for a trillion weights, one person, 20 words a second
One file, needs nothing but Python 3. The weakest number is `s`, the cost of one more layer. With twice the `s` the distance is half.

## Tables
    python3 make_tables.py check       # makes every table again and compares it with results/
    python3 make_tables.py             # writes them

## Proofs
    cd lean && lake exe cache get && lake build
Lean 4.36.0 with Mathlib. What is proved is "if the assumptions hold, then this follows".

| File | What it says |
|---|---|
| `Floor` | floors for cost, electricity, time and life from named assumptions |
| `Speed` | the cheapest memory for a wanted speed; line length, layers, cost against number made |
| `Tower` | a definition of memory; counting, errors, clearing, threshold, one wall |
| `OneWall` | height and thickness of a wall, volume, cost of material |
| `Wiring` | cells in a row, side by side, and short rows side by side, when some are dead |
| `Wave` | lines that carry their own names give back what was written in any order, and two read together are noticed; the same for a wave; how many models k bits can make |
| `Dead`, `RandomNames` | how much is left when the dead cells are known; names for wires connected at random |
| `SumCheck`, `SelfTest`, `Readback` | wrong answers that are always noticed |
| `Tiers`, `Layout` | what was written is read back across layers; often used data on short lines |

## Bad parts switched off, and two kinds of layers (January 1, 2027)
`model/salvage.py`, `model/mix.py`, `docs/salvage.md`, `docs/mix.md`. Switching off bad parts of a chip takes the nearest design to $11.9 / $47.7: under the plain line, above the good one, and 46.8% of 10,000 draws under $50. Two states where the model is read most and four elsewhere gives $10.1 / $50.4 and 43.1%. Neither reaches the goal. An earlier count of the second gave $9.95 / $49.1 and broke in our own check. Both rest on things nobody has confirmed. The scoreboard is now counted with every number of layers. `salvage.py again` and `mix.py again` check the point values; the 10,000 draws take minutes.

## A smaller circuit to tell 0 from 1: closed (January 1, 2027)
Drawn with two open sets of research rules (`model/drawn.py`, `docs/sense_drawn.svg`, `docs/sense.md`). About 61% to 87% of its area is left at 14 nm, and the design with four states needs 48% or less. A guess from drawings, not a measurement. Correcting each circuit once at power on does not help enough either.

## Goals that are not reached (January 1, 2027)
Good / plain assumptions, DeepSeek V3.2, memory alone. Calculated, never built. "Plain" was called "poor" until January 1, 2027; the Korean documents still say 나쁜 가정. It is not the worst case. When all numbers we do not know move at the same time (`docs/shake.md`, `docs/rescore.md`), the flash machine ($54 / $75) has its middle at $105, 9 of 10 draws between $64 and $184, the worst at $301. We chose the ranges, the shares are not chances, and designs that fail outright are not in them.
- Main goal: not flash, 250 words a second for one person, with package, test and multipliers, under $10 / under $50 (until January 1, 2027: $40): $26 / $85 on paper (middle $90; 9 of 10: $56 to $154; worst $314), cells written once, 64 lines to a circuit, one switch for each line (`model/ten.py`, `model/ends.py`, `model/leak.py`, `model/even.py`, `model/guesses.py`, `model/shake.py`, `model/rescore.py`, `model/dense.py`, `docs/ends.md`, `docs/dense.md`); $33 / $146 if the contents are printed in the plant, at a million machines (`model/printed.py`). Where the conversation lives: `model/talk.py`. A timetable for the multipliers, layers and line ends: `model/busy.py`. Starting cost: `model/firstcost.py`. A solar plant as anchor: `model/solar.py`.
- Flash at $30 / $50: the best point is $46 / $64 (middle $97; 9 of 10: $53 to $200; worst $356; 38% of the draws last under five years); $28 / $48 if four further steps are confirmed (`model/goal50.py`).
- Not flash, at the speed of HBM4 (18 TB/s), $30: $42 / $870 on paper (`model/endgame.py`). The cells were shown with four layers, in other devices.
- Not flash, 20 words a second, $1: the closest is a pressed film at $8.9 / $671, a range from a theory and not a design (`model/dollar.py`).

## Not ours
The height and thickness of the wall: Zhirnov, Cavin and Gammaitoni (2014). Heat of clearing: Landauer (1961). Two kinds of failure, series and parallel: Moore and Shannon (1956). That the cost of a bit flattens out with more layers is known from the makers of flash.

Apache License 2.0, see `LICENSE`. No files of others are included.
