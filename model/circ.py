#!/usr/bin/env python3
"""Cost of the circuits that read flash, counted from what must be read at once. CALCULATED. (good end, plain end)
Circuits under the cells are free until they fill the area below; the rest needs one more wafer of circuits."""
import sieve as S
MM=(.30,.51)           # mm2 of circuit for 1 KB sensed at once. Good: design study with 96 planes, 1.21 mm2 for 4 KB (arXiv 2607.10186). Plain: whole area of the 276-layer chip of about 49 mm2, 6 planes of 16 KB (TechInsights; page size E)
TR=(3e-6,4e-6)         # S: read of fast 1-bit flash: about 3 us reported for the newest, 4 us measured (ISSCC 2020)
USE=(.95,.85); CW=(700.,1500.); YC=.85; STAIR=(.05,.15)        # E: share of time the circuits work; cost of one more wafer of circuits; its good share; edge of the array as a share of the cells
T0={1:1.,1.5:1.5**.5,2:1.5}; CODE=1.12                         # 2 bits: as in sieve.py; 1.5 bits E, geometric mean
def array(gb,layers=332): return gb*8*CODE/(S.STO['charge trap']['d']*layers)             # mm2, for gb of cells at 1 bit
def kb(e,reads,slow=1.,harm=1.): return reads*1e9*CODE*TR[e]*slow/harm/USE[e]/1024
def cost(e,gb,reads,cells,bits=1,slow=None,harm=1.,layers=332):
    """gb: room of the cells in GB of data; reads GB/s; cells: $ of the cells"""
    a=kb(e,reads,T0[bits] if slow is None else slow,harm)*MM[e]; return max(0.,a-array(gb/bits,layers))*CW[e]/(S.A*YC)+STAIR[e]*cells
