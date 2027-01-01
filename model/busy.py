#!/usr/bin/env python3
"""Are the multipliers really idle? A timetable of one pass of DeepSeek V3.2 at 250 words a second, and the layers made with one exposure. CALCULATED, NEVER BUILT. (good end, plain end)
Floor terms: multipliers and sensing circuits for speed; exposures for a bit.
Placement: each matrix is cut by rows over ALL chips and all tiles, so each multiplier holds a strip of every layer and every expert. Then it works in every step, and it does not matter which expert is called."""
import math,random
import ten as T,fewer as FW_,printed as P,timing as TI_
E=T.E; I=T.I; e2=(0,1); W=T.W0; LAY=I.LAY
LINE=(2.5,1.25)          # GB/s of a wire between neighbouring chips. S: 20 Gb/s over 4.5 mm of ordinary package board, 28 nm, 0.54 pJ a bit (NVIDIA, 2013; abstract, which we read as the rate of each wire); plain E: half
HOP=(20e-9,50e-9)        # E: s to pass through one chip of the ring
PIPE=(.2e-6,.5e-6)       # E: s lost each time a step begins: wires over the chip, adders, the small function between two matrices
STEPS=10                 # steps that wait for one another in a layer: query down, query up, look through keys, choose, attend, out, choose experts, up, down, add
EVEN=(.95,.85)           # E: share of multipliers with work inside a step: rows do not divide evenly, mended and dead lines
SHARE8=.5                # of the weights' work at 16 bits, if numbers sent in have 8
def parts(e):
    """work of one pass, in multiplications of 8 x 8 bits: weights, looking through the keys, attending; bits of keys, of picked words"""
    n=I.D and I.n_pass(W,e,True)[1]; w=I.macs(I.CTX,True,e); scan=LAY*I.IDX[0]*I.IDX[1]*I.CTX*(I.FS or I.FW)[e]; return n*w[0],n*scan,n*(w[1]-scan)
def pas(e): return 1/I.n_pass(W,e,True)[0]
def plan(e,way='one',pins=None,copies=None,die=None,kind='once',**k):
    """the cheapest timetable. way 'one': all multipliers do everything, a small conversation chip sits on each weight chip; 'two': the conversation has multipliers of its own. k goes to ten.mach"""
    Tp=pas(e); w0,ws,wa=parts(e); w0*=1+1/TI_.GROUP[e]; late=TI_.odd(e,Tp,Tp,Tp,Tp)[0]; old=T.V.work(e,W,)*1.; a=T.chat(e,W); rate=I.MMT*EVEN[e]; nn=I.n_pass(W,e,True)[1]; best=None
    for dz in ([die] if die else (100.,150.,200.,300.)):
      n=T.mach(e,kind,W,die=dz,sx=1.,**k)['n']
      for _ in range(3):           # the number of chips and the plan must agree
        got=None
        for cp,p in [(c,q) for c in ((0,1) if copies is None else (copies,)) for q in ([pins] if pins else (16,32,64,128,256))]:
            # copies: the two matrices between the short form of a word and its keys and values lie in every chip; less to send, more to multiply
            by=I.out(e,1,bool(cp),sparse=True)[1]*nn; ww=w0+(cp and (n-1)*I.TWO*1e9*I.FW[e]*nn)
            link=by/(p*LINE[e]*1e9) if n>1 else 0.; O=LAY*STEPS*(PIPE[e]+E.TAU[e])+LAY*5*n*HOP[e]+link+late; free=Tp-O
            if free<=0: continue
            for i in range(0,40):
                f=.06+i*.022; tw=free*f; tc=free-tw      # f: share of the free time for the weights
                if way=='one': m=max(ww/tw,(ws+wa)/tc)/rate; ts=ws/(m*rate); ta=wa/(m*rate)
                else: m=(ww/tw+(ws+wa)/tc)/rate; ts=tc*ws/(ws+wa); ta=tc-ts
                pin=2*p*n*I.PHY[e] if n>1 else 0.; peak=max(a[2]*Tp/ts,a[3]*Tp/ta); own=2*peak/LINE[e]*T.V.HPHY[e] if way=='one' else 0.
                od=TI_.odd(e,Tp,tw,ts,ta)[1]; od_=sum(od.values()); x=T.mach(e,kind,W,die=dz,sx=Tp/tw,**{**k,'mm':(m*k.get('mm',1.)+pin+own+od_)/old})
                c=x['cost']+(n*((.05,.2)[e]+T.Q.WIRE[e]+T.M.TEST[e]*T.H.QUICK) if way=='one' else 0.)
                key=c*(1+1e-3*Tp/tw)          # between timetables of nearly equal cost take the one that reads less fast; the other cells use it too
                if got is None or key<got[3]: got=(c,x,dict(copies=cp,MB=by/1e6,m=m*k.get('mm',1.),pin=pin,own=own,odd=od,oddmm=od_,late=late,sense=x['sense'],tw=tw,ts=ts,ta=ta,O=O,link=link,p=p,n=n,die=dz,Tp=Tp,peak=peak,busy=(ww+ws+wa)/(m*I.MMT*Tp)),key)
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
    return T.mach(e,'res',W,dio=True,nl=nl or T.DIODE[e],cell=.5 if how=='half' else 1.,**({'lmax':lmax} if lmax else {}))
VOLT=(.5,1.,1.5,2.)
def volts():
    o=[]
    for v in VOLT:
        with P.use(VR=(v,v)): o.append([T.cost(e,'once') for e in e2])
    return o
CELL28=.066              # S (search extract): um2 of a whole resistance cell with its own transistor, 28 nm, 16 kbit array (2021)
def swap_switch():
    o=T.SWITCH; T.SWITCH=(min(o[0],CELL28),CELL28)
    try: return [T.cost(e,'once') for e in e2]
    finally: T.SWITCH=o
def expo(how,l): return l+1 if how=='drawn' else 2+math.ceil(math.log2(l))      # drawings. drawn: lines shared by the cells above and below; holes: one for holes, one for cuts, the rest for stairs, each halving what is left
OLD=(28.0,123.4)         # before the timetable, same day
def page():
    row,head,END=T.F.row,T.F.head,T.F.END; d=T.d; p=[plan(e) for e in e2]; q=[plan(e,'two') for e in e2]; us=lambda k:' / '.join(f'{x[k]*1e6:,.0f}' for x in p); w=[whole(e,x['n'],0) for e,x in zip(e2,p)]; w2=[whole(e,x['n'],256) for e,x in zip(e2,p)]; old=[T.V.work(e,W) for e in e2]; now=[T.cost(e,'once') for e in e2]; c=lambda how,l:[layer(e,how,lmax=l)['cost']+T.extra(e) for e in e2]; best=lambda how:[layer(e,how,lmax=128) for e in e2]; v=volts(); sw=swap_switch(); K_=__import__('breakfilm'); E8=__import__('inputs8').rows(); H__=lambda x:'under 1' if x<1 else f'{x:.1f}' if x<10 else (f'{x:,.0f}' if x<1e4 else 'over 10,000'); g=lambda f:' / '.join(f(x) for x in p); H_=[[b['L'] for b in best(h)] for h in ('drawn','hole','half')]; HL=' / '.join(map(str,H_[2]))
    return f"""<h3 id="busy">Are the multipliers idle? A timetable</h3>
<p><b>Less than we had guessed, but the timetable found two costs we had missed. With them {d(OLD)} became $29 / $139. Wider multipliers and <a href="#lineend">better line ends</a> then brought it to {d(now)}.</b> Good / plain assumptions, 250 words a second, DeepSeek V3.2. Calculated, not built.</p>
<p><b>The arrangement.</b> Each matrix is cut by rows over all chips. So each multiplier holds a strip of every layer and of every expert, and works in every step. Many arrays share one multiplier, and so do all {LAY} layers.</p>
<ul>
<li><b>Then it does not matter which expert is called.</b> If each expert stayed whole on one chip, the busiest chip would have {w[0]:.1f} / {w[1]:.1f} times the average work in a pass. With a second copy of every expert it would still be {w2[0]:.1f} / {w2[1]:.1f}. The spread of calls is fitted to what <a href="https://arxiv.org/abs/2611.40668">others measured on DeepSeek R1</a>, one layer; for V3.2 we found no such measurement.</li>
<li><b>A small conversation chip must sit on each weight chip.</b> Looking through the conversation is {sum(parts(0)[1:])/sum(parts(0))*100:.0f}% of the multiplying. If it had multipliers of its own, both halves would wait for each other and the memory would cost {d([x['cost'] for x in q])}.</li>
</ul>
"""+head('In one pass, millionths of a second','Good / plain')+row('Time there is for a pass, 1.9 / 1.85 words',us('Tp'))+row('Weights',us('tw'))+row('Looking through the keys of the conversation',us('ts'))+row('Attending to the words picked',us('ta'))+row('Waiting: steps that start, wires between chips',us('O'))+row('<b>Multipliers have work</b>','<b>'+g(lambda x:f"{x['busy']*100:.0f}%")+'</b>; guessed before 70% / 40%')+END+head('Circuits, mm<sup>2</sup> at 28 nm','Before','With the timetable')+row('Multipliers',' / '.join(f'{x:.0f}' for x in old),g(lambda x:f"{x['m']:.0f}"))+row('Wires between the chips','not counted',g(lambda x:f"{x['pin']+x['own']:.0f}"))+row('Softmax, normalization, picking words, with their small memories','left out until late on December 31',g(lambda x:f"{x['oddmm']:.1f}"))+row('Sensing: weights must be read in their share of the time','2 / 40',g(lambda x:f"{x['sense']:.0f}"))+END+f"""
<p><b>So 250 words a second fit,</b> with all steps of a layer one after the other. In the plain case {old[1]-p[1]['m']:.0f} mm<sup>2</sup> of multipliers go away and {p[1]['pin']+p[1]['own']+p[1]['sense']-40:.0f} mm<sup>2</sup> of other circuits come. For one person, other layers cannot work at the same time: each needs the answer of the one before.</p>
<p><b>Softmax and the like cost little room, but the plain case must wait for them.</b> They take {p[0]["oddmm"]:.1f} / {p[1]["oddmm"]:.1f} mm<sup>2</sup>. In the plain case the sum over 2,048 words must be finished before anything can be divided by it. That takes most of the $3 by which it rose from $139. The sizes come from <a href="https://arxiv.org/abs/2604.23647">circuits designed at 28 nm</a>, computed and not measured.</p>
<p><b>What this rests on.</b> A wire between chips that carries 20 Gb a second was <a href="https://research.nvidia.com/publication/2013-12_054-pjb-20-gbs-ground-referenced-single-ended-short-reach-serial-link-28-nm">shown at 28 nm</a> over 4.5 mm of ordinary board; we read that as the rate of each wire and take half in the plain case. Its area is our guess. On December 31, 2026 the same timetable went onto flash, DDR5, HBM and the goal at 18 TB a second. Kimi K3 followed later the same day. The tables for V3 still have the older guess.</p>
<h3 id="eight">Do numbers of 8 bits make the multipliers cheaper?</h3>
<p><b>Barely: about $1 of {d([now[1]])}.</b> The large part is looking through the conversation, {sum(parts(0)[1:])/sum(parts(0))*100:.0f}% of the multiplying, and that is not the part that DeepSeek runs in 8 bits. Good / plain, 250 words, calculated.</p>
"""+head('Numbers that go in','Multipliers, mm<sup>2</sup>','Wires between chips, mm<sup>2</sup>','Whole memory')+''.join(row(n,' / '.join(f'{x["m"]:.0f}' for x in q_),' / '.join(f'{x["pin"]+x["own"]:.0f}' for x in q_),d([x['cost'] for x in q_])) for n,q_ in E8)+END+f"""
<ul>
<li><b>It is true that V3 was trained in 8 bits.</b> <a href="https://arxiv.org/html/2412.19437">Its report</a> says that most of the matrix work takes 8-bit floating numbers in, and gives out 16 or 32 bits. But the parts that attend to earlier words, choose experts and give the answer stayed at higher precision. This is about training. The file of V3.2 is set up the same way.</li>
<li><b>Floating numbers of 8 bits are not small.</b> Such a multiplier needs <a href="https://arxiv.org/abs/2303.17951">1.5 to 2.8 times the gates</a> of one for whole numbers, by how wide the sums are. That was counted, not built. With wide sums the good case gets dearer.</li>
<li><b>Quality.</b> <a href="https://huggingface.co/nvidia/DeepSeek-V3.2-NVFP4">A published test</a> put both weights and inputs of V3.2 at 4 bits: 79.9% and not 80.2% on MMLU Pro, 83.5 and not 84.9 on GPQA. We found no test of 3.6-bit weights together with 8-bit inputs. So that stays open.</li>
<li><b>Our own small test warns about whole numbers.</b> On Qwen3 with 0.6 and 1.7 billion weights, 8-bit whole numbers as inputs made the error (perplexity) 2.1% and 0.3% worse. Larger models may be different.</li>
<li><b>The last two rows are not measured by anyone we found:</b> 8 bits for the keys too, and attention that costs half as much.</li>
</ul>
<h3 id="atonce">Can many layers be drawn at once?</h3>
<p><b>Yes, as flash does it, and since our lines became longer it would save something: {d(c('half',128))} with {HL} layers, not {d(now)}.</b> We do not count it yet, for the reasons below. Holes through all layers need few drawings. But a cell around a hole takes 8 / 13 times the area of a crossing of two 20 nm lines, so many more layers are needed.</p>
"""+head('How the layers are made','Drawings at 4, 24, 128 layers','Layers at most: 8','16','32','128','Cheapest number of layers')+''.join(row(n,', '.join(str(expo(h,l)) for l in (4,24,128)),*[d(c(h,l)) for l in (8,16,32,128)],' / '.join(map(str,H_[i]))) for i,(n,h) in enumerate((('<b>Each layer drawn: our design</b>','drawn'),('Holes through all layers, as in flash','hole'),('Holes cut in two, two cells in each','half'))))+END+f"""
<ul>
<li><b>Flash does the same</b> with 96 to 332 layers, and by our count its cells are about as large as our holes. That is why it needs so many.</li>
<li><b>It needs many layers:</b> {HL}, with two cells in each hole and layer; <a href="https://link.springer.com/article/10.1007/s40820-025-02035-1">sixteen were shown</a> (2023), in rewritable cells; we know this from search extracts of a review, not from the paper. With 8 / 16 / 24 / 48 layers the plain case is {' / '.join(f"${layer(1,'half',lmax=l)['cost']+T.extra(1):,.0f}" for l in (8,16,24,48))}, so 24 layers would still lose to drawing each one.</li>
<li><b>The diode in the hole must be nearly as good as a flat one.</b> If a half-chosen cell leaks 1 in 3,000 and not 1 in 10,000, the plain case is {'$%.0f'%(layer(1,'half',lmax=96,nl=3e3)['cost']+T.extra(1))}; at 1 in 1,000 it is {'$%.0f'%(layer(1,'half',lmax=96,nl=1e3)['cost']+T.extra(1))}. The cells of those sixteen layers are reported to pass over 5,000 times more when chosen than when half-chosen, and cells in <a href="https://ieeexplore.ieee.org/document/10275130/">two layers</a> over 10,000 times. So such a ratio is not out of reach. But they are rewritable cells, and we could not read the current they give; a small one reads too slowly for us. For a cell written once in a hole we found no measurement.</li>
<li><b>Written-once cells in holes are not new.</b> <a href="https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10490562">Patents</a> describe them. They also say that the diode which forms by itself in the hole leaks. The table gives it the same diode as in flat layers, which is too kind.</li>
</ul>
<p><b>So our base keeps drawn layers for now.</b> Their cost, $150 / $400 a wafer for each, stays a guess until a maker names a price.</p>
<h3 id="readvolt">The reading voltage, side by side</h3>
"""+head('Reading voltage',*[f'{x:g} V' for x in VOLT])+row('All else good',*[f'<b>{d([x[0]])}</b>' if VOLT[i]==1 else d([x[0]]) for i,x in enumerate(v)])+row('All else plain',*[f'<b>{d([x[1]])}</b>' if VOLT[i]==1.5 else d([x[1]]) for i,x in enumerate(v)])+END+f"""
<p>Bold is our base. We found currents for such cells at 2 V, and none at 0.5 V.</p>
"""+__import__("ends").page()+__import__("rescore").page()+__import__("dense").page()+f"""<h3 id="film3">A film that breaks at 3 V and stands five years of reading at 1 V</h3>
<p><b>On paper: about {K_.thick(3.,1e-5):.1f} nm of silicon oxide. With plain assumptions it just holds, and then the reading voltage must be off whenever the cell is not read.</b> Calculated from published breakdown times of oxide. Nobody measured our cell.</p>
"""+head('Reading voltage','While it is read: 21 billion times 10 ns','Voltage on all the time for 5 years','Lowest writing voltage that is safe, just while read')+''.join(row(f'{v_:g} V',*[' / '.join(H__(K_.spare(3.,v_,e,t_)) for e in e2) for t_ in (K_.CHOSEN,K_.YEARS)],' / '.join(f'{K_.least(v_,e,K_.CHOSEN):.1f}' for e in e2)+' V') for v_ in VOLT)+END+f"""
<p class="note">Times longer than needed until 1 cell in 1,000 is wrong, good / plain, with writing at 3 V. Under 1 fails.</p>
<ul>
<li><b>What it rests on:</b> 1.8 nm of oxide broke after an hour at 3.3 V and after 2.6 days at 3.0 V (Wu and others, 1999; <a href="https://repository.lib.ncsu.edu/server/api/core/bitstreams/dda8e1e9-eb3d-408a-b57a-584ecdc8c30e/content">told in a thesis</a>, which we read in an extract). So time falls with voltage to the power of about 43. We take 44 / 30.</li>
<li><b>A check:</b> the same rule gives 6.4 V for 2.0 nm in 100 ns. <a href="https://patents.google.com/patent/US7746606B2/en">A patent</a> reports 5.9 V.</li>
<li><b>The weak point:</b> nobody measured at 1 V for years. We stretch the rule far below the voltages that were tested, and it may bend there.</li>
<li><b>So {d([sw[1]])} holds on two conditions:</b> reading at 1 V, and voltage off between reads. At 1.5 V, our plain case until now, the film would need 4.4 V to write, and we know no switch that small for it. Reading the plain case at 1 V costs the same {d([now[1]])}. Until a chip shows it, our base stays at {d(now)}.</li>
<li><b>So thin a film leaks even unbroken,</b> by our estimate 5 billionths of an ampere at 1 V, against 1 to 5 millionths through a broken one.</li>
</ul>
<h3 id="solved">Solved by drawing, or still to be measured?</h3>
"""+head('Cause, plain case','State','What it did or could do to the whole memory')+row('Multipliers that wait','<b>solved by the timetable</b>',f'{old[1]:.0f} to {p[1]["m"]:.0f} mm<sup>2</sup>; the costs it uncovered were larger: {d([OLD[1]])} to $139')+row('Lines that all move for each read, and a second switch for each line','<b>solved by drawing</b>',f'{d([133.97])} to {d([now[1]])}')+row('Cost of drawing each layer',f'<b>not solved</b>; holes would give {d([c("half",128)[1]])}, if {H_[2][1]} layers can be made and their diodes do not leak',f'{d([T.cost(1,"once",good=("DRAW",))])} if a maker draws a layer for $150')+''.join(row(n,t,d([x])) for n,t,x in (('Size of the switch at a line end','to be measured, on a chip',T.cost(1,'once',good=('DRV','SW','HV'))),('Cells half as large','to be measured, on a chip',T.cost(1,'once',cell=.5)),('Reading voltage and current','to be measured, on a chip',T.cost(1,'once',good=('VR','SENSE'))),('Numbers of 8 bits as inputs','to be measured, by a program',E8[3][1][1]['cost']),('The same for the keys too','to be measured, by a program',E8[4][1][1]['cost'])))+END+"""
<p>Each row is alone, all else plain. None is under $40.</p>
<h3 id="testchip">One test chip, on one page</h3>
<p><b>Why.</b> Five unknowns hold most of the plain case: how much a half-chosen cell leaks, how small a switch and a cell can be, how small a circuit can tell 0 from 1, and whether a film that breaks at 3 V stands years of reading at 1 V. One plain 28 nm chip of 1 mm<sup>2</sup> can show all five. The thin oxide of its smallest transistors is itself a film that can be broken through, so no special layer is needed. Nobody has drawn or ordered it.</p>
<div class="wide"><table style="min-width:44em">
<tr><th>Draw</th><th>Measure</th><th>Pass</th><th>Fail</th></tr>
<tr><td><b>1. Cells</b> of 6 sizes, 65,536 of each, with a circuit that picks one</td><td>voltage that breaks them in 1 and 10 millionths of a second; then current at 0.5, 1, 1.5 and 2 V</td><td>breaks at 3 to 4 V; at least 5 millionths of an ampere at 1 V, also in the small ones</td><td>under 1 millionth at 1.5 V</td></tr>
<tr><td><b>2. Switches</b> of 12 sizes, 0.05 to 1 um<sup>2</sup>: one, two in a row, thick oxide</td><td>leak while holding 3 to 8 V; current when on</td><td>one takes at most 0.16 um<sup>2</sup>, holds the voltage found in 1, and passes 50 millionths of an ampere; 0.08 is the best we can use</td><td>over 0.25 um<sup>2</sup></td></tr>
<tr><td><b>3. Unwritten cells</b>, the same kind</td><td>1 V held for 210 and 2,100 seconds at 25 and 85 degrees; 210 seconds equal 21 billion reads, five years</td><td>fewer than 1 in 1,000 changed after 210 seconds</td><td>more</td></tr>
<tr><td><b>4. 64 lines</b> on one shared circuit</td><td>write one line, read the 63 others. Then set a line, open its switch, and watch its voltage at 85 degrees</td><td>no cell changes; the line moves by less than 5% in 0.1 thousandths of a second</td><td>a whole line changes, or the line moves faster</td></tr>
<tr><td><b>5. 3,000 cells</b> with diodes on one line</td><td>one chosen cell against the sum of the leaks</td><td>at least 3 times the sum</td><td>less</td></tr>
<tr><td><b>6. Circuits that tell 0 from 1,</b> in 4 sizes from 6 to 48 um<sup>2</sup>, each on a line with 3,000 cells</td><td>the smallest current and the smallest step each can tell, and the time it needs</td><td>1 millionth of an ampere and 0.1 V in 26 ns with at most 24 um<sup>2</sup></td><td>slower, or larger</td></tr>
<tr><td><b>7. Film switches,</b> laid on top of the finished chip, or on a bare wafer: gate 0.05 to 0.2 um long, set 0, 0.05 or 0.1 um away from the drain</td><td>leak while holding 3 to 8 V, a million times; current when on; the same after an hour at 85 degrees</td><td>at most 0.5 um<sup>2</sup> for a line, holds the voltage found in 1, and passes 50 millionths of an ampere; 0.05 is the best we can use</td><td>over 1 um<sup>2</sup>, or breaks</td></tr>
</table></div>
<p><b>Order,</b> by <a href="#measure">how much each moves the cost</a>: 6, 2, 1, then 5, 3, 4. If 3 fails at the voltage of 1, the small switch is of no use, and the rest matters less. <b>7 decides about the cheaper designs as a whole:</b> <a href="#rescore">all of them</a> move the switches into a film. The plant that makes the plain chip does not lay such a film, so 7 needs a laboratory that does. We found no public price, and it is not in the sums below.</p>
<div class="wide"><table style="min-width:40em">
<tr><th>What it costs</th><th>Public price</th><th>Note</th></tr>
<tr><td>The chip, 1 mm<sup>2</sup></td><td>&euro;9,169</td><td><a href="https://europractice-ic.com/schedules-prices-2027">2027 list</a>, buyer outside the EU; &euro;7,969 inside. Number of chips not stated</td></tr>
<tr><td>Ten packages with 100 leads</td><td>&euro;3,020, up to &euro;3,695 with small pads</td><td><a href="https://europractice-ic.com/services/packaging/asic-packaging/">list</a>: &euro;520 once and &euro;250 each. Not needed if bare chips are measured with needles</td></tr>
<tr><td>A needle station, 40 hours</td><td>$680 to $1,360</td><td>$17 to $34 an hour, 2024, one university laboratory. <a href="https://nanotech.osu.edu/user-fees">Another</a> asks $248 a visit from companies. The 40 hours are our guess</td></tr>
<tr><td>Measuring instruments, if there are none</td><td>$40,550 to $66,560 used</td><td>an analyzer at $15,600 to $41,610 and a pulse unit at $24,950, asking prices</td></tr>
<tr><td>Design programs</td><td>not public</td><td>the list is for members. Often a university has them already</td></tr>
<tr><td>Wages</td><td>not counted</td><td></td></tr>
<tr><td><b>Sum, where instruments and programs exist</b></td><td><b>&euro;12,189 to &euro;12,864, and $680 to $1,360</b></td><td></td></tr>
<tr><td><b>Sum, if instruments are bought used</b></td><td><b>the same and $40,550 to $66,560</b></td><td>programs and wages still missing</td></tr>
</table></div>
<ul>
<li><b>It cannot show</b> stacked layers, crossings of 20 nm lines, a diode made between metal layers, or what a maker asks for drawing a layer. And transistor oxide is not our film. A pass means that the idea holds at this size, not that our memory works.</li>
<li><b>The &euro;8,715 chip,</b> 130 nm with one layer of resistance cells, can show the shared circuit, mending, and reading currents of resistance cells. It cannot show the size of a 28 nm switch or our written-once film.</li>
</ul>
"""
if __name__=='__main__':
    for e in e2:
        ww,ws,wa=parts(e); print(('good','plain')[e],'work of a pass, 1e9:',[round(x/1e9) for x in (ww,ws,wa)],'pass ms',round(pas(e)*1e3,2),'today',round(T.cost(e,'once'),1),'mult mm2',round(T.V.work(e,W)),'busy assumed',I.UT[e])
        for way in ('one','two'):
            for p in (None,16,64): 
                r=plan(e,way,pins=p); print('  ',way,p,r and {k:(round(v*1e6) if k in('tw','ts','ta','O','link') else round(v,2)) for k,v in r.items() if k not in('x','Tp','odd')})
        print('   whole experts, busiest over average',[(c,k,round(whole(e,c,k,600),2)) for c in (3,12) for k in (0,26,77,256)])
        for how in ('drawn','hole','half'):
            print('  ',how,[(lm,nl,(lambda x:(round(x['cost'],1),x['L'],round(x['area'])))(layer(e,how,lmax=lm,nl=nl))) for lm in (16,32,64,128,200) for nl in ((None,) if how=='drawn' else (1e3,None))])
    p=[plan(e) for e in e2]; got=dict(busy=[round(x['m']/T.V.work(e,W),3) for e,x in zip(e2,p)],link=[round(x['pin']+x['own']+x['oddmm'],1) for x in p],peak=[round(x['Tp']/x['tw'],2) for x in p]); print('for ten.TABLE',got)
    assert all(abs(a-b)<=.01*b for k in got for a,b in zip(got[k],T.TABLE[k])),'ten.TABLE is old'
    print('plan',[round(x['cost'],1) for x in p],'ten',[round(T.cost(e,'once'),1) for e in e2])
