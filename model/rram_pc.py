#!/usr/bin/env python3
"""Ordinary computers with resistance memory in place of flash, a small SRAM in front, no DRAM. Nine programs, counts MEASURED (results/nine.csv); life, wait and cost CALCULATED, NEVER BUILT. (good end, plain end)
Changes the term 'area for a bit': no term gets smaller than for flash. The records hold totals of writes, not the count of each place."""
import csv,io,contextlib,pathlib,sys
with contextlib.redirect_stdout(io.StringIO()): import ten as T,no3 as N
NINE=pathlib.Path(__file__).resolve().parent.parent/'results/nine.csv'
def collect():
    """the few numbers needed, from our full counts"""
    import pages_table as P
    with open(NINE,'w',newline='') as f:
        w=csv.writer(f,lineterminator='\n'); w.writerow('program says threads instructions reads_from_memory lines_written_back bytes_touched misses_of_16_MB'.split())
        for n,s in P.NAMES.items(): z=P.P.snaps(str(P.D/f'{n}.12')); d=P.P.diff(z[-2],z[-1]); w.writerow([n,s,4 if n in('qwen','qwenlong','tpch') else 1,d['instr'],d['mem'],d['writeback'],z[-1]['pages']*4096,round(N.at(d,4096,lambda c:d['C'][c,0]['miss']))])
if sys.argv[1:]==['collect']: collect()
D={r['program']:r for r in csv.DictReader(open(NINE))}; NAMES={n:r['says'] for n,r in D.items()}
E=T.E; e2=(0,1); Y=3.156e7; GB=64; BW=45e9      # one module: 64 GB, 45 GB/s (one channel of DDR5-5600)
END=(1e6,1e4)      # writes a cell stands. good S: bit cell of a 22 nm process (WikiChip on Intel 22FFL), sold chips; plain S: 32 Mb macro at 12 nm, ISSCC 2024 (search extract)
EVEN=.97; NONE=.05 # S: share of the ideal life with Start-Gap and random places / with none (MICRO 2009; phase-change memory, other programs)
PATH=(10e-9,10e-9) # E: way in and out of a chip, half of the 20 ns we take for DRAM
SR=(3e-9,5e-9); MB=16; SBIT=.254  # E: SRAM read; its size is the smallest one counted; um2 a bit as in talk.py
LINE_=.068
def memory(e,gb=GB): return T.mach(e,'res',mul=False,bits_=gb*8e9*E.CODE,rb_=BW*gb/GB*8*E.CODE)
def sram(e): return MB*1.049e6*8*SBIT*1e-6*E.BASE/E.WAF/.8
def dollars(gb=GB): return [(memory(e,gb)['cost']+sram(e)*(gb/GB if gb>GB else 1))/gb for e in e2]
def one(n,e):
    r=D[n]; thr,ins,mem,back,own,mis=(int(r[k]) for k in list(r)[2:])
    miss=mis/mem; raw=memory(e)['t']+PATH[e]; w=SR[e]+miss*raw                       # first bytes asked for come first
    s=(ins*.33e-9+mem*w)/thr; r=back*64/s; need=r*5*Y/(GB*1e9)                                        # every dirty line that leaves the processor is written
    return dict(raw=raw*1e9,wait=w*1e9,miss=miss,mbs=r/1e6,need=need/EVEN,life=5*END[e]/(need/EVEN),bad=5*END[e]/(need/NONE),own=need*GB/(own/1e9))
def ends(e,s,gb=GB):
    """$ a GB if the two switches of a line take s um2"""
    w=T.SWITCH; T.SWITCH=(s,s)
    try: return (memory(e,gb)['cost']+sram(e)*gb/GB)/gb
    finally: T.SWITCH=w
def t(v,f): return ' / '.join(f(x) for x in v)
yr=lambda x:'under 0.01' if x<.005 else 'over 100' if x>100 else f'{x:.0f}' if x>=9.95 else f'{x:.1f}' if x>=.95 else f'{x:.2f}'
def table():
    o=[]
    for n,s in NAMES.items(): v=[one(n,e) for e in e2]; o.append(f"<tr><td>{s}</td><td>{t(v,lambda x:'%.0f'%x['mbs'])}</td><td>{t(v,lambda x:'%.1f'%(x['need']/1e5))}</td><td>{t(v,lambda x:yr(x['life']))}</td><td>{t(v,lambda x:yr(x['bad']))}</td><td>{t(v,lambda x:'%.0f'%x['wait'])}</td></tr>")
    return '<div class="wide"><table style="min-width:46em">\n<tr>'+''.join(f'<th>{h}</th>' for h in ('Program, real work','Written, MB a second','Writes to each place in 5 years, in 100,000s','Life in years, writes spread evenly','Life if they are not spread','Average wait, ns'))+'</tr>\n'+'\n'.join(o)+'\n</table></div>'
if __name__=='__main__':
    for gb in (64,512): print(f'{gb} GB: $/GB',t(dollars(gb),lambda x:f'{x:.3f}'),'times the line',t(dollars(gb),lambda x:f'{x/LINE_:.1f}'),'DDR5',N.S.DDR,'parts',[{k:round(memory(e,gb)[k]/gb,3) for k in('circ','store','shell')} for e in e2],'layers',[memory(e,gb)['L'] for e in e2])
    print('against DDR5, times as dear:',*[f'{gb} GB '+t(dollars(gb),lambda x:f'{x/N.S.DDR[0]:.2f}') for gb in (64,512)])
    print('plain case, $/GB by um2 of the two switches of a line:',*[f'{s}: {ends(1,s):.2f}' for s in (.5,.4,.3,.25,.2,.16,.1,.05)]); q=sorted(max(one(n,e)['need'] for e in e2) for n in NAMES); print(f'writes a place must stand for 5 years: {q[-1]:.3g} in all nine, {q[-2]:.3g} without the largest')
    print('no SRAM, ns',[round(one('qwen',e)['raw']) for e in e2],'SRAM $',[round(sram(e),2) for e in e2])
    for n in NAMES:
        for e in e2: x=one(n,e); print(f"{n:12}",'good' if e==0 else 'plain',' '.join(f'{k} {v:.3g}' for k,v in x.items()))
