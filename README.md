# Floors for memory, and a memory without DRAM
Calculations and proofs behind https://yoonsulee.org/memory

**Read this before you use a number.**
- **Calculated, not built.** No chip has been made. Many inputs are our own estimates: in the programs `E` is an estimate, `S` was read in a source, `S2` in a second-hand report, `D` was worked out from one of these.
- **Our cost may be too low, by 2.7 to 4 times if one outside figure holds for us.** An analyst is reported to put HBF, a different product with similar flash chips, at $0.64 a gigabyte. Ours comes to $0.17 with good and $0.24 with plain assumptions; the whole memory for one person, without DRAM and with 160 layers of flash, to $54 and $75 with DeepSeek V3.2 (processor not included; with it $60 and $96). Answers at 3.6 bits a weight were not tested for this model. By our own split, most of the gap is stacking, base chip, packaging and test, which our flat design leaves out or makes cheaper. Nobody has shown that such a flat package works at this speed and cost. See `model/hbfsplit.py` and `model/package.py`.
- **The life of our design rests on an experiment that we have not found anywhere:** see `docs/experiment.md`.
- **Others were before us.** HyPAIC (SK hynix, arXiv 2611.04144) has the same structure: one person, a model of a trillion weights, weights in flash. FLINT, PACER, FlashAccel, HBFWeave and SSD-LLaMA also keep weights in flash. HBF itself comes from Sandisk and SK hynix. KVNAND (arXiv 2512.03608) keeps the conversation in flash, for models of up to 70 billion weights. The sources of the theory are at the end.
- **What we add:** the cost of making such a memory, counted piece by piece; its life in years from the wear by reading; a version without DRAM for a model of 671 billion weights; floors that follow from named assumptions, checked in Lean; and small programs in which anyone can change the numbers. We did not find these in the works above. That does not mean that nobody has done them.

A floor follows from named assumptions. It is not a law of nature and not a value that can be reached.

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

## Design 1.0
`docs/design_1_0.md` (Korean, with pictures) and `model/design1.py`: what we have, the design we aim at ($14 / $61, middle $62, 9 of 10: $40 to $99, worst $182), and what must be true for it. It rests on four things nobody has confirmed, and it does not reach the goal.

## A third chip, from a new principle (January 1, 2027)
`docs/third_chip.md` (Korean, with a picture), `model/third.py`, `model/lots1.py` and `docs/wave_sim.md`: 31 ideas that each remove a piece of the cost, with the reason for each one that is closed. The one drawn in full lets lines draw lots and say their own name afterwards. On paper, with five years of electricity: middle $67.5 against $72.8 for the design we aimed at, 0.89% of the draws under $40 against 0.57%. The saving is gone if self-sorted lines cost as much as drawn ones. We found nobody who has shown it running. An earlier drawing, a wave through 64 lines, does not run as drawn in our own simulation; a wave of 2 lines does, at a middle of $70.5. The record is kept. Circuit simulation: `cc -O3 -o lots_t measure/wave/lots_t.c -lm`, then `python3 measure/wave/lots_scan.py ./lots_t`. `docs/rule.md` and `measure/pages/rule.py`: a test of how few bits of a model must be kept if the rest comes from a rule.

## Three experiments, one page each
`docs/exp_flash.md`, `docs/test_chip.md`, `docs/exp_film.md`: what to make, what to measure, when it passes, money and time.

`docs/experiment.md`: does a lower pass voltage make reads disturb 3D flash less? Our design depends on it and nobody we know of has measured it. `docs/test_chip.md`: one page for a small test chip of a memory written once. `model/own.py`: one person owning the whole machine against sharing one, electricity included. `docs/center.md` (Korean) and `model/dc.py`: many users at once against HBM. With a 5 nm processor glued on the memory at the good end it loses nowhere up to 4,096 users on paper, but at the plain end it loses on cost from 128 to 1,024 users, depending on the use, because of the place for the conversations. `docs/rram_pc.md` (Korean) and `model/rram_pc.py`: resistance memory for ordinary computers, calculated from counts of nine programs. Closed: $0.140 / 0.82 a gigabyte against a line of $0.068, with what would have to be measured to open it again.

## Not ours
The height and thickness of the wall: Zhirnov, Cavin and Gammaitoni (2014). Heat of clearing: Landauer (1961). Two kinds of failure, series and parallel: Moore and Shannon (1956). That the cost of a bit flattens out with more layers is known from the makers of flash.

Apache License 2.0, see `LICENSE`. No files of others are included.

## Goals that are not reached (January 1, 2027)
Good / plain assumptions, DeepSeek V3.2, memory alone. Calculated, never built. "Plain" was called "poor" until January 1, 2027; the Korean documents still say 나쁜 가정. It is not the worst case. When all numbers we do not know move at the same time (`docs/shake.md`, `docs/rescore.md`), the flash machine ($54 / $75) has its middle at $105, 9 of 10 draws between $64 and $184, the worst at $301. We chose the ranges, the shares are not chances, and designs that fail outright are not in them.
- Main goal: not flash, 250 words a second for one person, with package, test and multipliers, under $10 / under $40: $26 / $89 on paper (middle $95; 9 of 10: $58 to $160; worst $314), cells written once, 64 lines to a circuit, one switch for each line (`model/ten.py`, `model/ends.py`, `model/leak.py`, `model/even.py`, `model/guesses.py`, `model/shake.py`, `model/rescore.py`, `model/dense.py`, `docs/ends.md`, `docs/dense.md`); $33 / $167 if the contents are printed in the plant, at a million machines (`model/printed.py`). Where the conversation lives: `model/talk.py`. A timetable for the multipliers, layers and line ends: `model/busy.py`. Starting cost: `model/firstcost.py`. A solar plant as anchor: `model/solar.py`.
- Flash at $30 / $50: the best point is $46 / $64 (middle $97; 9 of 10: $53 to $200; worst $356; 38% of the draws last under five years); $28 / $48 if four further steps are confirmed (`model/goal50.py`).
- Not flash, at the speed of HBM4 (18 TB/s), $30: $43 / $876 on paper (`model/endgame.py`). The cells were shown with four layers, in other devices.
- Not flash, 20 words a second, $1: the closest is a pressed film at $8.9 / $671, a range from a theory and not a design (`model/dollar.py`).
