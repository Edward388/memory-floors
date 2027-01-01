#!/usr/bin/env python3
"""Ferroelectric cells in many layers: what stops 24? Plain end of ten.py, 8 bits, conversations at rest in flash (people.py). CALCULATED, NEVER BUILT.
Floor term: cells on one area (layers). Checks: the voltage to tell 0 from 1, pulses on cells that were not chosen, depth of the hole."""
import sys,json
import people as P,dc as X
T=X.T; E=X.E; Y=X.Y; N=(8,12,16,24,32,64)
DIST=1e6; LOST=.065          # S: a third of the writing voltage, 1e6 pulses, 6.5% of the charge lost (arXiv 2604.15131, two capacitors on each other, flat)
FILM=10.; GAP=(20.,20.)      # nm. film S; insulator between layers E
HOLE=(70.,32.); HIGH=(30.,20.)      # nm, as in AR of ten.py
def volts(e,l,k=16,floating=False):
    """V between 0 and 1 on a pillar of l layers with k pillars on a line; floating: cells not chosen are cut off"""
    return T.PR[e]*T.AR[e]/(k*E.CC[e]+(1 if floating else l)*T.CLIN[e])
def pulses(e,l,r=50): return (l-1)*r/X.D['s'][e]                       # a second, on a cell that is not chosen, when every layer of its pillar is read once a pass
def rewrite(e,l,r=50): return DIST/pulses(e,l,r)                       # s until it must be written again to stay inside what was measured
def deep(e,l): return l*(HIGH[e]+GAP[e]),l*(HIGH[e]+GAP[e])/(HOLE[e]+2*FILM)
def rows():
    o=[]
    for l in N:
        d,a=deep(1,l); o.append((l,volts(1,l),volts(1,l,floating=True),pulses(1,l)*5*Y,rewrite(1,l)/60,5*Y/rewrite(1,l)/T.FERE,d,a))
    return o
SWITCHED=(2.,1.5)            # E: with a film switch in every cell: times the area of a cell, times the cost of making a layer. Nobody's measurement
def cost(l,clin=None,switch=False):
    """$ for a GB, the machine with 384 people and long talks, and from how many people it loses on cost in the four uses, plain end"""
    a,b,c,d=T.LF,T.CLIN,E.CELL,E.STEP; T.LF=(a[0],l); T.CLIN=b if clin is None else (b[0],clin)
    if switch: E.CELL=(c[0],c[1]*SWITCHED[0]); E.STEP=(d[0],d[1]*SWITCHED[1])
    X.setup(**P.STEPS[4][1]); z=P.both(1,384,131072)[0]; g=z['conv']/X.model(384,1,131072,0)['kv']; w=[[P.first(1,n,k,m) for n,k,_ in X.SIT] for m in ('money','watt')]; T.LF,T.CLIN,E.CELL,E.STEP=a,b,c,d; X.setup(); return g,z['cost'],w
def table():
    o=[[l,f'${cost(l)[0]:.2f}',f'{v:.2f}'+(' (too little)' if v<T.DVF[1] else ''),f'{a:,.0f} billion',f'{m:,.0f} minutes',f'{w:,.0f} times'] for l,v,_,n,m,_,d,w in rows() for a in (n/1e9,)]
    return X.T_(o,('Layers','$ for 1 GB, plain case','Volts between 0 and 1 (0.10 needed)','Pulses on a cell that was not chosen, 5 years','Write it again every','Depth of the hole against its width'))
if __name__=='__main__':
    if sys.argv[1:]==['page']: print(json.dumps(dict(fer=table()))); sys.exit()
    for sw in (False,True):
        for l in (8,24,64): print(l,'layers, cells not chosen cut off,','with a switch in every cell' if sw else 'no cost for it','| $%.2f a GB, machine $%.0f | loses on cost, electricity by (short, long, short + reading, long + reading)'%cost(l,8e-17/l,sw)[:2],cost(l,8e-17/l,sw)[2])
    for x in rows(): print('layers %d | V %.3f (need %.2f), cut off %.2f | pulses in 5 y %.1e | rewrite every %.0f min, %.1e of its life | %.0f nm deep, %.0f times its width'%(x[0],x[1],T.DVF[1],*x[2:]))
    print('CC',E.CC,'CLIN',T.CLIN)
