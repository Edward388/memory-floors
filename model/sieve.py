#!/usr/bin/env python3
"""sieve: makes every combination of memory parts, scores it, drops what breaks the rules, ranks the rest by the bad case.
CALCULATED, NEVER FABRICATED.   usage: sieve.py check | sieve.py run
Pairs are (good end, bad end). Tags: S sourced, S2 second hand, D derived, E our estimate.  Sources: docs/*.md"""
import itertools,math,sys,csv
VP2=8.4**(.12/.4)                                                       # D: 0.4 V higher pass voltage disturbs 8.4x more on 160 real 3D chips (STRAW, arXiv 2501.02517); 2% of 6 V = 0.12 V -> 1.9x. Planar flash: 6.8x
ADJ=8.4                                                                 # S: a read disturbs each of the two next layers 8.4x more than a far one (STRAW)
def shakes(n): return max(n-3,0)+2*ADJ if n>=3 else ADJ*(n-1)           # per full read of n layers, in far-layer units
LADDER=32                                                               # S: layers shown for a flash ladder (Macronix 4Gb chip, VLSI 2026 T12.4; 34 in 2020)
D1B=.436; Y0=.85; DAY=86400.; DIE=100.; NDIE=16; IFACE=3.072e12        # S2 D1b density; E yield, die mm2; S HBF spec dies, TB/s
A=math.pi*150**2*.9; WAFER=(2000,2000)      # D: was (2000,6000) [E]. With 2000 a 162-layer 3-bit wafer gives $0.032 per GB (good end), and Sandisk paid $0.032 in FY2025 (flashcost.py); 6000 gave 0.150. Same for DRAM, HBM and every candidate, so ratios to DDR5 do not move
# per-layer density Gb/mm2 (1 bit); k wafer cost per layer; retention s; endurance E; own-read limit R; raw error rate; layers shown; cell current A
STO={
 'capacitor':   dict(d=.0299,k=(.0025,.010),ret=(.064,.064),E=(1e15,1e15),R=(1e99,1e99),ber=(1e-9,1e-7),shown=8,  I=2e-5,tag='d S2 sim, k E, ret S, layers S2'),
 'floating body':dict(d=.0291,k=(.003,.008),ret=(1.,.01),   E=(1e14,1e10),R=(1e99,1e99),ber=(1e-4,2e-2),shown=1,  I=6e-6,tag='ret S company / S Pal 2013 85C, E S company/E, ber E'),
 'oxide 2T':    dict(d=.0299,k=(.003,.006), ret=(1000,100),  E=(1e12,1e10),R=(1e99,1e99),ber=(1e-6,1e-4),shown=1,  I=3e-6,tag='ret S imec, rest E'),
 'charge trap': dict(d=.0291,k=(.0025,.004),ret=(3e7,DAY),   E=(1e5,3e4),  R=(4.2e6,1e6),ber=(1e-6,1e-4),shown=332,I=6e-6,tag='E S2, R S2 sim / S old SLC, ret S / S2 24h 85C'),
 'ferroelectric':dict(d=.0291,k=(.003,.006),ret=(3e8,3e7),   E=(1e11,1e8), R=(1e8,1e5),  ber=(1e-5,1e-3),shown=32, I=6e-6,tag='E S2 arXiv 2610.40000, R E, layers S2'),
 'oxide packet':dict(d=.0291,k=(.003,.006), ret=(200,20),    E=(1e12,1e10),R=(1e99,1e99),ber=None,       shown=3,  I=3e-6,tag='ret S flat device / E, eps E'),
}
WIR={ # area factor, cells shaken per read as share of L, note
 'plain':  dict(a=(1,1),    sh=0), 'series': dict(a=(1,1),sh=1), 'cut in 4': dict(a=(1.3,1.9),sh=.25), 'ladder': dict(a=(1.5,1.8),sh=0), 'relay': dict(a=(3,3),sh=0),
 'flat ladder': dict(a=(1.5,1.8),sh=0)}   # source and drain are flat films in every layer, so the channel is separate by construction (patents US12660250, US20250024685); area E
OXIDE=('ferroelectric','oxide 2T')       # oxide channel: continuous it allows about 4 layers in a ladder, cut 64 (imec, arXiv 2604.13624). Polysilicon flash: 32 layers run on a chip with a continuous channel pillar
CUT=dict(fix=(.03,.10),k=(1.1,1.5),y=(.99,.95)); FLATK=(1.5,2.5); BOND=dict(fix=(.25,.5),y=(.99,.95))   # E: cutting; films per layer of a flat ladder; each extra bonded array
CUTSI=False                              # set True to ask what happens if polysilicon ladders need the cut too
READ={ # bit-line F, word-line s, area factor, planes per die, bytes per page
 'page': dict(C=2e-12,wl=1e-5,a=(1,1),pl=8,pg=16384), 'wide': dict(C=2e-13,wl=1.5e-6,a=(1.1,1.5),pl=128,pg=4096), 'tile': dict(C=2e-14,wl=2e-8,a=(1.6,3.),pl=4096,pg=128), 'chip': dict(C=2e-14,wl=2e-8,a=(1,1),pl=16,pg=128)} # E, wide after XL-FLASH/HBF
ECC={'light':dict(o=.03,lim=1e-5,r=.2),'strong':dict(o=.12,lim=5e-3,r=.6),'strong+check':dict(o=.15,lim=1e-2,r=.8)}            # E
FAB={'leading':1.,'older':.85}                                                                                                   # E
def ok(sto,wir,L,bits,read):
    """rule 1: parts that cannot go together; returns the reason"""
    if (wir=='relay')!=(sto=='oxide packet'): return 'only packets can be passed along'
    if wir=='ladder' and sto in OXIDE and L>64: return 'oxide channel leaks between layers past 64 even when cut (imec)'
    if wir=='flat ladder' and sto in('capacitor','oxide 2T'): return 'cell has its own access transistor'
    if wir=='plain' and L>1 and sto not in('capacitor','oxide 2T'): return 'plain grid is for one layer'
    if wir!='plain' and L==1: return 'nothing to connect'
    if wir in('series','cut in 4') and sto in('capacitor','oxide 2T'): return 'cell has its own access transistor'
    if bits>1 and sto in('capacitor','floating body'): return 'too little charge for more than 1 bit'
    if bits==3 and sto not in('charge trap','ferroelectric'): return 'too little charge for 3 bits'
    if read=='chip' and L>1: return 'chip reading is the plain DDR5 case'
    if wir in('series','cut in 4','relay') and read=='tile': return 'series current or shifting is too slow for a tile'
    return ''
def die(e):
    """die area (share of DIE mm2) that makes the reference stack: 200 layers, 3 bits, wide, strong code = 512 GiB (published HBF), so 1 bit = 171 GiB"""
    d=STO['charge trap']['d']*200*3/READ['wide']['a'][e]; return 512*2**30/(d*DIE*NDIE/8*1e9/(1+ECC['strong']['o']))
PAID=.032; MIX=(3.,3.3)     # S: $ for a GB that Sandisk paid for wafers in FY2025, a small markup inside (flashcost.py). E: bits in a cell of what was sold; not filed
def paid(bits,e,area=1.): return PAID*MIX[e]/bits*area       # string flash as it is bought today, other bits in the same cells, more area for circuits
def score(sto,wir,keep,L,bits,read,vp,copies,ecc,fab,e,n=1):
    """e=0 good end, 1 bad end; L layers in all, in n bonded arrays"""
    s,w,r,c=STO[sto],WIR[wir],READ[read],ECC[ecc]; Lb=L if e==0 or L==1 else min(L,10*(min(s['shown'],LADDER) if 'ladder' in wir else s['shown']))
    d=D1B/r['a'][e] if L==1 and sto=='capacitor' else s['d']*Lb*bits/(w['a'][e]*r['a'][e])
    if sto=='oxide 2T': d*=(1.3,.6)[e]
    kl=s['k'][e]*(FLATK[e] if wir=='flat ladder' else 1); cut=wir=='ladder' and L>4 and (sto in OXIDE or (CUTSI and sto=='charge trap'))
    parts=dict(base=1. if L==1 else (.8,1.)[e],layers=0 if L==1 else kl*Lb,cut=(n*CUT['fix'][e]+kl*(CUT['k'][e]-1)*Lb) if cut else 0,bond=(n-1)*BOND['fix'][e]); xy=BOND['y'][e]**(n-1)*(CUT['y'][e]**n if cut else 1)
    W=sum(parts.values())*(FAB[fab] if e==0 else (1+FAB[fab])/2)
    Y=Y0*math.exp(-(.0003,.001)[e]*(Lb if L>1 else 0)); Y=(Y+c['r']*(1-Y)*(1,.5)[e])/(1+c['o'])
    stack=(.89,.79)[e]
    cost=8*WAFER[e]*W/(A*d*Y*stack*xy)*copies
    if e and sto=='charge trap' and wir in('series','cut in 4') and L>=112: cost=min(cost,paid(bits,1,r['a'][1]*w['a'][1])*copies)      # plain end: string flash of 112 layers and more can be bought for this. Not used for ladders, which are not sold at these layers
    if not e and sto=='charge trap' and wir in('series','cut in 4') and L>=112: cost=max(cost,paid(bits,0,r['a'][0]*w['a'][0])*copies)      # good end, since Dec 31, 2026: no cheaper than what such flash costs when bought today. Before: our model of the newest chips, $0.065 for 1 bit and 332 layers, 2.0 times 3-bit flash where 3.0 is the least
    n=2**bits-1; sense=n/bits; pieces=4 if wir=='cut in 4' else 1
    I=min(s['I'],3.3e-5/(L/pieces)) if wir in('series','cut in 4') else s['I']; I*=(1,.4)[e]
    if wir=='relay': t=1/4e6*bits; first=L/3/4e6; bw=NDIE*r['pl']*r['pg']/t
    # 4x: stacked word plates are slower than a flat DRAM row; set by the 3D AND flash check
    else: t=(r['wl']*(4 if L>1 and read=='tile' else 1)+r['C']*.3/I); first=t*sense; bw=NDIE*r['pl']*r['pg']/first
    arr=bw; bw=min(bw,.0056e12*NDIE if read=='chip' else IFACE); cap=d*DIE*die(e)*NDIE/8*1e9/(1+c['o'])/copies; f=bw/cap
    en=5.+(r['C']*.3*3+(L/pieces*1e-11*(r['pg']/16384)*36/(r['pg']*8) if w['sh'] else 0))*sense*1e12+(3*L/3*1e-16*9*1e12 if wir=='relay' else 0)
    E=s['E'][e]*{1:1,2:.3,3:.25 if sto=='charge trap' else .01}[bits]; ret=s['ret'][e]
    if keep=='minutes': E*=(2.7,1.)[e]; ret=min(ret,3600.)              # S: 2.7x in 3D for 3 days; bad end no gain
    R=s['R'][e]*{1:1,2:.7,3:.5}[bits]*((VP2,1.)[e] if vp else 1)            # D from 3D chips; bad end no gain
    ev=f/copies*shakes(L/pieces) if w['sh'] else 0                                                  # shakes per second per cell, cost of a full read
    own=f/copies                                                           # reads of the cell itself
    gap=min(ret,R/max(ev,own if s['R'][e]<1e98 else 0,1e-99))
    life=E*gap/(365*DAY)
    refresh=(cap*copies/arr)/gap if not (sto=='floating body' and 0) else 0 # share of array time spent rewriting (read back counts once)
    if s['ber'] is None:
        eps=(3e-4,3e-3)[e]; late=1-(1-eps)**L; ber=max(1e-6,.5*math.erfc((1-2*late)/(2*.12*math.sqrt(2))*1.0)) if late<.5 else .5
    else: ber=s['ber'][e]*{1:1,2:10,3:100}[bits]
    if sto=='ferroelectric' and bits>1 and e: ber=max(ber,.04)              # S: 4% measured on a flat 28 nm array wired in parallel, 2 bits, random data (Fraunhofer); we had guessed 1%
    if wir=='relay' and bits>1: ber=min(.5,ber*30)
    return dict(cost=cost,bw=bw/1e12,first=first,pj=en,life=life,ber=ber,refresh=refresh,gap=gap,E=E,cap=cap/1e9,f=f,lim=c['lim'],dens=d,parts=parts,Y=Y*stack*xy,aw=w['a'][e],ar=r['a'][e])
DDR=(.68,.68)
# ---- dropping rules, fixed before the first run -------------------------------------------------------------------------
def drop(sto,wir,g):
    if sto=='floating body' and wir in('series','cut in 4'): return 'lost already: C2, holes leave when neighbours are read'
    if g['refresh']>.10: return 'physics: more than 10% of the time goes into rewriting'
    if g['ber']>g['lim']: return 'physics: more errors than the code can repair'
    if g['bw']<1.2: return 'slower than one HBM3E stack (added by us: the goal is HBM speed)'
    if g['life']<5: return 'does not last 5 years nonstop (C1 reason)'
    if g['cost']>DDR[0]/10: return 'costs more than 1/10 of DRAM'
    return ''
# all rules use the GOOD end: a design is dropped only if it fails even when our assumptions are kind.
# ranking: bad-end margin = the smallest of log10(limit ratio) over cost(DDR5 high/10), life(5 y), errors, speed(1.2), rewriting(10%).
# at most 2 designs per (storage, wiring), so that ten near copies cannot fill the list.
def margin(b):
    m={'cost':DDR[1]/10/b['cost'],'life':b['life']/5,'errors':b['lim']/b['ber'],'speed':b['bw']/1.2,'rewriting':.1/max(b['refresh'],1e-12)}
    k=min(m,key=m.get); return math.log10(m[k]),k,m
def check():
    P=lambda *a:[score(*a,e) for e in(0,1)]
    T=[('DDR5',P('capacitor','plain','native',1,1,'chip',0,1,'light','leading'),dict(dens=.436,first=15e-9,pj=8,ret=.064)),
       ('3D NAND 332L 3-bit',P('charge trap','series','native',332,3,'page',0,1,'strong','leading'),dict(dens=29,first=4e-5,pj=10)),
       ('HBF 1-bit',P('charge trap','series','native',332,1,'wide',0,1,'strong','leading'),dict(first=4e-6,pj=8,bw=3.07,life=2.2*(5.59/(16.8*200/332))*(256/332))),
       ('XL-FLASH 96L 1-bit',P('charge trap','series','native',96,1,'wide',0,1,'strong','leading'),dict(dens=128/96.34,first=5e-6)),
       ('3D AND flash 34L',P('charge trap','ladder','native',34,1,'tile',0,1,'strong','leading'),dict(first=1e-7)),
       ('HBM3E',P('capacitor','plain','native',1,1,'tile',0,1,'light','leading'),dict(first=15e-9,pj=5,bw=1.2,dens=.436/3)),
       ('oxide 2T, 1 layer',P('oxide 2T','plain','native',1,1,'tile',0,1,'light','leading'),dict())]
    bad=0
    for n,x,v in (('STRAW: read one next layer',518420/ADJ,54560),('STRAW: read all layers in turn (>=48)',518420*48/shakes(48),518420)):
        q=x/v; m='ok' if 1/3<=q<=3 else 'OFF'; bad+=m=='OFF'; print(f'  {n:<40} model {x:.3g}   real {v:.3g}   {q:.2f}  {m}')
    for n,(g,b),real in T:
        for k,v in real.items():
            if k=='ret': continue
            x=math.sqrt(g[k]*b[k]); q=x/v; m='ok' if 1/3<=q<=3 else 'OFF'; bad+=m=='OFF'; print(f'  {n:<20}{k:<7} model {g[k]:.3g} .. {b[k]:.3g}   real {v:.3g}   middle/real {q:.2f}  {m}')
        print(f'  {n:<20}cost    model ${g["cost"]:.3f} .. {b["cost"]:.3f}/GB   real: not public')
    print('  not testable: any cost (no public wafer cost); oxide 2T beyond its retention, which is an input; relay (no loss figure)')
    print('OFF:',bad); return bad
def run(out):
    parts=[STO,WIR,('native','minutes'),(1,64,128,200,332),(1,2,3),READ,(0,1),(1,2,4),ECC,FAB]; why={}; keep=[]; n=0
    for c in itertools.product(*parts):
        sto,wir,kp,L,bits,read,vp,cp,ecc,fab=c; n+=1
        x=ok(sto,wir,L,bits,read)
        if not x and vp and not WIR[wir]['sh']: x='no pass voltage to lower'
        if x: why['cannot be built: '+x]=why.get('cannot be built: '+x,0)+1; continue
        g=score(*c,0); x=drop(sto,wir,g)
        if x: why[x]=why.get(x,0)+1; continue
        b=score(*c,1); keep.append((margin(b),c,g,b))
    keep.sort(key=lambda z:-z[0][0]); print(n,'combinations'); [print(f'  {v:>7}  {k}') for k,v in sorted(why.items(),key=lambda z:-z[1])]; print(f'  {len(keep):>7}  left; {sum(k[0][0]>=0 for k in keep)} of them pass everything at the bad end too')
    fam={}; top=[]
    for z in keep:
        q=z[1][:2]; fam[q]=fam.get(q,0)+1
        if fam[q]<=2: top.append(z)
    print('families left:',{' / '.join(k):v for k,v in fam.items()})
    for i,(m,c,g,b) in enumerate(top[:10],1):
        print(f'{i:>2}. {c}\n     bad-end margin 10^{m[0]:.2f} ({m[1]})  '+'  '.join(f'{k} {g[k]:.3g}..{b[k]:.3g}' for k in('cost','bw','first','pj','life','ber','refresh','cap')))
    with open(out,'w') as fh:
        w=csv.writer(fh); w.writerow(['margin','limit','storage','wiring','keep','layers','bits','read','vpass','copies','ecc','fab']+[f'{k}_{e}' for k in('cost','bw','first','pj','life','ber') for e in('good','bad')])
        for m,c,g,b in keep: w.writerow([f'{m[0]:.3f}',m[1],*c]+[f'{x[k]:.4g}' for k in('cost','bw','first','pj','life','ber') for x in(g,b)])
if __name__=='__main__':
    if sys.argv[1]=='check': sys.exit(check()>0)
    if check(): sys.exit('formulas are off: no search')
    run('results/sieve.csv')
