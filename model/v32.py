#!/usr/bin/env python3
"""DeepSeek V3.2 in one person's machine, and the same model in HBM and DDR5: memory alone, and the whole machine with its processor. CALCULATED, NEVER BUILT. (good end, plain end)"""
import ruler as R, nodram as N, inflash as I
F,Q,S=R.F,R.Q,R.S; e2=(0,1); z=N.person(); d=lambda v:' / '.join('$'+Q.H.z(x) for x in v); g=lambda v:' / '.join(Q.H.z(x) for x in v)
HPHY=(.011,.02)                 # E: mm2 of a data pin of HBM on the processor side: very short wires, so far less than for other memory
def work(e,r,sparse=True): p,n=I.n_pass(r,e,True); return sum(I.macs(I.CTX,sparse,e))*p*n/I.UT[e]/I.MMT
def chip(e,mm,fl,wires):
    """processor beside our flash: multipliers, mending, pins"""
    return (mm+fl*Q.CODE*I.EA[e]/I.SC[e]+wires*I.PHY[e])*I.FAB/(S.A*R.CI.YC)+I.PKG[e]+R.M.TEST[e]
BW=dict(hbm=1200.,ddr=12.8*4)         # GB/s of a stack of HBM3E, of a module of DDR5
def proc(e,r,kind,m,n,sparse=True,B=None):
    """processor of 28 nm at both ends, as in inflash.py: the same multipliers for every memory; data pins as that memory needs"""
    fl=0; pins={'hbm':n*1024*HPHY[e],'ddr':n*64*I.PHY[e]}[kind]
    import timing as T
    mm=min((x for x in (T.need(e,r,B or n*BW[kind],T.DRAMT,d=T.data(e,m,g),K=T.k3(m),S=g) for g in ((True,False) if T.k3(m) else (None,))) if x is not None)) if sparse and T.ON else work(e,r,sparse)
    return (mm+fl*Q.CODE*I.EA[e]/I.SC[e]+pins)*I.FAB/(S.A*R.CI.YC)+I.PKG[e]+R.M.TEST[e]
def whole(m,e,r,sparse=True):
    """ours with its processor"""
    if sparse: a=R.ours(m,e,r,zero=z); return a['cost']+chip(e,a['mm'],a['fl'],a['n']*80)
    o=I.D,I.z; iw=R.IW*2 if sparse else 0; I.D=dict(m,gb=m['gb']-iw,a=m['a']-iw,kv=9.2); I.D.pop('kvr',None); I.z=z
    v=I.machine(e,r,I.CTX,sparse,False)['cost']; I.D,I.z=o; return v
def row(m,r,sparse=True):
    o=[R.ours(m,e,r,zero=z) for e in e2]; h=[R.hbm(m,e,r) for e in e2]; x=[R.ddr(m,e,r) for e in e2]
    return dict(ours=[a['cost'] for a in o],hbm=[a[0] for a in h],ddr=[a[0] for a in x],W=[a['watts'] for a in o],hW=[a[2] for a in h],dW=[a[3] for a in x],life=[a['life'] for a in o],n=[a['n'] for a in o],hn=[a[1] for a in h],dn=[a[1] for a in x],fl=[a['fl'] for a in o],
      po=[whole(m,e,r,sparse)-o[e]['cost'] for e in e2],ph=[proc(e,r,'hbm',m,h[e][1],sparse) for e in e2],pd=[proc(e,r,'ddr',m,x[e][1],sparse) for e in e2],floor=[sum(R.floor(m,e,r,True)) for e in e2])
ROWS=((20,3,'3.6'),(20,4,'4'),(20,8,'8'),(50,3,'3.6'),(100,3,'3.6'))
same=lambda a:str(a[0]) if a[0]==a[1] else f'{a[0]} / {a[1]}'
add=lambda a,b:[x+y for x,y in zip(a,b)]
def table(sparse=True):
    o=[]
    for r,w,b in ROWS:
        if sparse: m=R.v32(w)
        elif w==3: m=R.DS
        else: a,x,xs=Q.perpass(w); m=dict(R.DS,gb=Q.FILE[w],a=a+.55*a*8/16.6/R.ALW,x=x,xs=xs)
        v=row(m,r,sparse); B=(lambda t:f'<b>{t}</b>') if r==20 and w==3 else (lambda t:t)
        o.append(F.row(B(r),f'{b} bits, {m["gb"]:.0f} GB',B(d(v['ours'])),d(v['hbm']),d(v['ddr']),B(d(add(v['ours'],v['po']))),d(add(v['hbm'],v['ph'])),d(add(v['ddr'],v['pd'])),' / '.join(F.z2(x) for x in v['life'])))
    return F.head('Words a second','Size of the weights','Memory alone: ours','HBM3E','DDR5','Whole machine: ours','with HBM3E','with DDR5','Life of ours, years').replace('<table>','<table style="min-width:56em">')+'\n'.join(o)+F.END
if __name__=='__main__':
    import re
    print(f'indexer: {R.IW:.2f} billion weights; kept {R.D32["kv"]:.1f} GB, read {R.D32["kvr"]:.1f} GB a pass')
    for s in (1,0): print('V3.2' if s else 'V3'); print(re.sub('<[^>]+>','|',table(s)).replace('||','|'),'\n')
    for nm,m,s in (('V3.2',R.D32,1),('V3',R.DS,0)):
        for r in (20,50,100): print(nm,r,{k:[round(x,1) for x in v] for k,v in row(m,r,s).items()})
