#!/usr/bin/env python3
"""The $50 machine and the floor under every machine. DeepSeek 671B, one user, 20 words a second, memory side with its packages. CALCULATED, NEVER BUILT. (good end, plain end)
A floor here is: named assumptions -> no design below. It is a conclusion from the assumptions, not a law of nature (proved as such in lean/Floor.lean)."""
import math
import machine as H, spots as P, fewer as F, som as M, circ as CI
S=F.S; D=P.D
# three forms of the weights. 8 bits: 671 GB and the part that guesses ahead, as in machine.py (the files on Hugging Face add up to 688.6). The other two: arXiv 2505.02390 t.1 and t.6, sizes there are in GiB ("377G", "281G")
GiB=1.0737; FILE={8:685.,4:377*GiB,3:281*GiB}
QK={3:3.4375,4:4.5,6:6.5625}     # S: bits of a weight in llama.cpp's q3_k, q4_k, q6_k
NP=dict(kv=1.28,att=10.1,shared=2.55,dense=1.19,out=.93)     # D: billions of weights read in every pass, from the shapes of the model (kv: two small matrices of attention). Sum 16.1
def perpass(w):
    """GB read in every pass (always, experts) and GB of all experts, place by place"""
    if w==8: return 16.6,20.4,652.8
    down=.534*QK[4]+.466*QK[6] if w==4 else .759*QK[3]+.207*QK[4]+.034*QK[6]; up=QK[4] if w==4 else QK[3]; ex=(2*up+down)/3
    sh=(2*QK[4]+(down if w==4 else QK[6]))/3; kv=QK[4] if w==4 else QK[6]; a=(NP['kv']*kv+NP['att']*QK[4]+NP['shared']*sh+NP['dense']*(2*QK[4]+QK[6])/3+NP['out']*QK[6])/8
    return a*16.6/16.05,20.4*ex/8,652.8*ex/8
class form:
    """for a while, let the model of reads and wear see weights of another size, place by place"""
    def __init__(s,w): s.w=w
    def __enter__(s): s.o=F.REST,F.EX,F.M[D]; a,x,_=perpass(s.w); F.REST,F.EX=a,x
    def __exit__(s,*k): F.REST,F.EX,F.M[D]=s.o
RES=1.02                         # spare blocks
WIRE=(.1,.3)                     # E: putting one more chip into a wire-bonded package
PIN=19.2                         # D: GB/s of a chip with 32 data pins at 4.8 Gb/s, the pin speed of the 332-layer chip (Kioxia). Such a chip with 32 pins is not sold
CODE=1.12
def reads(e,w):
    with form(w): return H.need(e,20)[0]
def life(n,e,w):
    with form(w): return F.lives(n,D,e,20/F.M[D][5][e])[0]
def dram(gb,e): n=gb/2; return gb*S.DDR[e],math.ceil(n/4)*(M.PACK[e]+4*WIRE[e])+n*M.TEST[e]       # chips of 16 Gb, 4 in a package
def talk(gb,width=6.4*2):        # words of conversation: limited by room (1 GB kept for buffers) and by speed: 16 data pins a chip
    k=min(gb-1,gb/2*width/(20/F.M[D][6][0])); return k/H.KV*131072,min(gb-1,H.KV),gb/2*width/(20/F.M[D][6][0])
def today(e,w=8,b=1,gb=32):
    """3D-stacked form as in the machine table, cut into pieces"""
    c=P.cost(b,e)*FILE[w]*RES/P.WIDE[e]; r=CI.cost(e,FILE[w]*RES,reads(e,w),c,b); cap=F.W[P.BASE if b==1 else P.TWO][0][e]['cap']; st=max(math.ceil(FILE[w]*RES/cap),math.ceil(reads(e,w)/3072)); d,dp=dram(gb,e)
    return {'weight cells':c,'reading circuits':r,'DRAM chips':d,'stacks, test':st*H.STK[e],'controllers':st*H.CTRL[e],'DRAM packages':dp if gb<32 else 6.},st
def flat(e,w=3,b=1,gb=16,cell=None):
    """ordinary wire-bonded packages of 4 chips on a wide bus, no tall stack"""
    c=(cell or P.cost(b,e))*FILE[w]*RES/P.WIDE[e]; r=CI.cost(e,FILE[w]*RES,reads(e,w),c,b); a=P.WIDE[e]; n=math.ceil(reads(e,w)*CODE/PIN/4)*4; d,dp=dram(gb,e); mm=c and FILE[w]*RES*8*CODE/(S.STO['charge trap']['d']*332*b/a)/n
    return {'weight cells':c,'reading circuits':r,'DRAM chips':d,'packages':n/4*M.PACK[e]+n*WIRE[e],'test':n*M.TEST[e],'controller':H.CTRL[e],'DRAM packages':dp,'board, power':M.BOARD[e]},n,mm
def watts(e,w,pj=None): r=reads(e,w); return r*8e-3*((pj or H.CELL[e])+H.WAY[e]),H.need(e,20)[1]*8e-3*H.DR[e]
# ---- floors. Assumptions: WB weight bits, L layers, b bits a cell, dens Gb/mm2 a layer, base and step of the process cost, everything else free and perfect
def floor_cost(e,w,b,L):
    """chips only, every chip good, no circuits, no code, no package. L=None: as many layers as you like"""
    s=S.STO['charge trap']; x=s['k'][e] if L is None else ((.8,1.)[e]+s['k'][e]*L)/L; return 8*S.WAFER[e]*x/(S.A*s['d']*b)*FILE[w]
def floor_dram(e,gb): return 8*S.WAFER[e]/(S.A*S.D1B)*gb
def floor_pj(V=5.7,L=332): return L*1e-11*V*V/(16384*8)*1e12,2e-13*.3*3*1e12            # E as in sieve.py: 10 pF a plate for 16 KB; short bit line .2 pF, .3 V swing from 3 V
KT=1.380649e-23*300*math.log(2)
def floor_reads(e): return F.M[D][5][e]                                                 # words for one reading
# ---- charge once, read m layers
def many(s,m,L=332): return s*(1/m+2*(m-1)/(m*L))+(1-s)          # energy of a page against today's. s: share for filling the plates; one change of layer moves two plates
T0,TS=(.5,.7),(1.,1.)                                                # E: filling and settling against sensing, in units of the sensing time
def wear(m,e): return (T0[e]+TS[e])/(T0[e]/m+TS[e])              # times less time under pass voltage for each page; gain only if harm goes with time
def mbest(e,w=4,planes=None):
    """m is limited by time (a wave of experts must arrive in its slot), by the layers, and by the planes that stay busy"""
    planes=planes or (3*16*128); C=20/F.M[D][6][e]; slot=1/C/61/2; page=4096; wave=reads(e,w)*1e9/20*F.M[D][5][e]/61/page/2; ts=(1.5e-6,4e-6)[e]
    need=wave/planes; mt=int((slot/2-T0[e]*ts)/ts); return dict(slot=slot,pages=wave,each=need,mtime=mt,m=min(332,mt,max(1,int(wave))),planes=wave/min(332,mt))
def hbm(e,w): n=math.ceil((FILE[w]+H.KV)/36); return n*(36*F.HBM+H.STK[e]),n
def ddr(e,w): return H.modules(e,FILE[w]+H.KV,reads(e,w)+H.need(e,20)[1])[:2]
if __name__=='__main__':
    p=lambda f,s=' / ':s.join(f(e) for e in (0,1)); tot=lambda d:sum(d.values())
    def show(t,a): print(f'{t}: '+p(lambda e:'$%.0f'%tot(a[e]))+'  | '+', '.join(f'{k} {a[0][k]:.1f}/{a[1][k]:.1f}' for k in a[0]))
    print('0. check: sizes from the places',*[f'{w}: {perpass(w)[2]+perpass(w)[0]:.0f} GB against {FILE[w]:.0f};' for w in (8,4,3)],'read in one pass',*[f'{w}: {perpass(w)[0]:.1f} + {perpass(w)[1]:.1f} GB;' for w in (8,4,3)],"AMD's 4-bit file, attention kept in 16 bits: 376 GB, about %.0f GB a pass"%(12.3*2+3.74*.53+20.4*.53))
    print('1. pieces')
    for w,b,g in ((8,1,32),(4,1,16),(3,1,16),(4,2,16),(3,2,16)): v=[today(e,w,b,g) for e in (0,1)]; show(f'tall stacks, {FILE[w]:.0f} GB, {b} bit a cell, {g} GB DRAM, {v[0][1]}/{v[1][1]} stacks',[x[0] for x in v])
    for w in (4,3):
        for b in (1,2): v=[flat(e,w,b) for e in (0,1)]; show(f'no tall stack, {FILE[w]:.0f} GB, {b} bit a cell, 16 GB, {v[0][1]}/{v[1][1]} chips',[x[0] for x in v])
    for w in (8,4,3): print(f'{FILE[w]:.0f} GB: reading {p(lambda e:"%.0f"%reads(e,w))} GB/s, {p(lambda e:"%.0f + %.0f"%watts(e,w))} W; HBM {p(lambda e:"$%.0f"%hbm(e,w)[0])} ({hbm(0,w)[1]} stacks), DDR5 {p(lambda e:"$%.0f"%ddr(e,w)[0])} ({ddr(0,w)[1]}/{ddr(1,w)[1]} modules); life '+', '.join(f'{n} '+p(lambda e:'%.3g'%life(c,e,w)) for n,c in (('1 bit, 0.3 V lower',P.BASE),('1 bit, 3.8 V',P.LOW),('2 bits',P.TWO))))
    print('DRAM: words of conversation',*[f'{g} GB: {talk(g)[0]:,.0f} (room {talk(g)[1]:.1f} GB, speed allows {talk(g)[2]:.1f} GB)' for g in (8,12,16)])
    print('charge once, read m layers. energy of a page against today, share 50% / 90%:',*[f'm={m}: {many(.5,m):.2f}/{many(.9,m):.2f}' for m in (1,2,4,8,16,32,332)])
    print('   time under pass voltage, times less:',*[f'm={m}: {wear(m,0):.2f}/{wear(m,1):.2f}' for m in (2,4,8,16,332)]); print('   largest m:',*[mbest(e,3,20*n) for n in (16,128) for e in (0,1)])
    for g in (1.45,5,8,10,12):
        F.W['m']=(F.W[P.TWO][0],'series',332,2,(g,g)); print(f'   2 bits with {g} times less disturbance, plain: {life("m",1,3):.2g} years')
