#!/usr/bin/env python3
"""Design No. 2, a vertical memory with one film: the tests that can kill it, then its cost, then the cost turned round. CALCULATED, NEVER FABRICATED.
Lines: goal.py. Measured inputs [M] are from flat cells, 15 to 65 nm wide; nobody was found who measured a stack of vertical ones."""
import math
from statistics import NormalDist
import sieve as S, goal as G
Q=lambda z:1-NormalDist().cdf(z); Y5=5*G.YR
# measured
RD_MED=1e9; RD_TAIL=1e8          # M: reads, median, "more than" (Samsung IEDM 2023, SK hynix VLSI 2024); D: at 200 ppm ten times less, as SK hynix measured for writes (1e8 against 1e7)
MARGIN=.5; WINDOW=1.0            # M: V between the 3-sigma edges, V between the middles (Samsung 16 nm)
DRIFT=(.010,.030)                # M: V a decade, both states (review 2026)
SAFE,LOST=1e-8,5e-8              # M: A below threshold; 10 nA keeps the state, 50 nA moves it 35 mV a decade, 100 nA erases it within a sweep of >10 s (imec, IRPS 2024)
ION=(1e-5,4e-5)                  # M: read/write current, A (POSTECH 2026 for writing; Samsung 56 ns)
IHALF=(1e-9,1e-8)                # M: off current, vertical-type films: 1 nA with a buffer (POSTECH VLSI 2023), 10 nA class (ALD GeSe 2026)
# ours
PITCH=(110.,135.); HOLE=60.; FILM=10.; TW,TI=25.,20.; VTH=3.
def tests():
    print('A. reading')
    ai=20*Y5; mean=.5*.8*44.8/64*Y5; full=44.8/64*Y5; hot=Y5/50e-9
    for n,x in (('AI weights or KV, all read 20 times a second',ai),('ordinary 64 GB, mean cell, half busy',mean),('ordinary, full speed, spread evenly',full),('ordinary, one row read without pause, no spreading',hot)):
        print(f'  {n:<52}{x:.1e} reads in 5 years; data turned over half the time {x/2:.1e}: against the median {G.f(G.short(x/2,RD_MED))}, against the weak cells {G.f(G.short(x/2,RD_TAIL))}')
    n=10/50e-9; print(f'  the cell that stays off: about 10 s near threshold erases it = {n:.0e} reads of 50 ns; rewrite every {n/10:.0e} reads = every {n/10/20/86400:.0f} days for AI, {ai/(n/10):.0f} writes in 5 years')
    print('B. leaks')
    p=PITCH[0]; N=(G.geom(64,1)[1]*1e3/p)**2; area=math.pi*HOLE*TW; print(f'  pillars under one plate {N:.1e}; wall of one cell {area:.0f} nm2 = {area/256:.0f} times a flat 16 nm cell')
    for i in (1e-10,1e-9,1e-8,1e-7):
        for on in ION: print(f'  half-chosen cell leaks {i*1e9:>5.3g} nA, read current {on*1e6:.0f} uA: layers until the pillar leaks a tenth of it {1+.1*on/i:>8.0f}; plate leaks {N*i*1e3:.3g} mA; state {"kept" if i<=SAFE else "lost"}')
    for i in IHALF:
        h=i*math.exp(.4/8.617e-5*(1/298-1/358)); print(f'  at 85 C (0.4 eV [E]) {i*1e9:.0f} nA becomes {h*1e9:.0f} nA: at most {1+.1*ION[0]/h:.0f} layers at 10 uA, {1+.1*ION[1]/h:.0f} at 40 uA; state {"kept" if h<=SAFE else "between kept (10 nA) and lost (50 nA)" if h<LOST else "lost"}')
    R=2*15e-6*1e-2/(TW*1e-9)                                              # ohm a square: 15 uOhm cm, doubled by the holes [E]
    for k in (1024,128): print(f'  {k} cells at once on a plate of {R:.0f} ohm a square: drop {k*ION[0]*R*.5*1e3:.0f} to {k*ION[1]*R*.5*1e3:.0f} mV of the {MARGIN*1e3:.0f} mV margin')
    print('C. telling 0 from 1')
    sg=(WINDOW-MARGIN)/6; dec=math.log10(G.KEEP/1e-6)
    print(f'  spread of a state {sg*1e3:.0f} mV; new, line in the middle: {Q(WINDOW/2/sg):.0e} wrong; measured after wear: 2e-04')
    for d in DRIFT:
        m=d*dec; e1=.5*(Q((WINDOW/2-m)/sg)+Q((WINDOW/2+m)/sg)); s2=math.hypot(sg,.1*m); print(f'  drift {d*1e3:.0f} mV a decade, {dec:.1f} decades to 10 years = {m*1e3:.0f} mV: fixed line {e1:.0e} wrong; line that moves with marker cells written at the same time, a tenth of the drift left as spread [E]: {Q(WINDOW/2/s2):.0e}')
    for cov in (.94,.98): v=VTH*(1-cov); print(f'  film {cov:.0%} as thick at the bottom: {v*1e3:.0f} mV shift; one line for all layers {Q((WINDOW/2-v/2)/sg):.0e} wrong with the line centred; a line for each layer removes it')
    for w in (1.0,1.4,2.0): print(f'  2 bits in a window of {w} V: {1.5*Q(w/6/sg)/2:.1e} of the bits wrong (code repairs 1e-02)')
    print('D. the film in the hole')
    for L in (16,32,64,128): h=L*(TW+TI)+200; print(f'  {L} layers: {h:.0f} nm deep, {h/HOLE:.0f} times its width; measured 12 times (10 nm GeSe2, 94%): {G.f(max(1,h/HOLE/12))}')
    core=HOLE-2*FILM; print(f'  metal core {core:.0f} nm wide, {2e-5*1e-2*3.1e-6/(math.pi*(core/2*1e-9)**2):.0f} ohm over 64 layers')
    print('E. speed and power')
    for n,on,t in (('kind',ION[0],20e-9),('measured in an array',ION[1],56e-9)):
        rc=R*.5*N*8.85e-12*10*area*1e-18/(FILM*1e-9); tot=5e-9+rc+t+10e-9; e=on*VTH*t*.5
        print(f'  {n}: address 5 + plate {rc*1e9:.1f} + pulse {t*1e9:.0f} + sensing 10 [E] = {tot*1e9:.0f} ns ({G.f(G.short(tot,G.READ))}); {e*1e12:.2g} pJ a bit in the cells, {e*8*44.8e9:.2g} W at 44.8 GB/s; {e*8*3e12:.0f} W at 3 TB/s')
    print(f'  pillar switch: {ION[0]*1e6:.0f}-{ION[1]*1e6:.0f} uA through a ring transistor {HOLE:.0f} nm wide = {ION[0]*1e6/(math.pi*HOLE*1e-3):.0f}-{ION[1]*1e6/(math.pi*HOLE*1e-3):.0f} uA/um; it sees +-{VTH/2:.1f} V, a write {VTH+WINDOW:.0f} V across the cell')
# ---- cost
O=S.ECC['strong+check']['o']; GB=64
PACK=(.3,.8); TEST=(.3,1.); BOARD=(8.,10.)     # E: a package, its test (no public figure found); S2: board, power chip, assembly, test of a small module (Tom's Hardware quoting a maker)
NDDR=32                                        # 16 Gb chips
def parts(L,bits,e,p=None,y=None,n=None):
    """$ for the chips of 64 GB, area mm2, good share; the same steps as sieve"""
    p=p or PITCH[e]; x,side,a=G.geom(L,bits); s=S.STO['one film']; d=s['d']*(148/p)**2*L*bits/(S.WIR['metal pillar']['a'][e]*a[e]); ar=GB*8*(1+O)/d; k=s['k'][e]*L
    W=(.8,1.)[e]+k+S.BOND['fix'][e]; n=n or max(1,round(ar/100)); y0=S.Y0**(ar/n/100)*math.exp(-(.0003,.001)[e]*L); y=y or (y0+S.ECC['strong+check']['r']*(1-y0)*(1,.5)[e])*S.BOND['y'][e]
    return S.WAFER[e]*W*ar/(S.A*y),ar,y,n
def rest(n,e): return n*(PACK[e]+TEST[e])
def ddr(e): return S.DDR[e]*GB
def solve(fn,lo,hi,good):
    if not fn(good): return None
    bad=lo if good==hi else hi
    for _ in range(50):
        m=(good+bad)/2
        if fn(m): good=m
        else: bad=m
    return good
def cost():
    print('F. cost of 64 GB: chips only | chips + package + test | the same on a small board. DDR5 counted the same way')
    for e in (0,1):
        c=ddr(e); t=c+rest(NDDR,e); print(f'  {("good","bad")[e]:<5}DDR5, {NDDR} chips            ${c:6.1f} | ${t:6.1f} | ${t+BOARD[e]:6.1f}    lines: ${c/10:.1f} | ${t/10:.1f} | ${(t+BOARD[e])/10:.1f}')
        for b in (1,2):
            for L in (32,64,128):
                m,ar,y,n=parts(L,b,e); pk=m+PACK[e]+n*TEST[e]; print(f'       {L} layers, {b} bit: {n:>2} chips of {ar/n:4.0f} mm2, {y:.0%} good  ${m:6.1f} | ${pk:6.1f} | ${pk+BOARD[e]:6.1f}    {G.f(G.short(m,c/10)):<11}| {G.f(G.short(pk,t/10)):<11}| {G.f(G.short(pk+BOARD[e],(t+BOARD[e])/10))}')
    print('   all chips of one 64 GB in one package. How many chips? 64 layers, 2 bits, chips + package + test:')
    for e in (0,1): print(f'       {("good","bad")[e]}: '+', '.join(f'{n} of {parts(64,2,e,n=n)[1]/n:.0f} mm2 ${parts(64,2,e,n=n)[0]+PACK[e]+n*TEST[e]:.1f}' for n in (1,2,3,4,6,8)))
    print('G. turned round: what reaches the line, chips only')
    for e in (0,1):
        line=ddr(e)/10; c=lambda L,b,p=None,y=None:parts(L,b,e,p,y)[0]
        for b in (1,2):
            Ls=[L for L in range(8,401) if c(L,b)<=line]; best=min(range(8,401),key=lambda L:c(L,b)); print(f'  {("good","bad")[e]} {b} bit: layers alone at {PITCH[e]:.0f} nm: '+(f'{Ls[0]}' if Ls else f'never; cheapest {best} layers ${c(best,b):.1f}, {c(best,b)/line:.1f}x short'))
            for L in (32,64,128):
                p=solve(lambda p:c(L,b,p)<=line,40,200,40); y=c(L,b)*parts(L,b,e)[2]/line; print(f'       {L:>3} layers: pitch '+(f'{p:.0f} nm' if p else 'under 40 nm')+f' at {parts(L,b,e,p)[2] if p else parts(L,b,e,40)[2]:.0%} good; or good chips '+(f'{y:.0%}' if y<=1 else f'{y:.0%}, impossible')+f' at {PITCH[e]:.0f} nm')
def shape():
    """only cells that switch on wear, so store mostly 'off' cells: a share q of 'on' cells carries H(q) bits a cell; places swap over time (data inverted, moved)"""
    print('H. mending the read life with a code: fewer cells switch on. Price = 1/H(q) more cells')
    H=lambda q:-(q*math.log2(q)+(1-q)*math.log2(1-q)); need=20*Y5
    for nm,lim in (('median cell, 1e9',RD_MED),('weak cell, 1e8',RD_TAIL),('ten times better, 1e10',1e10)):
        q=min(.5,lim/need); print(f'  {nm:<24} on cells at most {q:.1%}: {1/H(q):.2f} times the cells; 64 layers 1 bit, chips for 64 GB: '+', '.join(f'${parts(64,1,e)[0]/H(q):.1f} ({G.f(G.short(parts(64,1,e)[0]/H(q),ddr(e)/10))} {("good","bad")[e]})' for e in (0,1)))
    print('  assumes a read of an off cell does not wear it [E]; nobody was found who measured that apart')
if __name__=='__main__': tests(); shape(); cost()
