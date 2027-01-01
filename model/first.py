#!/usr/bin/env python3
"""The whole memory at the PLAIN end: which pair wins, piece by piece, with smaller KV numbers, and the floor without any new cell. CALCULATED, NEVER FABRICATED.
Rules fixed before the first run. A part is allowed only if AT THE PLAIN END errors<=code, life>=5 years nonstop, rewriting<=10%, >=1.2 TB/s."""
import itertools,io,contextlib,sys
import sieve as S, c8_fair as F, kv
M={'70B':(70,42.9),'405B':(405,67.6)}; E2=('plain','good')
DDRF=5.6e9/2e9                                   # a 16 Gb DDR5 chip reads itself 2.8 times a second
LV=(8,16,32,64,96,128,160,200,256,332)
def shown(c,n):  return n==1 and c[3]<={'charge trap':32 if 'ladder' in c[1] else 332,'capacitor':8,'oxide 2T':1,'floating body':1,'oxide packet':3,'ferroelectric':0}[c[0]]
def argued(c,n): return shown(c,n) or (c[3]//n<=64 and c[0] in('charge trap','ferroelectric') and 'ladder' in c[1] and c[3]//n>=8)   # imec's 64 for a cut channel, taken for flash too; bonding as for flash
def anyl(c,n): return True
def okp(c,g,use):
    lf=kv.years(g,1) if use=='kv' else g['life']*max(1,g['f']/20)
    return g['ber']*ROOM<=g['lim'] and g['refresh']<=.1 and g['bw']>=1.2 and lf>=5
def eff(g,f=20): return g['cost']*max(1,f/g['f'])
ROOM=1.
def best(tier,use):
    o=[]
    for c in itertools.product(S.STO,S.WIR,('native','minutes'),LV,(1,2,3),('page','wide','tile'),(0,1),(1,),S.ECC,('leading',)):
        if c[6] and not S.WIR[c[1]]['sh']: continue
        for n in (1,2,3,4):
            if c[3]%n or (n>1 and (c[3]//n not in LV)): continue
            x=S.ok(c[0],c[1],c[3]//n,c[4],c[5])
            if x or not tier(c,n) or S.drop(c[0],c[1],dict(refresh=0,ber=0,lim=1,bw=9,life=9,cost=0)): continue
            b=S.score(*c,1,n)
            if okp(c,b,use): o.append((eff(b),c,n))
    return sorted(o,key=lambda z:z[0])
HB=('HBM',); DD=('DDR5',)
def cost(d,e): return F.HBM[e] if d==HB else F.DDR[e]*max(1,20/DDRF) if d==DD else eff(S.score(*d[0],e,d[1]))
def mult(w,k,e,m,q=1.): a,b=M[m]; b*=q; return (a+b)*F.HBM[e]/(a*cost(w,e)+b*cost(k,e))
def name(d): return d[0] if len(d)==1 else f'{d[0][0]} / {d[0][1]}, {d[1]} x {d[0][3]//d[1]} layers, {d[0][4]} bit, {d[0][5]}, {d[0][8]}'
def pieces(w,k,e,m,q=1.):
    """share of the cost of HBM alone, in %, taken off in this order: slow reading, faults and codes, circuits beside the cells, pillars, then the wafer's own parts"""
    a,b=M[m]; b*=q; tot=(a+b)*F.HBM[e]; o={}
    for lab,d,sz in (('weights',w,a),('KV',k,b)):
        if len(d)==1: o[lab]={'all':sz*cost(d,e)/tot*100}; continue
        g=S.score(*d[0],e,d[1]); T=sz*eff(g)/tot*100; p={}; x=sz*g['cost']/tot*100; p['slow reading']=T-x
        y=x*g['Y']; p['faults and codes']=x-y; z=y/g['ar']; p['circuits beside the cells']=y-z; u=z/g['aw']; p['pillars']=z-u
        s=sum(g['parts'].values()); [p.__setitem__(n,u*v/s) for n,v in zip(('common steps','stacking layers','cutting','bonding'),g['parts'].values())]; o[lab]=p
    return o
LAD=lambda L,b=2,n=1:((('charge trap','ladder','native',L*n,b,'wide',0,1,'strong','leading')),n)
FE=lambda L,b=1,n=1:((('ferroelectric','ladder','native',L*n,b,'wide',0,1,'strong+check','leading')),n)
def line(t,w,k,q=1.): print(f'  {t:<58}'+'  '.join(f'{m} {mult(w,k,1,m,q):4.1f}-{mult(w,k,0,m,q):4.1f}x' for m in M))
if __name__=='__main__':
    print('1. errors of the ferroelectric cell at the plain end (code repairs 1%)')
    for b in (1,2): g=S.score(*FE(64,b)[0],1); print(f'  {b} bit: {g["ber"]:.1%} raw, {g["lim"]/g["ber"]:.2g}x room')
    from statistics import NormalDist as N; z=N().inv_cdf(1-.04/.75); print(f'  spread that gives 4% at 2 bits puts 1 bit at {.5*2*(1-N().cdf(3*z))/1:.0e} [D: Gaussian, same window]; 1% is reached if the spread grows {3*z/N().inv_cdf(.99):.1f}x')
    for n in (1,2):
        for b in (2,1): line(f'{n} x 64, KV {b} bit'+(' (fails on errors)' if b==2 else ''),LAD(64,2,n),FE(64,b,n))
    print('2. the floor: no ferroelectric')
    for L,n in ((32,1),(64,1),(64,2)):
        for k in (HB,DD): line(f'ladder flash {n} x {L} 2 bit + KV in {k[0]} at 20/s',LAD(L,2,n),k)
    print('3. cost of a cut in polysilicon too')
    S.CUTSI=True; line('2 x 64, KV 1 bit, both cut',LAD(64,2,2),FE(64,1,2)); line('1 x 64, KV 1 bit, both cut',LAD(64),FE(64)); S.CUTSI=False
    print('4. best pair at the plain end'); keepd={}
    for t,f in (('layers shown',shown),('up to 64 a stack',argued),('any layers',anyl)):
        W,K=best(f,'w'),best(f,'kv'); K=K+[(F.HBM[1],HB)]; K.sort(key=lambda z:z[0]); w=W[0][1:]; k=K[0][1:] if len(K[0])==3 else HB; keepd[t]=(w,k); line(t,w,k); print(f'      weights: {name(w)}  ${W[0][0]:.2f} plain\n      KV:      {name(k)}  ${K[0][0]:.2f} plain')
        for z in K[:4]: print('        next KV:',f'{z[0]:.2f}',name(z[1:]) if len(z)==3 else 'HBM')
        for z in W[:3]: print('        next weights:',f'{z[0]:.2f}',name(z[1:]))
    print('5. pieces, % of HBM alone; 10x means the sum is 10 or less')
    for t,(w,k) in list(keepd.items())[1:2]+[('2 x 64 bonded',(LAD(64,2,2),FE(64,1,2)))]:
        for e in (1,0):
            o=pieces(w,k,e,'70B'); print(f'  {t}, 70B, {"plain" if e else "good"}: sum {sum(sum(p.values()) for p in o.values()):.1f}')
            for lab,p in o.items(): print(f'    {lab:<8}{sum(p.values()):5.1f} = '+', '.join(f'{n} {v:.1f}' for n,v in p.items() if v>.005))
    print('6. smaller KV numbers, the same in HBM alone')
    for t,(w,k) in keepd.items():
        for q,b in ((1,16),(.5,8),(.25,4)): line(f'{t}, KV {b} bits',w,k,q)
    for q,b in ((1,16),(.5,8),(.25,4)): line(f'floor: ladder 1 x 32 + HBM, KV {b} bits',LAD(32),HB,q)
    print('7. C8 life with and without the voltage gain'); 
    for vp in (0,1): g=[S.score('charge trap','series','minutes',200,1,'wide',vp,1,'strong','leading',e) for e in (0,1)]; print(f'  lower voltage {vp}: {g[0]["life"]:.1f}-{g[1]["life"]:.2f} years; rewriting {g[0]["refresh"]:.2%}-{g[1]["refresh"]:.2%} of the time; ${g[0]["cost"]:.3f}-{g[1]["cost"]:.3f}')
    print('8. candidate No. 1: the same search, but errors must leave 5 times room'); ROOM=5.
    W,K=best(argued,'w'),best(argued,'kv'); w,k=W[0][1:],K[0][1:]; print('  weights:',name(w),f'${W[0][0]:.2f}'); print('  KV:     ',name(k),f'${K[0][0]:.2f}')
    for q,b in ((1,16),(.5,8),(.25,4)): line(f'No. 1, KV {b} bits',w,k,q)
    line('No. 1 without bonding',LAD(64),FE(64)); ROOM=1.
    for m in M:
        o=pieces(w,k,1,m); al={}; [al.__setitem__(n,al.get(n,0)+v) for p in o.values() for n,v in p.items()]; t=sum(al.values()); print(f'  {m} plain: sum {t:.1f}% of HBM alone; must fall by {100-1000/t:.0f}% to reach 10x. Weights {sum(o["weights"].values()):.1f}, KV {sum(o["KV"].values()):.1f}')
        for n,v in sorted(al.items(),key=lambda z:-z[1]): print(f'    {n:<28}{o["weights"].get(n,0):5.1f} +{o["KV"].get(n,0):5.1f} = {v:5.1f}   gone completely: {100/(t-v):.1f}x')
        x=t-al['faults and codes']; print(f'    no faults or codes at all, and circuits halved: {100/(x-al["circuits beside the cells"]/2):.1f}x')
    print('9. leak through the channel between layers, one layer, 1 V, 10 nm thick, 25 nm high, 60 nm long [E]')
    for n,rho in (('IGZO, 1e18 carriers, mobility 10',1/(1.6e-19*1e18*10)),('undoped polysilicon, 1e5 ohm cm',1e5)): I=1/(rho*.01*60e-9/(10e-9*25e-9)); print(f'  {n:<36}{I:.0e} A; layers until it equals a tenth of a 6 uA cell: {.6e-6/I:.2g}')
    print('10. cells whose channel is separate by construction (flat source and drain films): KV memory, 1 bit, $/GB at 20/s, and the whole with ladder flash 2 x 64')
    FL=lambda L,n: (('ferroelectric','flat ladder','native',L*n,1,'wide',0,1,'strong+check','leading'),n)
    for L,n in ((64,1),(64,2),(128,1),(160,1)): line(f'flat ladder {n} x {L}: ${cost(FL(L,n),0):.2f}-{cost(FL(L,n),1):.2f}',(('charge trap','ladder','native',128,2,'wide',0,1,'strong+check','leading'),2),FL(L,n))
    for L,n in ((64,1),(64,2)): print(f'  pillar ladder with the cut {n} x {L}: ${cost(FE(L,1,n),0):.2f}-{cost(FE(L,1,n),1):.2f}')
