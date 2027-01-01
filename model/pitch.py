#!/usr/bin/env python3
"""Floor term changed: density. Thinner layers in a hole of the same depth, possible because we keep 1 bit for a day, not 3 bits for ten years. CALCULATED, NEVER BUILT. (good end, plain end)
S: 40 nm today, about 30 um of stack, hole 80 nm; 30 nm BUILT with 5 layers of plates, 15 nm plate + 15 nm oxide, 1,000 cycles (imec, IMW 2025 and IEDM 2026). 25 and 20 nm: not built."""
import math
import fifty as Q, floor3 as T, passv as PV
F,P,S,M,H=Q.F,Q.P,Q.S,Q.M,Q.H; D=P.D; P0=40.
ST=S.STO['charge trap']; BASE0=(.8,1.)
def layers(p): return round(332*P0/p)
def rel(p,e,harsh):
    """cost of a bit against 40 nm. kind: a wafer costs the same, since the stack is as high. harsh: every layer costs what it costs today. Yield falls with the number of layers"""
    L,a=layers(p),332; y=math.exp(-(.0003,.001)[e]*(L-a)); w=(BASE0[e]+ST['k'][e]*L)/(BASE0[e]+ST['k'][e]*a) if harsh else 1.; return w/y*a/L
def field(p,dv): return dv/(p/2)*10                  # MV/cm across the oxide between two plates, half of the pitch
DV={1:8.,3:12.}                                      # E: written plate against its neighbour: 16-8 V with 1 bit, 20-8 V with 3
LIM=8.                                               # E: MV/cm that oxide bears for the time of all the writes; it breaks at once near 10
def near(p): return .03*P0/p*2*4.                    # E: V, push of two neighbours written by 4 V, 3% each at 40 nm, as 1 over the distance
ROOM={1:(2.4,1.6),3:(.25,.15)}                       # E: V between two levels that may be lost to neighbours
def keep(p,cut=False): return 1. if cut else (p/P0)**2     # D: charge that creeps along the film needs time as the square of the distance. cut: the film is parted between plates
def years(p,e,w=3,extra=0.,m=1,cut=False):
    """life at the given pitch: more layers shake each cell more; the day of keeping shrinks. extra: more volts off the pass voltage. m: pages for each fill"""
    L=layers(p); base=F.W[P.BASE]
    g=tuple(PV.gain(PV.VREF[i]-.3-extra,i)/(S.VP2 if i==0 else 1)*Q.wear(m,i) for i in (0,1)); F.W['p']=(base[0],'series',L,1,g); o=F.KEEP; F.KEEP=tuple(k*keep(p,cut) for k in o)
    try: return Q.life('p',e,w)
    finally: F.KEEP=o
def extra(p,e,m=1,cut=False):
    for i in range(0,201):
        if years(p,e,3,i*.01,m,cut)>=5: return i*.01
    return None
if __name__=='__main__':
    q=lambda f:' / '.join(f(e) for e in (0,1)); print('pitch | layers | cost of a bit, wafer costs the same | every layer costs the same | field 1 bit, 3 bits MV/cm | push of neighbours V | plate delay x | keep, h at the plain end | life y | volts more off for 5 y, plain | with 8 pages a fill')
    for p in (40,30,25,20):
        print(f'{p} nm | {layers(p)} | {q(lambda e:"%.2f"%rel(p,e,0))} | {q(lambda e:"%.2f"%rel(p,e,1))} | {field(p,DV[1]):.1f}, {field(p,DV[3]):.1f} | {near(p):.2f} | {(P0/p)**2:.1f} | {24*keep(p):.0f} | {q(lambda e:"%.3g"%years(p,e))} | {extra(p,1)} | {extra(p,1,8)}; cut film {extra(p,1,1,True)}')
    print('hole 80 -> 70 nm with the same wall between holes: density x%.2f; wall of films 2 x 20 nm leaves %d -> %d nm for channel and core; hole is %.0f -> %.0f times as deep as wide (30 um in one go)'%((1/(1-10/185))**2,80-40,70-40,30000/80,30000/70))
    print('machine with 302 GB, 1 bit a cell, $ good / plain')
    for n,mk in (('16 GB, 16/20 chips, as the main form',lambda e:sum(Q.flat(e,3,1,16)[0].values())),('A4: 8 chips, 8 GB, own test, same packages, controller in the processor',lambda e:T.small(e,1,8,test=.25,shared=True,ctrl=(1,3)))):
        for p in (40,30,25,20):
            c=[P.cost(1,e)*Q.FILE[3]*Q.RES for e in (0,1)]; print(f'  {n}, {p} nm: kind {q(lambda e:"%.0f"%(mk(e)-c[e]*(1-rel(p,e,0))))}; harsh {q(lambda e:"%.0f"%(mk(e)-c[e]*(1-rel(p,e,1))))}')
    print('floor per layer: thinner layers change "bits for each layer that is paid for" only if a layer gets cheaper; harsh case: floor for any number of layers stays %.1f / %.1f $'%tuple(Q.floor_cost(e,3,1,None) for e in (0,1)))
