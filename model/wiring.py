#!/usr/bin/env python3
"""In a row is AND, side by side is OR: how many cells survive, and which wiring is cheapest. Formulas proved in lean/Wiring.lean. CALCULATED, NEVER BUILT. (good end, plain end)
Floor term changed: density (more area for a cell) against the share of cells that work. Cells fail one by one; shorts, dead layers and dead lines are left out."""
import math
N=332; SIDE=(1.5,1.8)            # E: area of a cell with side lines (ladder) against a plain row, as in sieve.py
LESS=(.82,.94)                   # E: process cost with less care (careless.py)
row=lambda a,b,n=N:(1-a-b)*(1-a)**(n-1)
ladder=lambda a,b,n=N:(1-a-b)*(1-b)**(n-1)
mixed=lambda a,b,s,n=N:(1-a-b)*(1-a)**(s-1)*(1-b**s)**(n/s-1)
SS=(2,3,4,6,8,12,16,24,32,48,64,83,166)
def options(a,b,e):
    """(cost of a good cell against a perfect plain row, wiring, s)"""
    o=[(1/max(row(a,b),1e-300),'row',N),(SIDE[e]/max(ladder(a,b),1e-300),'ladder',1)]
    return o+[(SIDE[e]*(s+1)/s/max(mixed(a,b,s),1e-300),'mixed',s) for s in SS]       # one contact layer for each short row
best=lambda a,b,e:min(options(a,b,e))
COL={'row':'#257de0','ladder':'#f2c14e','mixed':'#8a5cc2'}; NAME={'row':'one row of 332','ladder':'ladder','mixed':'short rows side by side'}
LO,HI=-5,-.5; G=36
def svg():
    o=[]; A=o.append; A('<div class="wide"><svg viewBox="0 0 760 400" style="width:100%;min-width:560px;max-width:800px" role="img" aria-label="Map of the cheapest wiring against the share of blocked cells and of cells that are always on" font-family="inherit" font-size="13" fill="#111">')
    for e,x0 in ((0,70),(1,420)):
        w=290; c=w/G; A(f'<text x="{x0}" y="18" font-weight="bold">{("Good","Plain")[e]} assumptions</text>'); runs=[]
        for j in range(G):
            last=None
            for i in range(G+1):
                k=best(10**(LO+(i+.5)*(HI-LO)/G),10**(LO+(j+.5)*(HI-LO)/G),e)[1] if i<G else None
                if k!=last:
                    if last: A(f'<rect x="{x0+st*c:.1f}" y="{30+w-(j+1)*c:.1f}" width="{(i-st)*c+.2:.1f}" height="{c+.2:.1f}" fill="{COL[last]}"/>')
                    st,last=i,k
        P=lambda v:(math.log10(v)-LO)/(HI-LO)*w
        for v,t in ((1e-5,'0.001%'),(1e-4,'0.01%'),(1e-3,'0.1%'),(1e-2,'1%'),(1e-1,'10%')):
            A(f'<text x="{x0+P(v):.1f}" y="{30+w+18}" text-anchor="middle" fill="#555">{t}</text>'+(f'<text x="{x0-6}" y="{30+w-P(v)+4:.1f}" text-anchor="end" fill="#555">{t}</text>' if e==0 else ''))
        for v in (1e-3,1e-2,1e-1): z=best(v,v,e); A(f'<circle cx="{x0+P(v):.1f}" cy="{30+w-P(v):.1f}" r="4" fill="#111" stroke="#fff" stroke-width="2"/><text x="{x0+P(v)-8:.1f}" y="{30+w-P(v)-8:.1f}" text-anchor="end" fill="{"#fff" if z[1]!="ladder" else "#111"}" font-weight="bold">{z[0]:.1f}</text>')
        A(f'<text x="{x0+w/2}" y="{30+w+38}" text-anchor="middle" fill="#555">cells that block</text>')
    A('<text transform="translate(14,175) rotate(-90)" text-anchor="middle" fill="#555">cells that are always on</text>')
    for i,k in enumerate(COL): A(f'<rect x="{70+i*190}" y="378" width="14" height="14" fill="{COL[k]}"/><text x="{90+i*190}" y="390">{NAME[k]}</text>')
    A('</svg></div>'); return ''.join(o)
def table():
    import fewer as F; r=[]; pc=lambda x:f'{x:.0%}' if x>=.095 else (f'{x:.1%}' if x>=.001 else 'under 0.1%')
    for a,b in ((1e-3,1e-3),(1e-2,1e-2),(1e-2,1e-4),(1e-4,1e-2),(.1,.1)):
        m=max((mixed(a,b,s),s) for s in SS); z=[best(a,b,e) for e in (0,1)]
        r.append(F.row(f'{a:.2%}'.replace('.00',''),f'{b:.2%}'.replace('.00',''),pc(row(a,b)),pc(ladder(a,b)),f'{pc(m[0])}, rows of {m[1]}',' / '.join(f'{x[0]:.1f}' for x in z)+' times, '+' / '.join(dict.fromkeys(NAME[x[1]] for x in z))))
    return F.head('Cells that block','Always on','Usable, one row of 332','Ladder','Short rows side by side','Cheapest: cost of a good cell against a row without faults')+'\n'.join(r)+F.END
def quad(a,b): return (1-(1-a)**2)**2,1-(1-b*b)**2     # two pairs side by side, each of two in a row, for ONE bit: (blocks, always on)
if __name__=='__main__':
    import re
    print(re.sub('<[^>]+>','|',table()).replace('||','|'))
    for e in (0,1):
        lo,hi=1e-7,.1
        for _ in range(60): m=(lo*hi)**.5; lo,hi=(m,hi) if best(m,m,e)[1]=='row' else (lo,m)
        print(('good','plain')[e],f'one row is cheapest while a = b is below {lo:.3%}'); print('  less care pays with a row while a + b small: survive >',LESS[e],f': a below {1-LESS[e]**(1/N):.3%}'); print('  at 1% + 1% process cost must fall to',round(1/best(.01,.01,e)[0],2),'of today; least care can give with side lines:',round(1/min(SIDE[e]*(s+1)/s for s in SS),2))
    q=quad(.01,.01); print('Moore-Shannon square of 4 for one bit, 1%% + 1%%: blocks %.2e, always on %.2e; row of 332 such: %.3f usable, 4 cells a bit'%(*q,row(*q)))
