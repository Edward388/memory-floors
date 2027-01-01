#!/usr/bin/env python3
"""Take writing away from reading: contents printed in the plant, a writing machine outside, one circuit for many lines. 250 words, V3.2, multipliers, package, test, conversation included. CALCULATED, NEVER BUILT. (good end, plain end)
Floor term: circuits at the ends of lines, which count with the bits and not with the speed."""
import math
import ten as T
E=T.E; e2=(0,1); FIELD=858.; USED=.85          # K: mm2 of one exposure, 26 x 33; E: part of it that holds data
HV=T.SWITCH; DRV0=E.DRV
LOWDRV=(.13,.4); LOWSW=(.08,.2)                 # um2. S: a whole 28 nm SRAM cell of six transistors is 0.127; E: one such cell / three; two switches: two thirds of one / one and a half
SPARE=(.001,.005)                              # E: dead lines, their contents copied into cells that can be written
WAY={ # size of a cell um2, $ a wafer for the extra printed pattern of a layer, $ a master, $ a working copy, wafers a copy lasts
 'drawn, lines of 40 nm':dict(flat=4*.04**2,step=(50.,130.),master=(250e3,500e3),copy=(0.,0.),last=(1e9,1e9)),      # S: $250,000 for a data mask at 22 nm (patent, about 2011); plain: twice, E. step E: a third of a layer with lines
 'drawn, lines of 20 nm, 4 exposures':dict(flat=4*.02**2,step=(200.,520.),master=(4*250e3,4*500e3),copy=(0.,0.),last=(1e9,1e9)),      # E: pattern split over four masks
 'pressed, lines of 20 nm':dict(flat=4*.02**2,step=(40.,130.),master=(250e3,1e6),copy=(20e3,60e3),last=(2000,500))}    # S: a copy lasted 81 lots, about 2,000 wafers (Canon); rest E
class use:
    def __init__(s,**k): s.k=k
    def __enter__(s):
        s.o={}
        for n,v in s.k.items(): m=T if n in('SWITCH','DIODE') else E; s.o[n]=(m,getattr(m,n)); setattr(m,n,v)
    def __exit__(s,*a):
        for n,(m,v) in s.o.items(): setattr(m,n,v)
def conv(e,share=1): return T.extra(e,share=share)
def dead(e,share=1): return T.part(e,303.*SPARE[e],E.PERWORD[e]*T.W0/1e9*SPARE[e],share=share)['cost']
SH=(1,4,8,16,32,64)
def best(e,f): r=[(f(s),s) for s in SH]; return min(r,key=lambda z:z[0][0])
def chip(e,share,drv,sw,flat=None,draw=0.,**k):
    with use(DRV=drv,SWITCH=sw,FLAT=flat or E.FLAT,DRAW=tuple(a+b for a,b in zip(E.DRAW,draw if draw else (0,0)))): return T.mach(e,'once',share=share,**k)
def today(e,share=1): x=chip(e,share,DRV0,HV); c=conv(e,share); return x['cost']+c,x,c,0.
OUT=tuple(a+b for a,b in zip(HV,LOWDRV))       # E: writing machine outside: a switch lets its voltage in, a second keeps it off the small reading driver
def outside(e,share=1): x=chip(e,share,OUT,HV); c=conv(e,share); return x['cost']+c,x,c,0.
def masks(x,w): return math.ceil(T.BITS*WAY[w]['flat']*1e-6/(FIELD*USED))      # one large pattern for many layers, moved from step to step (offset printing); without it at least one for each layer
def printed(e,w,share=1,cs=None,**k):
    a=WAY[w]; x=chip(e,share,LOWDRV,LOWSW,a['flat'],a['step'],**k); c=conv(e,cs or share); sp=dead(e,cs or share); return x['cost']+c+sp,x,c,sp
def plates(e,w,x,q):
    """$ for one machine, when q have the same model"""
    a=WAY[w]; n=masks(x,w); waf=q*x['area']/E.WAF/.8; return (n*a['master'][e]+max(n,waf*n/max(1,n)/a['last'][e]*x['L'])*a['copy'][e])/q
D_='drawn, lines of 20 nm, 4 exposures'; P_='pressed, lines of 20 nm'; L_='drawn, lines of 40 nm'; Q3=(1e5,1e6,1e7)
ALLS=dict(lmax=(384,128),cell=.5,bare=True,mm=(.5,.6))
def rows():
    """name, [(value, share)] , way"""
    o=[('Before: written in the chip, a circuit for each line',[(today(e),1) for e in e2],None),('1. Contents pressed in the plant',[(printed(e,P_,1),1) for e in e2],P_),('1. The same, drawn with light in 4 exposures',[(printed(e,D_,1),1) for e in e2],D_),
     ('2. Writing machine outside the chip',[(outside(e,1),1) for e in e2],None),('3. 64 lines share one circuit: our design now',[(today(e,64),64) for e in e2],None),('2 and 3',[(outside(e,64),64) for e in e2],None),('1, pressed, and 3',[(printed(e,P_,64),64) for e in e2],P_)]
    return o
def even(e,share,ref):
    """machines of one model from which pressing beats ref; None if never"""
    v=printed(e,P_,share)
    for h in range(0,161):
        q=10**(4+h/40)
        if v[0]+plates(e,P_,v[1],q)<ref: return q
def page():
    row,head,END=T.F.row,T.F.head,T.F.END; d=T.d; r=rows(); t,p,dr,out,sh,_,ps=[[x[0] for x in a[1]] for a in r]; pl=[[plates(e,P_,p[e][1],q) for e in e2] for q in Q3]; n=masks(None,P_); m=WAY[P_]['master']; a=WAY[D_]; big=[printed(e,L_,1)[0] for e in e2]
    tot=lambda v,w,q:[v[e][0]+(plates(e,w,v[e][1],q) if w else 0) for e in e2]; ev=[even(e,1,t[e][0]) for e in e2]; es=[even(e,64,sh[e][0]) for e in e2]; say=lambda q:'never' if q is None else f'{q/1e6:.1f} million' if q>=1e6 else f'{round(q,-4):,.0f}'
    return f"""<h3 id="printed">What if the chip never has to write?</h3>
<p><b>Sharing circuits helps more than printing. With 64 lines to a circuit the written-once memory falls from {d([x[0] for x in t])} to {d([x[0] for x in sh])}. With contents pressed in the plant it costs {d(tot(p,P_,1e6))} at a million machines of one model.</b> Neither reaches $10 / $40. Good / plain assumptions, 250 words, multipliers, package, test and the conversation included. Calculated, not built.</p>
"""+head('Design','Each machine, no plates','Of it: circuits','Of it: conversation','With plates, 100,000 machines','1 million','10 million').replace('<table>','<table style="min-width:60em">')+'\n'.join(row(('<b>%s</b>' if i==4 else '%s')%nm,d([x[0][0] for x in v]),d([x[0][1]['circ'] for x in v]),d([x[0][2] for x in v]),*([d(tot([x[0] for x in v],w,q)) for q in Q3] if w else ['the same']*3)) for i,(nm,v,w) in enumerate(r))+END+f"""
<p><b>Others did this before us.</b></p>
<ul>
<li><b>Taalas</b> puts a language model of 8 billion weights into <a href="https://heise.de/-11185112">one chip of 815 mm<sup>2</sup></a> at 6 nm and reports about 17,000 words a second. Two metal layers are changed for each model, in about two months, as <a href="https://latent.space/wiki/taalas-ed78b912/">a wiki tells it</a>. By area alone V3.2 would take about 84 such chips. Its cost is not published. It is built for speed; ours is for one person and stacks the weights.</li>
<li><b>Mask memory in layers</b> is an old idea. A patent puts a diode at each crossing and a hole or no hole for each bit, and says that <a href="https://patents.google.com/patent/US9741448B2/en">one plate can serve many layers</a> if the wafer moves by one chip between prints. Each chip then has its layers in another order, and a small circuit sets that right. We use that. We found no product with many layers.</li>
</ul>
<p><b>1. Contents printed in the plant.</b></p>
<ul>
<li><b>The number of plates does not depend on the layers.</b> All bits must be on plates once: 2.6 trillion bits with 20 nm lines fill {n} plates of full size. We take ${m[0]/1e6:.2f} / {m[1]/1e6:.0f} million for each, from a patent's $250,000 for a plate at 22 nm; the plain end is our guess. So one model costs ${n*m[0]/1e6:.1f} / {n*m[1]/1e6:.0f} million in plates, which is {d(pl[0])} a machine at 100,000, {d(pl[1])} at a million, {d(pl[2])} at 10 million. Working copies wear out and are in it: one maker of such machines <a href="https://spectrum.ieee.org/nanoimprint-lithography">reports</a> up to 80 lots of 25 wafers for a copy. We take 2,000 / 500 wafers.</li>
<li><b>Do the plates cost less than the circuits they save?</b> Circuits fall from {d([x[1]['circ'] for x in t])} to {d([x[1]['circ'] for x in p])}, because reading needs low voltage. Each layer gets one more print. In sum pressing beats a circuit for each line from {say(ev[0])} / {say(ev[1])} machines of one model. Against shared circuits: {say(es[0])} / {say(es[1])}.</li>
<li><b>Light is the harder way.</b> Holes at random, 40 nm apart, need about 4 exposures a layer. With lines of 40 nm one is enough, but cells are 4 times larger and the memory costs {d(big)}.</li>
<li><b>A gain that is not money:</b> there is no thin film that reading could break. The doubt about 5 years of reading then falls on the diode alone.</li>
</ul>
<p><b>2. A writing machine outside.</b> It saves almost nothing: {d([x[0] for x in out])}. Each line still needs a switch that lets the high voltage in, and it must stand that voltage. Needles cannot touch hundreds of millions of lines.</p>
<p><b>3. Shared circuits.</b> One switch stays at each line. The line is set to its resting voltage through it and then left alone. Until January 1, 2027 we counted two. <a href="#lineend">Why one is enough</a>. Fewer than 2 in 1,000 lines are read at once, so lines seldom wait for each other.</p>
<p><b>A new model, when the contents are printed:</b> new plates for ${n*m[0]/1e6:.1f} / {n*m[1]/1e6:.0f} million, months in the plant, and a new board for {d([p[e][0]-p[e][2]-p[e][3] for e in e2])} plus its share of the plates. With cells written once it is a board and hours.</p>
<p><b>Cells printed wrong:</b> a fault on a plate is the same in each chip, so one list mends all; those bits are kept in cells that can be written. Single dead cells are mended by the 6% of extra bits. For dead lines we keep {SPARE[0]*100:.1f}% / {SPARE[1]*100:.1f}% of the data again in resistance cells, for less than $0.1 / {d([p[1][3]])}.</p>
<p><b>Weakest here:</b> the size of a switch, {HV[0]} / {HV[1]} um<sup>2</sup> for two, and the cost of a pressed plate. We found no public number for either.</p>
<p><b>The voltage for reading.</b> Good 1 V, plain 1.5 V. <a href="#readvolt">All voltages side by side are below.</a> A <a href="https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/7830697">patent</a> on such cells gives their current at 2 V; if ours need 2 V, the plain case is ${volt((1.,2.),1):.0f}, against ${sh[1][0]:.0f}. So with lines that rest the voltage hardly matters.</p>
"""
def volt(v,e):
    with use(VR=v): return today(e,64)[0]
if __name__=='__main__':
    print('pressing beats today / sharing from, machines of one model',[even(e,1,today(e)[0]) for e in e2],[even(e,64,today(e,64)[0]) for e in e2])
    for w in (P_,D_): print('every other saving and',w,[(round(v[0],1),[round(plates(e,w,v[1],q),2) for q in Q3]) for e in e2 for v in [min((printed(e,w,sh,**T.pick(ALLS,e)) for sh in (16,64)),key=lambda v:v[0])]])
    for n,f in [('today',today),('outside',outside)]+[(w,lambda e,s,w=w:printed(e,w,s)) for w in WAY]:
        print(n)
        for e in e2:
            for s in (1,None):
                v,sh=(f(e,1),1) if s else best(e,lambda s:f(e,s)); x=v[1]; print(f'  {("good","plain")[e]} share {sh}: ${v[0]:.1f} conversation {v[2]:.1f} spare {v[3]:.1f} | circ {x["circ"]:.1f} store {x["store"]:.1f} shell {x["shell"]:.1f} L{x["L"]} k{x["k"]:.0f} area {x["area"]:.0f} cells {x["cells"]:.0f} lines {x["lines"]:.0f} mult {x["mult"]:.0f} W {x["W"]:.0f}'+('' if n not in WAY else f' masks {masks(x,n)} plates at 1e5/1e6/1e7 '+' '.join(f'{plates(e,n,x,q):.2f}' for q in (1e5,1e6,1e7))))
    print('reading at 0.5 V, good; at 2 V, plain',volt((.5,1.5),0),volt((1.,2.),1))
    print('busy at once over lines there are',[(x:=today(e)[1])and (E.PERWORD[e]*T.W0*8*E.CODE*x['t'])/(T.BITS/x['k']*1.125) for e in e2])
