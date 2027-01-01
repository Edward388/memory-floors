#!/usr/bin/env python3
"""A memory that may be made carelessly: cost of a good bit = p(f) / (1 - f) x extra for code and map. CALCULATED, NEVER BUILT. (good end, plain end)"""
import math
import undrawn as U, shell as H
C0=.032                                   # $/GB, Sandisk 2025 average, wafers bought; unusable chips and blocks are already paid for in it
Y=(.9,.8)                                 # E: share of today's area that ends up sold. No public figure found
def h(f): return 0 if f<=0 or f>=1 else -f*math.log2(f)-(1-f)*math.log2(1-f)
def rmax(f,e,m=1.): return (1-f)/Y[e]/m       # largest p(f)/p(today) that still wins
DEP=(.60,.43); INSP=.14                     # share of depreciation in wafer cost (32 nm DRAM slide deck / a foundry of 2026); inspection's share of all tools in 2025 (Yole). Search extracts
FAST=(.10,0.)                               # E: faster etch and deposition
def r1(e): return 1-DEP[e]*INSP-FAST[e]
def s1(f,e): return C0*Y[e]*r1(e)/(1-f)
def s2(f,e,n=4): return U.cost(7,e,n,1-f)
def chain(q,n=332): return (1-q)**n
def qfor(loss,n): return 1-(1-loss)**(1/n)
X=lambda f:70+f/.6*560
def YY(c): return 340-(math.log10(c)-math.log10(.004))/(math.log10(.2)-math.log10(.004))*300
def svg():
    o=[]; a=o.append; B,O,G='#257de0','#c2560c','#6b7280'
    a('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 420" role="img" aria-label="Cost of a good gigabyte against the share of dead cells" font-family="Helvetica,Arial,sans-serif" font-size="13" fill="#111"><rect width="760" height="420" fill="#fff"/>')
    T=lambda x,y,s,an='start',c='#111':a(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{an}" fill="{c}">{s}</text>')
    for c in (.005,.01,.02,.05,.1,.2): a(f'<path d="M70 {YY(c):.1f}H630" stroke="#e5e7eb"/>'); T(62,YY(c)+4,f'${c:g}','end')
    for f in range(0,61,10): T(X(f/100),360,f'{f}%','middle')
    T(350,382,'Share of dead cells','middle'); T(70,24,'Cost of a good gigabyte, $, good to plain assumptions (log scale)')
    def draw(fn,c,lo,hi):
        p=[lo+(hi-lo)*i/40 for i in range(41)]; q=lambda e,s:' '.join(f'{X(f):.1f},{YY(fn(f,e)):.1f}' for f in s)
        a(f'<polygon points="{q(0,p)} {q(1,p[::-1])}" fill="{c}" opacity=".18"/>')
        for e in (0,1): a(f'<polyline points="{q(e,p)}" fill="none" stroke="{c}" stroke-width="2"/>')
    draw(s2,O,0,.6); draw(s1,B,0,.6)
    a(f'<path d="M70 {YY(C0):.1f}H630" stroke="{G}" stroke-width="2" stroke-dasharray="6 4"/>')
    for e in (0,1): a(f'<circle cx="{X(1-Y[e]):.1f}" cy="{YY(C0):.1f}" r="5" fill="{G}" stroke="#fff" stroke-width="2"/>')
    p=[i*.001 for i in range(0,216)]; a('<polyline points="'+' '.join(f'{X(f):.1f},{YY(v):.1f}' for f in p if (v:=C0*Y[0]*r1(0)/(1-f-h(f)))<.2)+f'" fill="none" stroke="#111" stroke-width="1.5" stroke-dasharray="2 3"/>')
    T(636,YY(C0)+4,'1. flash today'); T(636,YY(s1(.6,0))-12,'2. same factory,'); T(636,YY(s1(.6,0))+4,'less care'); T(636,YY(s2(.6,0))-8,'3. not drawn,'); T(636,YY(s2(.6,0))+8,'4 layers, 1 bit')
    T(X(.235),62,'2, if the map names every cell:'); T(X(.235),78,'the map eats all near 23%')
    T(70,406,'Dots: share of area lost today, our estimate. Lines 2 and 3 are calculated from estimates; we found no one who built them.',c='#555'); a('</svg>'); return ''.join(o)
if __name__=='__main__':
    print('share dead f | p(f)/p(today) must stay below | with 10% for code and map | map of every cell, bits per cell | left after such a map')
    for f in (.01,.1,.3,.5): print(f'  {f:.0%} | '+' / '.join(f'{rmax(f,e):.2f}' for e in (0,1))+' | '+' / '.join(f'{rmax(f,e,1.1):.2f}' for e in (0,1))+f' | {h(f):.2f} | {max(0,1-f-h(f)):.0%}')
    lo,hi=.1,.4
    for _ in range(60): m=(lo+hi)/2; lo,hi=(m,hi) if 1-m>h(m) else (lo,m)
    print(f'  a stored map of every cell uses up all good cells at f = {lo:.1%}')
    print('less care in the same factory: p/p(today) '+' / '.join(f'{r1(e):.2f}' for e in (0,1))+'; wins while f is below '+' / '.join(f'{1-Y[e]*r1(e):.0%}' for e in (0,1))+'; cost at f 1, 10, 30, 50%: '+', '.join(f'{s1(f,0):.3f} / {s1(f,1):.3f}' for f in (.01,.1,.3,.5)))
    print('not drawn, 4 layers, 7 nm, 1 bit, f 1, 10, 30, 50%: '+', '.join(f'{s2(f,0):.4f} / {s2(f,1):.4f}' for f in (.01,.1,.3,.5))+'; cheaper than $0.032 while f below '+' / '.join(f'{1-U.cost(7,e,4)/C0:.0%}' for e in (0,1)))
    print('whole units: chain of 332, a blocking cell takes the chain')
    for q in (1e-4,1e-3,.01,.1): print(f'  {q:g} of cells block: {chain(q):.3g} of chains left')
    print(f'  to lose 10% of chains: 1 cell in {1/qfor(.1,332):,.0f}; shorts between neighbouring plates, block lost: 1 pair in {1/qfor(.1,331):,.0f}')
    for N in (700,400): print(f'  grid {N} x {N}, a shorted crossing takes its two wires: to lose 10%, 1 crossing in {1/qfor(.1,2*N-1):,.0f}')
    print(f'  one layer of 332 lost but still conducting: {1/332:.1%}; a whole chip of 16 lost, mended by one spare chip: {1/16:.1%}')
    for g in (16,8):
        x=H.last(g)[1]; c=x['cells']+x['reading circuits']; print(f'machine, plain, {g} GB: now ${H.tot(x):.0f}; cells with circuits ${c:.0f}; with less care and no cell dead ${H.tot(x)-c*(1-Y[1]*r1(1)):.0f}')
    import os; os.makedirs('docs',exist_ok=True)
    open('docs/careless.svg','w').write(svg())
