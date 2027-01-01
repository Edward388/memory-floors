#!/usr/bin/env python3
"""The main goal, plain case: which numbers are still guesses, and how much each one weighs. CALCULATED, NEVER BUILT.
Floor term changed: none; this is a list of what the count rests on."""
import ten as T, endgame as E
from ends import put
G,P,M,C='guess','public, partly','measured elsewhere','our choice'
# name, where it lives, factor that makes it worse, what it rests on, a note
ROWS=(
 ('Switch at the end of each line, um2 at 28 nm',T,'SWITCH',2,G,'it must hold the writing voltage'),
 ('Circuit that tells 0 from 1, um2',E,'SA',2,P,'three layouts at 28 nm, from search extracts; made for other memories'),
 ('Time to tell 0 from 1, ns',E,'TAU',2,P,'26 ns measured on a written-once memory at 90 nm, cells under 0.2 uA; 5 ns on a 22 nm chip with resistance cells'),
 ('Drawing one layer, $ a wafer',E,'DRAW',2,P,'average step of a 28 nm process, times 3 for double patterning; the step that cuts line ends is a guess'),
 ('Chosen against half-chosen cell',T,'DIODE',.5,M,'larger cells, not hot'),
 ('Current of a cell, uA',E,'ION',.5,M,'larger cells; see the two cases above'),
 ('Area lost to faults, share for each mm2',E,'LOSS',2,G,'no published number for 28 nm found'),
 ('Share of chips lost for each layer',E,'YL',2,G,''),
 ('Charge of a line, fF a cell',E,'CC',2,G,''),
 ('Step that a circuit can tell, V',E,'DV',2,G,''),
 ('Resistance of a line, ohm a cell',T,'RL',2,G,'from the thickness of the line and a guess for narrow metal'),
 ('Circuit that drives a line, um2, shared',E,'DRV',2,G,''),
 ('Reading voltage, V',E,'VR',4/3,C,'films that break at 3 V must stand it'),
 ('Test of a chip, $',T.M,'TEST',2,G,''),
 ('Placing a chip and its wires, $',T.Q,'WIRE',2,G,''),
 ('Package, $',T.H,'BIG',2,G,''),
 ('Power chip, $',T.H,'POWER',2,G,''),
 ('Multipliers, mm2',T,'TABLE:busy',1.5,P,'from published multipliers at 45 nm; the timetable is ours'),
 ('Wires between chips, mm2',T,'TABLE:link',2,P,'speed shown at 28 nm, area a guess'),
 ('Resistance cells for the conversation, um2',E,'CELL',2,G,'seen from above, holes through all layers'),
 ('Holes and stairs for those cells, $ a wafer',E,'FIX',2,G,''),
 ('Price of a 28 nm wafer, $',E,'PROC',1.15,P,'an estimate by others; makers do not publish it'))
K='once'
def one(a):
    i,how=a; _,o,n,f,*_r=ROWS[i]
    if n=='PROC': 
        if how=='good': return None
        with put(T,NODE={k:(s,w*(f if k=='28' else 1)) for k,(s,w) in T.NODE.items()}): return T.cost(1,K)
    if ':' in n:
        a_,b=n.split(':'); d=getattr(o,a_); v=d[b]; x=v[0]*(T.V.work(0,T.W0)/T.V.work(1,T.W0) if b=='busy' else 1) if how=='good' else v[1]*f
        with put(o,**{a_:dict(d,**{b:(v[0],x)})}): return T.cost(1,K)
    v=getattr(o,n); x=v[0] if how=='good' else v[1]*f
    with put(o,**{n:(v[0],x)}): return T.cost(1,K)
def value(i):
    _,o,n,*_r=ROWS[i]; s={'TAU':1e9,'ION':1e6,'CC':1e15}.get(n,1)
    if n=='PROC': return 3000.,3000.
    if ':' in n:
        b=n.split(':')[1]; d=o.TABLE[b]; return tuple(x*(T.V.work(e,T.W0) if b=='busy' else 1) for e,x in enumerate(d))
    v=getattr(o,n); return v[0]*s,v[1]*s
def table():
    jobs=[(i,h) for i in range(len(ROWS)) for h in ('good','bad')]
    r={j:one(j) for j in jobs}
    now=T.cost(1,K); o=[dict(name=ROWS[i][0],v=value(i),good=r[i,'good'],bad=r[i,'bad'],f=ROWS[i][3],kind=ROWS[i][4],note=ROWS[i][5]) for i in range(len(ROWS))]
    return now,sorted(o,key=lambda x:-(x['bad']-min(now,x['good'] or now)))
def count(o): return {k:sum(x['kind']==k for x in o) for k in (G,P,M,C)}
if __name__=='__main__':
    now,o=table(); print('plain case now',round(now,1),count(o))
    for x in o: print(f"{x['name']} | good {x['v'][0]:.3g} plain {x['v'][1]:.3g} | at the good value ${x['good'] or now:.0f} | {x['f']:.3g} times: ${x['bad']:.0f} | {x['kind']} | {x['note']}")
