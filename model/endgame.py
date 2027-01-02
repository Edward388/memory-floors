#!/usr/bin/env python3
"""The last goal: V3.2 in $30 of memory at the speed of HBM4 (18 TB/s in all, and the most words one person can get from that), and $1 at 20 words, with any process. Solved backwards. CALCULATED, NEVER BUILT. (good end, plain end)
Floor terms: R tau circuits (lean/Speed.lean, speed_floor: bits read at once >= R tau), area for a bit."""
import math,itertools
import fast as X,bits as B,speed as P,inflash as I,v32 as V,shell as H
R,Q,S,CI,F,M=B.R,B.Q,B.S,B.CI,B.F,B.M; e2=(0,1); D=R.D32; MM=S.A/.9*1.; WAF=math.pi*150**2; Y=5*F.Y
TB=18e12; AIM=30.; HBM=(9,2e12)          # 9 stacks of 36 GB at 2 TB/s (JEDEC). Shipped for one processor with 8 stacks: 19.2 TB/s (press, 2026)
PERWORD=[sum(R.traffic(D,e,1.)[:2])*1e9 for e in e2]; WORDS=[TB/x for x in PERWORD]   # words a second for one person if memory were the limit
N=303e9*8; RB=TB*8; CODE=1.06            # E: extra bits for a fast cell with few errors
# --- processes. $ a 300 mm wafer: what one pays, share of it that is the maker's gross profit, $ of design and masks for one chip, who has it
PROC={ # S press or analysts: N2 30,000; N3 20,000; N7 10,000; N28 3,000. Margins: about 60% leading maker (E; press: above 53%), 25-29% for SMIC and UMC (press, 2026 / undated). Design: IBS as told in the press; 28 nm and older: E
 '2 nm':(30000.,.6,725e6,'3 can make this class; one sells most of it'),'3 nm':(20000.,.6,650e6,'3, the same'),'14 nm class':(5000.,.27,100e6,'5 or 6'),'7 nm':(10000.,.6,222e6,'3 or 4'),
 '28 nm':(3000.,.27,50e6,'6 or more'),'65 to 180 nm':(907*2.25,.25,10e6,'10 or more'),                       # D: SMIC's average price, $907 for an 8-inch wafer in 2025, by area
 'flash plant':(2000./(1-.05),.05,50e6,'6 have sold 96 layers or more')}                                       # ours: $2,000 to make; the makers also sell memory themselves
ROLLM2=[(P.FAB[X.X.K]['base'][e]+8*P.FAB[X.X.K]['step'][e]) for e in e2]
def mm2(p): return PROC[p][0]/WAF
def density(p,aim,make=False): w=mm2(p)*(1-PROC[p][1] if make else 1); return N/1e9/(aim/w)              # Gb on each mm2 if the whole sum buys wafer, all good
def by_number(p,area,q): w,g,n,_=PROC[p]; return area*w/WAF/.85+n/q,area*w*(1-g)/WAF/.85+n/q
# --- flash at this speed
def flash():
    """built to give 18 TB/s, whatever the words: no peak above it"""
    import timing as T
    w,T.ON=T.ON,False
    try: return _flash()
    finally: T.ON=w
def _flash():
    o=[]
    for e in e2:
        g=[(X.flash(e,WORDS[e],pl,L,t),pl,L) for pl in ((1,1,1),(1,1.5,2,.3),(1,2,3,.3)) for L in (96,160,332,500) for t in ((),('good','layers','volt'))]; b=min(g,key=lambda x:x[0]['cost']); o.append(b)
    return o
# --- cells that are not flash, stacked over circuits of 28 nm
TAU=(10e-9,26e-9)                        # good: 5 ns sensing was measured on a 22 nm chip (ISSCC 2019, 3.6 Mb), twice that; plain S2 (abstract): 26 ns measured on a written-once memory of 512 Kb at 90 nm with cells under 0.2 uA (JSSC 2013); the time to fill its lines is in it, and we add ours again. 50 was our guess until Jan 1, 2027
CC=(5e-17,1e-16); VR=(1.,1.5); ION=(5e-6,1e-6); DV=(.05,.1)     # E: F a cell on a line; V; A; V a circuit can tell
NLIN=(1e4,1e3)                           # plain: over 1,000 measured, four layers stacked (Nanoscale 2017, search extract); good E. Half-chosen cells on a line: a third of it at most
SA=(5.71,24.15); DRV=(.3,1.)             # um2 at 28 nm of a sensing circuit, S2: smallest and largest of three layouts told in search extracts (5.71: 2026 paper; 14 and 24.15: TCAS-I 2023, post-layout, 28 nm); 5 and 15 were our guess until Jan 1, 2027. Of a line end: E
LOC=(.1,.5); SENSE=(1e-14,5e-14)         # E: pJ a bit for about a mm of wire to the multipliers; J of a sensing
CELL=(.012,.02); LMAX=(128,32)           # E: um2 of a cell seen from above when one hole goes through all layers; layers tried
FLAT=4*.02**2                            # S: 0.0016 um2, lines of 20 nm drawn for each layer (TechInsights, 3D XPoint; 4 layers sold)
FIX=(800.,1200.); STEP=(5.,8.)           # E: $ a wafer: holes, stairs, lines on top; one more layer, as for flash
STEPW=(3000/52,3500/52)                  # $ a wafer for the average of 52 drawing steps of a 28 nm process. S2: $3,000, today's estimated price (vlsi.kr, 2026); $3,500 cost of making and the 52 steps, Gartner told by SemiEngineering (2015)
DRAW=(3*STEPW[0],4*STEPW[1])             # one drawing of 20 nm lines. S2: double patterning costs 3 times a single exposure (ASU design kit, search extract); plain: one more step to cut line ends, E. l layers need l+1 drawings, since lines are shared (S2: Chen 2020, 5 for four layers; 13 if each pillar is drawn by itself). Until Jan 1, 2027: a guess of $150 / 400 a layer
JOIN=(100.,300.); BLANK=100.             # E: gluing two wafers; the second wafer itself
YL=(.0005,.002)                          # E: share of chips lost for each layer
BASE=PROC['28 nm'][0]; MEND=I.EA[0]       # mm2 a GB/s at 28 nm
USE=(0,1); SHE=(0,1); LOSS=(.001,.002)   # which end for multipliers, for the shell; E: share of a chip's area lost to faults, for each mm2
FULL=500.                                # words a second asked at 18 TB/s: weights, keys and picked words follow one another, so the memory works part of the time. Chosen by us, the same for every memory
REST=lambda k:64./k                       # lines rest at half the reading voltage and just the chosen ones move; what is left is the word line, shared by k/64 bits. Until Jan 1, 2027: k/64/4, every line of the field lifted for each read. S: a standby of this kind, patent US7177181
LINK=(2.5,1.25); NET=(1,2)               # GB/s of a wire between chips, as in busy.py; which end for the bytes sent
import functools
@functools.lru_cache(None)
def MULT(u,r,B,tau,n):
    """mm2 of multipliers and of wires between n chips under the cells, when the memory gives B GB/s; None if the words cannot be reached. u: end"""
    import timing as T
    if not T.ON: return V.work(u,r)
    Tp=D['s'][u]/r; by=I.out(u,n,True,sparse=True)[1]*D['n'][u]; best=None
    for p in ((0,) if n<2 else (16,32,64,128,256,512,1024,2048)):
        t=by/(p*LINK[u]*1e9)/Tp if p else 0.; m=T.need(u,r,B,tau,t) if t<.9 else None
        if m is not None: a=m+2*p*n*I.PHY[u]; best=a if best is None else min(a,best)
    return best
def build(e,*a,**k):
    """with multipliers: also the cheapest speed of sensing above the average"""
    import timing as T
    if k.get('mul') is False or k.get('inside') is False or (len(a)>1 and not a[1]) or not T.ON: return _build(e,*a,**k)
    v=[_build(e,*a,**dict(k,sx=x)) for x in ((1.,) if k.get('rb',RB)==RB else (1.1,1.2,1.3,1.5,1.7,2.,2.5,3.2,4.,5.))]; return min((x for x in v if x),key=lambda x:x['cost'],default=None)
def every(cap,best,st=(1,2,4,8,16,32,64,96,128)):
    """numbers of layers: in steps, then each one between the neighbors of the best step"""
    yield from (x for x in st if x<=cap)
    if best() and best()['L'] in st: i=st.index(best()['L']); yield from (x for x in range(st[i-1]+1 if i else 1,(st+(129,))[i+1]) if x<=cap and x!=st[i])
def _build(e,kind='hole',inside=True,short=True,each=False,join='grown',L=None,n=None,rb=RB,words=None,node=1.,base=None,lmax=None,tau=None,nl=None,cell=None,mul=True,sx=1.):
    """cheapest machine. inside: multipliers under the cells; short: length of line free; each: circuits on each layer"""
    speed=words or FULL; words=WORDS[e] if words is None else words; bits=N*CODE; top=(nl or NLIN[e])/3; best=None; base=base or BASE
    for l in ([L] if L else every(lmax or LMAX[e],lambda:best)):
        for k in ([n] if n else ([2**i for i in range(4,15) if 2**i<=top]+[top] if short is True else [top] if not short else [short])):
            t=(tau or TAU[e])+k*CC[e]*DV[e]/ION[e]; m=rb*CODE*t; ends=bits/k*(1+1/8)                # E: a word plane shared by many lines counts an eighth
            cells=bits*(cell or (CELL[e] if kind=='hole' else FLAT))*1e-6/l; cir=(m*SA[e]*sx+ends*DRV[e])*1e-6*node; mult=(0.+(0 if inside else 2*rb/8e9*V.HPHY[e]))*node; mend=rb/8e9*MEND*node
            if inside and mul:
                nn=1
                for _ in range(4):       # chips and wires between them must agree
                    q_=MULT(USE[e],speed,rb/8e9*sx,t,nn); k_=None if q_ is None else max(1,math.ceil(max(cells,cir+q_*node+mend)/100))
                    if k_ is None or k_<=nn: break
                    nn=k_
                if q_ is None: continue
                mult+=q_*node
            if each: cir_b=mult+mend; extra=DRAW[e]; area=max(cells+cir*4/l,cir_b)                 # film transistors four times larger, on each layer
            else: extra=0.; area=max(cells,cir+mult+mend)
            mem=FIX[e]+l*STEP[e] if kind=='hole' else (l+1)*DRAW[e]
            w=base+mem+extra*l+(JOIN[e]+BLANK if join=='glued' else 0); dies=max(1,math.ceil(area/100)); a=area/dies; y=.9*math.exp(-a*LOSS[e])*(1-YL[e])**l*(.98 if join=='glued' else 1)
            sil=area*w/WAF/y; q=SHE[e]; sh=dies*(Q.WIRE[q]+M.TEST[q]*H.QUICK)+H.BIG[q]*(1 if inside else 2)+H.POWER[q]+(0 if inside else (20.,60.)[e])   # E: plate of fine wires beside the processor
            pj=(k*CC[e]*VR[e]**2*(1+REST(k))+ION[e]*VR[e]*t+SENSE[e])*1e12+(LOC[e] if inside else B.MA.WAY[e]); o=dict(cost=sil+sh,sil=sil,shell=sh,L=l,n=k,tau=t,M=m,area=area,cells=cells,cir=cir,mult=mult,mend=mend,pj=pj,W=pj*1e-12*rb*CODE,wafer=w,gb=N/1e9/area,wait=words/D['s'][e]*183*t)
            if best is None or o['cost']<best['cost']: best=o
    return best
SHORT=(512,128)
def levers(e,kind='hole'): return {k:build(e,kind,k[0],SHORT[e] if k[1] else False,k[2]) for k in itertools.product((False,True),repeat=3)}
GOOD=dict(TAU='reading time of a cell, 10 ns and not 26',NLIN='current of a chosen cell against a half-chosen one, 10,000 and not 1,000',DRV='circuit at the end of a line, 0.3 um2 and not 1',SA='sensing circuit, 5 um2 and not 15',CELL='cell, 0.012 um2 and not 0.02',LMAX='layers, up to 128 and not 32',STEP='one more layer, $5 a wafer and not $8',YL='chips lost for each layer',USE='multipliers busy more of the time',SHE='package, test and power chip',LOSS='faults on each square mm, half as many',FIX='holes and stairs, $800 a wafer and not $1,200')
def one(names,**kw):
    """everything plain but the named"""
    g=globals(); o={k:g[k] for k in names}
    for k in names: g[k]=(o[k][0],)*2
    try: return build(1,**kw)
    finally: g.update(o)
def mulw(e): return sum(I.macs(I.CTX,True,e))*FULL*I.PJ*1e-12
PAS=[WORDS[e]/D['s'][e] for e in e2]                 # times a second that the always-read part is read
KVW=D['kv']*1e9/131072                              # bytes of conversation for a word
def endless(e,cell,step): return N*CODE*cell*1e-6*step/WAF/.9
def layers_for(aim,cell,w,step=0.,fixed=0.,logic=0.,y=1.,shell=0.):
    for l in range(1,5001):
        if max(N*CODE*cell*1e-6/l,logic)*(w+fixed+step*l)/WAF/y+shell<=aim: return l
SHOWN=dict(L=4,tau=10e-9,nl=1e3,cell=FLAT)        # what has been shown, in different devices: 4 layers, 5 ns sensing, 1,000 to 1, 0.0016 um2. Nobody has shown them together
READS=[TB/303e9*Y*1,5e7]                         # reads of a bit in five years on average; reads tested (Shim et al., HfO2, 0.3 V)
d=lambda v:' / '.join('$'+(f'{x:,.0f}' if x>=10 else f'{x:.2g}') for x in v); g=lambda v,f=',.0f':' / '.join(format(x,f) for x in v)
# --- two speeds, the same pieces on every side
FAST=250.                              # S: the fastest measured for one person on HBM3E, see fast.py
def new(e,r,mul=False,**k): return build(e,rb=PERWORD[e]*r*8,words=r,mul=mul,**k)
def macw(e,r): return sum(I.macs(I.CTX,True,e))*r*I.PJ*1e-12        # W of the multipliers, the same for every memory
def ctl(e): return H.CMOS[e]+M.PACK[e]                              # the small chip beside the memory that runs the program
def sides(r):
    """{name: [(memory $, whole $, memory W)]}. r None: all of 18 TB/s"""
    o={k:[] for k in ('new','flash','hbm')}
    for e in e2:
        w=r or FULL; a=new(e,r) if r else build(e,mul=False); o['new'].append((a['cost'],(new(e,r,True) if r else build(e))['cost']+ctl(e),a['W']))
        if r: m=X.flash(e,r)
        else: m=flash()[e][0]
        import timing as T; mm=m['mm'] if r else T.need(e,w,TB/1e9,CI.TR[e]*1.)
        o['flash'].append((m['cost'],m['cost']+V.chip(e,mm,m['fl'],m['n']*80),m['W']))
        c=R.hbm(D,e,20)[0]; o['hbm'].append((c,c+V.proc(e,w,'hbm',D,9 if r else 18,B=9*1200. if r else TB/1e9),PERWORD[e]*(r or WORDS[e])*8e-12*B.MA.HRD+9*36*B.MA.HI/141))     # HBM4 has twice the pins; its GB at the cost of HBM3E
    return o
def stairs():
    """from all plain to all good, each time the piece that saves most"""
    left=list(GOOD); got=[]; o=[]
    while left:
        k=min(left,key=lambda k:one(got+[k])['cost']); got.append(k); left.remove(k); o.append((k,one([k])['cost'],one(got)['cost']))
    return o
LAY=(4,8,16,32,64,128)
def fast_page():
    row,head,END=F.row,F.head,F.END; t=[(n,sides(x)) for n,x in (('250 words a second',FAST),('All of HBM4, 18 TB a second; 500 words',None))]; NM=dict(new='New memory',flash='Flash',hbm='HBM'); z=lambda v,i:d([x[i] for x in v]); b=stairs(); lead=lambda c:c[0].upper()+c[1:].replace('um2','um<sup>2</sup>')
    ratio=lambda nl:build(1,rb=PERWORD[1]*FAST*8,words=FAST,mul=False,nl=nl)['cost']
    f=dict((n,o) for n,o in t); a=f['250 words a second']; lay=[('All good',lambda L:build(0,L=L)),('All plain',lambda L:build(1,L=L)),('Plain, but 10,000 to 1',lambda L:one(['NLIN'],L=L)),('The same, and small line ends',lambda L:one(['NLIN','DRV'],L=L))]
    return f'''<h3 id="endfast">The same memory at two speeds, next to flash and HBM</h3>
<p><b>At 250 words a second, the fastest measured for one person on HBM, the new memory costs {z(a['new'],0)} on paper, and flash {z(a['flash'],0)}. So it beats flash with good assumptions and loses with plain ones.</b> The memory alone and the whole machine are kept apart, and every side gets a processor for that speed.</p>
'''+head('Speed','Memory','Memory alone','Whole machine','Memory, W','Multipliers, W').replace('<table>','<table style="min-width:44em">')+'\n'.join(row(n,NM[k],z(o[k],0),z(o[k],1),g([x[2] for x in o[k]]),g([macw(e,FAST if '250' in n else FULL) for e in e2])) for n,o in t for k in ('new','flash','hbm'))+END+f'''
<ul>
<li><b>At the full speed the memory alone is {z(t[1][1]['new'],0)}.</b> With every assumption good it stands on the $30 line, not under it. With plain ones it is 26 times over. The {d([x['cost'] for x in (build(0),build(1))])} above has the multipliers in it, which HBM needs too, in its processor.</li>
<li><b>Counted again on December 31, 2026</b> with one timetable for all of them. Before, 18 TB a second was said to give one person over 1,000 words. With {FULL:.0f} words fewer multipliers are needed, so the sums fell, and so did the speed.</li>
<li><b>The processors are ideal:</b> just the multipliers, pins and mending at 28 nm. The measured 250 words took eight large processors. We found no speed for one person measured at the full bandwidth of HBM4. Its cost for a GB is taken as that of HBM3E.</li>
<li><b>Flash at 250 words lasts {' / '.join(F.z2(X.flash(e,FAST)['life']) for e in e2)} years.</b> For the new memory we cannot give years. Each bit is read {PERWORD[0]*FAST/303e9*Y/1e9:.1f} / {PERWORD[1]*FAST/303e9*Y/1e9:.1f} billion times in 5 years on average, and about {FAST/D['s'][1]*Y/1e9:.0f} billion times in the part that each word needs. Tests stopped near 50 million. If just that many are safe, that part must be written again about {FAST/D['s'][1]*Y/5e7:.0f} times.</li>
</ul>
<p><b>What makes the {build(1)['cost']/build(0)['cost']:.0f} times between good and plain.</b> Full speed, multipliers included. One piece made good alone, and then one after the other, the largest saving next:</p>
'''+head('Good instead of plain','Alone','Added to those above')+row('All plain','',d([build(1)['cost']]))+'\n'.join(row(lead(GOOD[k]),d([x]),d([y])) for k,x,y in b)+END+f'''
<p>The last step is {d([b[-1][2]])} and not {d([build(0)['cost']])}: the speed in words and small pieces of the reading current still differ.</p>
<p><b>Layers are not what makes it.</b> With plain assumptions more layers do not help, because the circuits under the cells fill the base, not the cells.</p>
'''+head('Layers',*[str(x) for x in LAY])+'\n'.join(row(n,*[d([fn(L)['cost']]) for L in LAY]) for n,fn in lay)+END+f'''
<ul>
<li><b>Under $300:</b> from 8 layers with good assumptions; with plain ones at no number of layers. If a chosen cell passes 10,000 times more than a half-chosen one, from 16 to 91 layers. Four have been shown.</li>
<li><b>How much better must the cell be?</b> At 250 words with all else plain, the memory costs {d([ratio(1e3)])} at 1,000 to 1, {d([ratio(2e3)])} at 2,000, {d([ratio(3e3)])} at 3,000 and {d([ratio(1e4)])} at 10,000. So about 2,000 to 1 is enough to beat flash there. Over 1,000 has been shown, in a small stack.</li>
</ul>
'''
def page():
    row,head,END=F.row,F.head,F.END; b=[build(e) for e in e2]; fl=flash(); sh=[build(e,'drawn',**SHOWN) for e in e2]; lv=[levers(e) for e in e2]; lo=[build(e,rb=PERWORD[e]*20*8,words=20) for e in e2]; gl=[build(e,join='glued') for e in e2]; nom=[build(e,mul=False) for e in e2]
    cand=[('Resistance cell (HfO<sub>2</sub>)','<a href="https://unpaywall.org/10.1109%2FISSCC.2019.8662393">5 ns</a> to sense, 22 nm, 3.6 Mb chip','tested to 50 million reads at 0.3 V; can be rewritten','four layers through one hole, <a href="https://pubs.rsc.org/en/content/getauthorversionpdf/C6NR02029A">over 1,000 to 1</a> between chosen and half-chosen','<b>Kept</b>'),
     ('Written once: diode and a film that is broken through','not found','no wear known; no rewriting, so a new model needs a new memory','layers drawn one by one; <a href="https://www.internetnews.com/it-management/sandisk-buys-matrix">sold</a> in the 2000s','<b>Kept</b> as second'),
     ('Phase change, crossing lines','305 ns in a sold module','rewritten often','4 layers sold, each drawn by itself','Out: lines are drawn again for each layer'),
     ('Chalcogenide that is its own switch','not found','about 100 million writes (a review)','makers sell DRAM and flash themselves','Out: no foundry found'),
     ('Magnetic','fast, at four foundries','reads do not wear it','one layer; the two states differ by 2 to 3 times','Out: cannot be stacked'),
     ('Ferroelectric transistor','not found for a stack','100 billion cycles in one cell (slides)','under 10 layers','In reserve')]
    names=[('As it would be with long lines and pins to a processor',(False,False,False)),('Compute where it is stored',(True,False,False)),('Short lines, 512 / 128 cells',(False,True,False)),('Circuits on each layer',(False,False,True)),('Compute in place and short lines',(True,True,False)),('Compute in place and circuits on each layer',(True,False,True)),('All three',(True,True,True))]
    nodes=[(n,[build(e,node=c,base=PROC[p][0]) for e in e2],PROC[p][3]) for n,p,c in (('65 nm','65 to 180 nm',(65/28)**2),('<b>28 nm, our base</b>','28 nm',1.),('14 nm class, to compare','14 nm class',.35),('7 nm, to compare','7 nm',.12),('3 nm, to compare','3 nm',.05))]
    procs=[(('<b>'+p+'</b>' if p=='28 nm' else p),f'{PROC[p][0]:,.0f} / {PROC[p][0]*(1-PROC[p][1]):,.0f}',' / '.join(f'{density(p,a):,.0f}' if density(p,a)>=100 else f'{density(p,a):.1f}' for a in (30,1)),' / '.join(f'{density(p,a)*.0064*1000:,.0f}' for a in (30,1)),*[d(by_number(p,300,q)) for q in (1e4,1e6,1e8)],PROC[p][3]) for p in PROC]
    return f'''<h3 id="endgoal">Path 2, the last goal: not flash, not DRAM, at the speed of HBM4 for $30</h3>
<p><b>Not reached. On paper it costs {d([x['cost'] for x in b])}, good / plain, which is {b[0]['cost']/30:.1f} / {b[1]['cost']/30:.0f} times too much.</b> The goals: (a) $30 at the full speed of HBM4, 18 TB a second in all; (b) $1 at 20 words a second. DeepSeek V3.2 as a whole, with package and test, no DRAM, at least 5 years. The base is a chip of 28 nm or older, which three or more companies can make. Calculated, not built. The multipliers are in this cost; <a href="#endfast">the memory alone</a> is less.</p>
<p><b>What $30 asks for.</b> 600 GB a second for each dollar; HBM4 itself gives {g([TB/1e9/R.hbm(D,e,20)[0] for e in e2])} by our cost. If memory were the limit, one person would get {g(WORDS)} words a second. It is not: weights, keys and picked words follow one another, and the multipliers must keep up. With our <a href="#busy">timetable</a> we count {FULL:.0f} words, for all three memories in this section. By the <a href="#speedlaw">theorem above</a>, bits read at once are at least speed times the time of a read: 1.5 million at 10 ns, 610 million at the 4 millionths of a second of flash. With $15 for keeping and $10 for reading, a circuit may cost $0.0000066 at 10 ns, and $0.000000016 at 4 millionths.</p>
<p><b>Flash cannot do it: {d([x[0]['cost'] for x in fl])} and {g([x[0]['W'] for x in fl])} W at that speed.</b> Its circuits cost $0.0000005 / $0.0000017 each, so it would have to read in {10/(P.silicon(0)*RB*CODE)*1e9:.0f} / {10/(P.silicon(1)*RB*CODE)*1e9:.0f} ns. It needs about 4,000.</p>
<p><b>Which cells are left.</b> Sorted by what others have measured. We ask that reads do not wear it out, that it keeps without power, and that three companies could make it. Writing may be slow.</p>
'''+head('Cell','Read','Wear','Layers','Result')+'\n'.join(row(*r) for r in cand)+END+f'''
<p><b>Why an earlier one disappeared.</b> Optane was phase change with crossing lines. Its maker's partner said there was <a href="https://www.tomshardware.com/news/micron-sell-3d-xpoint-fab-stop-development-intel">too little demand</a>, and the half-empty plant cost about $400 million a year. Intel then wrote off <a href="https://www.fool.com/investing/2022/07/31/intel-gives-up-on-optane-memory">$559 million</a> of stock. A plant of its own, and lines drawn again for each layer: we avoid both.</p>
<p><b>The design.</b> Resistance cells in holes that go through all layers at once, over a base of 28 nm that holds circuits and multipliers. We draw 64 / 8 layers; others have shown four. Three ideas, alone and together:</p>
'''+head('Design','Cost','Memory, W','Base needed by circuits and multipliers, mm<sup>2</sup>')+'\n'.join(row(n,'<b>'+d([lv[e][k]['cost'] for e in e2])+'</b>' if k==(True,False,False) else d([lv[e][k]['cost'] for e in e2]),g([lv[e][k]['W'] for e in e2]),g([lv[e][k]['cir']+lv[e][k]['mult']+lv[e][k]['mend'] for e in e2])) for n,k in names)+END+f'''
<ul>
<li><b>Compute where it is stored helps most.</b> It takes electricity from {lv[0][(False,)*3]['W']:.0f} / {lv[1][(False,)*3]['W']:.0f} W to {b[0]['W']:.0f} / {b[1]['W']:.0f}. A bit that travels to another chip costs more than reading it.</li>
<li><b>Short lines save electricity and cost money.</b> Each line needs a circuit at its end, and halving the line doubles those.</li>
<li><b>Circuits on each layer make this design dearer.</b> They must be drawn for each layer, and that loses the gain of one hole. Without them, one more layer costs about $5 / $8 a wafer and no fine drawing. With them, $173 / $269.</li>
</ul>
<p><b>Does it fit on 28 nm?</b> With good assumptions, at {b[0]['area']:.0f} mm<sup>2</sup> in several chips. But circuits and multipliers alone then cost ${(b[0]['cir']+b[0]['mult']+b[0]['mend'])*BASE/WAF/.8:.0f}, over the goal before any cell. Without the multipliers it would be {d([x['cost'] for x in nom])}. This table lets every circuit shrink with the base. Circuits that must stand the writing voltage may not, and then newer bases are dearer.</p>
'''+head('Base','Cost','Area of the base, mm<sup>2</sup>','Who has it')+'\n'.join(row(n,d([x['cost'] for x in v]),g([x['area'] for x in v]),w) for n,v,w in nodes)+END+f'''
<p><b>Layers.</b> Cells of 80 nm, 1 bit, $3,000 a wafer: $30 buys {layers_for(30,.0064,3000)} layers' worth and $1 {layers_for(1,.0064,3000)}, if the wafer were all there is. With the cost of stacking, losses and the shell it is {layers_for(30,.0064,3000,STEP[0],FIX[0],0,.8,5)} / {layers_for(30,.0064,3000,STEP[1],FIX[1],0,.6,17)} for $30, and with the circuits no number of layers is enough. For $1, endless layers still cost {' / '.join(f'${endless(e,.0064,STEP[e]):.1f}' for e in e2)} for the cells alone.</p>
<p><b>Any process, by cost for a bit.</b> The price of a wafer as the press gives it, and what it costs to make if we take off the maker's reported margin. The last columns are 300 mm<sup>2</sup> of chip with its design shared, bought / at making cost.</p>
'''+head('Process','$ a wafer, bought / made','Gb on a mm<sup>2</sup> for $30 / $1','Layers of 80 nm cells for $30 / $1','10,000 made','1 million','100 million','Who has it').replace('<table>','<table style="min-width:60em">')+'\n'.join(row(*r) for r in procs)+END+f'''
<ul>
<li><b>Discounts for large orders are not public,</b> so here the design alone is shared by number. Rolls, 8 layers: {d(ROLLM2)} a m<sup>2</sup>.</li>
<li><b>Grown on the base, or made apart and glued:</b> {d([x['cost'] for x in b])} against {d([x['cost'] for x in gl])}. Growing on top must stay below about 400 degrees.</li>
<li><b>Who could make it.</b> Resistance memory at 22 or 28 nm: TSMC makes it, by an <a href="https://www.yolegroup.com/product/report/emerging-non-volatile-memory-2024">industry report</a>, and <a href="https://fuse.wikichip.org/?p=2801">Intel</a> has shown it. The same firm names <a href="https://www.yolegroup.com/product/report/emerging-non-volatile-memory-2026/">SMIC and UMC</a> with plans. Gluing memory to logic: <a href="https://www.umc.com/en/News/press_release/Content/technology_related/20231031">UMC with Winbond</a>; Winbond sells DRAM itself. So three are possible, and we found none that offers many layers of it. Our rules ask for 28 nm lines, one kind of hole and no special wiring, so that the design is not tied to one of them.</li>
</ul>
<p><b>Electricity and waiting.</b> At 18 TB a second each pJ for a bit is 144 W. Under 200 W it must be below 1.4 pJ; HBM3E was measured at 5.8 without its idle part. Ours is {g([x['pj'] for x in b],'.2f')} by calculation. <b>With 1 V for reading, the good case takes 382 W and misses the 200.</b> Until today we had taken 0.5 V, and 110 W. Shorter lines bring it under 200 W for $41, or $28 with 64 lines to a circuit, memory alone. The multipliers add {g([mulw(e) for e in e2])} W at {FULL:.0f} words. Waiting for reads takes under 2% of the time.</p>
<p><b>The conversation</b> stays in the same cells, so there is no DRAM. At full speed without a pause, its 10 GB would be written {1.25:.2f} million times in 5 years, and 24,000 times at 20 words a second. A sold chip of this kind is rated for <a href="https://cdn.sparkfun.com/assets/c/3/8/0/7/MB85AS8MT_datasheet.pdf">1 million</a>. So at full speed it must move around in the whole memory; then each place is written about 42,000 times.</p>
<p><b>Do reads wear it out?</b> Not known. In 5 years a bit is read 9 billion times on average, and 90 billion in the part that each word needs. The longest <a href="https://par.nsf.gov/servlets/purl/10181614">test</a> we found stopped near 50 million. If just that many are safe, everything must be written again about 1,900 times in 5 years, which such cells stand.</p>
<p><b>What decides the cost,</b> with everything else plain:</p>
'''+head('Good instead of plain','Cost, not '+d([b[1]['cost']]))+'\n'.join(row(v[0].upper()+v[1:].replace('um2','um<sup>2</sup>'),d([one([k])['cost']])) for k,v in sorted(GOOD.items(),key=lambda x:one([x[0]])['cost'])[:5])+row('The two largest together',d([one(['NLIN','DRV'])['cost']]))+END+f'''
<ul>
<li><b>With what has been shown so far: {d([x['cost'] for x in sh])}, never shown together in one device.</b> That is four layers, 5 ns to sense, 1,000 to 1 and cells of 40 nm, each from a different device. It is {sh[0]['cost']/30:.0f} / {sh[1]['cost']/30:.0f} times from $30.</li>
<li><b>(b) $1 at 20 words:</b> this design costs {d([x['cost'] for x in lo])}. The pressed film is nearer at <a href="#dollar">$8.9 / $671</a>, a range from a theory and not a design.</li>
<li><b>One experiment decides it,</b> and it comes <a href="#order">after the one for flash</a>. One line with 3,000 half-chosen cells, and one chosen. Measure the sum of the leaks: the chosen cell must pass 3 times more. Then read the chosen cell 100 billion times at 10 ns, which takes 17 minutes. If the leak is too large the cost stays near {d([b[1]['cost']])}; if the cell changes, find after how many reads.</li>
<li><b>Weakest numbers:</b> the circuit at the end of a line, the cost of a layer, and the base after many layers have been stacked on it. They are our estimates.</li>
</ul>
'''+fast_page()
if __name__=='__main__':
    t=lambda f,u='{:,.3g}':' / '.join(u.format(f(e)) for e in e2)
    print(f'1. 18 TB/s, {t(lambda e:WORDS[e])} words a second if memory were the limit ({t(lambda e:PERWORD[e]/1e9)} GB a word). ${AIM:.0f}: {TB/1e9/AIM:.0f} GB/s a dollar; HBM4 itself {t(lambda e:TB/1e9/R.hbm(D,e,20)[0])}')
    for s in (10,15,20):
        print(f'   ${s} to keep, ${AIM-s-5:.0f} to read, $5 shell: ${s/303:.3f} a GB; a circuit at',', '.join(f'{x*1e9:.0f} ns: ${(AIM-s-5)/(RB*CODE*x):.1e}' for x in (10e-9,50e-9,1e-6,4e-6)),'; circuits at once',', '.join(f'{RB*CODE*x:.1e}' for x in (10e-9,50e-9,1e-6,4e-6)))
    print('   a flash circuit costs $',t(lambda e:P.silicon(e)),'so flash must read in ns',t(lambda e:10/(P.silicon(e)*RB*CODE)*1e9),'; waiting alone takes the whole second when a read takes us',t(lambda e:1e6/(WORDS[e]/D['s'][e]*183)))
    print('2. flash at that speed:'); [print('  ',('good','plain')[e],f'${b[0]["cost"]:,.0f}, {b[0]["W"]:,.0f} W, {b[0]["life"]:.2g} years, bits {b[1]}, {b[2]} layers, waits {b[0]["wait"]:.2f} of each second') for e,b in enumerate(flash())]
    print('   electricity: 1 pJ a bit is',RB/1e12,'W; 200 W is',200/(RB/1e12),'pJ; HBM3E measured',B.MA.HRD,'->',B.MA.HRD*RB/1e12,'W; flash',[(B.MA.CELL[e]+B.MA.WAY[e])*RB/1e12 for e in e2])
    print('3. cells stacked over 28 nm')
    f=lambda o:f'${o["cost"]:,.0f} (silicon {o["sil"]:,.0f}) L{o["L"]} n{o["n"]:.0f} {o["tau"]*1e9:.0f} ns {o["area"]:,.0f} mm2 [cells {o["cells"]:,.0f} circuits {o["cir"]:,.0f} multipliers {o["mult"]:,.0f} mending {o["mend"]:.0f}] {o["pj"]:.2f} pJ {o["W"]:,.0f} W wait {o["wait"]:.2f} {o["gb"]:.1f} Gb/mm2'
    for k in ('hole','drawn'):
        for e in e2:
            print('  ',k,('good','plain')[e]); [print('     inside %d short %d each %d: '%c,f(o)) for c,o in levers(e,k).items()]
    for j in ('grown','glued'): print('   ',j,' | '.join(f(build(e,join=j)) for e in e2))
    print('4. shown so far, put together:',' | '.join(f(build(e,'drawn',**SHOWN)) for e in e2)); print('   22 nm chip that was measured: 10.1 Mb a mm2 in its densest block:',N/10.1e6,'mm2, $',N/10.1e6*BASE/WAF); print(f'   reads in 5 years {READS[0]:.1e}, tested {READS[1]:.0e}: {READS[0]/READS[1]:.0f} times')
    print('   does it fit under the cells? 28 nm and others, circuits and multipliers mm2')
    for nm,sc in (('65 nm',(65/28)**2),('28 nm',1.),('14 nm class',.35),('7 nm',.12),('3 nm',.05)):
        pr={'65 nm':'65 to 180 nm'}.get(nm,nm); print('    ',nm,' | '.join(f(build(e,node=sc,base=PROC[pr][0])) for e in e2))
    print('   $1 at 20 words, same structure:',' | '.join(f(build(e,rb=PERWORD[e]*20*8,words=20)) for e in e2))
    print('5. processes: $ a mm2 to buy, to make; Gb a mm2 for $30 and $1'); 
    for p in PROC: print(f'   {p}: {mm2(p):.4f}, {mm2(p)*(1-PROC[p][1]):.4f}; {density(p,30):.1f}, {density(p,1):.0f} ({density(p,30,1):.1f}, {density(p,1,1):.0f} at making cost); layers of 0.012 / 0.02 um2 for $30: '+' / '.join(f'{density(p,30)*c*CODE*1000:.3g}' for c in CELL)+'; for $1: '+' / '.join(f'{density(p,1)*c*CODE*1000:.3g}' for c in CELL)+'; 300 mm2 each, bought / made, at 10 thousand, 1 million, 100 million: '+', '.join('$%.0f / $%.0f'%by_number(p,300,q) for q in (1e4,1e6,1e8)))
    print('   rolls, $ a m2 with 8 layers',t(lambda e:ROLLM2[e]),'; Gb a mm2 for $1',t(lambda e:N/1e9/(1/ROLLM2[e]*1e6)),'; $30',t(lambda e:N/1e9/(30/ROLLM2[e]*1e6)))
    print('6. plain, with one thing good:'); [print(f'   {v}: ${one([k])["cost"]:,.0f}') for k,v in GOOD.items()]; print('   the two / three largest:',round(one(['DRV','NLIN'])['cost']),round(one(['DRV','NLIN','TAU'])['cost']),round(one(['DRV','NLIN','TAU','SA'])['cost']),'all',round(one(list(GOOD))['cost']))
    print('7. layers by hand, cell 0.0064 um2, $3,000:',layers_for(30,.0064,3000),layers_for(1,.0064,3000),'; with cost of layers, losses and shell $5 / 17:',[layers_for(30,.0064,3000,STEP[e],FIX[e],0,(.8,.6)[e],(5,17)[e]) for e in e2],'; with the circuits and multipliers too:',[layers_for(30,.0064,3000,STEP[e],FIX[e],build(e)['cir']+build(e)['mult']+build(e)['mend'],(.8,.6)[e],(5,17)[e]) for e in e2]); print('   $1: endless layers, cells alone $',[round(endless(e,.0064,STEP[e]),2) for e in e2],'with our cells',[round(endless(e,CELL[e],STEP[e]),2) for e in e2])
    b=[build(e) for e in e2]; print('   circuits alone $',[round((x['cir']+x['mult']+x['mend'])*BASE/WAF/.8,1) for x in b],'; without multipliers:',[round(build(e,mul=False)['cost'],1) for e in e2],'; multipliers W',[round(mulw(e)) for e in e2])
    print('   best, 200 W at most in the memory:',' | '.join(f(x) for x in b)); print('   grown / glued',[round(build(e,join=j)['cost'],1) for j in ('grown','glued') for e in e2])
    print('8. reads in 5 years: average',f'{READS[0]:.1e}','always-read part',[f'{x*Y:.1e}' for x in PAS],'; rewrites needed if 5e7 reads are safe',[round(x*Y/5e7) for x in PAS]); print('   conversation: bytes a word',round(KVW),'; 5 years without a pause in its own',D['kv'],'GB: writes',[f'{WORDS[e]*KVW*Y/(D["kv"]*1e9):.1e}' for e in e2],'; at 20 words',f'{20*KVW*Y/(D["kv"]*1e9):.1e}','; bits written at once at 10 us',[round(WORDS[e]*KVW*8*1e-5) for e in e2])
    for x in (FAST,None): print('9. memory $, whole $, memory W; multipliers W',x or 'all 18 TB/s',{k:[tuple(round(y,1) for y in w) for w in v] for k,v in sides(x).items()},[round(macw(e,x or WORDS[e])) for e in e2])
    print('   from plain to good (alone, added):',[(k,round(a),round(b)) for k,a,b in stairs()])
