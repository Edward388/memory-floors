#!/usr/bin/env python3
"""A third chip: ideas that remove a piece of the cost instead of shrinking it. First part: does an idea hit a wall of physics or counting? CALCULATED, NEVER BUILT."""
import math,sys
import ten as T,endgame as E,ruler as R,busy
BITS=E.N*E.CODE; W=250.; e2=(0,1); Y5=5*365.25*86400
RATE=[E.PERWORD[e]*W*8 for e in e2]            # bits a second that must be read
def walls():
    o={}; lam=.4e-6
    o['GB']=R.D32['gb']; o['Tbit/s']=[x/1e12 for x in RATE]; o['share of all weights read for a word']=[E.PERWORD[e]/R.D32['gb'] if E.PERWORD[e]<1e6 else E.PERWORD[e]/(R.D32['gb']*1e9) for e in e2]
    o['bits read at once at 26 ns']=[x*26e-9 for x in RATE]
    # light, one fixed sensor for all pages: modes between medium A and sensor S at distance d are A S/(lam d)^2; d is at least sqrt(A)
    o['light: least sensor, m2, if the medium stays still and nothing else carries the address']=BITS*lam**2
    o['light, thick hologram: least volume, cm3']=BITS*lam**3*1e6
    pages=BITS/(RATE[0]*1e-6); o['hologram: pages at 1 us each']=pages; eta=(20/pages)**2; o['hologram: light that comes back (M number 20), one spot']=eta; o['hologram: W of laser at 1,000 photons a bit, 100 spots']=RATE[0]*1000*4.97e-19/((20/(pages/100))**2)
    # beam of electrons: reduced brightness of a cold field emitter 1e8 A/m2/sr/V, 1 kV, 10 mrad, 20 nm
    i=1e8*1000*math.pi*(10e-9)**2*math.pi*.01**2; o['beam: nA in a 20 nm spot']=i*1e9; n=1000/(i/1.602e-19); o['beam: ns for 1,000 electrons']=n*1e9; o['beam: beams needed']=RATE[0]*n
    # weights from a rule: with seeds of k bits at most 2^k models
    o['rule: bits saved for weights without pattern']=0
    # wafer as one machine
    o['wafer: $ of the base alone, 28 nm']=3000; o['wafer: mm2 for one layer of 20 nm lines']=BITS*E.FLAT*1e-6
    # conversation recomputed for each word: 128k words, all weights that are read
    o['no conversation memory: multiplications a second, times today']=E.PERWORD[0] and 131072
    # delay line: one wire, light in fibre 2e8 m/s, 40 Gb/s
    o['delay line: km of fibre']=BITS/40e9*2e8/1e3
    # tape or disc that moves: 1 head 2 Gb/s
    o['moving: heads at 2 Gb/s']=RATE[0]/2e9
    # pulled threads: a wire of radius r in hot glass breaks up in about eta r/gamma
    o['pulled threads: ms before a 20 nm wire breaks up in glass at 1e5 Pa s']=1e5*1e-8/.3*1e3
    # edges of films as lines: film area for a square of edge, 50 um deep, 40 nm each
    o['edges of films: m2 of film for the two edges of 64 layers']=2*64*BITS*E.FLAT*1e-12/64*50e-6/40e-9
    # printing by chance: names
    o['names by chance: coarse wires for 400 lines']=4.8*math.log2(400)
    return o
def rep():
    """how often a line must wake, five years"""
    a=W*Y5; return dict(always=a,expert=[a*E.PERWORD[e]/(R.D32['gb']*1e9) for e in e2])
# --- the wave chip: no line is drawn, named or switched. Each line wakes the next. (good, plain, worst)
import dense as DN,design1 as X1
P=dict(LAYER=(3000/52,2*3500/52,4*3500/52),       # $ a wafer for a layer of lines that sort themselves: 1 / 2 / 4 average steps of a 28 nm plant, E. Exposed twice: 173 / 269
 CHAIN=(.2,.5,1.),                               # um of film at the end of each line, E
 DEAD=(.01,.05,.10),                             # share of lines that are skipped, E
 SNAP=(1.,3.,6.),                                # um2 of silicon that takes over a level the film has already made large, E; the circuit it replaces takes 5.7 / 24
 SWING=(.1,.3,.6),                               # V a line must move until the film decides: six times the spread of its threshold. S2: spread under .03 V for one film (a review, search extract)
 STEP=(1.,5.,10.),                               # ns for a line to wake the next, E
 COPY=(1.,4.,8.))                                # copies of the 4% read for every word, so that no film fires more often than shown. S2: 1e11 firings (review); good: 1e12, E
S=8; TAP=64                                      # lines that share one taker; lines between two places where a wave can start
A4=12.5/303                                      # share of the weights read for every word
def wave(e,tab,v=None,w=W,bits=1.):
    """v: {name: value}; else the values of this end. bits: times the bits of today"""
    x=lambda n:v[n] if v and n in v else P[n][e]; rb=E.PERWORD[e]*w*8*E.CODE*bits; mult=T.V.work(e,w)*(.5,.6)[e]*tab['busy'][e]+tab['link'][e]; mend=rb/E.CODE/8e9*E.MEND; best=None; N_=BITS*bits
    for l in T.layers(E.LMAX[e],lambda:best,(4,8,12,16,24,32,48,64,96)):
        for k in (256,512,1024,1536,2048,2560,4096):
            t=E.TAU[e]+k*E.CC[e]*x('SWING')/E.ION[e]+.19*T.RL[e]*E.CC[e]*k*k+x('STEP')*1e-9
            if k>T.DIODE[e]/3 or E.ION[e]*T.RL[e]*k/2*k/S>T.SAG*E.VR[e]*k/8: continue
            n_=N_*(1+A4*(x('COPY')-1)); cells=n_*E.FLAT*1e-6/l*(1+x('CHAIN')/(k*.04))**2/(1-x('DEAD'))**2; c=max(rb*t*tab['peak'][e],n_/(k*S*l)); take=c*x('SNAP')*1e-6; start=n_/(k*TAP*l)*x('SNAP')*1e-6; circ=take+start+mult+mend; area=max(cells,circ); n=max(1,math.ceil(area/tab['die'][e]))
            y=.9*math.exp(-area/n*E.LOSS[e])*(1-E.YL[e])**l; q=lambda a,u:a*u/E.WAF/y; base=T.NODE['28'][1] if False else E.BASE; sh=n*(T.Q.WIRE[e]+T.M.TEST[e]*T.H.QUICK+T.MATE(e))+T.H.BIG[e]+T.H.POWER[e]
            o=dict(cost=q(area,base)+q(area,(l+1)*x('LAYER'))+sh+T.extra(e,w),base=q(area,base),layers=q(area,(l+1)*x('LAYER')),shell=sh,talk=T.extra(e,w),L=l,k=k,n=n,area=area,cells=cells,take=take+start,mult=mult,mend=mend,t=t*1e9)
            if best is None or o['cost']<best['cost']*(1-1e-9) or (o['cost']<=best['cost']*(1+1e-9) and o['k']<best['k']): best=o
    return best
# --- shaken 10,000 times like the rest. Ranges fixed in docs/third_chip.md before the run
import random
from concurrent.futures import ProcessPoolExecutor
from ends import put
SH,RS=DN.SH,DN.RS; N=RS.N
OWN={'layers that sort themselves':('LAYER',),'film at line ends':('CHAIN','STEP'),'lines that are skipped':('DEAD',),'the film decides':('SNAP','SWING'),'how often the film can fire':('COPY',)}
def price(tab,u,bits=1.):
    """plain case with every unknown number moved; u: {group: 0 to 1}"""
    by={}; t=dict(tab); w=1.
    for k,v in SH.sets('B').items():
        for o,n,a,b in v:
            if n=='NODE': w=SH.at(u[k],a,b,'log'); continue
            if n=='busy': r=T.V.work(0,W)/T.V.work(1,W); t[n]=(tab[n][0],SH.at(u[k],tab[n][0]*r,tab[n][1]*1.5,'log')); continue
            if n=='link': t[n]=(tab[n][0],SH.at(u[k],tab[n][0],tab[n][1]*2,'log')); continue
            by.setdefault(o,{})[n]=(getattr(o,n)[0],SH.at(u[k],a,b,'log'))
    by.setdefault(E,{})['BASE']=E.BASE*w; mm=SH.at(u['4-bit multipliers'],.5,1.,'log')/.6; t['busy']=(t['busy'][0],t['busy'][1]*mm); by.setdefault(T,{})['TABLE']=t
    v={n:SH.at(u[g],P[n][0],P[n][2],'log') for g,ns in OWN.items() for n in ns}; c=[put(o,**d) for o,d in by.items()]
    for q in c: q.__enter__()
    try: return wave(1,t,v,bits=bits)['cost']
    finally:
        for q in reversed(c): q.__exit__(None,None,None)
def draws(n=N):
    d=DN.draws(n); r=random.Random(RS.SEED+7)
    for u in d: u.update({k:r.random() for k in OWN})
    return d
def chunk(a): return [price(a[0],u,a[2]) for u in a[1]]
CASES=(('wave',{},1.),('the film wears out after 1e10 firings',{'how often the film can fire':'X'},1.),('layers cost as much as drawn ones',{'layers that sort themselves':1.},1.),('spread of the film at its worst',{'the film decides':1.},1.),('one in ten lines skipped',{'lines that are skipped':1.},1.),('wave, half the bits',{},.5))
def first(c): return f'first 200 draws together {sum(c[:200]):.3f}'
def again():
    """the first 200 of the same 10,000 draws once more, for each case"""
    tab=DN.table(X1.AIM)[0]; d=draws(N)[:200]; o={}
    with ProcessPoolExecutor(8) as p:
        for nm,hold,b in CASES:
            if 'X' in hold.values(): continue
            dd=[{**u,**hold} for u in d]; c=[0.]*200
            for j,q in enumerate(p.map(chunk,[(tab,dd[j::8],b) for j in range(8)])): c[j::8]=q
            o[nm]=first(c)
    return o
def main(n=N):
    tab=DN.table(X1.AIM)[0]; d=draws(n)
    with put(T,TABLE=tab): g=[wave(e,tab) for e in e2]; h=[wave(e,tab,bits=.5)['cost'] for e in e2]
    with ProcessPoolExecutor(8) as p:
        for nm,hold,b in CASES:
            if 'X' in hold.values(): print(f'{nm} | no design: 64 lines to a taker need {rep()["expert"][1]*64:.1e} firings, 8 lines {rep()["expert"][1]*8:.1e}'); continue
            dd=[{**u,**hold} for u in d]; c=[0.]*n
            for j,q in enumerate(p.map(chunk,[(tab,dd[j::16],b) for j in range(16)])): c[j::16]=q
            s=RS.sums(c,(11,40,1123)); print(f'{nm} | good {(h if b<1 else [x["cost"] for x in g])[0]:.1f} plain {(h if b<1 else [x["cost"] for x in g])[1]:.1f} |',' '.join(f'{k} {v:.4g}' for k,v in s.items()),'|',first(c),flush=True)
            if nm=='wave': print('   ',' | '.join(f'{k} {t:.0%}' for t,k in sorted(((SH.tie([u[k] for u in d],c),k) for k in d[0]),reverse=True)[:6]))
    for e in e2: print(('good','plain')[e],{k:(round(v,1) if isinstance(v,float) else v) for k,v in g[e].items()})
# --- the page
IDEAS=(('drawing, line ends','Lines that sort themselves and get names afterwards','became the next one','400 lines need about 42 coarse wires to tell them apart, and those take the room'),
('<b>drawing, line ends, names</b>','<b>No names and no switches: a line that is on wakes the next</b>','<b>2 lines at a time, not 64</b>','a line that is on holds its neighbours back, so long waves stop. Turned around it became the chip above: lines draw lots'),
('drawing','Pull a thick rod into threads','closed','a 20 nm metal thread in molten glass breaks into drops in about 3 thousandths of a second'),
('drawing','Use the edges of stacked films as lines','closed','takes about 10 m<sup>2</sup> of film'),
('drawing each layer','Draw once and let the pattern grow upward','closed','crossing lines must go into deep holes, and our design with holes costs $29 / $76'),
('all lines','Read a printed plate with an electron beam','wall','10 billionths of an ampere fit into a 20 nm spot: 521,000 beams'),
('stacking','One layer on a long film, rolled up','closed','our film costs $8.9 / $671 at 20 words a second, and its lines are too slow for 250'),
('drawing each layer','Everything in one deep hole','closed','the same, $29 / $76'),
('layers, lines','Press a thick hologram','closed','it fits into 0.16 cm<sup>3</sup>, but 80,000 pages on top of each other leave so little light that the laser needs 26 W; others tried to sell such discs'),
('<b>bits we keep</b>','<b>Make weights from a rule, keep just what differs</b>','closed for trained models','<a href="#seeds">at most a quarter of a bit for each weight can be won</a>, $1.7 / $2.8'),
('line ends','Each line rings at its own pitch','wall','our lines are resistors and do not ring'),
('lines in a layer','A layer without lines, place told by time','closed','gives one bit at a time; we need 930,000 at once'),
('0-or-1 circuit','Light up a page and use a camera','wall','a plate and a camera that stand still need a camera of 0.41 m<sup>2</sup>'),
('<b>0-or-1 circuit</b>','<b>A film at the end of the line snaps on by itself</b>','closed','both directions then need such films, and moving whole lines for every bit takes too much electricity'),
('0-or-1 circuit','Add the currents of many cells','closed','the answer is not exact; many do it already'),
('multipliers','Keep products and let cells pick one','closed','a mix of known parts, as far as we know; we did not search'),
('multipliers','Currents do the adding','closed','not exact, as above'),
('multipliers','Multiply by the length of a pulse','closed','16 bits take 65,536 beats'),
('silicon base','Film circuits on glass do everything','closed','film transistors are slow and large; our glass plate lost already'),
('cutting, package, wires between chips','One wafer is one machine','closed','the base alone costs $3,000; we need 66 / 255 mm<sup>2</sup>'),
('cutting','Scatter thousands of chips like dust','closed','each needs power and a way to talk'),
('package','Bare chips on a board','closed','counted before, no gain'),
('test','The chip tests itself when it starts','in use','what is left of plant tests is $0.3 / $1'),
('conversation','Work out the past again for each word','wall','131,000 times the multiplications for a long chat'),
('conversation','Just keep adding, in cells written once','closed','without rest it fills the room of a whole model in about 9 hours'),
('mending','Pick numbers that fit the dead cells','closed','saves $1'),
('lines','Let bits run through one long line','wall','13 million km of glass fibre'),
('lines','A disc or tape that moves','wall','16,000 heads'),
('diode','One film is memory and diode','closed','half-chosen cells leak too much'),
('layers','All 3.6 bits in one cell','closed','<a href="#dense">more states cost more in the plain case</a>'),
('writing','Print the contents in the plant','closed','$33 / $167 for a million machines'))
def told():
    import pathlib; o={}
    for l in (pathlib.Path(__file__).resolve().parent.parent/'results/third.txt').read_text().splitlines():
        p=l.split(' | ')
        if len(p)<3 or l[0]==' ' or not p[1].startswith('good'): continue
        q=p[1].split(); w=p[2].split(); o[p[0]]={**{w[i]:float(w[i+1]) for i in range(0,len(w)-1,2)},'case':(float(q[1]),float(q[3]))}
    return o
NM={'wave':'The wave chip','layers cost as much as drawn ones':'A layer costs as much as a drawn one','spread of the film at its worst':'Thresholds of the film are spread widely','one in ten lines skipped':'One line in ten is skipped','wave, half the bits':'Half the bits, if the rule works (not shown)'}
def page():
    import lots1; H_,R_,END=T.F.head,T.F.row,T.F.END      # lots1 reads this file, so it is read here and not at the top
    return lots1.block()+f"""<h3 id="ideas">31 ideas that remove a piece, and what closed them</h3>
<p>We started from the pieces of the cost and asked of each what would happen without it. Then four questions: is there a wall of physics or of counting, does it reach 250 words a second, does it stay without DRAM, and can it get under $11?</p>
"""+H_('','Removes','Idea','Result','Why')+''.join(R_(str(i+1),*x) for i,x in enumerate(IDEAS))+END
if __name__=='__main__':
    for k,v in walls().items(): print(k,':',[float('%.3g'%x) for x in v] if isinstance(v,list) else float('%.3g'%v))
    print('reads of a cell in five years',rep())
    import pathlib
    if 'check' in sys.argv: sys.exit()
    if 'again' in sys.argv:
        R_=(pathlib.Path(__file__).resolve().parent.parent/'results/third.txt').read_text(); a=again(); bad=[k for k,v in a.items() if not any(l.startswith(k+' |') and l.endswith(v) for l in R_.splitlines())]; print('ok' if not bad else 'OFF '+', '.join(bad)); sys.exit(bool(bad))
    main()
