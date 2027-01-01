#!/usr/bin/env python3
"""Three layers of floors beside our design: today's technology / the end of engineering / physics. DeepSeek 671B, weights of 302 GB (3.59 bits on average), one user, 20 words a second. CALCULATED, NEVER BUILT. (good end, plain end)
A floor is NOT a value that can be reached. "Room" is our design divided by the floor (for speed and life: the ceiling divided by our design)."""
import math
import fifty as Q
H,P,F,M,S=Q.H,Q.P,Q.F,Q.M,Q.S; D=P.D; KB=8.617e-5; BITS=Q.FILE[3]*8e9; W=3             # form of the weights
T10=10*3.156e7; F0=1e13                        # E: attempts a second to leave a trap, usual value
def barrier(t,T,p): return KB*T*math.log(t*F0/-math.log1p(-p))                # eV. Floor.barrier_floor
def our(e): a=Q.flat(e,W,1,16); w=Q.watts(e,W); return dict(cost=sum(a[0].values()),watt=sum(w),life=Q.life(P.BASE,e,W),speed=20*a[1]*Q.PIN/Q.CODE/Q.reads(e,W))
def today(e):
    g=F.W[P.BASE][0][e]; tb=Q.FILE[W]*g['bw']*1e3/g['cap']                    # GB/s if every chip reads as fast as the published fast flash
    return dict(cost=Q.floor_cost(e,W,1,332)+Q.floor_dram(e,H.KV),watt=Q.reads(e,W)*8e-3*8.,life=F.cyc(P.BASE,e)*F.KEEP[e]/F.Y/86400 if F.Y<1e5 else F.cyc(P.BASE,e)*F.KEEP[e]/F.Y,speed=20*tb/Q.reads(e,W))
def end(e):
    f,l=Q.floor_pj(); ts=(1.5e-6,4e-6)[e]; byte=Q.reads(e,W)/20*1e9; at=BITS/332                          # every string senses one cell at once, 1 bit
    one=max(byte*8/at*ts,122*ts/F.M[D][5][e]); return dict(cost=Q.floor_cost(e,W,3,None)+Q.floor_dram(e,H.KV),watt=Q.reads(e,W)*8e-3*(f/332+l),life=math.inf,speed=1/one)
ROW=(('cost','Cost, $',1),('watt','Reading, W',1),('speed','Speed, words a second',-1),('life','Life, years',-1))
def z(x): return 'none' if x==math.inf else f'{x:,.0f}' if x>=9.95 else f'{x:.1f}' if x>=.95 else f'{x:.2g}'
def table():
    o=[our(e) for e in (0,1)]; L=[('Today\'s technology',[today(e) for e in (0,1)]),('The end of engineering',[end(e) for e in (0,1)])]; r=[]
    for k,n,s in ROW:
        for nm,v in L:
            q=['&ndash;' if v[e][k]==math.inf else z((o[e][k]/v[e][k])**s) for e in (0,1)]; r.append(F.row(n,nm,' / '.join(z(v[e][k]) for e in (0,1)),' / '.join(z(o[e][k]) for e in (0,1)),' / '.join(q)))
        if k=='cost':
            import undrawn as U
            m=U.material(); v=[m[1][e]+m[3][e] for e in (0,1)]; r.append(F.row(n,'Material alone, at today\'s cell size',' / '.join(f'{x:.4f}' for x in v),' / '.join(z(o[e][k]) for e in (0,1)),' / '.join(z(o[e][k]/v[e]) for e in (0,1))))
            import tower as TW
            r.append(F.row(n,'Material alone, if cells shrink to the wall (see below)',' / '.join(f'{TW.wall_cost(e)[1]*1e9:.1f}' for e in (0,1))+' billionths',' / '.join(z(o[e][k]) for e in (0,1)),'&ndash;')); continue
        r.append(F.row(n,'Physics',{'cost':'none known','watt':'%.9f'%(Q.reads(1,W)*8e9*Q.KT),'speed':'none used','life':'none known'}[k],' / '.join(z(o[e][k]) for e in (0,1)),'&ndash;'))
    return F.head('What','Layer','Floor or ceiling','Our design','Room, times')+'\n'.join(r)+F.END
# ---- ten designs against the two widest gaps
def pj(s,m=1,rec=0.,groups=1): return s*(1-rec)*(1/(m*groups)+(2*(m-1)/(m*groups*332)))+(1-s)
def small(e,b,n,gb=8,test=1.,ctrl=None,dp=True,shared=False):
    """wire-bonded machine with n flash chips of more pins each"""
    c=P.cost(b,e)*Q.FILE[W]*Q.RES/P.WIDE[e]; c+=Q.CI.cost(e,Q.FILE[W]*Q.RES,Q.reads(e,W),c,b); nd=math.ceil(gb/2); k=(n+nd) if shared else n; a=c+gb*S.DDR[e]+math.ceil(k/4)*M.PACK[e]+k*Q.WIRE[e]+(n+nd)*M.TEST[e]*test+(H.CTRL[e] if ctrl is None else ctrl[e])+M.BOARD[e]
    return a if shared else a+math.ceil(nd/4)*M.PACK[e]+nd*Q.WIRE[e]
if __name__=='__main__':
    import re; p=lambda f:' / '.join(f(e) for e in (0,1)); print(re.sub('<[^>]+>','|',table()).replace('||','|'))
    print('barrier to keep a bit, eV (attempts 1e13 a second):')
    for t,n in ((T10,'10 years'),(86400.,'1 day')):
        for T in (300.,358.): print(f'  {n}, {T-273.15:.0f} C: no limit on loss, kT ln(t f) {KB*T*math.log(t*F0):.2f}; with a code that mends 0.5% {barrier(t,T,5e-3):.2f}; no code, at most one of {BITS:.1e} bits {barrier(t,T,1/BITS):.2f}')
    print('electricity, W of reading at 302 GB (good 8 pJ / plain 30 pJ), share for the plates 50% and 90%')
    for n,a in (('as today',{}),('E1 one fill, 8 layers',dict(m=8)),('E2 half of the charge handed to the next block',dict(rec=.5)),('E3 filled in 4 steps with charge taken back',dict(rec=.75)),('E4 4 string groups under one fill',dict(groups=4)),('E5 string cut in 4',None),('E1+E4',dict(m=8,groups=4)),('E1+E2+E4',dict(m=8,groups=4,rec=.5))):
        f=(lambda s:pj(s,**a)) if a is not None else (lambda s:s/4+1-s); print(f'  {n}: '+' | '.join(p(lambda e:'%.0f'%Q.watts(e,W,H.CELL[e]*f(s))[0]) for s in (.5,.9)))
    print('packages and test, $ good / plain; 2 bits a cell unless said')
    for n,f in (('20 chips, 16 GB',lambda e,b:small(e,b,20,16)),('20 chips, 8 GB',lambda e,b:small(e,b,20)),('A1 8 chips of 80 pins',lambda e,b:small(e,b,8)),('A2 + tested by the machine itself, quarter of the test',lambda e,b:small(e,b,8,test=.25)),('A3 + DRAM in the same packages',lambda e,b:small(e,b,8,test=.25,shared=True)),('A4 + controller inside the processor, $1 / 3',lambda e,b:small(e,b,8,test=.25,shared=True,ctrl=(1,3))),('A5 4 chips of 160 pins, one package',lambda e,b:small(e,b,4,test=.25,shared=True,ctrl=(1,3)))): print(f'  {n}: 2 bits {p(lambda e:"%.0f"%f(e,2))}; 1 bit {p(lambda e:"%.0f"%f(e,1))}')
    x=[small(e,2,8,test=.25,shared=True,ctrl=(1,3)) for e in (0,1)]; c=[P.cost(2,e)*Q.FILE[W]*Q.RES for e in (0,1)]; print(f'  A4 in pieces, plain: cells with circuits {c[1]:.1f}, DRAM {8*.68:.1f}, board and power 10, controller 3, packages and test {x[1]-c[1]-8*.68-13:.1f}')
    print('reads a cell must bear: always-read part in 5 years %.1e'%(20/1.85*5*3.156e7))
