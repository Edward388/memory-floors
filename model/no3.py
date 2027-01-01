#!/usr/bin/env python3
"""Design No. 3: flash with a small fast DRAM layer, seen from outside as one memory. CALCULATED, NEVER BUILT. Miss rates are measured (measure/pages), DRAM level only.
usage: no3.py            cost by part, misses allowed
       no3.py DIR ...    adds the counts of measure/pages found in DIR"""
import sys,glob,os,re
import sieve as S, c8_fair as F, ladder as LA, flashline as FN, som as M, goal as G
HIT=G.FAST; LINE=G.READ                                    # 20 ns inside a DRAM chip [E], line 50 ns
sc=lambda *a:[S.score(*a,e) for e in (0,1)]
one=sc('charge trap','series','native',332,1,'wide',0,1,'strong','leading'); la1=sc(*LA.lad(128,1)); la2=sc(*LA.lad(128,2)); c8=F.c8(200)
# name: chip $/GB (good, plain), first read s (good, plain), program/erase cycles (good, plain), source of the read time
BACK={'plain flash, 3 bits':(FN.FL[1],(40e-6,58e-6),(3000,1000),'read S: TLC at ISSCC 2021; cycles E'),
 'fast flash, 1 bit':([x['cost'] for x in one],(3e-6,5e-6),(1.5e5,5e4),'read S: Kioxia XL-FLASH, 3 us is a prototype; cycles S prototype / E; cost ours, small blocks as in HBF'),
 'C8, 1 bit, rewritten often':([x['cost'] for x in c8],[x['first'] for x in c8],[x['E'] for x in c8],'ours'),
 'ladder flash, 128 layers, 1 bit':([x['cost'] for x in la1],[x['first'] for x in la1],[x['E'] for x in la1],'ours'),
 'ladder flash, 128 layers, 2 bits':([x['cost'] for x in la2],[x['first'] for x in la2],[x['E'] for x in la2],'ours')}
CAP=512.; CTRL=(4.,10.)                                    # E: one controller chip for a 512 GB part, $
MAPS=.002                                                  # D: 8 bytes of DRAM for each 4 KiB of flash
def parts(b,x,e):
    n=CAP/64; return dict(flash=BACK[b][0][e],dram=(x+MAPS)*S.DDR[e],controller=CTRL[e]/CAP,package=(M.PACK[e]+M.TEST[e]*16)/CAP)
def ddrpk(e): return S.DDR[e]+M.rest(M.NDDR,e)/64
def room(b,e): return (S.DDR[e]/10-BACK[b][0][e])/S.DDR[e]-MAPS
def load(p):
    snaps=[]; cur=None
    for l in open(p):
        w=l.split()
        if not w: continue
        if w[0]=='MARK': snaps.append(('mark',int(w[1])))
        elif w[0]=='T': cur=dict(zip(w[1::2],map(int,w[2::2]))); cur['B']={}; cur['C']={}; snaps.append(cur)
        elif w[0]=='B': cur['B'][int(w[1])]=int(w[3])
        elif w[0]=='C': cur['C'][int(w[1]),int(w[2])]=dict(zip(w[3::2],map(float,w[4::2])))
    a=None
    for i,s in enumerate(snaps):
        if isinstance(s,tuple) and i+1<len(snaps): a=snaps[i+1]
    z=[s for s in snaps if isinstance(s,dict)][-1]
    zero=lambda d:{k:0 for k in d}
    if a is None or a is z: a=dict(zero(z),B=zero(z['B']),C={k:zero(v) for k,v in z['C'].items()})
    d={k:z[k]-a[k] for k in ('refs','instr','mem','new','writeback','uses')}; d['pages']=z['pages']; d['ps']=z['page_bytes']; d['thr']=4 if os.path.basename(p).split('.')[0] in('qwen','qwenlong','tpch') else 1
    d['B']={k:z['B'][k]-a['B'][k] for k in z['B']}; d['C']={k:{q:z['C'][k][q]-a['C'][k][q] for q in z['C'][k]} for k in z['C']}; return d
def at(d,cap,f):                                           # value of f at a capacity between two powers of two, in pages
    c=sorted(d['B']); cap=max(c[0],min(c[-1],cap)); lo=max(x for x in c if x<=cap); hi=min(x for x in c if x>=cap); return f(lo) if lo==hi else f(lo)+(f(hi)-f(lo))*(cap-lo)/(hi-lo)
FR=(.02,.05,.10,.20)
def rates(d,x):
    m=max(1,d['mem']); cap=x*d['pages']; g=lambda f:at(d,cap,f)/m; C=d['C']
    return dict(plain=g(lambda c:C[c,0]['miss']),pf2=g(lambda c:C[c,1]['miss']+C[c,1]['late']),late2=g(lambda c:C[c,1]['late']),pf45=g(lambda c:C[c,2]['miss']+C[c,2]['late']),best=g(lambda c:d['B'][c]),wb=at(d,cap,lambda c:C[c,0]['wb']),wbpf=at(d,cap,lambda c:C[c,1]['wb']),rd=at(d,cap,lambda c:C[c,0]['miss']+C[c,0]['wmiss']),rdpf=at(d,cap,lambda c:C[c,1]['miss']+C[c,1]['wmiss']+C[c,1]['pf']),waste=at(d,cap,lambda c:C[c,1]['waste']/max(1,C[c,1]['pf'])))
WA=(1.5,3.)                                                # E: pages moved inside the flash for each page written
def wear(d,x,b,e,k='wb'):                                  # whole-device rewrites in 5 years nonstop, wear spread evenly; flash as large as what the program touched
    r=rates(d,x); L=BACK[b][1][e]; miss=(r['plain'] if k=='wb' else r['pf2'])*d['mem']; t=(d['instr']*.33e-9+miss*L)/d['thr']; return r[k]/d['pages']*WA[e]/t*5*365*86400
if __name__=='__main__':
    print(f'cost by part, $ per GB, good/plain. A {CAP:.0f} GB part of 16 chips. DDR5 chips ${S.DDR[0]:.2f}; a tenth ${S.DDR[0]/10:.3f}. DDR5 packed and tested ${ddrpk(0):.2f}/{ddrpk(1):.2f}')
    for b in BACK:
        print(f'  {b} ({BACK[b][3]})')
        for x in FR:
            p=[parts(b,x,e) for e in (0,1)]; ch=[q['flash']+q['dram'] for q in p]; al=[sum(q.values()) for q in p]
            print(f'    DRAM {x:4.0%}: '+', '.join(f'{k} {p[0][k]:.3f}/{p[1][k]:.3f}' for k in p[0])+f' | chips {ch[0]:.3f}/{ch[1]:.3f} = {ch[0]/S.DDR[0]*10:.1f}/{ch[1]/S.DDR[1]*10:.1f} of the line | all {al[0]:.3f}/{al[1]:.3f} = {al[0]/ddrpk(0)*10:.1f}/{al[1]/ddrpk(1)*10:.1f} of a tenth of packed DDR5')
        print(f'    DRAM that fits under the line: {max(0,room(b,0)):.1%} good, {max(0,room(b,1)):.1%} plain. misses allowed for {LINE*1e9:.0f} ns on average: {(LINE-HIT)/BACK[b][1][0]:.2%} good, {(LINE-HIT)/BACK[b][1][1]:.2%} plain. worst: behind a paused erase about {(BACK[b][1][1]+G.ERASE)*1e6:.0f} us [E], behind a whole one 5,000 us (S, arXiv 2104.09611)')
    for d0 in sys.argv[1:]:
        for p in sorted(glob.glob(d0+'/*.1[24]')):
            try: d=load(p)
            except (IndexError,KeyError): continue
            if d['mem']<=0: continue
            print(f"{os.path.basename(p)}: pages of {d['ps']//1024} KiB, touched {d['pages']*d['ps']/2**30:.2f} GiB; references {d['refs']:.3g}, reached memory {d['mem']:.3g} = {d['mem']/d['refs']:.2%}; new pages {d['new']/d['mem']:.3%}; written back {d['writeback']/d['mem']:.0%}")
            for x in FR:
                r=rates(d,x); avg=lambda q,b,e:(HIT+q*BACK[b][1][e])*1e9
                print(f"          rewrites of the flash in 5 years, good/plain (it stands): "+'; '.join(f"{b.split(',')[0]} {wear(d,x,b,0):.2g}/{wear(d,x,b,1):.2g} ({BACK[b][2][0]:.0g}/{BACK[b][2][1]:.0g})" for b in BACK if '2 bits' not in b))
                print(f"    {x:4.0%}: misses of memory reads: plain {r['plain']:.3%}, ahead {r['pf2']:.3%} (late {r['late2']:.3%}), best possible {r['best']:.3%}; of all references {r['plain']*d['mem']/d['refs']:.4%} | average ns plain/ahead/best: "+'; '.join(f"{b.split(',')[0]} {avg(r['plain'],b,0):.0f}/{avg(r['pf45'] if 'plain' in b else r['pf2'],b,0):.0f}/{avg(r['best'],b,0):.0f}" for b in BACK if '2 bits' not in b)+f" | flash reads x{r['rdpf']/max(1,r['rd']):.2f}, writes x{r['wbpf']/max(1,r['wb']):.2f}, fetched in vain {r['waste']:.0%}")
