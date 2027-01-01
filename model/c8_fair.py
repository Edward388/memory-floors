#!/usr/bin/env python3
"""C8 against HBM and DDR5 with every cost in: layers, codes, yield, read-width area, stacking. One model on both sides. CALCULATED, NEVER FABRICATED."""
import sieve as S
FH=1.2e12/36e9; FS=S.score('charge trap','series','minutes',200,1,'wide',1,1,'strong','leading',0)['f']; DDR=(.68,.68); HBM=tuple(3*x for x in DDR)   # 3 times the wafers for the bits that come out, so losses are inside already (Micron FQ2 2024; TrendForce shares give 2.85). Before Dec 31 2026 we divided by the stacking yield once more
def c8(L): return [S.score('charge trap','series','minutes',L,1,'wide',1,1,'strong','leading',e) for e in (0,1)]
if __name__=='__main__':
    for L in (200,332):
        g=c8(L); k=[x['cost'] for x in g]; print(f'C8 {L} layers: ${k[0]:.3f}-{k[1]:.3f}/GB  life at full speed {g[0]["life"]:.0f}-{g[1]["life"]:.1f} years')
        for f in (20,100,250):
            sp=max(1,f/FS); r=[HBM[i]*max(1,f/FH)/(k[i]*sp) for i in (0,1)]; d=[DDR[i]/(k[i]*sp) for i in (0,1)]
            print(f'  {f:>3} tokens/s: {r[1]:.1f}-{r[0]:.1f}x cheaper than HBM at this speed; {d[1]:.1f}-{d[0]:.1f}x than DDR5 per GB')
        for n,w,kv in (('70B 8K',70,2.7),('70B 128K',70,42.9),('405B 8K',405,4.2),('405B 128K',405,67.6),('671B 128K',671,9.2)):
            t=[(w+kv)*HBM[i]/(w*k[i]*20/FS+kv*HBM[i]) for i in (0,1)]; print(f'  whole, {n}: {min(t):.1f}-{max(t):.1f}x')
