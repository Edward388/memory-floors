#!/usr/bin/env python3
"""Leak of half-chosen cells, from measured curves, and what it does to the cost of the main goal. CALCULATED, NEVER BUILT.
Floor term changed: circuits that follow the number of bits."""
import math
import ten as T, endgame as E, ends as N
e2=(0,1); K='once'
# S: log10 of the current in A against V, read off two patent drawings by program (our reading, about 0.05 off). Silicon diodes of about 0.13 to 0.15 um, room temperature as far as the text goes: it gives no temperature and no number of cells
CURVE={'US7285464 fig. 3, diode':[(.1,-12.1),(.2,-11.5),(.3,-10.8),(.4,-9.94),(.5,-9.23),(.6,-8.37),(.7,-7.59),(.75,-7.2),(.8,-6.9),(.95,-6.05),(1.05,-5.64),(1.25,-5.22),(1.5,-4.95),(1.75,-4.77),(2.05,-4.61)],
 'US7830697 fig. 10, programmed':[(.1,-12.08),(.15,-11.72),(.2,-11.42),(.25,-11.03),(.3,-10.69),(.35,-10.37),(.4,-10.01),(.5,-9.30),(.6,-8.59),(.7,-7.86),(.75,-7.54),(.8,-7.23),(.9,-6.71),(.95,-6.48),(1.05,-6.14),(1.25,-5.68),(1.5,-5.30),(1.75,-5.02),(1.9,-4.91),(2.3,-4.66)]}
BACK=[[(.25,-13.85),(.55,-13.06),(1.1,-12.39),(2.05,-11.86)],[(.25,-11.9),(.55,-11.48),(1.1,-11.08),(2.05,-10.65)]]      # the other way round: the lowest and the highest curve seen in the two drawings; the last point of the second from the axis, by eye
SPREAD='US7706177 fig. 6: 8 cells, 2 to 35 uA at 2 V, median 15; US7830697 fig. 14: 13 cells, 6 to 20 uA'      # S, read by eye
def lin(c,v):
    for (a,x),(b,y) in zip(c,c[1:]):
        if v<=b: return 10**(x+(y-x)*(v-a)/(b-a))
    return 10**c[-1][1]
amp=lambda i,v:lin(list(CURVE.values())[i],v)
back=lambda e,v:lin(BACK[e],v)
ratio=lambda i,v,a=None:amp(i,v)/amp(i,a or v/2)
DRIFT=.05; WRITTEN=.5                # E: V a line may move while it is left alone; half of the cells are written
def split(e,a,heat=1.,v=None):
    """lines rest so that a half-chosen cell gets a volts forward and a resting cell v-2a backward. The chosen cell is a weak one (our current, a fifth of the curve in the plain case); the leaks are those of the whole curve"""
    v=v or E.VR[e]; i=1-0*e if e else 0; b=v-2*a; on=E.ION[e]; r=on/(WRITTEN*amp(i,a+DRIFT)*heat); back_=back(e,max(b,.25))*heat*WRITTEN
    hold=DRIFT*E.CC[e]/back_; rest=T.BITS*(1+1/8)*back_*b; return dict(a=a,b=b,r=r,hold=hold,rest=rest,swing=(v-a)/(v/2))
STEP_=5e-9                          # E: s to set one line again by 0.05 V: 0.3 to 3 ns for the charge through the switch, and the wire
AT=.3                               # V forward on a half-chosen cell, chosen: room for 3 times more leak forward, and little leak backward
def cost(e,a=None,heat=1.,r=None,small=1.,on=None):
    """-> the whole memory. a None: lines rest at half, with the ratio r. small: a smaller cell passes this much less of every current; on: of the reading current, if that differs"""
    on=small if on is None else on
    tup=lambda old,x:tuple(x if i==e else y for i,y in enumerate(old)); one=dict(SWING=tup(T.SWING,1.),BACKW=tup(T.BACKW,0.),AGAIN=tup(T.AGAIN,0.))
    if a is None:
        with N.put(T,DIODE=tup(T.DIODE,r),**one): return dict(c=T.cost(e,K),two=0)
    s=split(e,a,heat); s['r']*=on/small; s['hold']/=small; s['rest']*=small; best=None
    for two in (0,1):
        busy=64*STEP_/s['hold']
        if not two and busy>.4: continue
        with N.put(T,DIODE=tup(T.DIODE,min(s['r'],1e5)),SWITCH=tuple(x*(1+two) for x in T.SWITCH),SWING=tup(T.SWING,s['swing']),BACKW=tup(T.BACKW,s['rest']),AGAIN=tup(T.AGAIN,0. if two else busy)),N.put(E,ION=tup(E.ION,E.ION[e]*on)):
            try: c=T.cost(e,K); m=T.mach(e,K)
            except Exception: continue
        if c<1e4 and (best is None or c<best['c']): best=dict(s,c=c,two=two,busy=busy,k=m['k'],W=m['W'])
    return best
def least(e,**k): return min((x for x in (cost(e,a,**k) for a in (.1,.15,.2,.25,.3,.35,.4)) if x),key=lambda x:x['c'])
def series(i):
    """curve i as a diode and one fixed resistance: V for a factor of ten, log10 A at 0 V, ohm. The resistance is the median over the points from 1.25 V up"""
    c=list(CURVE.values())[i]; lo=[p for p in c if .35<=p[0]<=.8]; n=len(lo); x=sum(p[0] for p in lo)/n; y=sum(p[1] for p in lo)/n; b=sum((p[0]-x)*(p[1]-y) for p in lo)/sum((p[0]-x)**2 for p in lo); a=y-b*x
    r=sorted((v-(z-a)/b)/10**z for v,z in c if v>=1.25); return 1/b,a,r[len(r)//2]
def smaller(i,v,area=1/40,res=1.):
    """A at v when the diode has `area` of the one measured and the resistance is `res` times larger"""
    d,a,r=series(i); lo,hi=0.,1e-2
    for _ in range(80):
        q=(lo+hi)/2
        if q*r*res+(math.log10(q/area)-a)*d>v: hi=q
        else: lo=q
    return lo
def sizes(e):
    """the cell 40 times smaller in area: cost if the resistance belongs to the broken spot, and if it belongs to the silicon"""
    i=1 if e else 0; v=E.VR[e]; now=smaller(i,v,1.); return [(smaller(i,v,1/40,k),least(e,small=1/40,on=smaller(i,v,1/40,k)/now)['c']) for k in (1.,40.)]
def check():
    """the numbers that ten.py uses are the ones of these curves"""
    s=[split(e,AT) for e in e2]; near=lambda a,b:abs(a-b)<=.01*abs(b)
    assert all(T.DIODE[e]<=s[e]['r'] for e in e2),s; assert all(near(T.SWING[e],s[e]['swing']) and near(T.BACKW[e],s[e]['rest']) and abs(T.AGAIN[e]-64*STEP_/s[e]['hold'])<.002 for e in e2),s
if __name__=='__main__':
    check()
    for i,n in enumerate(CURVE): print(n,{v:f'{amp(i,v)*1e6:.2g} uA; against half of it {ratio(i,v):.0f}; against 0.25 V {ratio(i,v,.25):.0f}, 0.3 V {ratio(i,v,.3):.0f}' for v in (1.,1.5,2.)})
    print('spread of the chosen cell:',SPREAD)
    print('now',[round(T.cost(e,K),1) for e in e2],'split',[{k:float(f'{v:.3g}') for k,v in split(e,AT).items()} for e in e2])
    print('lines at half, plain, ratio 175:',round(cost(1,r=ratio(1,1.5))['c']),'good, 1,000 and 2,450:',[round(cost(0,r=r)['c']) for r in (ratio(1,1.),ratio(0,1.))])
    for n,k in (('as measured',{}),('leaks 3 times more, heat',dict(heat=3.)),('10 times',dict(heat=10.)),('30 times',dict(heat=30.)),('a smaller cell, all currents / 3',dict(small=1/3)),('/ 10',dict(small=.1)),('/ 40, like the area',dict(small=.025)),('/ 10 and heat 10',dict(small=.1,heat=10.))):
        for e in e2:
            x=least(e,**k); print(n,('good','plain')[e],{a:float(f'{b:.3g}') for a,b in x.items()})
