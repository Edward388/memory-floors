#!/usr/bin/env python3
"""Flash, HBM and DDR5 for one person: making alone, and with five years of electricity. MEMORY ALONE: the processor's electricity is left out on every side. 10,000 words written and 140,000 read a day (own.py), nothing drawn when nobody asks.
Two ways: 'each' reads all the weights it needs again for every word, also for words of a question (the way twice.py counts the new memory); 'once' reads the weights one time for a whole question, so that only written words count. 'once' leaves out the little that a question still needs.
In the 10,000 draws the watts stay at the plain end and just the price of electricity moves. usage: twiceflash.py [again]"""
import sys,json,random,functools
import lots1 as M,design1 as X1,rescore as RS,ruler as R,v32 as Q
from concurrent.futures import ProcessPoolExecutor
N=RS.N; O=M.O; OUT=RS.T.F.R_/'twice_flash.txt' if hasattr(RS.T.F,'R_') else M.L.R_/'twice_flash.txt'; e2=(0,1); WAYS=dict(each=sum(O.WORDS),once=O.WORDS[0])
five=lambda W,r,way,kwh:W/1e3*5*8766*WAYS[way]/r/86400*kwh
def table():
    o=[]
    for nm,m in (('V3.2',R.D32),('K3',R.K3)):
        for r in (20,50,100):
            v=Q.row(m,r); o.append(dict(name=nm,r=r,**{k:dict(make=v[a],W=v[w],**{y:[v[a][e]+five(v[w][e],r,y,M.KWH[e]) for e in e2] for y in WAYS}) for k,a,w in (('ours','ours','W'),('hbm','hbm','hW'),('ddr','ddr','dW'))}))
    return o
def watt(w): return (X1.best(e=1)['W'] if w=='best point' else R.ours(R.K3 if w=='K3' else R.D32,1,20,zero=Q.z)['watts'])
def price(j): return [RS.fprice(u)[0] if j[0]=='now' else X1.fprice(j[0],u)[0] for u in j[1]]
def run(n):
    d=X1.fdraws(n); g=random.Random(RS.SEED+5); k=[RS.SH.at(g.random(),M.KWH[0],M.KWH[2],'log') for _ in d]
    with ProcessPoolExecutor(5) as p:
        fu={w:[p.submit(price,(w,d[j::15])) for j in range(15)] for w in ('now','best point','K3')}
        for w,f in fu.items():
            c=[None]*n
            for j,q in enumerate(f): c[j::15]=q.result()
            W=watt(w); yield w,W,{'make':c,**{y:[a+five(W,20,y,b) for a,b in zip(c,k)] for y in WAYS}}
@functools.lru_cache(None)
def told(): return json.loads(OUT.read_text())
if __name__=='__main__':
    n=100 if 'again' in sys.argv else N; r={w:dict(W=W,first=round(sum(sum(x[:100]) for x in c.values()),3),**{k:{a:round(b,3) for a,b in RS.sums(x,(50,62.6,411)).items()} for k,x in c.items()}) for w,W,c in run(n)}
    if n==100: ok=all(abs(r[w]['first']-told()['shaken'][w]['first'])<.01 for w in r) and json.loads(json.dumps(table()))==told()['table']; print('ok' if ok else 'OFF'); sys.exit(not ok)
    OUT.write_text(json.dumps(dict(table=table(),shaken=r),indent=1)+'\n'); print(OUT.read_text())
