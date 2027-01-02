#!/usr/bin/env python3
"""Chips that are not thrown away, one plate for two layers, and every number of layers. Rule: docs/salvage.md, written before the run. CALCULATED, NEVER BUILT. usage: salvage.py [draws] | again"""
import sys,json,pathlib
import cross as C,twice as W,lots1 as M,dense as DN,design1 as X1,ten as T
from concurrent.futures import ProcessPoolExecutor
from ends import put
e2=(0,1); R=pathlib.Path(__file__).resolve().parent.parent; OUT=R/'results/salvage.txt'
ON=(('steps',dict(FINE=False)),('every',dict(FINE=True)),('bad parts off',dict(FINE=True,SAVE=True)),('one plate for two',dict(FINE=True,TWO=True)),('both',dict(FINE=True,SAVE=True,TWO=True)))
FILM4={k:v for k,v in X1.AIM.items() if k!='stamp'}
def single(a,how='new'):
    """[good, plain], making alone, and the machines"""
    if how=='once': return [T.cost(i,'once') for i in e2],[T.mach(i,'once') for i in e2]
    with put(X1,AIM=a): o=getattr(M.ends,'__wrapped__',M.ends)()
    i=(4,5) if how=='lots' else (0,1); return [o[j]['all']-o[j]['five'] for j in i],[o[j] for j in i]
def waves():
    tab=DN.table(X1.AIM)[0]
    with put(T,TABLE=tab): o=[M.waved(e,tab,None,True) for e in e2]
    return [x['cost'] for x in o],o
ROW=(('Our design today','once',None),('Film switches, multipliers for 4 bits','new',FILM4),('The design we aim at, 1.0','new',X1.AIM),('1.0 with lines that draw lots','lots',X1.AIM),('1.0 with waves of 2 lines','wave',X1.AIM),('1.0 on a base of 14 nm','new',C.A14),('1.0 with lots, 14 nm','lots',C.A14),('1.0 with four states in a cell, 14 nm','new',C.B14),('1.0 with lots and four states, 14 nm','lots',C.B14),('1.0 with lots and three states, 14 nm','lots',{**C.A14,**DN.THREE}))      # the last one was added after the first look at the others
def point(how,a):
    with put(T,STIFF=(False,True)): return waves() if how=='wave' else single(a,how)
def row(j):
    i,k=j; nm,how,a=ROW[i]
    with put(T,**dict(ON)[k]): c,m=point(how,a)
    return c,[{x:(round(q[x],4) if isinstance(q[x],float) else q[x]) for x in ('L','n','area','y','spare','store','circ','shell') if x in q} for q in m]
import random
from functools import partial
T_=T; NEW={'faults that no spare saves':(('KILL',.1,.6),),'switching parts off':(('OFF',.02,.1),('ZONE',1.,4.),('MORE',1.25,2.)),'faults in clumps':(('NEXT',.1,.6),('CLUMP',2.,.5)),'price of one plate for two':(('PAIR',.65,1.1),),'faults and room with one plate':(('PFLT',1.5,4.),('PROOM',1.,1.4),('PSIG',1.1,1.6))}
def draws(n):
    d=M.draws(n); r=random.Random(20270101); q=[{k:r.random() for k in NEW} for _ in range(10000)][:n]
    return [{**u,**v} for u,v in zip(d,q)]
NOW=X1.NOW
def tabof(how,a): 
    with put(T,STIFF=(False,True)): return DN.table(X1.AIM if how=='wave' else NOW if how=='once' else a)[0]
def work(j):
    how,a,opt,tab,us=j; o=[]
    with put(T,STIFF=(False,True),**opt):
        for u in us:
            v={k:x for k,x in u.items() if k not in NEW}; new={n:(getattr(T,n)[0],M.SH.at(u[g],lo,hi,'log')) for g,ns in NEW.items() for n,lo,hi in ns}
            with put(T,**new):
                if how=='lots':
                    with put(X1,AIM=a): o.append(W.pair('lots','film',250.,tab,v))
                elif how=='wave': o.append(W.pair('lots','wave2',250.,tab,v))
                else: o.append(W.pair('new',NOW if how=='once' else a,250.,tab,v))
    return o
def shake(n,opts,names=None,hold={}):
    us=[{**u,**hold} for u in draws(n)]; js=[(i,k) for k in opts for i,x in enumerate(ROW) if names is None or x[0] in names]; o={}
    with ProcessPoolExecutor(8) as p:
        t={}
        for i,k in js:
            with put(T,**dict(ON)[k]): t[i,k]=p.submit(tabwork,ROW[i][1],ROW[i][2],dict(ON)[k])
        f={j:[p.submit(work,(ROW[j[0]][1],ROW[j[0]][2],dict(ON)[j[1]],t[j].result(),us[m::16])) for m in range(16)] for j in js}
        for j in js: c=[x for q in f[j] for x in q.result()]; yield ROW[j[0]][0],j[1],dict(make=C.sums([x[0] for x in c]),all=C.sums([x[1] for x in c]))
def tabwork(how,a,opt):
    with put(T,**opt): return tabof(how,a)
def told(): return [json.loads(l) for l in OUT.read_text().splitlines()]
def others():
    """HBM and DDR5 at 250 words, memory alone, as counted and with no chip thrown away (15% off the whole, more than the chips alone would give)"""
    R_=DN.R; f=lambda g:[g(DN.D,e,250)[0] if isinstance(g(DN.D,e,250),tuple) else g(DN.D,e,250)['cost'] for e in e2]; h,d=f(R_.hbm),f(R_.ddr); return h,d,[.85*x for x in h],[.85*x for x in d]
if __name__=='__main__':
    if 'again' in sys.argv:          # the three rows nearest the lines, point values only
        t={(x['name'],x['how']):x['case'] for x in told()}; js=[(i,k) for i,r in enumerate(ROW) if r[0] in ('1.0 with lots, 14 nm','1.0 with waves of 2 lines','Our design today') for k in ('every','bad parts off')]
        with ProcessPoolExecutor(6) as p: ok=all(abs(a-b)<1e-6 for j,(c,_) in zip(js,p.map(row,js)) for a,b in zip(c,t[ROW[j[0]][0],j[1]]))
        print('ok' if ok else 'OFF'); sys.exit(not ok)
    js=[(i,k) for i in range(len(ROW)) for k,_ in ON]; n=int(sys.argv[1]) if len(sys.argv)>1 else 10000
    with ProcessPoolExecutor(8) as p: o={(ROW[i][0],k):(c,m) for (i,k),(c,m) in zip(js,p.map(row,js))}
    r={(nm,k):x for nm,k,x in shake(n,('every','bad parts off'))}
    with open(OUT,'w') as f:
        for (nm,k),(c,m) in o.items(): f.write(json.dumps(dict(name=nm,how=k,case=c,machine=m,**({**r[nm,k],'n':n} if (nm,k) in r else {})))+'\n')
    for (nm,k),x in r.items(): print(nm,k,'%.1f/%.1f'%tuple(o[nm,k][0]),'u50 %.2f%%'%(100*x['make']['u50']/n))
