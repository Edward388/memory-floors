#!/usr/bin/env python3
"""One machine for one user: DeepSeek 671B, 8 bits, 128K, 20 or 50 words a second. Memory side only, no processor. CALCULATED, NEVER BUILT. (good end, plain end)"""
import math
import circ as CI, spots as P, fewer as F, som as M
S=F.S; D=P.D; GB=685.; KV=9.2
# energy, pJ for a bit
CELL=(8.,30.)                    # S2: reading flash. 8: HBF row of arXiv 2610.40000 t.1; 30: "reported for contemporary devices", arXiv 2603.01175 s.3.2. Neither says what is inside
HB=248.; HI=39.; HR=4.52         # S measured on three H200, 141 GB of HBM3E: W at 4.52 TB/s, W idle with refresh (read by us from fig. 22, 34-45), TB/s. arXiv 2610.14244
HRD=(HB-HI)/(HR*8)               # D: 5.8 pJ, everything inside the stack and its pins
WAY=(2.,HRD)                     # E good; plain: as much as a whole HBM read. Way from the cells to the pins, and the controller
SSDW=9.0/(14.8*8)*1e3            # D: a whole drive, 9.0 W at 14.8 GB/s (Samsung 9100 PRO 4 TB, as listed by StorageReview)
DI,DR=1.17/16,(3.6,9.2)          # S2: DDR5, W idle for a GB and pJ, from data sheet maximum currents (arXiv 2612.09494, seen in a summary)
STK=(20.,60.); CTRL=(4.,10.)     # E: stacking and test of one stack, for HBM and for ours alike; controller
DIMM=51.2; BD=10.                # D: GB/s of one DDR5-6400 module; E: board of a module
def need(e,r,spec=True):
    o=F.ours(D,P.ONE,e,r,1,spec); return o['reads']*r,KV*r/(F.M[D][6][e] if spec else 1)           # GB/s weights, conversation
def ours(e,r,low=True,bits=1):
    n={1:(P.BASE if r<=20 else P.LOW) if low else P.ONE,2:P.TWO}[bits]          # 20 words: 0.3 V lower, inside what was measured; 50 words: 3.8 V
    w,k=need(e,r); cap=F.W[n][0][e]['cap']; st=max(math.ceil(GB*1.02/cap),math.ceil(w/(F.W[n][0][e]['bw']*1e3)))
    x=P.cost(bits,e)*GB*1.02/P.WIDE[e]; c=dict(flash=x+CI.cost(e,GB*1.02,w,x,bits),dram=32*S.DDR[e] if k<=2*DIMM else 36*F.HBM,stack=st*(STK[e]+CTRL[e])+(2*3. if k<=2*DIMM else STK[e]))
    wr=w*8e-3*(CELL[e]+WAY[e]); wk=k*8e-3*(DR[e] if k<=2*DIMM else HRD)+(32*DI if k<=2*DIMM else HI/141*36)
    return c,wr,wk,st,w,k,F.lives(n,D,e,r/F.M[D][5][e])[0],16*GB*1.02/cap
def hbm(e,r): w,k=need(e,r); g=GB+KV; n=math.ceil(g/36); return dict(chips=n*36*F.HBM,stack=n*STK[e]),n*36*HI/141,(w+k)*8e-3*HRD,n
def modules(e,g,bw):
    """equal modules of 16 to 64 GB that hold g GB and give bw GB/s: the cheapest. (cost, number, size)"""
    return min((n*(z*S.DDR[e]+BD+M.rest(M.NDDR,e)*z/64),n,z) for z in (16,24,32,48,64) for n in (max(math.ceil(g/z),math.ceil(bw/DIMM)),))
def ddr(e,r): w,k=need(e,r); c,n,z=modules(e,GB+KV,w+k); return dict(chips=n*z*S.DDR[e],stack=c-n*z*S.DDR[e]),n*z*DI,(w+k)*8e-3*DR[e],n
def ssd(e,r):
    w,k=need(e,r); n=math.ceil(w/14.8); return dict(chips=max(n*1000,GB)*(S.PAID)+32*S.DDR[e],stack=n*(BD+CTRL[e]+M.PACK[e])),0,w*8e-3*SSDW,n
def z(x): return f'{x:,.0f}' if x>=9.95 else f'{x:.1f}'
def table(r):
    R=lambda f,g:' / '.join(f(g(e)) for e in (0,1)); o=[]
    for r in (r,):
        v=[ours(e,r) for e in (0,1)]; t=[('C8, 1 bit, pass voltage 0.3 V lower, 32 GB of DDR5' if r==20 else 'C8, 1 bit, 3.8 V (not tested), 1 HBM stack',' / '.join(str(x[3]) for x in v)+' stacks',' / '.join('$'+z(sum(x[0].values())) for x in v),' / '.join(z(x[1]+x[2]) for x in v))]
        for nm,f,u in (('HBM3E',hbm,'stacks'),('DDR5',ddr,'modules'),('Ordinary SSDs',ssd,'drives')):
            v=[f(e,r) for e in (0,1)]; t.append((nm,' / '.join(str(x[3]) for x in v)+' '+u,' / '.join('$'+z(sum(x[0].values())) for x in v),' / '.join(z(x[1]+x[2]) for x in v)))
        o+=[F.row(a,b,c,d) for a,b,c,d in t]
    return F.head('Memory','Parts','Cost to make','Watts')+'\n'.join(o)+F.END
# step 0: chips that are sold. 1 Tb of 3 bits gives 42.7 GB with 1 bit
DIE=1e12/8e9/3; TR=(22.5e-6,52e-6); PL,PG=4,16384; CH=3.6     # S: 22.5 us, 1 bit, 160 chips of 48 layers (arXiv 2209.05566); S2: 52 us, 64 layers, search excerpt, original not found. E: planes, GB/s of a chip's pins
SPOT=9.236/64                    # S: 512 Gb of 3 bits, TrendForce spot average, week of Dec 21 2026; $ for a GB at 3 bits. A PRICE
def step0(e):
    n=math.ceil(GB*1.02/DIE); bw=min(CH,PL*PG/TR[e]/1e9); g=need(e,1)[0]; return n,bw,n*bw/g,math.ceil(20*g/bw),n*DIE*3*S.PAID,n*DIE*3*SPOT
if __name__=='__main__':
    p=lambda f,s=' / ':s.join(f(e) for e in (0,1))
    print(f"check of an estimate by hand: 37 GB x 8 bits x 20 = {37*8*20/1e3:.2f} Tb/s; x 8 pJ = {37*8*20*8e-3:.0f} W, x 30 pJ = {37*8*20*30e-3:.0f} W")
    print(f'HBM3E measured: {HB/(HR*8):.2f} pJ for a bit with idle, {HRD:.2f} without; idle {HI/141:.3f} W for a GB. Whole SSD: {SSDW:.0f} pJ')
    for r in (20,50):
        print(f'{r} words a second. weights {p(lambda e:"%.0f"%need(e,r)[0])} GB/s, conversation {p(lambda e:"%.0f"%need(e,r)[1])} GB/s')
        for nm,a in (('1 bit, lower voltage',(True,1)),('1 bit today',(False,1)),('2 bits',(True,2))):
            v=[ours(e,r,*a) for e in (0,1)]; print(f'  C8 {nm}: {v[0][3]}/{v[1][3]} stacks, {v[0][7]:.0f}/{v[1][7]:.0f} chips; '+' | '.join(', '.join(f'{k} ${x:.0f}' for k,x in y[0].items())+f' = ${sum(y[0].values()):.0f}; reading {y[1]:.0f} W + DRAM {y[2]:.0f} W; {y[1]/y[3]:.0f} W a stack; life {y[6]:.3g} y' for y in v))
        for nm,f in (('HBM',hbm),('DDR5',ddr),('SSD',ssd)):
            v=[f(e,r) for e in (0,1)]; print(f'  {nm}: {v[0][3]}/{v[1][3]} units; '+' | '.join(f'chips ${y[0]["chips"]:.0f} + ${y[0]["stack"]:.0f}; idle {y[1]:.0f} + reading {y[2]:.0f} W' for y in v))
    print('stacks needed to stay at 30 W each [30 W: assumption of arXiv 2603.01175]:',*[f'{r} words: {p(lambda e:str(math.ceil(ours(e,r)[1]/30)))}' for r in (20,50)])
    print('one ordinary SSD: '+p(lambda e:'%.2f'%(14.8/need(e,1)[0]))+' words a second')
    v=[step0(e) for e in (0,1)]; print(f'step 0, chips of 1 Tb used with 1 bit: {v[0][0]} chips; {v[0][1]:.1f}/{v[1][1]:.1f} GB/s each; {v[0][2]:.1f}/{v[1][2]:.1f} words a second; chips for 20 words {v[0][3]}/{v[1][3]}; cost to make ${v[0][4]:.0f}, selling price ${v[0][5]:.0f}; at 20 words cost ${v[0][3]*DIE*3*S.PAID:.0f}/{v[1][3]*DIE*3*S.PAID:.0f}')
    for e in (0,1): print(f'  life at that speed, today\'s voltage, swapped: {F.lives(P.ONE,D,e,v[e][2]/F.M[D][5][e])[0]:.3g} y, in place {F.lives(P.ONE,D,e,v[e][2]/F.M[D][5][e])[1]:.3g} y')
    import re; print(re.sub('<[^>]+>','|',table(20)+table(50)).replace('||','|'))
