#!/usr/bin/env python3
"""The goal ladder: 10, 30, 100 times cheaper than DDR5. What each factor would have to be. CALCULATED, NEVER FABRICATED.
The speed line stays: first read 50 ns. Cost is of making the chips, not price."""
import math
import sieve as S, goal as G, som as M
Q=M.Q; EE=('good','bad'); STEP=(10,30,100); D0=.436; O=S.ECC['strong+check']['o']
line=lambda n,e:S.DDR[e]/n                                   # $/GB
f=lambda x:'ok' if x<=1.0001 else f'{x:.2g}x short'
def cost(L,b,e,p=None,y=None): return M.parts(L,b,e,p,y)[0]/M.GB
# world: what has been shown [S], with the kind of cell it was shown in
SEEN=dict(layers=(332,'flash, Kioxia and Sandisk 2026'),bits=(4,'flash in production; 2 in a one-film cell, Micron 2025'),pitch=(148,'flash holes'),dens=(37,'Gb/mm2, 332 layers, 4 bits'))
def factors(L,b,e,p=None):
    """product = how many times cheaper than DDR5; every factor against a DDR5 chip"""
    p=p or M.PITCH[e]; t,ar,y,n=M.parts(L,b,e,p); d=M.GB*8*(1+O)/ar; ddy=8*S.WAFER[e]/(S.A*D0*S.DDR[e]); k=G.S.STO['one film']['k'][e]*L; W=(.8,1.)[e]+k+S.BOND['fix'][e]
    cell=(1e12/(D0*1e9))/p**2; use=d/(L*b*cell*D0)
    return dict(layers=L,bits=b,cell=cell,fill=use/(1+O),wafer=1/W,good=y/ddy)
def decompose():
    print('A. 100 times as a product, against a DDR5 chip (cell with its share of circuits: %.0f nm2)'%(1e12/(D0*1e9)))
    for e in (0,1):
        for L,b in ((64,2),(332,2),(332,4)):
            x=factors(L,b,e); pr=math.prod(x.values()); c=S.DDR[e]/cost(L,b,e); print(f'  {EE[e]:<5}{L} layers, {b} bits: '+' x '.join(f'{k} {v:.3g}' for k,v in x.items())+f' = {pr:.0f}   (cost model {c:.0f})')
    print('  one factor changed alone, the rest as in 64 layers with 2 bits; "never" = it runs out first')
    for e in (0,1):
        for n in STEP:
            t=line(n,e); c0=cost(64,2,e); Ls=[L for L in range(8,2001,4) if cost(L,2,e)<=t]; p=M.solve(lambda p:cost(64,2,e,p)<=t,15,200,15); y=M.parts(64,2,e)[2]*c0/t; best=min(range(8,2001,4),key=lambda L:cost(L,2,e))
            print(f'  {EE[e]:<5}{n:>3} times = ${t:.4f}: now {f(c0/t):<11} layers {Ls[0] if Ls else f"never (cheapest {best} layers, {cost(best,2,e)/t:.1f}x short)"} | pitch {f"{p:.0f} nm" if p else "under 15 nm"} | area cost /{max(1,c0/t):.1f} | good chips {y:.0%}{" impossible" if y>1 else ""}')
    print('  together: layers and bits both raised, pitch needed')
    for e in (0,1):
        for n in STEP:
            print(f'  {EE[e]:<5}{n:>3} times: '+' | '.join(f'{L} layers {b} bits: '+(f'{p:.0f} nm' if (p:=M.solve(lambda p:cost(L,b,e,p)<=line(n,e),15,200,15)) else 'under 15 nm') for L,b in ((128,2),(332,2),(332,3),(332,4))))
def flash():
    print('B. today\'s flash: density [S] on our wafer cost [E]')
    o=[]
    for nm,d in (('332 layers, 3 bits',29.),('332 layers, 4 bits',37.)):
        r=[]
        for e in (0,1):
            W=(.8,1.)[e]+S.STO['charge trap']['k'][e]*332+S.BOND['fix'][e]; r.append(8*S.WAFER[e]*W/(S.A*d*(.9,.8)[e]))
        o.append(r); print(f'  {nm}: ${r[0]:.4f}-{r[1]:.4f}/GB; {S.DDR[0]/r[0]:.0f} to {S.DDR[1]/r[1]:.0f} times cheaper than DDR5; against the 100 line {f(r[0]/line(100,0))} good, {f(r[1]/line(100,1))} bad')
    print('  cross-check: makers lost money in 2023 and sold near 5 cents (one buyer\'s figure), so the true cost is likely a few cents'); return o
def glass():
    print('C. memory without silicon: films on glass, small silicon for the circuits')
    si=[w/(math.pi*.15**2) for w in S.WAFER]                 # $/m2, one array wafer
    PAN=(150.,700.)                                          # $/m2: E, simple transistor panel; S, a whole display (LG Display 2009-2012, 645-742)
    LAY=(2.,8.)                                              # E: $/m2 for the two films of a layer
    print(f'  processed silicon ${si[0]:,.0f}-{si[1]:,.0f}/m2, glass ${PAN[0]:.0f}-{PAN[1]:.0f}; bare 300 mm wafer about $100 [E] = {100/S.WAFER[1]:.0%}-{100/S.WAFER[0]:.0%} of the wafer cost, so changing only the base saves no more than that')
    def gc(p,L,b,e,phi=0.,y=(.9,.7)):                        # p in um; phi: silicon as a share of the panel
        gb=1e12/p**2*L*b/8e9/(1+O); return (PAN[e]+LAY[e]*L+phi*si[e])/(gb*y[e])
    for e in (0,1):
        print(f'  {EE[e]}: pitch 3 um (lines of 1.5 um, Nikon and Canon 2022): '+', '.join(f'{L} layers 2 bits ${gc(3,L,2,e):.2f}/GB ({f(gc(3,L,2,e)/line(10,e))} for 10)' for L in (16,64,128)))
        same=M.PITCH[e]*1e-3*math.sqrt(si[e]*factorW(64,e)/(PAN[e]+LAY[e]*64)); print(f'     equal to our silicon design at 64 layers: pitch {same:.2f} um (lines {same/2*1e3:.0f} nm); today 3 um: {3/same:.1f}x too coarse')
        for n in STEP:
            for L in (64,128):
                p=M.solve(lambda p:gc(p,L,2,e)<=line(n,e),.05,20,.05); print(f'     {n:>3} times, {L} layers, 2 bits: pitch {p:.2f} um; lines {p/2*1e3:.0f} nm, {1.5/(p/2):.1f}x finer than today',end='; ')
                print(f'silicon may cover {(.1*(PAN[e]+LAY[e]*L))/si[e]:.2%} of the glass for a tenth more cost')
    # connections and time
    r=1.7e-8/(1.5e-6*.5e-6); c=1e-9                          # ohm/m copper line 1.5 x 0.5 um; F/m with crossings E
    x=math.sqrt(10e-9/(.38*r*c)); print(f'  a copper line on glass gives 10 ns up to {x*1e3:.0f} mm; a plate at 3 um pitch leaks (1 nA for a 60 nm hole, by wall: x{1.5/.06:.0f}) {1.5/.06*1e-9*(1e-3/3e-6)**2*1e3:.1f} mA for 1 mm2, so plates stay near 1 mm2 [D]')
    n=1.0/(3e-6)**2/64; print(f'  if every pillar had its own contact: {1/(3e-6)**2:.1e} a m2; with transistors on the glass choosing 1 of 64: {n:.1e}; at 40 um spacing they cover {n*(40e-6)**2:.1f} times the panel, at 10 um {n*(10e-6)**2:.2f}. The choosing must be done on the glass')
    print('  temperature: display glass softens near 669 C (strain point, Corning); one-film cell needs under 350 C (SK hynix); oxide and ferroelectric films about 400 C [E]. Heat is not what stops it; line width is')
def factorW(L,e): return (.8,1.)[e]+G.S.STO['one film']['k'][e]*L+S.BOND['fix'][e]
def twobits():
    print('D. two bits in a one-film cell: 4 levels, spread 83 mV measured for 2 levels, code repairs 1e-02')
    s=(M.WINDOW-M.MARGIN)/6; dec=math.log10(G.KEEP/1e-6)
    for w in (1.0,1.2,1.4,2.0):
        o=[]
        for m,n in ((1.,'as measured'),(1.5,'middle levels 1.5x wider [E]')):
            for d in M.DRIFT: t=math.hypot(s*m,.1*d*dec); o.append(f'{n}, drift {d*1e3:.0f}: {.75*Q(w/6/t):.0e} {"ok" if .75*Q(w/6/t)<=1e-2 else "FAIL"}')
        print(f'  window {w} V: '+' | '.join(o))
    for m in (1.,1.5):
        t=math.hypot(s*m,.1*.03*dec); lo=next(w/100 for w in range(50,400) if .75*Q(w/600/t)<=1e-2); print(f'  spread x{m}: window needed {lo:.2f} V; shown 1.0 (array), 1.4 (single cells)')
def cross():
    print('E. where package, test and circuits pass the cells (one package)')
    for e in (0,1):
        pt=M.PACK[e]+M.TEST[e]; print(f'  {EE[e]}: package and test ${pt:.2f}; equal to the chip at '+', '.join(f'{n} times {pt/line(n,e):.0f} GB' for n in STEP)+f'; with a board (${M.BOARD[e]:.0f}) '+', '.join(f'{(pt+M.BOARD[e])/line(n,e):.0f} GB' for n in STEP))
        for L in (32,64,128,332): k=G.S.STO['one film']['k'][e]*L; W=factorW(L,e); print(f'     {L} layers: of the wafer cost, films {k/W:.0%}, bonded circuits {S.BOND["fix"][e]/W:.0%}, steps that do not depend on layers {(.8,1.)[e]/W:.0%}')
if __name__=='__main__': decompose(); flash(); glass(); twobits(); cross()
