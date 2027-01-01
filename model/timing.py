#!/usr/bin/env python3
"""One timetable for every memory, DeepSeek V3.2, one person. CALCULATED. (good end, poor end)
A pass has three kinds of work that follow one another in each layer: weights, looking through the keys, attending. In each, either the memory or the multipliers are the slower one.
Until Dec 31, 2026 the multipliers were counted as busy for 70% / 40% of the time and the memory was taken at its average speed."""
import math,functools
import inflash as I, ruler as R
e2=(0,1); LAY=I.LAY
PIPE=(.2e-6,.5e-6); STEPS=10; EVEN=(.95,.85)       # E: as in busy.py
DRAMT=100e-9                                       # E: s, a read of DRAM or HBM that had to be waited for
def work(e,ctx=None):
    """multiplications of 8 x 8 bits in a pass"""
    n=I.n_pass(1,e,True)[1]; c=ctx or I.CTX; w=I.macs(c,True,e); s=LAY*I.IDX[0]*I.IDX[1]*c*(I.FS or I.FW)[e]; return n*w[0],n*s,n*(w[1]-s)
def data(e,m=None):
    """GB read in a pass: weights, keys, picked words"""
    m=m or R.D32; f,d,*_=R.traffic(m,e,1.); s=m['s'][e]; k=I.IDX[1]*I.CTX*LAY/1e9; return f*s,k,max(0.,d*s-k)
ON=True                                            # False: as before Dec 31, 2026
GRID=(1.05,1.1,1.15,1.2,1.25,1.3,1.4,1.5,1.7,2.,2.3,2.7,3.2,4.,5.)
def grid(m): return GRID if ON and m.get('name')=='DeepSeek V3.2' else (1.,)
def price(mm): return 0. if mm is None else mm*I.FAB/(R.S.A*R.CI.YC)      # $ of multipliers in a processor of 28 nm
def choose(f,e,r,m,avg,tau,conv=None,key=lambda o:o['cost']):
    """f(up) builds a memory that reads `up` times faster than its average; the cheapest together with the multipliers it then needs. avg: GB/s of weights and of conversation together, or of weights if the conversation has a memory of its own (conv: its GB/s)"""
    best=None
    for up in grid(m):
        if up==1. and len(grid(m))==1: o=f(1.); o.update(up=1.,mm=None); return o
        d=data(e,m); o=f(up); mm=need(e,r,avg*up,tau,d=d,B2=max(conv*up,o.get('D',0)*6.4) if conv else None)      # 16 Gb of DRAM give 12.8 GB/s
        if mm is None: continue
        o.update(up=up,mm=mm)
        if best is None or key(o)+price(mm)<key(best)+price(best['mm']): best=o
    return best
@functools.lru_cache(None)
def need(e,r,B,tau,u=0.,d=None,B2=None,ctx=None,key=None):
    """mm2 of multipliers at 28 nm, so that a pass fits; None if it cannot. B: GB/s of the memory; tau: s of a read; u: share of the time lost to pins"""
    Tp=R.D32['s'][e]/r; free=Tp*(1-u)-LAY*(STEPS*PIPE[e]+3*tau); w,b=work(e,ctx),d or data(e); bw=(B,B2 or B,B2 or B); t=lambda m:sum(max(x/(m*I.MMT*EVEN[e]),y/z) for x,y,z in zip(w,b,bw))
    if t(1e9)>=free: return None
    lo,hi=1e-3,1e9
    for _ in range(70): m=math.sqrt(lo*hi); lo,hi=(lo,m) if t(m)<=free else (m,hi)
    return hi
def busy(e,r,m): return sum(work(e))/(m*I.MMT*R.D32['s'][e]/r)
if __name__=='__main__':
    print('work, 1e9:',[[round(x/1e9) for x in work(e)] for e in e2],'GB a pass:',[[round(x,1) for x in data(e)] for e in e2])
    import v32 as V
    for r in (20,50,100,250):
        for e in e2:
            avg=sum(R.traffic(R.D32,e,r)[:2]); print(r,('good','poor')[e],f'average {avg:.0f} GB/s; before {V.work(e,r):.1f} mm2; now at times the average:',{u:(lambda m:None if m is None else round(m,1))(need(e,r,avg*u,(3e-6,4e-6)[e])) for u in (1,1.1,1.25,1.5,2,3)},'HBM',round(need(e,r,10800,DRAMT),1))
