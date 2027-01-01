#!/usr/bin/env python3
"""Ladder flash (cells side by side between two pillars) and the whole system with a KV memory. CALCULATED, NEVER FABRICATED."""
import math,itertools
import sieve as S, c8_fair as F, kv
print('1. pillars: n+ poly 1 mOhm cm [E], 30 x 60 nm each [E], 50 nm per layer [E], source and drain pillar in series')
for L in (32,64,128,200,332):
    R=2*1e-5*L*50e-9/(30e-9*60e-9); C=L*.1e-15
    print(f'  {L:>3} layers: {R/1e3:5.0f} kOhm; drop {R*1e-6*1e3:4.0f} mV at 1 uA, {R*6e-6*1e3:4.0f} mV at 6 uA; pillar load {C*1e15:.0f} fF; off cells must leak below {1e-6/10/L:.0e} A each at 1 uA')
def J(E,B=250.): return E*E*math.exp(-B/E)
for L in (128,332):
    on,off=20/15e-7/1e6,9/15e-7/1e6; print(f'  writing disturbs the other layers of a pillar [E: 20 V on the chosen cell, 9 V on the others, 15 nm]: {L} layers x 50 us at {J(off)/J(on):.0e} of the current -> {L*J(off)/J(on):.0e} of one write, per rewrite')
print('  reading at 1 V on the pillar: field about 1.4 MV/cm across 7 nm, tunnelling negligible; hot carriers not calculated')
print('\n2. cost by layers and bits (wide read, strong code, leading fab); rule: 1/10 of DDR5 = $0.068 good end, $0.204 bad end')
for bits in (1,2,3):
    for L in (32,64,128,200,332):
        c=('charge trap','ladder','native',L,bits,'wide',0,1,'strong','leading'); g,b=[S.score(*c,e) for e in (0,1)]
        print(f'  {bits} bit {L:>3} layers: ${g["cost"]:.3f}-{b["cost"]:.3f}  life {g["life"]:.0f}-{b["life"]:.0f} years  errors {g["ber"]:.0e}-{b["ber"]:.0e}  '+(S.drop(c[0],c[1],g) or 'good end passes')+('; bad end passes' if S.margin(b)[0]>=0 else f'; bad end fails: {S.margin(b)[1]} by {10**-S.margin(b)[0]:.1f}x'))
print('\n3. whole system against HBM only: 20 tokens/s, 128K, one chat; stacks sized as the published HBF')
def lad(L,b): return ('charge trap','ladder','native',L,b,'wide',0,1,'strong','leading')
WT={'C8 200L':('charge trap','series','minutes',200,1,'wide',1,1,'strong','leading'),'ladder 1b 128L':lad(128,1),'ladder 2b 128L':lad(128,2),'ladder 1b 332L':lad(332,1),'ladder 3b 332L':lad(332,3)}
B=kv.best(); K={'HBM':None,'C4':B[('oxide 2T','plain')],'C6':B[('floating body','ladder')],'C7':B[('oxide packet','relay')],'ferro ladder 128L':B[('ferroelectric','ladder')],'ferro series 332L':B[('ferroelectric','series')]}
M={'70B':(70,42.9),'405B':(405,67.6)}
def eff(g,f=20): return g['cost']*max(1,f/g['f'])
print(f'{"weights in":<16}{"KV in":<20}'+''.join(f'{m:>16}' for m in M)+'   KV memory $/GB at speed')
for wn,wc in WT.items():
    for kn,z in K.items():
        o=[]
        for m,(w,k) in M.items():
            t=[]
            for e in (0,1):
                kc=F.HBM[e] if z is None else eff((z[4],z[5])[e]); t.append((w+k)*F.HBM[e]/(w*eff(S.score(*wc,e))+k*kc))
            o.append(f'{t[1]:.1f}-{t[0]:.1f}x')
        print(f'{wn:<16}{kn:<20}'+''.join(f'{x:>16}' for x in o)+('' if z is None else f'   {eff(z[4]):.3f}-{eff(z[5]):.2f}'))
print('\n4. doubt: the pair that reaches 10x at both ends, with fewer layers and more errors')
def pair(Lw,Lk,bw=2,bk=2):
    w=lad(Lw,bw); k=('ferroelectric','ladder','native',Lk,bk,'wide',0,1,'strong+check','leading'); o=[]
    for m,(a,b) in M.items():
        t=[(a+b)*F.HBM[e]/(a*eff(S.score(*w,e))+b*eff(S.score(*k,e))) for e in (0,1)]; o.append((t[1],t[0]))
    x,y=S.score(*w,1),S.score(*k,1); return o,x['life'],kv.years(y,1),x['ber']/x['lim'],y['ber']/y['lim']
for a in ((32,32),(64,64),(96,96),(128,128),(200,200),(128,32),(128,128,1,1),(128,128,2,1),(200,200,2,1),(332,332,2,1)):
    o,l1,l2,e1,e2=pair(*a); bb=a[2:] or (2,2)
    print(f'  weights {a[0]:>3} layers {bb[0]} bit, KV {a[1]:>3} layers {bb[1]} bit: '+'  '.join(f'{m} {x[0]:.1f}-{x[1]:.1f}x' for m,x in zip(M,o))+f'   bad end: life {l1:.0f} and {l2:.0f} years, errors at {e1*100:.0f}% and {e2*100:.0f}% of what the code repairs')
