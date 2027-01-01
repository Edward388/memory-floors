#!/usr/bin/env python3
"""Design No. 4: three layers in one memory: DRAM a, short-line 1-bit flash b, dense flash for everything. CALCULATED, NEVER BUILT.
The short-line flash (first read 140-231 ns) is OUR ESTIMATE; the fastest flash we found built reads in 3-5 us. usage: three.py DIR ...   (counts of measure/pages)"""
import sys,glob,os,io,contextlib
with contextlib.redirect_stdout(io.StringIO()): import no3 as N
S=N.S; TEN=S.DDR[0]/10
def chip(rd,e): return S.score('charge trap','series','native',332,1,rd,0,1,'strong','leading',e)
nor=lambda L,e:S.score('charge trap','ladder','native',L,1,'tile',0,1,'strong','leading',e)
MID={'short-line flash (ours)':([chip('tile',e)['cost'] for e in (0,1)],[chip('tile',e)['first'] for e in (0,1)]),'3D NOR, 32 layers (built: under 100 ns)':([nor(32,e)['cost'] for e in (0,1)],(100e-9,100e-9)),'3D NOR, 128 layers (not built)':([nor(128,e)['cost'] for e in (0,1)],(100e-9,100e-9)),'fast flash (built: 3-5 us)':([chip('wide',e)['cost'] for e in (0,1)],(3e-6,5e-6))}
PL=N.BACK['plain flash, 3 bits']; PAR=16/15                # one chip in 16 holds the XOR (T3)
CYC=(1.5e5,5e4)
def mid(m,a,e):                                            # largest middle layer that keeps the chips under a tenth of DDR5
    c=MID[m][0][e]*PAR; d=PL[0][e]*PAR; return max(0,min(1,(TEN-(a+N.MAPS)*S.DDR[e]-d)/c))   # the dense flash holds everything, the middle holds copies
A=(.01,.02,.03,.04,.05)
def avg(d,m,a,e,pf=1):
    b=mid(m,a,e); r1=N.rates(d,a); r2=N.rates(d,min(1,a+b)); m1=r1['plain']; m2=min(m1,r2['pf45'] if pf else r2['plain']); return N.HIT+m1*MID[m][1][e]+m2*PL[1][e],b,m1,m2
def best(d,m,e): return min(((avg(d,m,a,e)+(a,)) for a in A if mid(m,a,e)>0),default=None)
def life(d,a,b,e,av,gb=None):                              # years of the middle and of the dense flash, flash as large as the program or gb
    t=d['instr']*.33e-9/d['thr']+av*d['mem']/d['thr']; P=d['pages'] if gb is None else gb*2**30/d['ps']; r=N.rates(d,min(1,a+b)); r1=N.rates(d,a); Y=365*86400
    w_mid=(r['rd']+r1['wb'])*N.WA[e]; w_d=r['wb']*N.WA[e]; return CYC[e]*b*P*t/max(1e-9,w_mid)/Y,PL[2][e]*P*t/max(1e-9,w_d)/Y
if __name__=='__main__':
    for m in MID: print(f'{m}: ${MID[m][0][0]:.3f}/{MID[m][0][1]:.3f} per GB; largest middle layer: '+', '.join(f'DRAM {a:.0%} -> {mid(m,a,0):.0%}/{mid(m,a,1):.0%}' for a in A))
    for d0 in sys.argv[1:]:
        for p in sorted(glob.glob(d0+'/*.1[24]')):
            try: d=N.load(p)
            except (IndexError,KeyError): continue
            if d['mem']<=0: continue
            print(f"{os.path.basename(p)}: {d['pages']*d['ps']/2**30:.2f} GiB, {d['mem']/d['refs']:.1%} of references reach memory")
            for m in MID:
                for e in (0,1):
                    z=best(d,m,e)
                    if z is None: print(f"   {m}, {('good','plain')[e]}: no room under the line"); continue
                    av,b,m1,m2,a=z; q=N.rates(d,a+b*0); two=min((N.HIT+N.rates(d,x)['plain']*PL[1][e],x) for x in (.05 if e else .07,)); l=life(d,a,b,e,av); l5=life(d,a,b,e,av,512)
                    print(f"   {m}, {('good','plain')[e]}: DRAM {a:.0%} + middle {b:.0%}: misses {m1:.2%} then {m2:.3%}; average {av*1e9:.0f} ns = {av/N.LINE:.1f}x the line (DRAM + dense only: {two[0]*1e9:.0f}); years middle/dense {l[0]:.2g}/{l[1]:.2g}, in a 512 GB part {l5[0]:.2g}/{l5[1]:.2g}")
