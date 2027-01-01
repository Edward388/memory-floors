#!/usr/bin/env python3
"""How many DRAM wafers does a design set free? Supply only, no prices. CALCULATED, NEVER FABRICATED."""
RATIO={'HBM3E':3.,'HBM4E (forecast)':4.}      # S: Micron, wafers for the same bits against DDR5 on the same node (fiscal Q3 2024 call; forecast in the fiscal Q1 2027 call)
SHARE={'2026':(.22,.09),'2027 (forecast)':(.30,.13)}   # S2: TrendForce, HBM's share of wafers and of bits, three largest makers
PIM=1/(1-.28)                                 # as in flips.py D
D=[ # design, DRAM wafers it uses for 1 GB (DDR5 = 1), where [E], can it take HBM's place today on paper, why not
 ('C8, rewritten flash',0,'flash fab','weights only','wears out in 0.27 to 19 years'),
 ('Ladder flash',0,'flash fab','weights only','cost'),
 ('No. 1, ladder flash + ferroelectric ladder',0,'flash fab + a new film','yes','cost at the plain end'),
 ('No. 2, vertical one-film memory',0,'flash fab + a new film; circuits from an older logic fab','no','reads wear it: 1.6 to 16 times short'),
 ('Flash + 5% fast DRAM layer',.05,'flash fab + DRAM fab','weights only','waits of microseconds, up to 1 ms'),
 ('C4, oxide transistors',0,'new line','conversation only','cost at the plain end, one layer shown'),
 ('Adding inside DDR5',PIM,'DRAM fab','yes','uses the same scarce wafers')]
def gain(x,s): return x*s/(1-s)               # freed wafers all make ordinary DRAM, same yield
INF=(.38,.50,.67)      # S2: share of AI computing that is inference: 38% one count for 2025; about half in 2025 and two thirds in 2026, Deloitte's forecast. Nobody splits HBM this way: taken to be the same share [E]
TOTAL=40.              # S2: EB of DRAM of all kinds in 2026, TrendForce's estimate of December 2025
def freed(y,x): w,b=SHARE[y]; return x*w,gain(x,w),gain(x,w)*(1-b)*TOTAL       # share of all wafers, growth of ordinary DRAM, EB (2026)
if __name__=='__main__':
    for y in SHARE:
        for x in INF: a=freed(y,x); print(f'all inference without HBM, {y}, inference {x:.0%} of HBM: {a[0]:.1%} of all DRAM wafers freed, ordinary DRAM +{a[1]:.1%}'+(f', {a[2]:.1f} EB, {a[2]*1e9/16/1e6:,.0f} million PCs of 16 GB' if y=='2026' else ''))
    for y,(w,b) in SHARE.items(): print(f'check {y}: HBM {w:.0%} of wafers, {b:.0%} of bits: {(w/b)/((1-w)/(1-b)):.2f} wafers for one of ordinary DRAM')
    print('1 GB of HBM replaced sets free the wafers of this many GB of DDR5')
    for n,u,f,r,why in D: print(f'  {n:<46}'+'  '.join(f'{k} {v-u:.2f}' for k,v in RATIO.items())+f'  | {f} | takes the place of HBM: {r} | {why}')
    print('share of HBM replaced, by something that uses no DRAM wafers: growth of all ordinary DRAM (DDR5, phone DRAM and the rest)')
    for y,(w,_) in SHARE.items(): print(f'  {y:<16}'+'  '.join(f'{x:.0%}: +{gain(x,w):.1%}' for x in (.1,.3,.5)))
    print('  same with DDR5 that adds inside:  '+'  '.join(f'{x:.0%}: +{gain(x,.22)*(3-PIM)/3:.1%}' for x in (.1,.3,.5)))
