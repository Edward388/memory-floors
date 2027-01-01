#!/usr/bin/env python3
"""How low may the voltage on the cells that are not read go, when a cell holds 1 bit? CALCULATED, NEVER BUILT. (good end, plain end)
Order: errors and forgetting fix the two levels -> the highest cell fixes the lowest pass voltage -> that fixes current and speed -> reads per write -> life."""
import math
import fewer as F
S=F.S; Q=lambda z:.5*math.erfc(z/math.sqrt(2)); N=332
VREF=(6.,5.)                     # S: about 6 V (arXiv 1805.03283, 2608.14073). Plain E: 1-bit parts may already use less (patents US11573740, US12057161: lower than for more bits, no full voltage given), so part of the gain may be spent
DEC=(math.log10(8.4)/.4,math.log10(8.4)/.8)     # D: decades of disturbance for each volt. 8.4 times for about 0.4 V, on real 3D chips (arXiv 2501.02517; neighbours of the read layer, not a sweep). Plain E: half, because worn cells leak in other ways
CAI={0:1,1:1.7,2:6.8,3:22,4:100,5:470,6:1300}   # S: planar, 2 bits, 20-24 nm: % below nominal -> reads that can be stood (arXiv 1805.03283, table 1)
VE=(-2.,-1.)                     # E: erased level
SIG=(.15,.25)                    # D/E: 3 bits need 8 levels about 0.8 V apart, so about 0.13 V is written today; plain: twice, for worn cells
LOSS=(.2,.5)                     # E: volts lost by a written cell in 3 days / 1 day, worn
UP=.5                            # rule: rewrite when reads have pushed the erased cells up by 0.5 V
Z=3.1                            # 1 error in 1,000 on each side; the code repairs 5 in 1,000
IREF=(3.3e-5/N,.4*3.3e-5/N); OD=4.5   # as in sieve; D: mean overdrive at 6 V when the levels average 1.5 V
def levels(b,e):
    """means of the levels, lowest pass voltage: 1 string in 10,000 may be blocked by any of its other cells"""
    v=[VE[e]]; v.append(max(VE[e]+UP+LOSS[e]+2*Z*SIG[e],LOSS[e]+Z*SIG[e]))       # read level not below 0 V
    for _ in range(2**b-2): v.append(v[-1]+LOSS[e]+2*Z*SIG[e])
    z=3.
    while Q(z)*N/2**b>1e-4: z+=.01
    return v,v[-1]+z*SIG[e]
def cur(V,b,e): v,_=levels(b,e); od=[V-x for x in v]; return IREF[e]*(1/OD)/(sum(1/x for x in od)/len(od)) if min(od)>0 else 0.
def speed(V,b,e):
    """read time against the one in sieve"""
    if levels(b,e)[1]>=VREF[e]: return 1.      # cannot go lower: stays as today
    r=S.READ['wide']; return min(1.,(r['wl']+r['C']*.3/IREF[e])/(r['wl']+r['C']*.3/cur(V,b,e)))
def gain(V,e): return 10**(DEC[e]*max(0,VREF[e]-V))
def cell(b,V):
    base=F.W['C8, 332 layers, %d bit%s'%(b,'s' if b>1 else '')][0]; g=[dict(x) for x in base]
    for e in (0,1): g[e]['f']*=speed(V[e],b,e)
    return (g,'series',N,b,(gain(V[0],0)/S.VP2,gain(V[1],1)))
BASE=.3                          # volts below today's, the step our machine rests on. Needed, plain end, 20 words: 0.19 V with guessing ahead, 0.26 V without (volts.py). Cai measured up to 0.36 V (planar, 2 bits), STRAW compared layers about 0.4 V apart
PICK=3.8                         # one voltage for both ends: a margin of 1 V over the lowest point of the plain end, and 24 times less disturbance there
def add():
    lo={b:[min(VREF[e],max(levels(b,e)[1],0)) for e in (0,1)] for b in (1,2)}
    F.W['C8, 1 bit, 0.3 V less']=cell(1,[v-BASE for v in VREF]); F.W['C8, 1 bit, 0.4 V less (measured step)']=cell(1,[v-.4 for v in VREF]); F.W['C8, 1 bit, lowest pass voltage']=cell(1,lo[1]); F.W['C8, 1 bit, pass voltage 3.8 V']=cell(1,(PICK,PICK)); F.W['C8, 2 bits, lowest pass voltage']=cell(2,lo[2]); return lo
LOW=add()
if __name__=='__main__':
    print('1. backwards: levels, lowest pass voltage, current, speed, reads for each write')
    for b in (1,2):
        for e in (0,1):
            v,m=levels(b,e); V=LOW[b][e]; print(f'  {b} bit {("good","plain")[e]}: levels {", ".join("%.2f"%x for x in v)} V; lowest pass {m:.2f} V'+(f' (above today: no gain)' if m>=VREF[e] else '')+f'; at {V:.2f} V current {cur(V,b,e)*1e9:.0f} nA (today {IREF[e]*1e9:.0f}), speed x{speed(V,b,e):.2f}, disturbance / {gain(V,e):.3g}')
    print('  1 bit, step by step (volts: current nA, speed, disturbance less by)')
    for e in (0,1):
        V=VREF[e]
        while V>=LOW[1][e]-1e-9: print(f'   {("good","plain")[e]} {V:.1f}: {cur(V,1,e)*1e9:.0f}, {speed(V,1,e):.2f}, {gain(V,e):.3g}{"" if VREF[e]-V<=.401 else "  beyond the measured step"}'); V=round(V-.4,3)
    print('  check on the slope: tunnelling through 15 nm, 240 MV/cm [E], from 6 V on a cell at -2 V: decades for a volt','%.1f'%((240/(80/15)**2+2/(80/15))/1.5/math.log(10)),'; planar measured','%.1f'%(math.log10(1300)/.36),'; 3D used','%.1f / %.1f'%DEC)
    print('\n2. DeepSeek 671B, 128K: times over the line | life | times under HBM; good/plain')
    for n in ('C8, 332 layers, 1 bit','C8, 1 bit, 0.4 V less (measured step)','C8, 1 bit, pass voltage 3.8 V','C8, 1 bit, lowest pass voltage','C8, 332 layers, 2 bits','C8, 2 bits, lowest pass voltage','ladder flash, 332 layers, 2 bits'):
        for B in (1,8,32):
            print(f'  {n}, {B} users: '+' ; '.join((lambda v:f'{r}: x{v[0][1]["all"]/F.TEN:.1f}/{v[1][1]["all"]/F.TEN:.1f}, {v[0][1]["life"]:.2g}/{v[1][1]["life"]:.2g} y, {v[0][0]:.0f}/{v[1][0]:.1f}x, flash x{v[1][1]["more"]:.1f}')([F.versus('DeepSeek 671B, 128K',n,e,r,B) for e in (0,1)]) for r in (20,50,100)))
    b=F.W['C8, 332 layers, 1 bit']; worst=min(F.versus('DeepSeek 671B, 128K','C8, 332 layers, 1 bit',1,r,B)[1]['life'] for r in (20,50,100) for B in (1,8,32))
    print(f'\n  needed at the plain end: life {worst:.2f} y -> 5 y, disturbance {5/worst:.0f} times less; the measured step (0.4 V) gives {gain(4.6,1):.1f} to 8.4')
    print('\n3. where the plain cost sits, DeepSeek, 1 user, 20 words: '+str({k:(round(v,3) if isinstance(v,float) else v) for k,v in F.versus('DeepSeek 671B, 128K','C8, 1 bit, lowest pass voltage',1,20,1)[1].items()}))
