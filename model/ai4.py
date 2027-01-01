#!/usr/bin/env python3
"""Design No. 4 judged for AI alone. CALCULATED, NEVER BUILT. Weights are read whole for every word; the order is known beforehand; the conversation (KV) grows and is read whole too."""
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): import no3 as N, three as TH
S=N.S; LINE=N.LINE; HIT=N.HIT; TEN=S.DDR[0]/10; Y=365*86400.; F=20.                                  # words a second
HBMBW=1.2e12/36e9                                          # bytes a second for each byte held, HBM3E: 1.2 TB/s, 36 GB
def sc(sto,wir,keep,L,b,rd,vp): return [S.score(sto,wir,keep,L,b,rd,vp,1,'strong','leading',e) for e in (0,1)]
CELL={'dense flash, 332 layers, 3 bits':(sc('charge trap','series','native',332,3,'page',0),'series'),
 'dense flash, 3 bits, wide read':(sc('charge trap','series','minutes',332,3,'wide',1),'series'),
 'C8 flash, 332 layers, 1 bit, rewritten':(sc('charge trap','series','minutes',332,1,'wide',1),'series'),
 'C8 flash, 200 layers, 1 bit, rewritten':(sc('charge trap','series','minutes',200,1,'wide',1),'series'),
 '3D NOR, 32 layers, 1 bit, short lines':(sc('charge trap','ladder','native',32,1,'tile',0),'ladder'),
 '3D NOR, 32 layers, 1 bit, wide read':(sc('charge trap','ladder','native',32,1,'wide',0),'ladder'),
 '3D NOR, 128 layers, 1 bit, wide read':(sc('charge trap','ladder','native',128,1,'wide',0),'ladder'),
 '3D NOR, 332 layers, 2 bits, wide read':(sc('charge trap','ladder','native',332,2,'wide',0),'ladder')}
LAY={n:int(n.split(' layers')[0].split()[-1]) if ' layers' in n else 332 for n in CELL}
def gap(n,e,f):                                            # seconds between rewrites when everything is read f times a second
    g=CELL[n][0][e]; b=3 if '3 bits' in n else 2 if '2 bits' in n else 1; vp='wide' in n and CELL[n][1]=='series' or 'C8' in n
    R=S.STO['charge trap']['R'][e]*{1:1,2:.7,3:.5}[b]*((S.VP2,1.)[e] if vp else 1); return R/(f*(S.shakes(LAY[n]) if CELL[n][1]=='series' else 1))
def cyc(n,e):
    return N.BACK['plain flash, 3 bits'][2][e] if '3 bits' in n else CELL[n][0][e]['E']
def life(n,e,f): return cyc(n,e)*gap(n,e,f)/Y
AI={'Qwen2.5 7B, 32K':(7.6,28*4*128*2*2*32768/1e9,1),'Llama 70B, 8K':(70,2.7,1),'Llama 70B, 128K':(70,42.9,1),'Llama 405B, 128K':(405,67.6,1),'DeepSeek 671B, 128K (reads 37 of 671)':(671,9.2,37/671)}
TURN=(600.,120.)                                           # E, as in kv.py: a new conversation in the same place every 10 or 2 minutes
SHOW=('dense flash, 3 bits, wide read','C8 flash, 332 layers, 1 bit, rewritten','C8 flash, 200 layers, 1 bit, rewritten','3D NOR, 32 layers, 1 bit, wide read','3D NOR, 128 layers, 1 bit, wide read','3D NOR, 332 layers, 2 bits, wide read')
def whole(m,wn,e):                                         # dollars for each GB of weights and conversation
    w,k,a=AI[m]; g=CELL[wn][0][e]; more=max(1,F*a/g['f']); q=CELL['C8 flash, 332 layers, 1 bit, rewritten'][0][e]
    kf=N.BACK['fast flash, 1 bit'][0][e]*max(k*max(1,F/q['f']),k/TURN[e]*5*Y/(1.5e5,5e4)[e]); kd=min(S.DDR[e]*max(1,F/(.0056e12/2e9)),2.04)*k; t=w+k   # a DDR5 chip reads itself 2.8 times a second, so at 20 the cheapest DRAM is HBM (corrected Dec 31, 2026: we had taken one share of DDR5)
    r=dict(more=more,pw=g['cost']*more*w/t,pd=.01*w*S.DDR[e]/t,pk=min(kf,kd)/t,kin='HBM' if kd<=kf else '1-bit flash',life=life(wn,e,F*a)*more); r['all']=r['pw']+r['pd']+r['pk']; return r
if __name__=='__main__':
    print('1. each kind of cell when all of it is read 20 times a second. $/GB, times a tenth of DDR5, first read, bytes a second for each byte held against HBM3E, life')
    for n,(g,w) in CELL.items(): print(f'  {n}: ${g[0]["cost"]:.3f}/{g[1]["cost"]:.3f} = {g[0]["cost"]/TEN:.1f}/{g[1]["cost"]/TEN:.1f} x; read {g[0]["first"]*1e9:.0f}/{g[1]["first"]*1e9:.0f} ns; full reads a second {g[0]["f"]:.3g}/{g[1]["f"]:.3g}; rewritten every {gap(n,0,F):.0f}/{gap(n,1,F):.0f} s; life {life(n,0,F):.2g}/{life(n,1,F):.2g} years = {life(n,0,F)/5:.2g}/{life(n,1,F)/5:.2g} of 5')
    print(f'   without the area of the read circuits: short lines would cost {CELL["3D NOR, 32 layers, 1 bit, short lines"][0][0]["cost"]/S.READ["tile"]["a"][0]:.3f}/{CELL["3D NOR, 32 layers, 1 bit, short lines"][0][1]["cost"]/S.READ["tile"]["a"][1]:.3f}')
    print('2. how slow may the flash be? 64-byte reads in order, DRAM hit 20 ns')
    for pg in (4096,16384): print(f'  nothing fetched ahead, pages of {pg//1024} KiB: one read in {pg//64} waits; {LINE*1e9:.0f} ns on average holds up to {(LINE-HIT)*pg/64*1e6:.1f} us; at 3/5 us {1e9*(HIT+3e-6*64/pg):.0f}/{1e9*(HIT+5e-6*64/pg):.0f} ns, at 40/58 us {1e9*(HIT+40e-6*64/pg):.0f}/{1e9*(HIT+58e-6*64/pg):.0f} ns')
    print(f'  fetched ahead, order known: DRAM needed = 2 x speed x wait. At {F:.0f} words a second that is {2*F*3e-6:.4%} (3 us), {2*F*58e-6:.3%} (58 us) of the weights; 1% of DRAM holds up to {.01/2/F*1e6:.0f} us')
    print('3. the conversation: bytes written in 5 years, and the 1-bit flash it needs')
    for m,(w,k,a) in AI.items():
        o=[]
        for e in (0,1): wr=k/TURN[e]*5*Y; o.append((k/TURN[e]*1e3,wr/1e6,wr/(1.5e5,5e4)[e]))
        print(f'  {m}: weights {w} GB, conversation {k:.1f} GB; {o[0][0]:.0f}/{o[1][0]:.0f} MB/s, {o[0][1]:.1f}/{o[1][1]:.0f} PB; 1-bit flash of at least {o[0][2]:.0f}/{o[1][2]:.0f} GB = {o[0][2]/k:.1f}/{o[1][2]/k:.0f} times the conversation; in dense flash {wr/(3000):.0f} GB (plain)')
    print('4. whole memory, with enough flash for the speed: flash is added until all weights can be read 20 times a second (37 of 671 GB for the last). 1% of the weights as DRAM; the conversation where it is cheaper')
    for m in AI:
        for wn in SHOW:
            v=[whole(m,wn,e) for e in (0,1)]; print(f'  {m} | {wn}: flash x{v[0]["more"]:.1f}/{v[1]["more"]:.1f}; $/GB weights {v[0]["pw"]:.3f}/{v[1]["pw"]:.3f}, DRAM {v[0]["pd"]:.3f}/{v[1]["pd"]:.3f}, conversation {v[0]["pk"]:.3f}/{v[1]["pk"]:.3f} (in {v[0]["kin"]}/{v[1]["kin"]}) = {v[0]["all"]:.3f}/{v[1]["all"]:.3f} = {v[0]["all"]/TEN:.1f}/{v[1]["all"]/TEN:.1f} of a tenth of DDR5; {3*S.DDR[0]/v[0]["all"]:.1f}/{3*S.DDR[1]/v[1]["all"]:.1f}x under HBM; life {v[0]["life"]:.2g}/{v[1]["life"]:.2g} y')
