#!/usr/bin/env python3
"""One timetable for every memory, DeepSeek V3.2 and Kimi K3, one person. CALCULATED. (good end, plain end)
A pass has three kinds of work that follow one another in each layer: weights, looking through the keys, attending. In each, either the memory or the multipliers are the slower one.
Until Dec 31, 2026 the multipliers were counted as busy for 70% / 40% of the time and the memory was taken at its average speed."""
import math,functools
import inflash as I, ruler as R
e2=(0,1); LAY=I.LAY
PIPE=(.2e-6,.5e-6); STEPS=10; EVEN=(.95,.85)       # E: as in busy.py
DRAMT=100e-9                                       # E: s, a read of DRAM or HBM that had to be waited for
# Kimi K3. S, its config: 93 layers, 24 look at every earlier word, 96 heads, short form of 512 numbers, no numbers for the place; 69 keep a running state of 96 x 128 x 128 instead
KL,KFULL,KHD,KRANK,KRUN=93,24,96,512,69*96*128*128
KTIMES=(3.,5.)                                     # E: multiplications for each number of the running state
def k3(m): return m is not None and 'Kimi' in m['name']
@functools.lru_cache(None)
def guess(e,S=None):
    """S: said by the caller. K3: guess words ahead (True) where that lowers the reading, as ruler.py does"""
    return S if S is not None else R.traffic(R.K3,e,1.)[0]<R.traffic(R.K3,e,1.,False)[0]
def won(e,K=False,S=None): return (R.K3['s'][e] if guess(e,S) else 1.) if K else R.D32['s'][e]      # words that one pass gains
def work(e,ctx=None,K=False,S=None):
    """multiplications of 8 x 8 bits in a pass"""
    if K:
        m=R.K3; n,d=(m['n'][e],m['draft'][e]) if guess(e,S) else (1,(0,0)); c=ctx or I.CTX
        return n*104.2e9*I.FW[e]+d[0]*1e9*(n if e==0 else d[1])*I.FW[e],0.,n*(KFULL*KHD*2*KRANK*c+KRUN*KTIMES[e])*I.FK[e]      # the small model that guesses: 1 byte a weight
    n=I.n_pass(1,e,True)[1]; c=ctx or I.CTX; w=I.macs(c,True,e); s=LAY*I.IDX[0]*I.IDX[1]*c*(I.FS or I.FW)[e]; return n*w[0],n*s,n*(w[1]-s)
def data(e,m=None,S=None):
    """GB read in a pass: weights, keys, picked words"""
    m=m or R.D32
    if k3(m): f,d,*_=R.traffic(m,e,1.,guess(e,S)); return f*won(e,True,S),0.,d*won(e,True,S)
    f,d,*_=R.traffic(m,e,1.); s=m['s'][e]; k=I.IDX[1]*I.CTX*LAY/1e9; return f*s,k,max(0.,d*s-k)
ON=True                                            # False: as before Dec 31, 2026
GRID=(1.05,1.1,1.15,1.2,1.25,1.3,1.4,1.5,1.7,2.,2.3,2.7,3.2,4.,5.)
def grid(m): return GRID if ON and (m.get('name')=='DeepSeek V3.2' or k3(m)) else (1.,)
def price(mm): return 0. if mm is None else mm*I.FAB/(R.S.A*R.CI.YC)      # $ of multipliers in a processor of 28 nm
def choose(f,e,r,m,avg,tau,conv=None,key=lambda o:o['cost'],S=None):
    """f(up) builds a memory that reads `up` times faster than its average; the cheapest together with the multipliers it then needs. avg: GB/s of weights and of conversation together, or of weights if the conversation has a memory of its own (conv: its GB/s)"""
    best=None
    for up in grid(m):
        if up==1. and len(grid(m))==1: o=f(1.); o.update(up=1.,mm=None); return o
        d=data(e,m,S); o=f(up); mm=need(e,r,avg*up,tau,d=d,B2=max(conv*up,o.get('D',0)*6.4) if conv else None,K=k3(m),S=S)      # 16 Gb of DRAM give 12.8 GB/s
        if mm is None: continue
        o.update(up=up,mm=mm)
        if best is None or key(o)+price(mm)<key(best)+price(best['mm']): best=o
    return best
# what is not a product of a matrix: softmax, normalization, SiLU, picking, rounding. Left out until Dec 31, 2026. All memories get the same
UM=dict(soft=(942.,10081.),norm=(1199.,3684.),silu=(600.,2400.),round=(1200.,2400.),pick=(300.,600.))      # um2 at 28 nm of a lane that takes one number each tick. soft, norm: S, designs computed at 28 nm, not measured: 8 bits (arXiv 2604.23647), and 16 bits / 32 bits as its table tells of earlier ones. One number a tick is our reading of "N ticks for N numbers". The rest E: a table with one product of 8 x 8 / 16 x 16
TICK=(.7e9,.5e9); USE=(.8,.5)                      # E: ticks a second, share of the lanes with work
RAM=(.25,.4)                                       # E: mm2 for 1 Mb of SRAM at 28 nm with its circuits
GROUP=(256,32)                                     # weights that share one scale, E: each group costs one product more
HURRY=.01                                          # E: share of a pass that waits for normalization; the lanes are made for it
def odd(e,Tp,tw,ts,ta,K=False,n=2,ctx=None):
    """-> s lost in a pass, mm2 by kind. tw, ts, ta: s in a pass for weights, looking through the keys, attending"""
    c=ctx or I.CTX; lay=KL if K else LAY; f=TICK[e]*USE[e]
    num=dict(soft=n*(KFULL*KHD*c if K else LAY*I.HD*min(c,I.IDX[2])),norm=n*lay*(2*I.HID+I.QR+I.KR+I.IDX[1]),silu=n*lay*9*2*I.FF,round=n*lay*(9*2*2*I.FF+4*I.HID+I.HD*(I.VH+I.KP)),pick=0 if K else n*LAY*c)
    sec=dict(soft=max(ta,1e-9),norm=HURRY*Tp,silu=tw,round=tw,pick=max(ts,1e-9)); lane={k:math.ceil(num[k]/sec[k]/f) for k in num}
    mm={k:lane[k]*UM[k][e]*1e-6 for k in num}; mm['memory']=((0 if K else n*c*(1,2)[e]*8/1e6)+min(lane['soft'],n*I.HD)*min(c,I.IDX[2])*16/1e6)*RAM[e]
    return HURRY*Tp+(0. if e==0 else lay*min(c,I.IDX[2])/TICK[1]),mm      # good: divide by the sum after the products with V; plain: wait for the sum
@functools.lru_cache(None)
def need(e,r,B,tau,u=0.,d=None,B2=None,ctx=None,key=None,K=False,S=None):
    """mm2 of multipliers at 28 nm, so that a pass fits; None if it cannot. B: GB/s of the memory; tau: s of a read; u: share of the time lost to pins"""
    Tp=won(e,K,S)/r; n_=(R.K3['n'][e] if guess(e,S) else 1) if K else 2; late=odd(e,Tp,Tp,Tp,Tp,K,n_,ctx)[0]; free=Tp*(1-u)-(KL if K else LAY)*(STEPS*PIPE[e]+3*tau)-late; w,b=work(e,ctx,K,S),d or data(e,R.K3 if K else None,S); w=(w[0]*(1+1/GROUP[e]),)+tuple(w[1:]); bw=(B,B2 or B,B2 or B); t=lambda m:sum(max(x/(m*I.MMT*EVEN[e]),y/z) for x,y,z in zip(w,b,bw))
    if t(1e9)>=free: return None
    lo,hi=1e-3,1e9
    for _ in range(70): m=math.sqrt(lo*hi); lo,hi=(lo,m) if t(m)<=free else (m,hi)
    sh=[max(x/(hi*I.MMT*EVEN[e]),y/z) for x,y,z in zip(w,b,bw)]; return hi+sum(odd(e,Tp,*sh,K,n_,ctx)[1].values())
def busy(e,r,m): return sum(work(e))/(m*I.MMT*R.D32['s'][e]/r)
if __name__=='__main__':
    print('work, 1e9:',[[round(x/1e9) for x in work(e)] for e in e2],'GB a pass:',[[round(x,1) for x in data(e)] for e in e2])
    import v32 as V
    for r in (20,50,100,250):
        for e in e2:
            avg=sum(R.traffic(R.D32,e,r)[:2]); print(r,('good','plain')[e],f'average {avg:.0f} GB/s; before {V.work(e,r):.1f} mm2; now at times the average:',{u:(lambda m:None if m is None else round(m,1))(need(e,r,avg*u,(3e-6,4e-6)[e])) for u in (1,1.1,1.25,1.5,2,3)},'HBM',round(need(e,r,10800,DRAMT),1))
