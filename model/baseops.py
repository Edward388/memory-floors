#!/usr/bin/env python3
"""What the base of the new memory can compute, and what one more bit costs. DeepSeek V3.2, 250 words a second, 28 nm. CALCULATED, NEVER BUILT. (good end, plain end)
Floor term: multipliers for speed."""
import sys,math,json
from concurrent.futures import ProcessPoolExecutor
import busy as B,inputs8 as P8,timing as TI
T,I,E=B.T,B.I,B.E; e2=(0,1)
# S: one multiplier with its sum, 8 x 8 bits into 32, computed at TSMC 28 nm: 1,298 um2 at 3.3 GHz, 48% multiplier, 46% sum, 6% rest (WrapNet, arXiv 2007.13242, tables 11 and 12). Our rate comes from a real chip: 1,263 um2 at 0.7 GHz
MUL,SUM,REST=96/199,91/199,12/199
def area(a,b,s): return I.wide(a,b,s)          # multiplier as the product of the widths, sum as its width; in inflash.py since it became the base of every table
def need(a,b,k): return a+b-1+math.ceil(math.log2(k))      # bits of a sum of k products, sign included, that can never overflow
K=dict(weights=18432,keys=128,attend=128)
BASE=dict(a=8,b=8,sw=32,q=8,k=8,sk=32,x=16,y=16,sx=40,store=None)
def run(z):
    e,c=z; c={**BASE,**c}; keep=E.N,E.PERWORD
    if c['store']: import fewbits as FB; m=FB.form(c['store']); E.N=keep[0]*m['gb']/E.R.D32['gb']; E.PERWORD=[sum(E.R.traffic(m,i,1.)[:2])*1e9 for i in e2]
    I.AW=None
    try:
        with P8.use(c.get('fw') or area(c['a'],c['b'],c['sw']),c.get('fs') or area(c['q'],c['k'],c['sk']),c['a']/8,c.get('fk') or area(c['x'],c['y'],c['sx'])): p=B.plan(e)
    finally: E.N,E.PERWORD=keep
    return (p['cost'],p['m'],p['odd'],p['n']) if p else None
CASES=[('base',{})]+[(f'in {a}',dict(a=a,sw=max(32,need(a,8,18432)))) for a in (4,6,9,10,12,16)]+[('in 16 as two products of 8',dict(a=16,fw=2.))]+[(f'weight {b}',dict(b=b)) for b in (4,5,6)]+[(f'sum {s}',dict(sw=s)) for s in (24,28,36,40,48,64)]+[(f'keys {q}',dict(q=q,k=q,sk=32)) for q in (4,6,10,12,16)]+[(f'keys sum {s}',dict(sk=s)) for s in (23,24,28)]+[(f'attend {x}',dict(x=x,y=x,sx=need(x,x,128))) for x in (8,10,12,14)]+[('our plain design',dict(a=16,sw=40,q=16,k=8,sk=32)),('our plain design, products of 8 bits instead',dict(a=16,fw=2.,fs=2.,fk=4.)),('store 4',dict(store=4.)),('store 8',dict(store=8.))]+[('window 7: weights of 8 bits kept, input 16 as two',dict(store=8.,a=16,fw=2.))]
if __name__=='__main__':
    with ProcessPoolExecutor(6) as X: r=list(X.map(run,[(e,c) for _,c in CASES for e in e2]))
    d=[B.plan(e) for e in e2]; print('our design: products of 8 bits for an input, a key, an attention product',I.FW,I.FS,I.FK,[round(x['cost'],1) for x in d])
    for w in ('soft','norm','silu','round','pick','memory'): print('  mm2',w,[round(x['odd'][w],3) for x in d])
    print('  um2 for one number each tick',TI.UM,'waiting us',[round(x['late']*1e6) for x in d])
    o=TI.odd
    def exact(*a,**k):      # E: softmax digit by digit as window 7 does it, about 1,000 steps of 32 bits for a number, each on a multiplier of 32 bits with its sum
        t,m=o(*a,**k); m=dict(m); m['soft']=2*61*128*2048/a[4]/(TI.TICK[a[0]]*TI.USE[a[0]])*1000*area(32,32,64)*1263e-6; return t,m
    TI.odd=exact; x=[B.plan(e) for e in e2]; TI.odd=o; print('softmax exact digit by digit',[round(v['cost']-w['cost'],1) for v,w in zip(x,d)],'mm2',[round(v['odd']['soft']) for v in x])
    h=T.HOT; T.HOT=1e9; f=[run((e,{})) for e in e2]
    for n in (4.,8.): print(f'no limit of heat: stored {n:.0f} bits, more than at 3.6',[round(run((e,dict(store=n)))[0]-w[0],1) for e,w in zip(e2,f)])
    T.HOT=h
    b=r[:2]; out={}
    for i,(n,_) in enumerate(CASES):
        x=r[2*i:2*i+2]; out[n]=[None if v is None else round(v[0],2) for v in x]; print(f'{n:52}',' / '.join('does not fit' if v is None else f'${v[0]:.1f} ({v[0]-w[0]:+.2f}) mult {v[1]:.0f} mm2' for v,w in zip(x,b)))
    print('odd circuits mm2',[{k:round(v,3) for k,v in x[2].items()} for x in b]); print('bits a sum needs: weights 8x8',need(8,8,18432),'16x8',need(16,8,18432),'keys 8x8',need(8,8,128),'attend 16x16',need(16,16,128))
