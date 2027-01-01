#!/usr/bin/env python3
"""The grid of docs/wave_sim.md, section 8, for lots_t.c. W and SLOPE are chosen on one set of blocks and judged on another. usage: lots_scan.py PROGRAM [PROCESSES] [low]; low: lines rest at -0.4 V, to save electricity"""
import sys,json,subprocess,itertools
from concurrent.futures import ThreadPoolExecutor
def go(k): return json.loads(subprocess.run([sys.argv[1]]+[f'{a}={b}' for a,b in k.items()],capture_output=True,text=True,check=True).stdout)
def one(f):
    low=f.pop('low',0); hi=f['v0']-f['v']-f['vh']; c=[dict(w=.4,slope=s) for s in (.01,.03,.08)] if low else [dict(w=round(hi*q,3),slope=s) for q in (.3,.45,.6,.75) for s in (.01,.03,.08)] if hi>.2 else []
    if not c: return None
    o=[go({**f,**x,'blocks':150}) for x in c]; i=max(range(len(o)),key=lambda j:(round(o[j]['lines'],2)-o[j]['beats']*.1-o[j]['ns']*1e-4,-j)); return {**f,**c[i],**go({**f,**c[i],'blocks':1500,'seed':9})}
if __name__=='__main__':
    A=[dict(T=T,wid=q,g=g,sig=s,v0=v0,v=V,vh=.5) for T,q,g,s,v0,V in itertools.product((2,4,8,16),(.02,.04,.06),(.15,.25,.35),(.03,.1),(3,4),(1,1.5))]
    A+=[dict(T=T,wid=q,g=g,sig=.1,v0=4,v=V,vh=.5,low=1) for T,q,g,V in itertools.product((2,4,8),(.02,.04,.06),(.15,.25,.35),(1,1.5))] if 'low' in sys.argv else []
    if 'low' in sys.argv: A=[a for a in A if 'low' in a]
    else: A+=[dict(T=4,wid=.04,g=.25,sig=.03,v0=v0,v=V,vh=vh) for v0 in (1.5,2,2.5,3,4) for V in (.5,1,1.5) for vh in (.3,.5,1.,1.5)]+[dict(T=4,wid=.04,g=.25,sig=.03,v0=3,v=1,vh=.5,tau=t,rf=r) for t in (1000,5000,20000) for r in (1,3,10)]
    f=next((a[5:] for a in sys.argv if a.startswith('have=')),None)      # go on from a file that is not finished: only the points that are missing
    if f:
        K=('T','wid','g','sig','v0','v','vh','tau','rf'); had={tuple(json.loads(l).get(k) for k in K) for l in open(f) if l[0]=='{'}; A=[a for a in A if tuple(a.get(k) for k in K) not in had]; A.sort(key=lambda a:a['T'])
    with ThreadPoolExecutor(int(sys.argv[2]) if len(sys.argv)>2 else 8) as p:
        for r in p.map(one,A):
            if r: print(json.dumps(r),flush=True)
    print('END')
