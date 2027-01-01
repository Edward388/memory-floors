#!/usr/bin/env python3
"""Lines draw lots. A block of T lines hangs on one clock node through a threshold film; no line has a name outside, each carries its own name in a few cells.
Round: a down pulse charges every line of the block to -W. Each beat the node rises slowly. The line whose film gives in first rises and is read;
it loads the node, so the node falls to its reading level and the others stay off. A line that has been read is back near zero and cannot fire again before the next round.
Event by event, not every instant: between events all lines float and move only through their neighbours. wave.py's kind of film. Numbers: docs/wave_sim.md
usage: lots.py check | scan [PROCESSES]"""
import sys,json,itertools
import numpy as np
P=dict(T=8,vth=3.,vh=.5,v=1.,g=.25,sig=.03,jit=.01,drop=.1,dead=.05,
 w=1.2,          # V, charge before the round
 load=.15,       # share by which the level of a line that is read may be off, since the number of ones differs
 res=.003,       # V the node still rises while the first film is giving in: 3 mV a ns, 1 ns
 droop=.05,      # V a waiting line loses in one round
 rest=.3,        # V left on a line that was read
 rounds=3,blocks=4000,seed=1)
def run(**k):
    p={**P,**k}; T,M,g=p['T'],p['blocks'],p['g']; r=np.random.default_rng(p['seed']); ix=np.arange(M)
    th=p['vth']+p['sig']*r.standard_normal((M,T)); dead=r.random((M,T))<p['dead']; got=dead.copy(); after=[]; beats=0; twice=0; bad=np.zeros(M,bool)
    def move(v,j,to):
        """line j goes to a level; lines beside it float and follow by g"""
        d=to-v[ix,j]; v[ix,j]=np.where(live,to,v[ix,j])
        for s in (-1,1):
            q=j+s; f=(q>=0)&(q<T)&live; v[ix[f],q[f]]+=g*d[f]
    for R in range(p['rounds']):
        v=np.full((M,T),-p['w'])+p['sig']*.3*r.standard_normal((M,T)); v[:,0]+=g*p['w']*0; fired=np.zeros((M,T),bool); live=~got.all(1); v[dead]=0.
        for b in range(T+1):
            jt=th+p['jit']*r.standard_normal((M,T)); need=jt-p['drop']*fired*0+v+0.; need[dead]=99.        # node level at which each line gives in
            need=np.where(fired,jt-p['drop']+v,need); need[dead]=99.; j=need.argmin(1); lo=need[ix,j]; top=p['vth']-4*p['sig']-p['drop']-g*p['v']  # the node is never raised above this, so that lines already read stay off
            live=live&(lo<top)
            if not live.any(): break
            beats+=live.sum(); hit=(need<(lo+p['res'])[:,None])&live[:,None]; n=hit.sum(1)
            lev=p['v']*(1+p['load']*r.uniform(-1,1,M)); move(v,j,lev); node=lev+p['vh']
            need2=jt-p['drop']*fired+v; need2[dead]=99.; need2[ix,j]=99.; more=(need2<node[:,None])&live[:,None]; n=n+(more&~hit).sum(1)
            hit|=more; good=live&(n==1)&~fired[ix,j]; twice+=int((live&(n>1)).sum()); got[ix[good],j[good]]=True; fired|=hit
            for q in range(T):                                       # any other line that fired with it was charged and falls as well
                f=hit[:,q]&(q!=j); v[f,q]=p['rest']
            move(v,j,np.full(M,p['rest'])); v=np.where(fired|dead,np.clip(v,-.5,p['rest']),v+p['droop']/T)
        after.append(float(got.all(1).mean()))
        if R==0: first=float((got&~dead).sum()/max(1,(~dead).sum()))
    return dict(end1=round(after[0],4),end=round(after[-1],4),lines=round(float((got&~dead).sum()/(~dead).sum()),4),first=round(first,4),beats=round(beats/max(1,(~dead).sum()),3),twice=round(twice/max(1,beats),4))
def go(k): return run(**k)
if __name__=='__main__':
    a=sys.argv[1:]
    if a[0]=='check':
        for q in (.0,.01,.03,.05): print(q,run(sig=q,jit=q/3))
    if a[0]=='scan':
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(int(a[1]) if len(a)>1 else 8) as p:
            for T,q,vth,g,d,V in itertools.product((2,4,8,16),(.01,.02,.03,.05,.1),(2.,3.,4.),(.15,.25,.35),(.05,),(.5,1.,1.5)):   # V: the voltage a cell is read at, fixed by the cost count, not chosen
                f=dict(T=T,sig=q,jit=q/3,vth=vth,g=g,dead=d,vh=.5); c=[dict(w=w,v=V) for w in np.round(np.arange(.2,3.41,.1),2)]
                o=list(p.map(go,[{**f,**x,'blocks':400} for x in c])); b=max(range(len(o)),key=lambda i:(o[i]['lines'],o[i]['end1'],-i)); e=run(**{**f,**c[b],'seed':9})
                print(json.dumps({**f,**{k:float(x) for k,x in c[b].items()},**e}),flush=True)
        print('END')
