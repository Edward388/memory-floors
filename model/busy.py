#!/usr/bin/env python3
"""Are the multipliers really idle? A timetable of one pass of DeepSeek V3.2 at 250 words a second, and the layers made with one exposure. CALCULATED, NEVER BUILT. (good end, poor end)
Floor terms: multipliers and sensing circuits for speed; exposures for a bit.
Placement: each matrix is cut by rows over ALL chips and all tiles, so each multiplier holds a strip of every layer and every expert. Then it works in every step, and it does not matter which expert is called."""
import math,random
import ten as T,fewer as FW_,printed as P
E=T.E; I=T.I; e2=(0,1); W=T.W0; LAY=I.LAY
LINE=(2.5,1.25)          # GB/s of a wire between neighbouring chips. S: 20 Gb/s over 4.5 mm of ordinary package board, 28 nm, 0.54 pJ a bit (NVIDIA, 2013; abstract, which we read as the rate of each wire); poor E: half
HOP=(20e-9,50e-9)        # E: s to pass through one chip of the ring
PIPE=(.2e-6,.5e-6)       # E: s lost each time a step begins: wires over the chip, adders, the small function between two matrices
STEPS=10                 # steps that wait for one another in a layer: query down, query up, look through keys, choose, attend, out, choose experts, up, down, add
EVEN=(.95,.85)           # E: share of multipliers with work inside a step: rows do not divide evenly, mended and dead lines
SHARE8=.5                # of the weights' work at 16 bits, if numbers sent in have 8
def parts(e):
    """work of one pass, in multiplications of 8 x 8 bits: weights, looking through the keys, attending; bits of keys, of picked words"""
    n=I.D and I.n_pass(W,e,True)[1]; w=I.macs(I.CTX,True,e); scan=LAY*I.IDX[0]*I.IDX[1]*I.CTX*I.FW[e]; return n*w[0],n*scan,n*(w[1]-scan)
def pas(e): return 1/I.n_pass(W,e,True)[0]
def plan(e,way='one',pins=None,copies=None,die=None,kind='once',**k):
    """the cheapest timetable. way 'one': all multipliers do everything, a small conversation chip sits on each weight chip; 'two': the conversation has multipliers of its own. k goes to ten.mach"""
    Tp=pas(e); w0,ws,wa=parts(e); old=T.V.work(e,W,)*1.; a=T.chat(e,W); rate=I.MMT*EVEN[e]; nn=I.n_pass(W,e,True)[1]; best=None
    for dz in ([die] if die else (100.,150.,200.,300.)):
      n=T.mach(e,kind,W,die=dz,sx=1.,**k)['n']
      for _ in range(3):           # the number of chips and the plan must agree
        got=None
        for cp,p in [(c,q) for c in ((0,1) if copies is None else (copies,)) for q in ([pins] if pins else (16,32,64,128,256))]:
            # copies: the two matrices between the short form of a word and its keys and values lie in every chip; less to send, more to multiply
            by=I.out(e,1,bool(cp),sparse=True)[1]*nn; ww=w0+(cp and (n-1)*I.TWO*1e9*I.FW[e]*nn)
            link=by/(p*LINE[e]*1e9) if n>1 else 0.; O=LAY*STEPS*(PIPE[e]+E.TAU[e])+LAY*5*n*HOP[e]+link; free=Tp-O
            if free<=0: continue
            for i in range(0,40):
                f=.06+i*.022; tw=free*f; tc=free-tw      # f: share of the free time for the weights
                if way=='one': m=max(ww/tw,(ws+wa)/tc)/rate; ts=ws/(m*rate); ta=wa/(m*rate)
                else: m=(ww/tw+(ws+wa)/tc)/rate; ts=tc*ws/(ws+wa); ta=tc-ts
                pin=2*p*n*I.PHY[e] if n>1 else 0.; peak=max(a[2]*Tp/ts,a[3]*Tp/ta); own=2*peak/LINE[e]*T.V.HPHY[e] if way=='one' else 0.
                x=T.mach(e,kind,W,die=dz,sx=Tp/tw,**{**k,'mm':(m*k.get('mm',1.)+pin+own)/old})
                c=x['cost']+(n*((.05,.2)[e]+T.Q.WIRE[e]+T.M.TEST[e]*T.H.QUICK) if way=='one' else 0.)
                if got is None or c<got[0]: got=(c,x,dict(copies=cp,MB=by/1e6,m=m*k.get('mm',1.),pin=pin,own=own,sense=x['sense'],tw=tw,ts=ts,ta=ta,O=O,link=link,p=p,n=n,die=dz,Tp=Tp,peak=peak,busy=(ww+ws+wa)/(m*I.MMT*Tp)))
        if got is None: break
        if got[1]['n']==n: break
        n=got[1]['n']
      if got:
        c=T.part(e,a[0]+a[1],got[2]['peak'])['cost']; r=dict(got[2],cost=got[0]+c,conv=c,x=got[1])
        if best is None or r['cost']<best['cost']: best=r
    return best
# --- experts kept whole, each on one chip: the slowest chip sets the step
def whole(e,chips,copies=0,n=4000,seed=1):
    """mean of (busiest chip / average) for 16 experts called in a pass; spread of the calls as fitted to what was measured on R1 (fewer.py). copies: the most called get a second home, and the emptier one works"""
    r=random.Random(seed); s=0.
    for _ in range(n):
        q=sorted((r.lognormvariate(0,FW_.SK[e]) for _ in range(256)),reverse=True); home=[r.randrange(chips) for _ in q]; two=[r.randrange(chips) for _ in q]; load=[0]*chips
        for _w in range(2):
            left=list(range(256)); w=q[:]
            for _k in range(8):
                j=r.choices(range(len(left)),w)[0]; x=left.pop(j); w.pop(j); h=home[x]
                if x<copies and load[two[x]]<load[h]: h=two[x]
                load[h]+=1
        s+=max(load)/(16/chips)
    return s/n
# --- layers
def layer(e,how,L=None,lmax=None,nl=None):
    """memory without the conversation. how: 'drawn', 'hole', 'half' (a cut through the holes gives two cells in each)"""
    if how=='drawn': return T.mach(e,'once',W,**({'lmax':lmax} if lmax else {}))
    return T.mach(e,'res',W,nl=nl or T.DIODE[e],cell=.5 if how=='half' else 1.,**({'lmax':lmax} if lmax else {}))
VOLT=(.5,1.,1.5,2.)
def volts():
    o=[]
    for v in VOLT:
        with P.use(VR=(v,v)): o.append([T.cost(e,'once') for e in e2])
    return o
CELL28=.066              # S (search extract): um2 of a whole resistance cell with its own transistor, 28 nm, 16 kbit array (2021)
def swap_switch():
    o=T.SWITCH; T.SWITCH=(min(o[0],2*CELL28),2*CELL28)
    try: return [T.cost(e,'once') for e in e2]
    finally: T.SWITCH=o
def expo(how,l): return l+1 if how=='drawn' else 2+math.ceil(math.log2(l))      # drawings. drawn: lines shared by the cells above and below; holes: one for holes, one for cuts, the rest for stairs, each halving what is left
OLD=(28.0,123.4)         # before the timetable, same day
def page():
    row,head,END=T.F.row,T.F.head,T.F.END; d=T.d; p=[plan(e) for e in e2]; q=[plan(e,'two') for e in e2]; us=lambda k:' / '.join(f'{x[k]*1e6:,.0f}' for x in p); w=[whole(e,x['n'],0) for e,x in zip(e2,p)]; w2=[whole(e,x['n'],256) for e,x in zip(e2,p)]; old=[T.V.work(e,W) for e in e2]; now=[T.cost(e,'once') for e in e2]; c=lambda how,l:[layer(e,how,lmax=l)['cost']+T.extra(e) for e in e2]; best=lambda how:[layer(e,how,lmax=128) for e in e2]; v=volts(); sw=swap_switch(); g=lambda f:' / '.join(f(x) for x in p); H_=[[b['L'] for b in best(h)] for h in ('drawn','hole','half')]
    return f"""<h3 id="busy">Are the multipliers idle? A timetable</h3>
<p><b>Less than we had guessed, but the timetable found two costs we had missed. The memory now stands at {d(now)}, not {d(OLD)}.</b> Good / poor assumptions, 250 words a second, DeepSeek V3.2. Calculated, not built.</p>
<p><b>The arrangement.</b> Each matrix is cut by rows over all chips. So each multiplier holds a strip of every layer and of every expert, and works in every step. Many arrays share one multiplier, and so do all {LAY} layers.</p>
<ul>
<li><b>Then it does not matter which expert is called.</b> If each expert stayed whole on one chip, the busiest chip would have {w[0]:.1f} / {w[1]:.1f} times the average work in a pass. With a second copy of every expert it would still be {w2[0]:.1f} / {w2[1]:.1f}. The spread of calls is fitted to what <a href="https://arxiv.org/abs/2611.40668">others measured on DeepSeek R1</a>, one layer; for V3.2 we found no such measurement.</li>
<li><b>A small conversation chip must sit on each weight chip.</b> Looking through the conversation is {sum(parts(0)[1:])/sum(parts(0))*100:.0f}% of the multiplying. If it had multipliers of its own, both halves would wait for each other and the memory would cost {d([x['cost'] for x in q])}.</li>
</ul>
"""+head('In one pass, millionths of a second','Good / poor')+row('Time there is for a pass, 1.9 / 1.85 words',us('Tp'))+row('Weights',us('tw'))+row('Looking through the keys of the conversation',us('ts'))+row('Attending to the words picked',us('ta'))+row('Waiting: steps that start, wires between chips',us('O'))+row('<b>Multipliers have work</b>','<b>'+g(lambda x:f"{x['busy']*100:.0f}%")+'</b>; guessed before 70% / 40%')+END+head('Circuits, mm<sup>2</sup> at 28 nm','Before','With the timetable')+row('Multipliers',' / '.join(f'{x:.0f}' for x in old),g(lambda x:f"{x['m']:.0f}"))+row('Wires between the chips','not counted',g(lambda x:f"{x['pin']+x['own']:.0f}"))+row('Sensing: weights must be read in their share of the time','2 / 40',g(lambda x:f"{x['sense']:.0f}"))+END+f"""
<p><b>So 250 words a second fit,</b> with all steps of a layer one after the other. In the poor case {old[1]-p[1]['m']:.0f} mm<sup>2</sup> of multipliers go away and {p[1]['pin']+p[1]['own']+p[1]['sense']-40:.0f} mm<sup>2</sup> of other circuits come. For one person, other layers cannot work at the same time: each needs the answer of the one before.</p>
<p><b>What this rests on.</b> A wire between chips that carries 20 Gb a second was <a href="https://research.nvidia.com/publication/2013-12_054-pjb-20-gbs-ground-referenced-single-ended-short-reach-serial-link-28-nm">shown at 28 nm</a> over 4.5 mm of ordinary board; we read that as the rate of each wire and take half in the poor case. Its area is our guess. The other tables of this page that use multipliers, for flash, HBM and the goal at 18 TB a second, still have the older guess.</p>
<p><b>What is left of the multipliers is not idleness.</b> The poor case sends 16-bit numbers in, the good one 8-bit. Sellers already run V3.2 with 8-bit numbers, and <a href="https://help.aliyun.com/en/document_detail/3030290.html">publish scores</a>; we found no comparison with 16 bits. A program can measure that, without a chip.</p>
<h3 id="layers">Can many layers be drawn at once?</h3>
<p><b>Yes, as flash does it, but with poor assumptions it saves nothing.</b> Holes through all layers need few drawings. But a cell around a hole takes 8 / 13 times the area of a crossing of two 20 nm lines, so many more layers are needed.</p>
"""+head('How the layers are made','Drawings at 4, 24, 128 layers','Layers at most: 8','16','32','128','Cheapest number of layers')+''.join(row(n,', '.join(str(expo(h,l)) for l in (4,24,128)),*[d(c(h,l)) for l in (8,16,32,128)],' / '.join(map(str,H_[i]))) for i,(n,h) in enumerate((('<b>Each layer drawn: our design</b>','drawn'),('Holes through all layers, as in flash','hole'),('Holes cut in two, two cells in each','half'))))+END+f"""
<ul>
<li><b>Flash does the same</b> with 96 to 332 layers, and by our count its cells are about as large as our holes. That is why it needs so many.</li>
<li><b>With good assumptions holes do help:</b> {d([c('half',128)[0]])} and not {d([now[0]])}. That needs 64 layers; <a href="https://pubs.acs.org/doi/10.1021/acs.nanolett.3c04577">eight were shown</a>, in rewritable cells.</li>
<li><b>Written-once cells in holes are not new.</b> <a href="https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10490562">Patents</a> describe them. They also say that the diode which forms by itself in the hole leaks. The table gives it the same diode as in flat layers, which is too kind.</li>
</ul>
<p><b>So our base keeps drawn layers.</b> Their cost, $150 / $400 a wafer for each, stays a guess until a maker names a price.</p>
<h3 id="readvolt">The reading voltage, side by side</h3>
"""+head('Reading voltage',*[f'{x:g} V' for x in VOLT])+row('All else good',*[f'<b>{d([x[0]])}</b>' if VOLT[i]==1 else d([x[0]]) for i,x in enumerate(v)])+row('All else poor',*[f'<b>{d([x[1]])}</b>' if VOLT[i]==1.5 else d([x[1]]) for i,x in enumerate(v)])+END+f"""
<p>Bold is our base. We found currents for such cells at 2 V, and none at 0.5 V.</p>
<h3 id="lineend">How small can a line end be?</h3>
<p><b>We found no measured size for a 28 nm transistor that stands the 6 to 8 V of writing.</b> But at a lower voltage small ones are known: a whole <a href="https://www.researchgate.net/publication/352010305_16kbit_1T1R_OxRAM_arrays_embedded_in_28nm_FDSOI_technology_demonstrating_low_BER_high_endurance_and_compatibility_with_core_logic_transistors">resistance cell with its transistor</a> takes {CELL28} um<sup>2</sup> at 28 nm. We read that in an extract.</p>
<p><b>That points to a design change:</b> a thinner film that breaks through at about 3 V. Two switches of that size then take {2*CELL28:.2f} um<sup>2</sup> and not 0.5, and the poor case falls to {d([sw[1]])}. The price is a film that reading could break sooner. So voltage of writing and years of reading must be measured together.</p>
<h3 id="solved">Solved by drawing, or still to be measured?</h3>
"""+head('Cause, poor case','State','What it did or could do to the whole memory')+row('Multipliers that wait','<b>solved by the timetable</b>',f'{old[1]:.0f} to {p[1]["m"]:.0f} mm<sup>2</sup>; the costs it uncovered are larger: {d([OLD[1]])} to {d([now[1]])}')+row('Cost of drawing each layer','<b>not solved</b>; holes just match it',f'{d([T.cost(1,"once",good=("DRAW",))])} if a maker draws a layer for $150')+''.join(row(n,t,d([x])) for n,t,x in (('Size of a line end','to be measured, on a chip',T.cost(1,'once',good=('DRV','SW','HV'))),('Cells half as large','to be measured, on a chip',T.cost(1,'once',cell=.5)),('Reading voltage and current','to be measured, on a chip',T.cost(1,'once',good=('VR','SENSE'))),('Numbers of 8 bits','to be measured, by a program',T.cost(1,'once',good=('USE',)))))+END+"""
<p>Each row is alone, all else poor. None is under $40.</p>
<h3 id="testchip">One test chip for three of them</h3>
<p><b>A plain 28 nm chip of 1 mm<sup>2</sup> can test line ends, cell size and reading voltage together,</b> because the thin oxide of its smallest transistors is itself a film that can be broken through. <a href="https://europractice-ic.com/schedules-prices-2027">The 2027 price list</a> has such a chip at &euro;9,169. We have not ordered or drawn it.</p>
"""+head('Drawn on it','Measured','Pass','Fail')+row('Switches of 12 sizes, from 0.05 to 1 um<sup>2</sup>: single, two in a row, thick oxide','leak while holding 3 to 8 V; current when on','two take at most 0.16 um<sup>2</sup>, hold the writing voltage and pass 50 millionths of an ampere','more than 0.5 um<sup>2</sup> for two: worse than our poor case')+row('64 lines on one shared circuit','writing one line, then reading the 63 others','no cell of the others changes','any row of cells changes')+row('Oxide cells of 6 sizes, 65,536 of each','voltage and current to break them; current at 0.5, 1 and 2 V','at least 5 millionths of an ampere at 1 V, the same in the smaller cells','under 1 millionth at 1.5 V')+row('The same cells, read voltage held for 210 seconds, at 25 and 85 degrees','cells that change; this equals 21 billion reads','fewer than 1 in 1,000','more')+row('3,000 cells with diodes on one line','sum of the leaks against one chosen cell','chosen cell at least 3 times the sum','less')+END+"""
<ul>
<li><b>It cannot show</b> stacked layers, crossings of 20 nm lines, a diode made between metal layers, or what a maker asks for drawing a layer.</li>
<li><b>The &euro;8,715 chip,</b> 130 nm with one layer of resistance cells, can show the shared circuit, mending, and reading currents of resistance cells. It cannot show the size of a 28 nm switch or our written-once film.</li>
</ul>
"""
if __name__=='__main__':
    for e in e2:
        ww,ws,wa=parts(e); print(('good','poor')[e],'work of a pass, 1e9:',[round(x/1e9) for x in (ww,ws,wa)],'pass ms',round(pas(e)*1e3,2),'today',round(T.cost(e,'once'),1),'mult mm2',round(T.V.work(e,W)),'busy assumed',I.UT[e])
        for way in ('one','two'):
            for p in (None,16,64): 
                r=plan(e,way,pins=p); print('  ',way,p,r and {k:(round(v*1e6) if k in('tw','ts','ta','O','link') else round(v,2)) for k,v in r.items() if k not in('x','Tp')})
        print('   whole experts, busiest over average',[(c,k,round(whole(e,c,k,600),2)) for c in (3,12) for k in (0,26,77,256)])
        for how in ('drawn','hole','half'):
            print('  ',how,[(lm,nl,(lambda x:(round(x['cost'],1),x['L'],round(x['area'])))(layer(e,how,lmax=lm,nl=nl))) for lm in (16,32,64,128,200) for nl in ((None,) if how=='drawn' else (1e3,None))])
    p=[plan(e) for e in e2]; got=dict(busy=[round(x['m']/T.V.work(e,W),3) for e,x in zip(e2,p)],link=[round(x['pin']+x['own'],1) for x in p],peak=[round(x['Tp']/x['tw'],2) for x in p]); print('for ten.TABLE',got)
    assert all(abs(a-b)<=.01*b for k in got for a,b in zip(got[k],T.TABLE[k])),'ten.TABLE is old'
    print('plan',[round(x['cost'],1) for x in p],'ten',[round(T.cost(e,'once'),1) for e in e2])
