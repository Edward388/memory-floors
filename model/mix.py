#!/usr/bin/env python3
"""What is read for every word in two states, the rest in four. Rule: docs/mix.md, written before the run. CALCULATED, NEVER BUILT. usage: mix.py | mix.py draws N | mix.py again"""
import sys,math,json,pathlib
import salvage as V
T,C,DN,M=V.T,V.C,V.DN,V.M; R,F,E,put=DN.R,DN.R.F,T.E,V.put; e2=(0,1); SKEW=(1.05,.65)      # good, plain: here calls that gather on a few experts help, so the plain case takes the weaker end
from concurrent.futures import ProcessPoolExecutor
ON=dict(FINE=True,SAVE=True); DRAWN=(.775,.873); D=DN.D
def split(x,e):
    """x: share of the experts in two states, the most called first. (share of the stored bits, share of the reading) in two states"""
    qa=D['a']/D['gb']; p=R.traffic(D,e,1.); ra=D['a']*1e9*p[2]/E.PERWORD[e]; z=sorted((math.exp(SKEW[e]*i) for i in F.ZQ),reverse=True); c=sum(z[:round(len(z)*x)])/sum(z)
    c=max(0.,c-3*math.sqrt(c*(1-c)/(58*8*D['n'][e]))) if 0<x<1 else c
    return qa+x*(1-qa),ra+c*(1-ra)
def mixed(x): return None if x is None else tuple(split(x,e) for e in e2)
def point(j):
    """j: x or 'two' or 'four', options"""
    x,o=j[0],dict(j[1]); st=o.pop('STIFF',(False,True)); a=C.A14 if x=='two' else C.B14
    with put(T,STIFF=st,MIX=None if x in ('two','four') else mixed(x),**{**ON,**o}): c,m=V.single(a,'lots')
    return c,[{k:m[e].get(k) for k in ('L','k','k1','n','area','cells','lines','sense','mult','spare','y','circ','store','shell','W')} for e in e2]
XS=('two','four',0.,.02,.05,.1,.2,.3,.4,.5,.65,.8,1.); KS=(0.,.1,.2,.3,.4,.5,.6,.7,.8,.9,1.)
def lack(c): return max(0,c[0]-10)+max(0,c[1]-50)
import random
NEW={**V.NEW,'circuit that reads both ways':(('MODES',.03,.2),)}
def draws(n):
    d=V.draws(n); r=random.Random(20270102); q=[(r.random(),r.random()) for _ in range(10000)][:n]
    return [{**u,'circuit that reads both ways':a,'calls that gather':b} for u,(a,b) in zip(d,q)]
def tab(x,st):
    with put(T,STIFF=st,MIX=mixed(x),APART=True,**ON): return C.tabof(C.B14,st)
def work(j):
    global SKEW
    x,st,tb,us=j; o=[]; a=C.B14; keep=SKEW
    for u in us:
        v={k:z for k,z in u.items() if k not in NEW and k!='calls that gather'}; new={n:(getattr(T,n)[0],M.SH.at(u[g],lo,hi,'log')) for g,ns in NEW.items() for n,lo,hi in ns}
        SKEW=(1.05,1.05*(1-u['calls that gather']))          # from the good end to no gathering at all
        with put(T,STIFF=st,APART=True,MIX=mixed(x),**{**ON,**new}),put(V.X1,AIM=a): o.append(V.W.pair('lots','film',250.,tb,v))
    SKEW=keep; return o
def shake(n,cases):
    us=draws(n)
    with ProcessPoolExecutor(8) as p:
        t=[p.submit(tab,*c) for c in cases]; f=[[p.submit(work,(*c,q.result(),us[m::40])) for m in range(40)] for c,q in zip(cases,t)]
        for c,g in zip(cases,f): z=[x for q in g for x in q.result()]; yield c,dict(make=C.sums([x[0] for x in z]),all=C.sums([x[1] for x in z]))
OUT=V.R/'results/mix.txt'; DRAWS=V.R/'results/mix_draws.txt'; BEST=.55
A_=('APART',True); D_=('STIFF',DRAWN)
def jobs():
    """(name, share of the experts in two states, options)"""
    yield 'two states','two',(); yield 'four states','four',(); yield 'two states, drawn area','two',(D_,)
    for x in (0.,.1,.2,.3,.4,.5,BEST,.6,.8): yield 'same layers',x,(); yield 'two kinds of layers',x,(A_,)
    for x in (.4,.45,.5,BEST,.6): yield 'two kinds of layers, drawn area',x,(A_,D_)
    for k in KS:
        for x,o in (('two',()),(BEST,(A_,))): yield f'cannot be saved {k:.0%}',x,(*o,('KILL',(k,k)))
def told(): return [json.loads(l) for l in OUT.read_text().splitlines()]
def drawn(): return [json.loads(l) for l in DRAWS.read_text().splitlines()]
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='draws':
        n=int(sys.argv[2])
        with open(DRAWS,'w') as f:
            for c,r in shake(n,[(BEST,s) for s in ((False,True),DRAWN)]): f.write(json.dumps(dict(x=c[0],area=c[1],n=n,**r))+'\n')
        sys.exit()
    js=list(jobs()); again='again' in sys.argv; js=[j for j in js if j[1] in ('two',BEST) and 'cannot' not in j[0]] if again else js
    with ProcessPoolExecutor(8) as p: o=list(p.map(point,[j[1:] for j in js]))
    if again:
        t={(x['name'],x['x']):x['case'] for x in told()}; ok=all(abs(a-b)<1e-6 for j,(c,_) in zip(js,o) for a,b in zip(c,t[j[0],j[1]])); print('ok' if ok else 'OFF'); sys.exit(not ok)
    with open(OUT,'w') as f:
        for j,(c,m) in zip(js,o): f.write(json.dumps(dict(name=j[0],x=j[1],case=c,machine=m))+'\n'); print(j[0],j[1],'%.2f/%.2f lack %.2f'%(*c,lack(c)),'L %s/%s'%tuple(q['L'] for q in m))
