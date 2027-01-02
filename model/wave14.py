#!/usr/bin/env python3
"""Waves of 2 lines on a base of 14 nm, and two kinds of layers on top. Rule: docs/wave14.md, written before the run. CALCULATED, NEVER BUILT. usage: wave14.py | wave14.py draws [N] | wave14.py again"""
import sys,json,random,pathlib
import salvage as V,mix as X,lots as L,cross as C
from concurrent.futures import ProcessPoolExecutor
T,DN,M,X1,put=V.T,V.DN,V.M,V.X1,V.put; e2=(0,1); ON=X.ON; OUT=V.R/'results/wave14.txt'; DRAWS=V.R/'results/wave14_draws.txt'
GOOD_,BAD_=(.608,.654),(.775,.873); XS=(0.,.1,.2,.3,.4,.5,.55,.6,.7,.8,.9); NEWSEED=20270201
def opts(x,node,snaps): return dict(NODE=node,SNAPS=snaps,MIX=None if x is None else X.mixed(x))
def tab(node='14'):
    with put(T,STIFF=(False,True),**ON): return DN.table(C.A14 if node=='14' else X1.AIM)[0]
def point(j):
    """x: share of the experts in two states, None: all; node; SNAPS; options of ten.py"""
    nm,x,node,sn,o=j; tb=tab(node)
    with put(T,STIFF=(False,True),TABLE=tb,**{**ON,**dict(o)}),put(L,**opts(x,node,sn)): r=[M.waved(e,tb,None,True) for e in e2]
    return [z.get('cost',9999.) for z in r],[z['all'] for z in r],[{k:z.get(k) for k in ('L','k','k2','n','area','cells','take','start','mult','layers','base','shell','watt','ns')} for z in r]
def fresh(n):
    """draws that were not used to choose anything"""
    r=random.Random(NEWSEED); return [{k:r.random() for k in u} for u in X.draws(n)]
def work(j):
    x,node,sn,tb,us=j; o=[]; keep=X.SKEW
    for u in us:
        v={k:z for k,z in u.items() if k not in X.NEW and k!='calls that gather'}; new={n:(getattr(T,n)[0],M.SH.at(u[g],lo,hi,'log')) for g,ns in X.NEW.items() for n,lo,hi in ns}
        X.SKEW=(1.05,1.05*(1-u['calls that gather']))
        with put(T,STIFF=(False,True),**{**ON,**new}),put(L,**opts(x,node,sn)): o.append(V.W.pair('lots','wave2',250.,tb,v))
    X.SKEW=keep; return o
def shake(n,cases):
    d={False:X.draws(n),True:fresh(n)}
    with ProcessPoolExecutor(8) as p:
        t={nd:p.submit(tab,nd) for nd in {c[2] for c in cases}}; f=[[p.submit(work,(*c[1:4],t[c[2]].result(),d[c[4]][m::16])) for m in range(16)] for c in cases]
        for c,g in zip(cases,f): z=[a for q in g for a in q.result()]; yield c,dict(make=C.sums([a[0] for a in z]),all=C.sums([a[1] for a in z]))
def jobs():
    yield '28 nm',None,'28',None,(); yield '14 nm',None,'14',None,()
    for x in XS: yield '14 nm, two kinds of layers',x,'14',None,()
def told(): return [json.loads(l) for l in OUT.read_text().splitlines()]
def best(): return min((x for x in told() if x['name']=='14 nm, two kinds of layers'),key=lambda x:C.lacks(*x['case']))['x']
def ends(x):
    nm='14 nm' if x is None else '14 nm, two kinds of layers'
    return [(nm+t,x,'14',sn,o) for t,sn,o in ((', drawn good end',GOOD_,()),(', drawn bad end',BAD_,()),(', 30% cannot be saved',None,(('KILL',(.3,.3)),)),(', drawn bad end, 30% cannot be saved',BAD_,(('KILL',(.3,.3)),)))]
if __name__=='__main__':
    a=sys.argv[1:]
    if a[:1]==['draws']:          # draws [N] [one]: 'one' leaves out the two kinds of layers, which take over an hour
        n=int(a[1]) if len(a)>1 else 10000; b=best(); K=2 if 'one' in a else 4
        with open(DRAWS,'w') as f:
            for c,r in shake(n,[('14 nm',None,'14',None,False),('14 nm',None,'14',None,True),('14 nm, two kinds of layers',b,'14',None,False),('14 nm, two kinds of layers',b,'14',None,True)][:K]): f.write(json.dumps(dict(name=c[0],x=c[1],new=c[4],n=n,**r))+'\n'); print(c,'mid %.1f lo %.1f hi %.1f worst %.0f u50 %.2f%% u40 %.2f%% elec mid %.1f u50 %.2f%%'%(*[r['make'][k] for k in ('mid','lo','hi','worst')],100*r['make']['u50']/n,100*r['make']['u40']/n,r['all']['mid'],100*r['all']['u50']/n),flush=True)
        sys.exit()
    js=list(jobs()); again='again' in a; js=js[:2] if again else js
    with ProcessPoolExecutor(8) as p:
        o=list(p.map(point,js))
        if again: t={(z['name'],z['x']):z['case'] for z in told()}; ok=all(abs(u-v)<1e-6 for j,(c,_,_) in zip(js,o) for u,v in zip(c,t[j[0],j[1]])); print('ok' if ok else 'OFF'); sys.exit(not ok)
        b=min((C.lacks(*c),j[1]) for j,(c,_,_) in zip(js,o) if j[1] is not None)[1]; more=ends(None)+ends(b); js+=more; o+=list(p.map(point,more))
    with open(OUT,'w') as f:
        for j,(c,al,m) in zip(js,o): f.write(json.dumps(dict(name=j[0],x=j[1],case=c,all=al,machine=m))+'\n'); print(j[0],j[1],'%.2f/%.2f lack %.2f elec %.1f/%.1f'%(*c,C.lacks(*c),*al),*['L %s k %s/%s n %s cells %.0f take %.0f start %.0f mult %.0f layers %.1f base %.1f shell %.1f'%tuple(q[k] if q.get(k) is not None else 0 for k in ('L','k','k2','n','cells','take','start','mult','layers','base','shell')) for q in m],sep=' | ')
