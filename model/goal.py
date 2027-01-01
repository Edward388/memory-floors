#!/usr/bin/env python3
"""Fast, cheap and lasting at once: known cells against four lines, one chip with a fast layer, the physics, and design No. 2. All costs come from sieve. CALCULATED, NEVER FABRICATED.
Lines (user, 2026-12-31): first read 50 ns; cost to make <= DDR5/10; 10 years without power; 5 years nonstop. Fixed before the first run. Pairs are (good end, bad end)."""
import math
import sieve as S
YR=365*86400.; READ=50e-9; KEEP=10*YR; LINE=(S.DDR[0]/10,S.DDR[1]/10)
WRITES=.5*44.8e9*.2/64e9*5*YR*2      # E: 64 GB on one DDR5-5600 channel, half busy, 1 write in 5, wear spread evenly to a factor 2
def short(x,line): return max(1.,x/line)
def f(x): return 'ok' if x<=1.0001 else f'{x:.2g}x short'
# ---- 1. known cells. value, tag: M measured, V vendor's datasheet or statement, P projected, E our estimate, - not found
CELLS=[ # name, read s, write s, keep s, writes, layers, density Gb/mm2 of a real or projected chip (None: cost from sieve)
 ('DRAM (DDR5)',             (15e-9,'V'),(15e-9,'V'),(.064,'V'),(1e15,'E'),(1,'V'),(.436,'V')),
 ('3D NAND, 1 bit, fast kind',(4e-6,'V'),(1e-4,'V'),(KEEP,'V'),(1e5,'V'),(332,'V'),None),
 ('3D NOR flash, 32 layers', (1e-7,'V'),(1e-5,'E'),(KEEP,'E'),(1e5,'E'),(32,'V'),None),
 ('Ferroelectric transistor, 3D',(3e-8,'P'),(1e-7,'M'),(1e4,'M'),(1e11,'V'),(32,'P'),(3.2,'P')),
 ('Ferroelectric capacitor (NVDRAM)',(7e-8,'E'),(7e-8,'E'),(KEEP,'V'),(1e15,'V'),(2,'M'),(.45,'V')),
 ('Oxide 2T0C',              (1e-8,'E'),(1e-8,'M'),(1.6e4,'M'),(1e11,'M'),(1,'M'),None),
 ('Phase change (3D XPoint)',(3.05e-7,'M'),(1e-7,'M'),(KEEP,'E'),(1e8,'E'),(4,'M'),(1.31,'M')),
 ('Resistive, vertical',     (1.8e-8,'M'),(1e-7,'E'),(1e4,'M'),(1e8,'M'),(16,'M'),None),
 ('Magnetic, 64 Mb part',    (3.5e-8,'E'),(3.5e-8,'E'),(KEEP,'V'),(1e14,'V'),(1,'V'),(.1,'E')),
 ('Magnetic, 64 Gb cross-point',(5e-8,'E'),(5e-8,'E'),(KEEP,'E'),(1e3,'M'),(1,'M'),(.4,'E')),
 ('Selector-only (one film)',(5e-8,'E'),(3e-8,'M'),(KEEP,'V'),(1e7,'M'),(2,'M'),(1.31,'E'))]
def cellcost(n,c):
    """times DDR5's cost, good end: sieve where it has the cell, else density alone and a wafer that costs the same as DRAM's (kind)"""
    d=c[6]
    if d: return .436/d[0]
    k={'3D NAND, 1 bit, fast kind':('charge trap','series','native',332,1,'wide',0,1,'strong','leading'),'3D NOR flash, 32 layers':('charge trap','ladder','native',32,1,'tile',0,1,'strong','leading'),
       'Oxide 2T0C':('oxide 2T','plain','native',1,1,'tile',0,1,'light','leading')}.get(n)
    if k: return S.score(*k,0)['cost']/S.DDR[0]
    return .436/(.0291*16/1.6)                                             # vertical resistive: NAND density a layer, 16 layers, tile area
# ---- 2. one chip: cheap flash and a thin fast layer
TH=.1                                                                      # D: share served by the hottest part x is x^TH; 20% -> 85% (Meta TPP, Cache1), 10% -> 80% (Meta object cache)
FAST=20e-9; ERASE=1e-3; PROG=1e-4
def need(miss,law):
    """share of all bits that must sit in the fast layer for a 50 ns average"""
    m=(READ-FAST)/miss
    return 0. if m>=1 else (1-m)**(1/TH) if law=='skew' else 1-m
# ---- 3. physics
KB=8.617e-5
def barrier(t,tau,p): return math.log(t/(tau*-math.log1p(-p)))             # in kT: chance p to be lost within t
# ---- 4. design No. 2: metal pillar, one film, word plates; circuits on a second wafer under the array
S.STO['one film']=dict(d=.0291,k=(.003,.006),ret=(KEEP,KEEP/10),E=(5e10,1e7),R=(5e10,1e7),ber=(1e-5,2e-4),shown=4,I=1e-5,tag='E S IEDM 2026 20-7 / SK hynix; ber S 200 ppm; k,R E; ret S vendor / E')
S.WIR['metal pillar']=dict(a=(1.05,1.2),sh=0)                              # E: slits and the pillar switch; no drain pillar, no channel
SHRINK=(1.8,1.2)                                                           # E: hole pitch 110 / 135 nm against 148 nm in flash, because film and metal need less room than oxide layers and a channel
SIDE=math.sqrt(S.DIE/S.READ['tile']['pl'])*1e3                             # um, side of a sieve tile, whose word plates take 80 ns
def geom(L,bits):
    n=2**bits-1; t=READ*bits/n-1.6e-9; x=min(1.,math.sqrt(t/80e-9)); side=SIDE*x
    return x,side,tuple(1+.5*L/rows/side for rows in (4,1))                # E: 0.5 um a stair, 4 or 1 stairs side by side
def build(sto,wir,L,bits,e,shrink=(1,1)):
    x,side,a=geom(L,bits); S.READ['fit']=dict(C=2e-14,wl=80e-9*x*x,a=a,pl=int(4096/x**2),pg=128)
    keep=S.STO[sto]; S.STO[sto]={**keep,'d':keep['d']*shrink[e],'shown':10**6}
    try: r=S.score(sto,wir,'native',L,bits,'fit',0,1,'strong+check','leading',e,2)    # n=2: array wafer + circuit wafer
    finally: S.STO[sto]=keep
    r['cost']*=(.89,.79)[e]; r['side']=side; return r                       # single chips in a package: sieve's loss for a stack of 16 does not apply, as for DDR5
KINDS=(('one film, metal pillar','one film','metal pillar',SHRINK),('ferroelectric ladder','ferroelectric','ladder',(1,1)),('ladder flash','charge trap','ladder',(1,1)))
if __name__=='__main__':
    print(f'lines: read {READ*1e9:.0f} ns; cost ${LINE[0]:.3f} (good) ${LINE[1]:.3f} (bad) per GB = ${LINE[0]*64:.1f}-{LINE[1]*64:.0f} for 64 GB; {KEEP:.2g} s without power; {WRITES:.1e} writes in 5 years [E]\n1. known cells')
    for c in CELLS:
        n=c[0]; k=cellcost(n,c); s=dict(read=short(c[1][0],READ),cost=short(k,.1),keep=short(KEEP,c[3][0]),wear=short(WRITES,c[4][0])); bad=[a for a,v in s.items() if v>1.0001]
        print(f'  {n:<34}read {c[1][0]*1e9:>6.3g} ns {c[1][1]}  write {c[2][0]*1e9:>8.3g} ns {c[2][1]}  keep {c[3][0]:.1e} s {c[3][1]}  writes {c[4][0]:.0e} {c[4][1]}  layers {c[5][0]} {c[5][1]}  cost {k:.2g} of DDR5 | '+', '.join(f'{a} {f(s[a])}' for a in s)+f' | missing {len(bad)}')
    print('2. one chip: flash + fast layer')
    for nm,c in (('flash strings, 2 bit','series 2'),('flash strings, 3 bit','series 3'),('ladder flash 128, 2 bit','ladder 2')):
        w,b=c.split(); k=[S.score('charge trap',w,'native',128 if w=='ladder' else 332,int(b),'wide',0,1,'strong','leading',e) for e in (0,1)]; room=[max(0,(LINE[e]-k[e]['cost'])/S.DDR[e]) for e in (0,1)]; m=k[1]['first']; m=max(m,4e-6) if w=='series' else m
        print(f'  {nm:<26}${k[0]["cost"]:.3f}-{k[1]["cost"]:.3f}  read {m*1e6:.1f} us  errors {k[1]["ber"]:.0e} of {k[1]["lim"]:.0e}  room for DRAM: {room[0]:.1%} good, {room[1]:.1%} bad')
        buf=S.IFACE*m*2/(k[1]['cap']*1e9)
        print(f'     needs: AI, weights only {buf:.4%} (known order, 2 buffers); AI with the KV of a 70B model in the fast layer {42.9/112.9:.0%}, 405B {67.6/472.6:.0%}; ordinary computer {need(m,"skew"):.0%}; random {need(m,"flat"):.1%}')
        for q in (.01,.05,.1): print(f'     fast layer {q:.0%}: ordinary average {FAST*1e9+(1-q**TH)*m*1e9:.0f} ns, random average {FAST*1e9+(1-q)*m*1e9:.0f} ns; worst {m*1e6:.0f} us idle, {(m+PROG)*1e6:.0f} us behind a write, {(m+ERASE)*1e6:.0f} us behind an erase')
    print('  slowest read allowed behind the fast layer for a 50 ns average: '+', '.join(f'{q:.0%} fast: ordinary {(READ-FAST)/(1-q**TH)*1e9:.0f} ns, random {(READ-FAST)/(1-q)*1e9:.0f} ns' for q in (.01,.03,.05)))
    bw=S.NDIE*S.READ['wide']['pl']*S.READ['wide']['pg']/PROG
    for q in (.01,.05,.38): B=q*512*2**30; J=B*8*1e-10; print(f'  power fails, {q:.0%} of 512 GiB is dirty: {B/1e9:.0f} GB, {B/bw:.2f} s at {bw/1e9:.0f} GB/s, {J:.0f} J at 100 pJ a bit = {J/B*bw:.0f} W; capacitor 5 V to 3 V: {J*2/(25-9):.1f} F')
    print('3. physics')
    for p in (.5,1e-4,1e-9): print(f'  lost with chance {p:g} in 10 years: barrier {barrier(KEEP,1e-9,p):.0f} kT')
    D=barrier(KEEP,1e-9,1e-9); W=math.log(10e-9/(1e-9*math.log(1e9))); RD=barrier(1e8*READ,1e-9,1e-9)
    print(f'  written in 10 ns with 1 miss in 1e9: barrier {max(0,W):.1f} kT, so the write must take away all of the {D:.0f}; time ratio {KEEP/1e-8:.1e}; 1e8 reads of 50 ns: barrier {RD:.0f} kT, so a read may push at most {1-RD/D:.0%} as hard as a write if the barrier falls in a line')
    Ea=KB*358*math.log(KEEP/1e-13); print(f'  heat alone: {Ea:.2f} eV holds 10 years at 85 C; 10 ns needs {Ea/(KB*math.log(1e-8/1e-13)):.0f} K')
    print('4. first read 50 ns, circuits under the array: cost and what is missing')
    for n,sto,wir,sh in KINDS:
        for b in (1,2):
            for L in (16,32,64,128,200):
                if sto=='ferroelectric' and L>64: continue
                r=[build(sto,wir,L,b,e,sh) for e in (0,1)]
                print(f'  {n:<24}{L:>4} layers {b} bit  ${r[0]["cost"]:.3f}-{r[1]["cost"]:.3f}  good {f(short(r[0]["cost"],LINE[0])):<11} bad {f(short(r[1]["cost"],LINE[1])):<11} first {r[1]["first"]*1e9:.0f} ns  tile {r[1]["side"]:.0f} um  {r[0]["dens"]:.1f}-{r[1]["dens"]:.1f} Gb/mm2  errors {r[1]["ber"]:.0e} (code {r[1]["lim"]:.0e})')
