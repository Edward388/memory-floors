#!/usr/bin/env python3
"""How small can the circuit be that tells 0 from 1? Pelgrom's law, and three ways round it. Rule: docs/sense.md. CALCULATED. usage: sense.py | sense.py draws"""
import sys,json,pathlib
import cross as C,twice as W,lots1 as M,dense as DN,design1 as X1,ten as T
from concurrent.futures import ProcessPoolExecutor
from ends import put
E=T.E; e2=(0,1); OUT=pathlib.Path(__file__).resolve().parent.parent/'results/sense.txt'
AVT={'28':(2.53,2.87),'14':(1.4,1.5)}; Z=(3.7,5.2); PAIRS=(1,3); LAY=(4,8)      # mV um (S2); sigmas; E; E
def bound(e,node='28',dv=None,left=1.):
    """um2 that mismatch asks for: pairs x two transistors x gate area x layout. left: share of the spread left after the circuit corrects itself"""
    s=(dv or E.DV[e])*1e3/2/Z[e]; wl=PAIRS[e]*(AVT[node][e]*left/s)**2; return PAIRS[e]*2*wl*LAY[e]
def plain(a,**o):
    """[good, plain] with lots and with other numbers of endgame"""
    with put(E,**o): return C.point(a)[1]
F=(1.,.8375,.675,.5125,.35)                       # size left on the base of 14 nm
BIT=(4,6); LATCH=(1.,1.5); TUNE=(1.,2.); LEFT=(1/5,1/3); MORE=(1.05,1.2)        # correcting at power on, docs/sense.md section 3, all E
def fixed(f):
    """(what SA becomes, electricity of a sensing) with the correction, so that SA times f is the area on 14 nm"""
    o=[]
    for e in e2: o.append(E.SA[e]-bound(e)+bound(e,left=LEFT[e])+(BIT[e]*LATCH[e]*.35+TUNE[e])/f)
    return tuple(o),tuple(x*m for x,m in zip(E.SENSE,MORE))
def sweep(n):
    us=M.draws(n); rows=[]
    with ProcessPoolExecutor(8) as p:
        for fix in (False,True):
            for f in F:
                sa,se=fixed(f) if fix else (E.SA,E.SENSE); st=(f,f)
                with put(E,SA=sa,SENSE=se),put(T,STIFF=st): g,b=C.point(C.B14)[1]; tab=DN.table(C.B14)[0]
                rows.append((fix,f,sa,se,g,b,[p.submit(job,sa,se,(C.B14,st,tab),us[i::16]) for i in range(16)]))
        for fix,f,sa,se,g,b,fu in rows:
            c=[x for q in fu for x in q.result()]; yield dict(fix=fix,f=f,sa=[round(x,2) for x in sa],good=g,plain=b,n=n,make=C.sums([x[0] for x in c]),all=C.sums([x[1] for x in c]))
def job(sa,se,a,us):
    with put(E,SA=sa,SENSE=se): SH=W.RS.SH; old=SH.REST['telling 0 from 1']; SH.REST['telling 0 from 1']=tuple((o,k,sa[0],sa[1]*2) if k=='SA' else (o,k,x,y) for o,k,x,y in old); r=C.work(('lots',a[0],a[1],a[2],us)); SH.REST['telling 0 from 1']=old; return r
if __name__=='__main__':
    lines=[]; say=lambda o:(lines.append(json.dumps(o)),print(o,flush=True))
    if 'sweep' in sys.argv:
        for r in sweep(int(sys.argv[2]) if len(sys.argv)>2 else 10000): say(r)
        OUT=OUT.with_name('sense_sweep.txt')
    elif 'draws' not in sys.argv:
        for n in AVT: say(dict(bound=n,um2=[round(bound(e,n),3) for e in e2],circuit=list(E.SA)))
        for d in (1,2,4): say(dict(signal=d,um2=[round(bound(e,'28',E.DV[e]*d),3) for e in e2]))
        for nm,st in (('does not shrink',(False,True)),('shrinks like logic',(False,False))):
            with put(T,STIFF=st):
                for s in (1,2): 
                    f=[E.SA[e]-bound(e)+bound(e,'28',E.DV[e]*s) for e in e2]; say(dict(case=nm,way=f'signal x{s}',lots=plain(C.A14,DV=tuple(x*s for x in E.DV),SA=tuple(f)),four=plain(C.B14,DV=tuple(x*s for x in E.DV),SA=tuple(f))))
                f=[E.SA[e]-bound(e)+bound(e,left=.2) for e in e2]; say(dict(case=nm,way='corrects itself, a fifth of the spread left, 5 / 10 ns more for each read',sa=f,lots=plain(C.A14,SA=tuple(f),TAU=(E.TAU[0]+5e-9,E.TAU[1]+10e-9)),four=plain(C.B14,SA=tuple(f),TAU=(E.TAU[0]+5e-9,E.TAU[1]+10e-9))))
                say(dict(case=nm,way='corrected at power on, a fifth left, no time in a read',lots=plain(C.A14,SA=tuple(f)),four=plain(C.B14,SA=tuple(f))))
    else:
        n=10000; us=M.draws(n); a=C.B14; tab=C.tabof(a,(False,False))
        with ProcessPoolExecutor(8) as p:
            c=[x for q in p.map(C.work,[('lots',a,(False,False),tab,us[i::16]) for i in range(16)]) for x in q]; say(dict(name='lots and four states, 14 nm, circuit shrinks like logic',n=n,make=C.sums([x[0] for x in c]),all=C.sums([x[1] for x in c])))
    open(OUT,'a' if 'draws' in sys.argv else 'w').write('\n'.join(lines)+'\n')
