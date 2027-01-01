#!/usr/bin/env python3
"""The best point of flash for one person's machine: bits in a cell, layers, length of a string, and other bits for other data. DeepSeek V3.2, 20 words, 3.6 bits a weight, no DRAM. CALCULATED, NEVER BUILT. (good end, plain end)
Floor terms changed: bits in a cell and layers. No unmeasured trick is used except the pass voltage 0.3 V lower where the levels leave room for it."""
import math,itertools
import v32 as V,passv as PV,nodram as N
R,Q,F,S,H,CI,M=V.R,V.Q,V.F,V.S,V.R.H,V.R.CI,V.R.M; P=R.P; D=R.D32; MA=R.MA; e2=(0,1); ST=S.STO['charge trap']
BITS=(1,1.5,2,2.5,3); LV={1:2,1.5:3,2:4,2.5:6,3:8}                     # 2 cells of 3 levels hold 3 bits, 2 cells of 6 levels hold 5
TIME={1:1.,1.5:1.5**.5,2:1.5,2.5:(1.5*2.5)**.5,3:2.5}                   # read time; 2 and 3 as on the rest of the page (E), the half steps geometric means (E)
SEN={b:(LV[b]-1)/b for b in BITS}                                       # levels tried for each bit read: electricity
HURT={1:1.,1.5:.7**.5,2:.7,2.5:.35**.5,3:.5}                            # harm a cell stands, as in sieve.py; half steps geometric means (E)
CODE={1:Q.CODE,1.5:1.13,2:1.14,2.5:1.16,3:1.17}                        # extra bits. 1 bit: 12% as on the rest of the page, although mending.py needs 6 / 11%, so that the plain end is not made milder here. 3 bits: a code of rate .85; between: E
E1=[F.cyc(P.ONE,e) for e in e2]; CYC={1:E1,2:[.3*x for x in E1],3:[3000.,1000.]}; CYC[1.5]=[math.sqrt(.3)*x for x in E1]; CYC[2.5]=[math.sqrt(a*b) for a,b in zip(CYC[2],CYC[3])]
CUT={1:(1.,1.),2:(1.15,1.4),4:(1.3,1.9)}                                # a string cut in k parts that are read apart: area. 4 as in sieve.py, 2 between (E)
LAY=(96,112,128,160,200,332,430,500)
def lowest(b,e):
    v=[PV.VE[e]]; v.append(max(v[0]+PV.UP+PV.LOSS[e]+2*PV.Z*PV.SIG[e],PV.LOSS[e]+PV.Z*PV.SIG[e]))
    for _ in range(LV[b]-2): v.append(v[-1]+PV.LOSS[e]+2*PV.Z*PV.SIG[e])
    return v[-1]+3.7*PV.SIG[e]
WANT=(PV.BASE,PV.BASE)      # volts we lower the pass voltage, if the levels leave room
def drop(b,e): return max(0.,min(WANT[e],PV.VREF[e]-lowest(b,e)))
def gap(b,e,f,L,k):
    """seconds until a place read f times a second must be rewritten"""
    r=ST['R'][e]*HURT[b]*(S.VP2 if e==0 else 1.)*((PV.gain(PV.VREF[0]-drop(b,0),0)/S.VP2) if e==0 else PV.gain(PV.VREF[1]-drop(b,1),1)); return min(F.KEEP[e],r/(f*S.shakes(L/k)))
LOW=tuple(v-3.8 for v in PV.VREF)
def layer(e,L,k):
    """cost of a cell against one of 332 layers"""
    return R.layer(e,L)*CUT[k][e]
def slow(e,L,k):
    return R.slow(e,L/k)
import functools
@functools.lru_cache(None)
def kept(L,m=1,low=False,share=None):
    """times the size of the conversation that five years take, with L layers"""
    o=F.OV
    if share is not None: F.OV=(share,)*2
    try:
        with R.at(L): return [N.spare(R.DS,e,N.DAY[e]*R.DS['kv']/N.WORDS,N.OUT[e]/20,P.LOW if low else P.BASE,m)[0] for e in e2]
    finally: F.OV=o
def machine(e,ba,bh,bx,hot=0.,L=332,k=1,r=20,t=(),share=None):
    """ba: bits for what every word reads; bh: for the `hot` share of experts read most; bx: for the others; conversation always 1 bit. Wear is shared by all blocks.
    t: unmeasured tricks, see tricks.py: volt, layers, good. share: part of the experts that neighbouring words share, both ends"""
    global WANT
    o=(WANT,H.BAD,F.OV); m=8 if "layers" in t else 1
    if "volt" in t: WANT=LOW
    if "good" in t: H.BAD=(.001,.001)
    if share is not None: F.OV=(share,)*2
    try:
        import timing as T
        z=kept(L,m,"volt" in t,share)[e]; return T.choose(lambda up:_machine(e,ba,bh,bx,hot,L,k,r,m,z,up),e,r,D,_machine(e,ba,bh,bx,hot,L,k,r,m,z)['fl'],CI.TR[e]*slow(e,L,k)*max(TIME[x] for x in (ba,bh,bx)))
    finally: WANT,H.BAD,F.OV=o
def _machine(e,ba,bh,bx,hot,L,k,r,m,z,up=1.):
    h=Q.wear(m,e) if m>1 else 1.
    fl,dr,pas,need,ex=min((R.traffic(D,e,r,x) for x in (True,False)),key=lambda y:y[0]); q=sorted((math.exp(F.SK[e]*x) for x in F.ZQ),reverse=True); t=sum(q); nh=round(F.NX*hot); per=r/D['s'][e]
    pl=[(D['a'],pas,ba,D['a']*per),(D['kv']*z,0.,1,dr)]+[(D['xs']/F.NX,pas*min(1.,ex*F.NX*x/t),bh if i<nh else bx,0.) for i,x in enumerate(q)]+[(max(0.,D['gb']-D['a']-D['xs']),0.,bx,0.)]; xr=fl-D['a']*per
    cells=used=sense=en=0.
    for i,(g,f,b,w) in enumerate(pl):
        if 1<i<len(pl)-1: w=xr*q[i-2]/t
        c=g/b*CODE[b]/Q.CODE; cells+=c; sense+=w*TIME[b]*CODE[b]/Q.CODE; en+=w*SEN[b]
        if f: used+=c/(CYC[b][e]*gap(b,e,f/h,L,k))
    fl+=dr; one=P.cost(1,e)/P.WIDE[e]*layer(e,L,k); cc=cells*Q.RES*one; sl=sense/fl*slow(e,L,k); arr=CI.array(cells*Q.RES,L)*CUT[k][e]
    rc=max(0.,CI.kb(e,fl*up,sl,h)*CI.MM[e]-arr)*CI.CW[e]/(S.A*CI.YC)+CI.STAIR[e]*cc+R.SRAM[e]*CI.CW[e]/(S.A*CI.YC)
    n=max(8,math.ceil(fl*up*Q.CODE/R.PINS/4)*4,math.ceil(arr/R.DIE/4)*4); packs=max(1,round(n/20))
    o={'cells':cc,'reading circuits':rc,'packages':packs*H.BIG[e]+n*Q.WIRE[e],'test':n*M.TEST[e]*H.QUICK}; o['thrown away']=((1/(1-H.BAD[e]))**(n/packs)-1)*sum(o.values()); o['controller']=H.CMOS[e]; o['board, power']=H.POWER[e]
    wat=8e-3*(MA.CELL[e]*(.5*en*L/k/332*(1/m+2*(m-1)/(m*L/k))+.5*en)+MA.WAY[e]*fl); return dict(cost=sum(o.values()),o=o,life=cells/used/F.Y,W=wat,n=n,fl=fl,avg=(D['gb']+D['kv']*z)/cells)
def grid(plans,lay=LAY,cut=(1,2,4)): return [(p,L,k,[machine(e,*p,L=L,k=k) for e in e2]) for p in plans for L in lay for k in cut]
def page(L):
    with R.at(L): return [round(R.ours(D,e,20,zero=N.person())['cost'],1) for e in e2]
SAME=[(b,b,b,0.) for b in BITS]; MIX=[(a,h,x,t) for a in BITS for h in BITS for x in BITS for t in (.05,.1,.2,.3,.5,.7) if a<=h<x]+[(a,x,x,0.) for a in BITS for x in BITS if a<x]
def best(g,e,both=False):
    ok=[x for x in g if x[3][e]['life']>=5 and (not both or x[3][1-e]['life']>=5)]; return min(ok,key=lambda x:x[3][e]['cost']) if ok else None
if __name__=='__main__':
    f=lambda x:f'bits {x[0][0]}/{x[0][1]}/{x[0][2]} hot {x[0][3]:.0%}, {x[1]} layers, cut {x[2]}: '+' | '.join(f'${m["cost"]:.1f} (cells {m["o"]["cells"]:.1f} circ {m["o"]["reading circuits"]:.1f}) {m["life"]:.2g} y {m["W"]:.0f} W {m["avg"]:.2f} b/cell' for m in x[3])
    a=machine(0,1,1,1),machine(1,1,1,1); print('check, 1 bit, 332 layers: ',[round(x['cost'],1) for x in a],[round(x['life'],1) for x in a],'page:',page(332),'lower volts possible',{b:[round(drop(b,e),2) for e in e2] for b in BITS})
    print('1. the same bits everywhere, 332 layers'); [print('  ',f(x)) for x in grid(SAME,(332,),(1,))]
    g1=grid(SAME); g2=grid(MIX)
    for n,g in (('same bits',g1),('mixed',g2)):
        for e in e2:
            b=best(g,e); print(f'2. {n}: cheapest with 5 years, {("good","plain")[e]} end:',f(b) if b else 'none')
        b=best(g,1,True); print('   cheapest at the plain end with 5 years at both:',f(b) if b else 'none')
    for b in BITS:
        for e in e2:
            x=best([y for y in g1 if y[0][0]==b],e); print(f'   {b} bits, {("good","plain")[e]}:',f(x) if x else 'no layers or cut give 5 years; longest '+f(max((y for y in g1 if y[0][0]==b),key=lambda y:y[3][e]['life'])))
    print('3. the cheapest plain point if one of our estimates is worse'); k=best(g2,1,True); pl,L,c,_=k; keep=dict(CYC),dict(TIME),dict(HURT)
    def try_(n): x=machine(1,*pl,L=L,k=c); g=[(p,l,q,[None,machine(1,*p,L=l,k=q)]) for p in SAME+MIX for l in (96,112,128,160,200) for q in (1,)]; g=[y for y in g if y[3][1]['life']>=5]; b=min(g,key=lambda y:y[3][1]['cost']); print(f'   {n}: same point ${x["cost"]:.1f}, {x["life"]:.2g} y; cheapest that still lasts 5 years ${b[3][1]["cost"]:.1f}, bits {b[0]}, {b[1]} layers')
    try_('as it is')
    CYC[1.5]=[x/2 for x in CYC[1.5]]; CYC[2]=[x/2 for x in CYC[2]]; try_('1.5 and 2 bits stand half the writes'); CYC.update(keep[0])
    HURT[1.5]/=2; HURT[2]/=2; try_('1.5 and 2 bits stand half the harm'); HURT.update(keep[2])
    TIME[1.5]=1.5; TIME[2]=2.; try_('1.5 and 2 bits read slower, 1.5 and 2 times'); TIME.update(keep[1])
    o=PV.BASE; PV.BASE=0.; 
    try: try_('pass voltage cannot go lower')
    except ValueError: print('   pass voltage cannot go lower: nothing lasts 5 years')
    PV.BASE=o
    for L in LAY: print('   1 bit,',f((SAME[0],L,1,[machine(e,1,1,1,L=L) for e in e2])))
