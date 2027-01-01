#!/usr/bin/env python3
"""Memory for the conversation (KV), scored by sieve. KV is written once and read by every later token. CALCULATED, NEVER FABRICATED.
Rules fixed before the first run. usage: kv.py"""
import itertools,math
import sieve as S, c8_fair as F
Y=365*86400.; HBM=F.HBM
TURN=(600.,120.)      # E: a 128K region is given to a new chat every 10 min (good end) or 2 min (bad end), nonstop: 2.6e5 or 1.3e6 writes in 5 years
# drop, good end: rewriting >10% of the time; errors above the code; below 1.2 TB/s a stack; wears out before 5 years; dearer than HBM/10; C2 wiring
def years(g,e): return g['E']*min(g['gap'],TURN[e])/Y
def drop(c,g):
    if c[0]=='floating body' and c[1] in('series','cut in 4'): return 'C2 wiring'
    if g['refresh']>.10: return 'rewriting takes more than 10% of the time'
    if g['ber']>g['lim']: return 'more errors than the code repairs'
    if g['bw']<1.2: return 'slower than one HBM3E stack'
    if years(g,0)<5: return 'wears out before 5 years'
    if g['cost']>HBM[0]/10: return 'dearer than 1/10 of HBM'
    return ''
def margin(b):
    m={'cost':HBM[1]/10/b['cost'],'life':years(b,1)/5,'errors':b['lim']/b['ber'],'speed':b['bw']/1.2,'rewriting':.1/max(b['refresh'],1e-12)}
    k=min(m,key=m.get); return math.log10(m[k]),k
def allc():
    for c in itertools.product(S.STO,S.WIR,('native',),(1,64,128,200,332),(1,2,3),S.READ,(0,),(1,),S.ECC,S.FAB):
        if not S.ok(c[0],c[1],c[3],c[4],c[5]): yield c
def best():
    out={}
    for c in allc():
        g,b=S.score(*c,0),S.score(*c,1); x=drop(c,g); m=margin(b); q=c[:2]; z=(not x,m[0],m[1],c,g,b,x)
        if q not in out or (z[0],z[1])>(out[q][0],out[q][1]): out[q]=z
    return out
if __name__=='__main__':
    print('what KV needs (20 tokens/s, 16 bit)')
    for n,k in (('70B Llama 3.1',80*8*128*4),('405B Llama 3.1',126*8*128*4),('671B DeepSeek-V3',61*576*2)):
        t=k*131072; print(f'  {n:<18}{t/1e9:6.1f} GB at 128K; written {k*20/1e6:5.1f} MB/s while answering, {t/60/1e9:.2f} GB/s if a full prompt loads in a minute; read {t*20/1e12:.2f} TB/s; each number read up to 131,071 times per write')
    print(f'  hold: one chat, minutes to hours. Writes in 5 years, nonstop: {5*Y/TURN[0]:.1e} (new chat every 10 min) to {5*Y/TURN[1]:.1e} (every 2 min)\n')
    names={('oxide 2T','plain'):'C4',('oxide 2T','ladder'):'C4 ladder',('floating body','ladder'):'C6',('oxide packet','relay'):'C7'}
    for q,(k,m,why,c,g,b,x) in sorted(best().items(),key=lambda z:(-z[1][0],-z[1][1])):
        print(f'{names.get(q,""):<10}{" / ".join(q):<26}{"stays" if k else "OUT: "+x:<48}{c[3]} layers {c[4]} bit {c[5]} {c[8]} {c[9]}\n{"":10}bad-end margin 10^{m:.2f} ({why})  ${g["cost"]:.3f}-{b["cost"]:.3f}  years {years(g,0):.3g}-{years(b,1):.3g}  errors {g["ber"]:.0e}-{b["ber"]:.0e}  rewriting {g["refresh"]:.1e}-{b["refresh"]:.1e}  TB/s {g["bw"]:.1f}-{b["bw"]:.1f}')
