#!/usr/bin/env python3
"""Drawing lots in one direction only, with five years of electricity, beside the target of Design 1.0 with the same electricity.
Rows: lines that sort themselves, T of them behind one real switch, found by lots (measure/wave/lots_t.c, results/lots_time.txt). Columns: printed lines and film switches, as in the target.
Rules and pass line: docs/wave_sim.md, sections 8 and 9, committed before the run. usage: lots1.py [again|svg]"""
import sys,math,json,random,functools
import lots as L,third as H,endgame as E,ten as T,dense as DN,design1 as X1,own as O
from concurrent.futures import ProcessPoolExecutor
from ends import put
RS,SH=H.RS,H.SH; e2=(0,1); W=250.; N=RS.N; V0=4; SG=.1
TS=(2,4,8); WID=(.02,.04,.06); G=(.15,.25,.35); KWH=(*O.HOME,.60); SLOT=.5/(W*61)          # half of the time of one layer for one word is free for reading an expert
BUSY=sum(O.WORDS)/O.R/86400; HOURS=5*8766*BUSY
@functools.lru_cache(None)
def table(f='lots_time.txt'):
    o={}
    for l in (L.R_/f).read_text().splitlines():
        if l[0]!='{': continue
        r=json.loads(l)
        if 'tau' not in r and r['v0']==V0 and r['sig']==SG and r['vh']==.5: o[r['T'],r['wid'],r['g'],r['v']]=(r['lines'],r['beats'],r['ns'])
    return o
def share(Tn,q,g,v,f='lots_time.txt'):
    """(living lines read, beats for each, ns for each); straight lines between simulated points"""
    o=table(f)
    def near(a,x):
        x=min(max(x,a[0]),a[-1]); i=next(i for i in range(len(a)-1) if x<=a[i+1]); w=(x-a[i])/(a[i+1]-a[i]); return ((a[i],1-w),(a[i+1],w))
    return [sum(a*b*c*o[Tn,q_,g_,v_][i] for q_,a in near(WID,q) for g_,b in near(G,g) for v_,c in near((1,1.5),v)) for i in range(3)]
def watts(o,e): return o['W']+T.part(e,sum(T.chat(e)[:2]),sum(T.chat(e)[2:]),'res')['W']+MUL[e]+O.X.net(e,o['n'],1,W)[0]
MUL=[O.X.ops(e,131072)*W*O.X.I.PJ*1e-12 for e in e2]
def full(e,k,kwh,lot=None):
    """the machine with electricity. lot: None for the target, else the numbers of the lots"""
    if lot is None: o=T.mach(e,'once',W,**k); w=watts(o,e); five=w/1e3*HOURS*kwh; return dict(o,all=o['cost']+T.extra(e,W)+five,watt=w,five=five)
    best=None; K=3000
    for Tn in TS:
        u,b,ns=share(Tn,lot['WID'],lot['G'],E.VR[e]); u*=1-lot['DEAD']; t=E.TAU[e]+K*E.CC[e]*E.DV[e]/E.ION[e]+.19*T.RL[e]*E.CC[e]*K*K
        groups=max(1,min(64,int(SLOT/Tn/(t+(ns*1e-9+(b-1)*t)/1))))            # column groups read while one row stays on; then an expert has read its T rows inside its time
        more=(ns*1e-9+30e-9+(b-1)*t)/groups; flat=E.FLAT*(1/u)*K/(K-L.NAME)*(1+lot['CHAIN']/(K*.04))
        with put(E,FLAT=flat,TAU=tuple(x+more for x in E.TAU),DRAW=tuple((x+lot['LAYER'])/2 for x in E.DRAW),DRV=tuple(x*(1+1/Tn)/2 if lot.get('film') else x/2+64*lot['SNAP']/Tn/2 for x in E.DRV)),put(T,FILM=tuple(x*(1+(1/Tn if lot.get('film') else 0))/2 for x in T.FILM)): o=T.mach(e,'once',W,**k)
        if o['cost']>9e3: continue
        rows=E.PERWORD[e]*W*8*E.CODE/(groups*K/64)*b; w=watts(o,e)+rows*K*E.CC[e]*(V0+.5)**2*2            # every draw moves one row from -W to the reading voltage and back
        five=w/1e3*HOURS*kwh; z=dict(o,all=o['cost']+T.extra(e,W)+five,watt=w,five=five,T=Tn,groups=groups,u=u,beats=b,more=more*1e9)
        if best is None or z['all']<best['all']: best=z
    return best or dict(all=9999.,watt=0.)
LOW=.4; VHOLD=.5; ONE=L.one
def both(e,tab,v=None):
    """lots in both directions (lots.py), shares and waiting from the simulation in time, lines resting at -0.4 V"""
    x=lambda n:v[n] if v and n in v else P[n][e]; f='lots_low.txt'; sh=lambda kind,Tn,s,g,V:share(Tn,x('WID'),x('G'),V,f)[:2]
    with put(L,share=sh,TS=(2,4,8),LIFT=0.,LINE=share(4,x('WID'),x('G'),E.VR[e],f)[2]*1e-9/1.5): o=ONE('lots',e,tab,v)
    if o['cost']>9e3: return dict(all=9999.)
    V=E.VR[e]; w=watts(T.mach(e,'once',W,film=True,mm=(.5,.6)[e]),e)+E.PERWORD[e]*W*8*E.CODE*(o['k']*E.CC[e])*(V+LOW)*(V+VHOLD+LOW)*share(8,x('WID'),x('G'),V,f)[1]; five=w/1e3*HOURS*x('KWH')
    return dict(o,all=o['cost']+five,watt=w,five=five)
REAL=(.9922,.9805)      # share of the lines a wave of 2 reads with a film of 3 V as uneven as measured, results/wave_real.txt
def waved(e,tab,v=None,two=False):
    """the short wave in both directions, 2 to 16 lines, thresholds spread 0.01 to 0.03 V, with electricity: each bit moves one crossing line from -0.35 V to the reading voltage"""
    x=lambda n:v[n] if v and n in v else P[n][e]
    with put(L,**(dict(TS=(2,),share=lambda *a:(REAL[1],1.)) if two else {})): o=ONE('wave',e,tab,v)
    if o['cost']>9e3: return dict(all=9999.)
    V=E.VR[e]; w=watts(T.mach(e,'once',W,film=True,mm=(.5,.6)[e]),e)+E.PERWORD[e]*W*8*E.CODE*(o['k']*E.CC[e])*(V+.35)*(V+VHOLD+.35); five=w/1e3*HOURS*x('KWH')
    return dict(o,all=o['cost']+five,watt=w,five=five)
OWN={'layers that sort themselves':('LAYER',),'film at line ends':('CHAIN',),'lines that are skipped':('DEAD',),'the switch of a block':('SNAP',),'width of firing':('WID',),'pull between lines':('G',),'price of electricity':('KWH',)}
P={**{k:H.P[k] for k in ('LAYER','CHAIN','DEAD','SNAP')},'WID':WID,'G':G,'KWH':KWH}
def price(lotted,tab,u):
    if lotted in ('wave','wave2'):
        with put(L,OWN={**L.OWN,'price of electricity':('KWH',)},P_={**H.P,'SIG':L.SIG,'G':L.G,'KWH':KWH},one=lambda kind,e,t,v:dict(cost=waved(e,t,v,lotted=='wave2')['all'])): return L.price('wave',tab,u)
    if lotted=='both':
        with put(L,OWN=BOTH,P_={**P,'STEP':H.P['STEP'],'SWING':H.P['SWING'],'COPY':H.P['COPY']},one=lambda kind,e,t,v:dict(cost=both(e,t,v)['all'])): return L.price('lots',tab,u)
    v={n:SH.at(u[g],P[n][0],P[n][2],'log') for g,ns in OWN.items() for n in ns}
    def cost(a,w,tab_,e=1,**o):
        k=RS.arg(a,e); k.update(o); k.pop('kind',0)
        with put(T,W0=w,TABLE=tab_): return full(e,k,v['KWH'],v if lotted else None)['all']
    if lotted=='film': v['film']=True
    with put(RS,cost=cost): return DN.price(X1.AIM,W,tab,u)
BOTH={**OWN,'the film decides':('SWING',),'film at line ends':('CHAIN','STEP'),'how often the film can fire':('COPY',)}
def draws(n=N):
    d=DN.draws(N)[:n]; a=random.Random(RS.SEED+7); b=random.Random(RS.SEED+9); c=random.Random(RS.SEED+10); z=[{k:a.random() for k in H.OWN} for _ in range(N)][:n]
    for u,q in zip(d,z): u.update({k:q[k] for k in H.OWN if k in q}); u.update({k:b.random() for k in BOTH if k not in q}); u['spread of thresholds']=c.random()
    return d
CASES=(('the target, with electricity',False,{}),('lots for the rows only, the switch of a block in film too','film',{}),('lots in both directions, lines resting at -0.4 V','both',{}),('lots for the rows only, with electricity',True,{}),('lots for the rows only, self-sorted layers as dear as printed ones at worst',True,{'layers that sort themselves':1.}),('lots for the rows only, one in ten lines dead',True,{'lines that are skipped':1.}),
 ('film switch, self-sorted layers at their dearest','film',{'layers that sort themselves':1.}),('film switch, one in ten lines dead','film',{'lines that are skipped':1.}),('film switch, lots at their widest','film',{'width of firing':1.,'pull between lines':1.}),('short wave in both directions, with electricity','wave',{}),('wave of 2 lines in both directions, film as uneven as measured','wave2',{}))      # these were added after the first run
def chunk(a): return [price(a[0],a[1],u) for u in a[2]]
def run(n,cases=None):
    tab=DN.table(X1.AIM)[0]; d=draws(n)
    with ProcessPoolExecutor(8) as p:
        for nm,l,hold in cases or CASES:
            c=[0.]*n
            for j,q in enumerate(p.map(chunk,[(l,tab,[{**u,**hold} for u in d[j::40]]) for j in range(40)])): c[j::40]=q
            yield nm,c,d
def ends():
    b,m,st=DN.split(X1.AIM); tab=DN.table(X1.AIM)[0]; o=[]
    for lotted in (False,True,'film'):
        for e in e2:
            with put(E,DRAW=tuple(x*y for x,y in zip(E.DRAW,st)),**m),put(T,W0=W,TABLE=tab):
                k=RS.arg(b,e); k.pop('kind',0); o.append(full(e,k,KWH[e],{**{n:P[n][e] for n in P},'film':lotted=='film'} if lotted else None))
    with put(T,TABLE=tab): o+=[both(e,tab) for e in e2]
    return o
def main():
    for nm,o in zip(('target good','target plain','rows good','rows plain','rows, film good','rows, film plain','both good','both plain'),ends()): print(nm,{a:(round(b,2) if isinstance(b,float) else b) for a,b in o.items() if a in ('all','five','watt','circ','store','shell','L','k','area','n','T','groups','u','beats','more','lines','cells')},flush=True)
    base=None
    for nm,c,d in run(N):
        s=RS.sums(c,(11,40,62,1123)); base=base or c; print(f'{nm} |',' '.join(f'{k} {v:.4g}' for k,v in s.items()),f'cheaper than the target {sum(x<y for x,y in zip(c,base))} |',H.first(c),flush=True)
        if c is base or nm in (CASES[1][0],CASES[2][0]): print('   ',' | '.join(f'{k} {t:.0%}' for t,k in sorted(((SH.tie([u[k] for u in d],c),k) for k in d[0]),reverse=True)[:7]))
def told():
    o={}
    for l in (L.R_/'lots1.txt').read_text().splitlines():
        q=l.split(' | ')
        if len(q)>2 and q[1].startswith('mid'): x=q[1].split(); o[q[0]]={x[i]:float(x[i+1]) for i in range(0,14,2)}
    return o
NM={'the target, with electricity':'The design we aimed at','lots for the rows only, the switch of a block in film too':'<b>Lots for one direction, all switches in film</b>','film switch, self-sorted layers at their dearest':'The same, if self-sorted lines cost as much as drawn ones','film switch, one in ten lines dead':'The same, one line in ten dead','film switch, lots at their widest':'The same, films that fire most unevenly','lots for the rows only, with electricity':'Lots for one direction, a silicon switch for each block','lots in both directions, lines resting at -0.4 V':'Lots for both directions','short wave in both directions, with electricity':'A wave of 2 to 16 lines, both directions, films more even than measured ones','wave of 2 lines in both directions, film as uneven as measured':'A wave of 2 lines, both directions, film of 3 V as uneven as measured'}
def cut():
    """one block drawing lots, seen from above"""
    I,M_,BL_,PA=X1.INK,X1.MUTE,X1.BLUE,X1.PALE; o=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 300" style="width:100%;min-width:600px;max-width:800px" role="img" aria-label="Four lines seen from above, all joined to one node through a film. One line has fired and carries the current; the others wait. Each line ends in cells that hold its name." font-family="inherit" font-size="13">']
    t=lambda x,y,s,c=I,a='start': o.append(f'<text x="{x}" y="{y}" fill="{c}" text-anchor="{a}">{s}</text>')
    o.append('<rect x="92" y="44" width="34" height="170" fill="#f6dfb0"/><rect x="26" y="44" width="48" height="170" rx="3" fill="#dfe3e8"/>'); t(50,124,'one',a='middle'); t(50,140,'node',a='middle'); t(109,34,'film',a='middle'); t(262,34,'weights',a='middle'); t(428,34,'name',a='middle')
    for i in range(4):
        y=66+i*42; c=BL_ if i==2 else '#b9534a' if i==3 else '#8fa3b8'
        o.append(f'<path d="M74 {y}H92" stroke="#8a8f98" stroke-width="2"/><path d="M126 {y}H470" stroke="{c}" stroke-width="{9 if i==2 else 6}"/>')
        for j in range(4):
            if (5,10,6,9)[i]>>j&1: o.append(f'<circle cx="{396+j*21}" cy="{y}" r="6" fill="{I}"/>')
    for x in [*range(150,380,36),*range(396,470,21)]: o.append(f'<path d="M{x} 46V212" stroke="#8fa3b8" stroke-width="1"/>')
    for y,a,b in ((78,'These wait','The node fell when the blue one fired'),(150,'This one fired','Its name says which weights these are'),(192,'A dead line never fires','Nobody has to know where it is')): t(490,y-3,a); t(490,y+13,b,M_)
    t(26,246,'The voltage of the node rises slowly until one film fires. Which one is chance; the name tells it afterwards.',M_); t(26,264,'If two fire together, more cells of the name are on than one name can have, and the block draws again.',M_); t(26,286,'Not to scale. 4 lines in a block; 16 cells for a name, 4 drawn.',M_); o.append('</svg>'); return ''.join(o)
def block():
    """the part of the page before the list of ideas"""
    import twice as TW
    u=told(); D_,pc=X1._D,X1._pc; H_,R_,END=T.F.head,T.F.row,T.F.END; a,f=u['the target, with electricity'],u['lots for the rows only, the switch of a block in film too']; worst=u['film switch, self-sorted layers at their dearest']; g=ends(); t=table(); z=[x for k,x in t.items() if k[0]==4]
    return f"""<h2 id="third">A third chip: lines draw lots</h2>
<p><b>Nobody we found has shown this running, in any size. On paper, with five years of electricity, it saves {D_(a['mid']-f['mid'])} on the design we aimed at: a middle of {D_(f['mid'])} against {D_(a['mid'])}, and {pc(f['u40'])} of 10,000 draws under $40 against {pc(a['u40'])}.</b> 9 of 10 land between {D_(f['lo'])} and {D_(f['hi'])}, the worst is {D_(f['worst'])}. The saving rests on one guess, the cost of lines that sort themselves. If they cost as much as drawn lines, it is gone: {D_(worst['mid'])}. We chose the ranges, they are not a probability, and a design that fails outright is not in them. DeepSeek V3.2, one person, 250 words a second, no DRAM. Our number stays $26 / $89. Written down on January 1, 2027.</p>
<p><b>What to know before the numbers</b> (January 1, 2027):</p>
<ul>
<li><b>Electricity.</b> With lots in both directions the chip draws {g[6]['watt']-g[0]['watt']:.0f} / {g[7]['watt']-g[1]['watt']:.0f} W more than the design we aimed at, good / plain. An earlier count of ours, with lines that rest at a lower level, said 72 / 140 W more, and that was not in its cost. Now it is in every cost below, and that version lost. With lots in one direction it is {g[4]['watt']-g[0]['watt']:.1f} / {g[5]['watt']-g[1]['watt']:.1f} W more.</li>
<li><b>Crossing lines are not simulated.</b> We simulated the lines that draw lots. Those that cross them have ordinary film switches here, and we took their behaviour from the design we aimed at.</li>
<li><b>Search for earlier work:</b> done on January 1, 2027, by web search, much of it read in extracts. Each part is known, and the names are at the end of this section. We did not see the whole. A search by a patent office would go further.</li>
</ul>
<p><b>Goals are judged on making alone. Electricity stands beside it,</b> for five years. The sums at the top of this section hold it. For one person who uses it about 10 minutes of work a day it is {' / '.join(D_(g[i]['five']) for i in (0,1))} in the design we aimed at. With it, that design falls from 5.5% under $40 to {pc(a['u40'])}.</p>
<h3 id="thirdpic">How it works</h3>
<div class="wide">{cut()}</div>
<ol>
<li>Lines in one direction sort themselves on the wafer. Nobody draws them one by one, and nobody knows where each one is. Lines in the other direction are printed and have ordinary film switches.</li>
<li>Four lines share one node, through a film that lets nothing through until its voltage passes a threshold. Then it snaps on.</li>
<li>The voltage of the node rises slowly. One film fires, by chance. The node falls at once, so the others stay off.</li>
<li>The line that fired is read. 16 of its cells hold its name, so we know afterwards which weights came. The next draw brings another line, until all have come.</li>
<li>A second film that leaks a little pulls every line back, so each is ready again after some millionths of a second.</li>
</ol>
<p><b>How to make it:</b> a plain 28 nm base with one layer of film switches; lines that sort themselves, 1 nm of oxide, a diode, printed crossing lines, again and again; a contact for every 4 lines and the two films over the line ends; cut and test; then write once. A line gets its name when it is written.</p>
<h3 id="thirdcost">What it costs, and what loses</h3>
"""+TW.RULER+H_('In 10,000 draws',*TW.COLS)+''.join(R_(n,*TW.cells('lots1|'+k,False)) for k,n in NM.items())+END+f"""
<ul>
<li><b>Good / plain, making alone:</b> {' / '.join(D_(g[i]['all']-g[i]['five']) for i in (4,5))}, against {' / '.join(D_(g[i]['all']-g[i]['five']) for i in (0,1))} for the design we aimed at. <b>With electricity:</b> {' / '.join(D_(g[i]['all']) for i in (4,5))}, against {' / '.join(D_(g[i]['all']) for i in (0,1))}. None of the 10,000 draws came under $11, which was our own test for a new principle.</li>
<li><b>Both directions by lot loses.</b> Every bit then moves a whole crossing line: {g[7]['watt']:.0f} W in the plain case, against {g[1]['watt']:.0f}. Waiting for the draws also needs more circuits.</li>
<li><b>A silicon switch for each block loses too.</b> With film switches, a line needs about 0.016 square micrometers of silicon. A silicon switch shared by four lines takes 0.75 for each.</li>
</ul>
<h3 id="thirdtime">Followed in time, by simulation</h3>
<p><b>It passed the lines we had written down before.</b> A film does not fire at one exact voltage. <a href="https://arxiv.org/abs/2010.10986">For one film</a> the chance was measured to go from low to high over 0.032 to 0.1 V, at 1.5 to 1.8 V. We put that in, with lines that pull each other and one in twenty dead.</p>
"""+H_('4 lines to a block','Needed','Simulated')+R_('Living lines that are read, ordinary film','over 99%','99.97% or more')+R_('Two fire together, ordinary film','under 5% of the draws','2.1% to 3.6%; noticed, and drawn again')+R_('Living lines that are read, uneven film','over 95%','98.4% or more')+R_('Time for a draw, with waiting','fits in 250 words a second',f'{min(x[2] for x in z):.0f} to {max(x[2] for x in z):.0f} billionths of a second; counted in the cost')+END+f"""
<ul>
<li><b>Does it need a film for 3 to 4 V?</b> Less than we had feared. To read at 1 V, a film of 2 V is enough: 99.9% of the lines come, and 5.7% of the draws must be repeated. To read at 1.5 V, take 3 V. Two films of 1.5 V on top of each other would do for 1 V, if they share the voltage evenly; we found no measurement of such a pair. Thicker film is the other way: <a href="https://www.nature.com/articles/s41598-024-57029-7">3.8 to 4.8 V at 44 nm</a> was measured (search extract).</li>
<li><b>Not simulated:</b> writing, where the films must hold back 3 to 4 V; films that age or drift; heat.</li>
<li><b>How often a film fires:</b> about 40 billion times in five years if the machine never stops, for weights that every word needs. <a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC10784450/">100 billion</a> and more were reported for some films (a review).</li>
</ul>
<h3 id="waveleft">What we drew before, and what is left of it</h3>
<p><b>A line that is on was to wake the next one, 64 in a row. As we drew it, that does not run; its middle of $45 on paper is withdrawn. A wave of 2 lines survives, at about the same cost as the lots.</b> We simulated both.</p>
<ul>
<li><b>The picture was wrong.</b> A line that is on holds its neighbours back. The wave moves if the clock also swings the other way.</li>
<li><b>Long waves need very even films.</b> With equal lines the wave passes 100. With thresholds that differ by 0.01 V it still can, in up to 99% of the tries, if each line pulls more on the next one than on the one behind and no line is dead. At 0.02 V half of the waves stop within 29 lines, at 0.03 V within 5. This is for films of 1.5 V; 181 of 320 cases have run, and films of 3 V are still running.</li>
<li><b>Waves of 8 or 16 lines</b> passed the line we had set, more than 70% of the lines read with films that differ by 0.03 V and one line in twenty dead, for a film of 3 V whose lines pull more on the next one: 86% to 94%. With a film of 1.5 V they did not.</li>
<li><b>With the unevenness that was measured,</b> 0.06 V and more, waves of 4 and longer fall to 81% and less. A wave of 2 lines with a film of 3 V still reads 98% to 99%. At three times that unevenness it reads 89%. The last row of the table is this wave.</li>
<li><b>Experts are called in no fixed order.</b> So a start is needed for every few lines and not for every 64. That takes most of the gain away.</li>
</ul>
<p>Turning the fault around gave the lots: if a line that is on holds back the others, let them all be ready and keep the one that wins.</p>
<p><b>What would show that it is wrong:</b> four lines, one film over their ends, one node. Raise the voltage a million times. If two lines fire together in more than one of twenty rounds, or one line never comes, or a line cannot be told by its name, the idea is dead. It could ride along on <a href="#testchip">the test chip</a>. We have not done it, and we have asked nobody.</p>
<p><b>Proved in Lean</b> (<code>lean/Wave.lean</code>), from named assumptions and not from physics: lines that carry their own names give back what was written, in whatever order they come; and if every name has the same number of cells on, two lines read together are always noticed.</p>
<p><b>Not ours:</b> switches that hold each other back through <a href="https://www.researchgate.net/publication/26625241_Winner-Take-All_Neural_Network_with_Massively_Optoelectronic_Interconnections">one shared resistor</a>; films that fire <a href="https://arxiv.org/abs/2010.10986">by chance</a>; wires whose <a href="https://www.freepatentsonline.com/6963077.html">names are found afterwards</a>. For the wave: <a href="https://patents.google.com/patent/US5177405">rows of lamps that scan themselves</a>, <a href="https://patents.google.com/patent/US4510417">plasma displays</a>, and a memory with <a href="https://patents.google.com/patent/US7495993">a chain of registers in place of its decoder</a>. In CCDs, bubbles and <a href="https://en.wikipedia.org/wiki/Racetrack_memory">racetracks</a> the data itself moves. <b>What differs here:</b> the data stays, a line is chosen by chance, and it says its own name. We did not see a memory that does this in what we searched on January 1, 2027.</p>
"""
if __name__=='__main__':
    if 'svg' in sys.argv: (L.R_.parent/'docs/third_lots.svg').write_text(cut().replace('font-family="inherit"','font-family="sans-serif"')+'\n'); sys.exit()
    if 'again' in sys.argv:
        R=(L.R_/'lots1.txt').read_text().splitlines(); bad=[nm for nm,c,d in run(200) if not any(l.startswith(nm+' |') and l.endswith(H.first(c)) for l in R)]; print('ok' if not bad else 'OFF '+', '.join(bad)); sys.exit(bool(bad))
    main()
