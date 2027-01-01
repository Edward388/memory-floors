#!/usr/bin/env python3
"""Circuits at the ends of lines, main goal: what design alone takes away, and what has to be measured. CALCULATED, NEVER BUILT. (good end, plain end)
Floor term changed: circuits that follow the number of bits."""
import math,contextlib
import ten as T, endgame as E
e2=(0,1); K='once'; M=lambda e,**k:T.mach(e,K,**k); C=lambda e,**k:T.cost(e,K,**k)
@contextlib.contextmanager
def put(o,**k):
    old={a:getattr(o,a) for a in k}; [setattr(o,a,b) for a,b in k.items()]
    try: yield
    finally: [setattr(o,a,b) for a,b in old.items()]
LIFT=lambda k:k/64/4                                              # every line of a field lifted for each read
TWO=dict(SWITCH=(.16,.5)); ONE=T.SWITCH
HALF=dict(SWING=(1.,1.),BACKW=(0.,0.),AGAIN=(0.,0.),DIODE=(1e5,1e4))      # lines rest at half the reading voltage, with the leak we had guessed
both=lambda f=C,**k:[f(e,**k) for e in e2]
def steps():
    """one design change after the other"""
    o=[]
    with put(T,**TWO,**HALF),put(E,REST=LIFT): o.append(both())
    with put(T,**TWO,**HALF): o.append(both())
    with put(T,**HALF): o.append(both())
    o.append(both()); return o
def alone():
    """each thing that must be measured, alone at the value of the good end, or at a stated value; plain case"""
    r={}
    for v in (.16,.12,.08,.04):
        with put(T,SWITCH=(.08,v)): r['sw',v]=C(1)
    for v in (1.,2.): 
        with put(E,VR=(1.,v)): r['vr',v]=C(1)
    with put(T,SWITCH=(.0001,.0001)): r['none']=C(1)
    for v in (.6,.4,.25):
        with put(T,FREE=v): r['free',v]=C(1)
    for v in (4.,16.):
        with put(T,RL=(3.,6.*v)): r['rl',v]=C(1)
    r['cell']=C(1,cell=.5); r['hv']=C(1,good=('HV',)); return r
# the floating line. S/E: leak of a switch that is off, A: 1 pA good, 10 pA plain at 85 C, E. WV: writing voltage; OFF: S, patent US6618295: lines not chosen stand 0.5 to 2 V from the chosen level
LEAK=(1e-12,1e-11); WV=(6.,8.); NEXT=.25       # NEXT, E: share of a line's capacitance that is to one neighbour
def floating(e):
    m=M(e); k=m['k']; c=k*E.CC[e]; v=E.VR[e]; drift=.05*v/2*c/LEAK[e]      # s until it has moved by 5% of half the reading voltage
    rb=E.PERWORD[e]*T.W0*8*E.CODE; lines=T.BITS/k*(1+1/8); turn=64*m['t']; fields=T.BITS/k/k; at=rb*m['t']*T.TABLE['peak'][e]
    return dict(k=k,pF=c*1e12,ms=drift*1e3,turn=turn*1e6,used=at/(lines/64),perfield=at/fields,fields=fields,sag=E.ION[e]*T.RL[e]*k/2/E.VR[e],
        wl=at/fields*E.ION[e]*T.RL[e]*k/8/E.VR[e],rc=.095*T.RL[e]*E.CC[e]*k*k*1e9,t=m['t']*1e9,
        half=k*E.ION[e]/T.DIODE[e]/E.ION[e],jump=NEXT*v/2,refresh=lines*.5e-15*9/(drift/2),rest=lines*LEAK[e]*v/2,lines=lines)
def halfwrite(e):
    """if lines not chosen stood at half the writing voltage, so that no switch sees more than half: current of the written half-chosen cells of one line, A, against what one switch passes, 50 uA"""
    return M(e)['k']/2*E.ION[e]*(WV[e]/2/E.VR[e])
def tripled():
    """each cell drawn by itself: 3l+1 drawings for l layers and not l+1"""
    o=[]
    for e in e2:
        l=M(e)['L']
        with put(E,DRAW=tuple(x*(3*l+1)/(l+1) for x in E.DRAW)): o.append(C(e))
    return o
def page():
    import leak as L,even as V,guesses as U,shake as SH
    row,head,END,d=T.F.row,T.F.head,T.F.END,T.d; s=steps(); a=alone(); f=[floating(e) for e in e2]; h=[halfwrite(e) for e in e2]; now=s[3]; was=(28.67,133.97); step_=((28.7,122.6),(23.9,95.4),(23.9,97.3),(26.1,87.8),(26.1,97.2)); sz=[L.sizes(e) for e in e2]; gnow,gl=U.table(); gc=U.count(gl); trip=tripled(); D=lambda v:d([v]); sp=[L.split(e,L.AT) for e in e2]; A=lambda i,v:f"{L.amp(i,v)*1e6:.1f}"; q=lambda i,v,a=None:f"{float(f'{L.ratio(i,v,a):.2g}'):,.0f}"
    hot=[L.least(1,heat=x)['c'] for x in (3.,10.)]; half=1080.; hg=(40.,70.); ev=V.SEEN
    with put(T,SWITCH=(.08,CELL28)): thin=C(1)
    return f"""<h3 id="lineend">Circuits at the ends of lines: what drawing solves, and what must be measured</h3>
<p><b>Without any test chip the plain case falls from {D(was[1])} to {D(step_[2][1])}, and the good one from {D(was[0])} to {D(step_[2][0])}. With <a href="#layercost">three guesses replaced by public numbers</a> they are {D(now[1])} and {D(now[0])}. The goal is still not reached: $40 and $10.</b> The rest of this part needs a chip that is measured. Main goal, 250 words a second, calculated, not built.</p>
"""+head('Solved by drawing','What changes','Whole memory, good / plain')+row('Before','every line has two switches; all lines move for each read',d(was))+row('1. Lines rest at half the reading voltage','just the chosen lines move. They are fed at their middle and can hold up to 4,096 / 3,333 cells, not 4,096 / 2,048',d(step_[0]))+row('2. One switch for each line, not two','a line that is not chosen is set through the same switch and then left alone',d(step_[1])+', with a leak we had guessed')+row('The leak as others measured it','with lines at half, a half-chosen cell passes far more than our guess',f'<b>${hg[0]:.0f} to ${hg[1]:.0f} / ${float(f"{half:.3g}"):,.0f}</b>')+row('<b>3. Lines rest at two voltages, not one</b>',f'a half-chosen cell gets {L.AT} V forward, and a resting cell a little backward. A diode passes almost nothing either way',d(step_[2]))+row('<b>4. The cost of a layer, from public numbers</b>','not a drawing change: our guess of $150 / $400 is gone',d(step_[3]))+row('<b>5. The circuit that tells 0 from 1, from public layouts</b>','not a drawing change: 5.7 / 24 um<sup>2</sup>, not 5 / 15',d(step_[4]))+row('<b>6. The time to tell 0 from 1, measured by others</b>','not a drawing change: 10 / 26 ns, not 10 / 50','<b>'+d(now)+'</b>')+END+f"""
<h3 id="halfleak">The leak of a half-chosen cell: our guess was wrong, and how the drawing gets around it</h3>
<p><b>We had guessed 1 in 10,000 for the plain case. Two measured curves say about 1 in 175 at 1.5 V.</b> The good case had 1 in 100,000; at 1 V they say 1 in 1,000 to 2,500. With lines at half the reading voltage the plain case would be ${float(f"{half:.3g}"):,.0f}, not $95.</p>
"""+head('Measured on silicon diodes about 0.15 um wide','Current at 1 V','At 1.5 V','At 2 V','Against half the voltage, 1 / 1.5 / 2 V','Against 0.3 V, 1 / 1.5 V')+''.join(row(n,*(A(i,v)+' uA' for v in (1.,1.5,2.)),' / '.join(q(i,v) for v in (1.,1.5,2.)),' / '.join(q(i,v,.3) for v in (1.,1.5))) for i,n in enumerate(('<a href="https://patents.google.com/patent/US7285464B2/en">US7285464</a>, figure 3, a diode','<a href="https://patents.google.com/patent/US7830697B2/en">US7830697</a>, figure 10, a cell after writing')))+END+f"""
<ul>
<li><b>How we read them.</b> The patents print curves, not numbers. A program read the curves off the drawings. The texts give no temperature and no count of cells.</li>
<li><b>Spread.</b> At 2 V, 8 written cells lie between 2 and 35 uA in <a href="https://patents.google.com/patent/US7706177B2/en">figure 6 of US7706177</a>, and 13 between 6 and 20 uA in figure 14 of US7830697. Cells not yet written pass thousands of times less. So few cells say nothing about one bad cell in a million. We found no spread of the leak at half voltage. In the plain case the chosen cell is a weak one, with a fifth of the current of the curve, while all others leak as the curve does.</li>
<li><b>The way around.</b> At 0.3 V the curves give 1 in {sp[0]['r']:,.0f} / {float(f"{sp[1]['r']:.2g}"):,.0f} for our weak cell. We count 1 in 100,000 / 10,000, because nobody measured them hot. The chosen line moves further, so reading takes more electricity. Resting cells leak backward, {sp[0]['rest']:.2f} / {sp[1]['rest']:.0f} W for the whole memory. In the plain case that leak moves a line by 0.05 V in {sp[1]['hold']*1e6:.1f} millionths of a second, so the circuits spend {T.AGAIN[1]*100:.0f}% of their time on setting lines again.</li>
<li><b>None of this is new.</b> <a href="https://patents.google.com/patent/US7177181">A resting voltage</a>, lines left floating in <a href="https://patents.google.com/patent/US6667900">reading</a> and <a href="https://patents.google.com/patent/US6462984">writing</a>, and <a href="https://patents.google.com/patent/US6618295B2/en">two resting voltages</a> are in old patents. We add what it does to the cost.</li>
</ul>
{PATENTS}<h3 id="even">Can the circuits work together? A program says yes, if the model is laid out in order</h3>
<p><b>In the plain case {f[1]['used']*100:.0f}% of the circuits at line ends would read at once, if each served 64 lines.</b> Setting lines again takes another {T.AGAIN[1]*100:.0f}%. We laid every matrix of DeepSeek V3.2 over all {f[1]['fields']:,.0f} fields and ran one pass through all 61 layers, step by step. A step ends when its slowest field is done.</p>
"""+head('How the model is laid out','Share of the circuits at work, plain case','Enough for 64 lines each?')+row('In order: each matrix goes over all fields, and the next begins where it ended',f"{ev['order']*100:.0f}%",'yes')+row('The same, and 1 piece in 100 sits on a dead line and is read from a spare',f"<b>{ev['dead']*100:.0f}%</b>",'<b>yes</b>')+row('By chance',f"{ev['chance']*100:.0f}%",'no')+END+f"""
<p>Sizes of the matrices are those of V3.2. Which experts are called was measured on DeepSeek-R1, not on V3.2, and is drawn by chance here. We still count with {T.FREE*100:.0f}%, less than the program found. {'So in our cost a circuit of the plain case serves 32 lines, not 64, and half as much work is enough.' if f[1]['used']+T.AGAIN[1]>T.FREE else 'The plain case needs '+format((f[1]['used']+T.AGAIN[1])*100,'.0f')+'%, so a circuit can serve 64 lines there too.'}</p>
<p><b>Tried, and lost.</b> Half the writing voltage on each side, so that a switch has to stand just half. Cells already written would then pass {h[0]*1e3:.0f} / {h[1]*1e3:.0f} thousandths of an ampere for each line, and one switch gives 0.05. A newer base does not help the plain case either, because these switches must stand the writing voltage and do not shrink.</p>
"""+head('What a chip must tell','What we assume, plain','If it is otherwise','Whole memory, plain')+row('<b>Current of a cell as small as ours</b>, 20 nm wide','1 uA at 1.5 V, a fifth of a measured cell with about 40 times our area',f'the resistance belongs to the broken spot: {L.smaller(1,1.5,1.)/sz[1][0][0]:.1f} times less<br><b>it belongs to the silicon: {L.smaller(1,1.5,1.)/sz[1][1][0]:.0f} times less</b>',f"{D(sz[1][0][1])}<br><b>{D(sz[1][1][1])}</b>")+row('Leak when the chip is hot','as in the curves','3 times more<br>10 times more',f"{D(hot[0])}<br>{D(hot[1])}")+row('Size of the one switch, which stands the writing voltage','0.25 um<sup>2</sup>','0.16 um<sup>2</sup><br>0.08 um<sup>2</sup>',f"{D(a['sw',.16])}<br>{D(a['sw',.08])}")+row('Resistance of a 20 nm line','6 ohm for each cell','4 times more',D(a['rl',4.]))+row('A film that breaks at 3 V and stands reading','not assumed','it works; a small switch is then enough',D(thin))+END+f"""
<p><b>So measure the current of a small cell before the rest, cold and hot.</b> If its resistance belongs to the silicon, the plain case is {D(sz[1][1][1])} and the good one {D(sz[0][1][1])}. Smaller switches bring at most ${now[1]-a["sw",.08]:.0f}. Even if the ends of lines took no room at all, the plain case would be {D(a['none'])}. So this part alone cannot reach $40.</p>
<p><b>On the size:</b> we found no measured size of a 28 nm transistor that stands 6 to 8 V. At a lower voltage small ones are known: a whole <a href="https://www.researchgate.net/publication/352010305_16kbit_1T1R_OxRAM_arrays_embedded_in_28nm_FDSOI_technology_demonstrating_low_BER_high_endurance_and_compatibility_with_core_logic_transistors">resistance cell with its transistor</a> takes {CELL28} um<sup>2</sup>. We read that in an extract. A thinner film that breaks at about 3 V would allow such a switch.</p>
<h3 id="smallcell">Does a smaller cell give less current? It depends on where the resistance is</h3>
<p><b>Both measured curves look like a diode with one fixed resistance behind it: about {L.series(0)[2]/1e3:.0f} and {L.series(1)[2]/1e3:.0f} thousand ohm.</b> One curve gives nearly the same resistance at every voltage from 1.25 V up. The other drifts from 112 to 52. That is our reading of the curves, not a measurement of its own.</p>
"""+head('A cell 40 times smaller in area','Current at 1.5 V, second curve','Whole memory, good / plain')+row('The cell that was measured',f"{L.smaller(1,1.5,1.)*1e6:.1f} uA",d(now))+row('The resistance is in the broken spot, and just the diode shrinks',f"{sz[1][0][0]*1e6:.1f} uA",d([x[0][1] for x in sz]))+row('The resistance is in the silicon, and grows as the area shrinks',f"{sz[1][1][0]*1e6:.2f} uA",'<b>'+d([x[1][1] for x in sz])+'</b>')+END+f"""
<ul>
<li><b>For the spot:</b> in films of 2.1 to 3.8 nm <a href="https://ddd.uab.cat/pub/artpub/1999/116280/appphylet_a1999m6v75n7p959.pdf">broken spots</a> were put at 1 to 100 nm<sup>2</sup>. Our cell has 400, so a spot fits inside. Abstracts of other work say that the current after breaking does not follow the area of the film. Those were large capacitors, not cells with diodes.</li>
<li><b>For the silicon:</b> nobody we found measured one kind of written cell at several sizes. Extracts of two papers give 1 and 8 million ampere for a cm<sup>2</sup> of polysilicon diode. That would be 4 and 32 uA for our area, enough for us. We could not read at which voltage.</li>
<li><b>A weaker spot of our good case:</b> it counts 5 uA at 1 V. The best measured cell gave 1.4, and a smaller one may give about 0.1. That makes the good case {D(sz[0][0][1])} to {D(sz[0][1][1])}.</li>
<li><b>So this is item 1 of the <a href="#testchip">test chip</a>:</b> the same cell in six sizes, read at 0.3, 1, 1.5 and 2 V. Two sizes are enough to tell the two cases apart.</li>
</ul>
<h3 id="layercost">What does one drawn layer cost?</h3>
<p><b>About ${E.DRAW[0]:.0f} / ${E.DRAW[1]:.0f} for each drawing of 20 nm lines, and 8 layers need 9 drawings.</b> Before, we had guessed $150 / $400 a layer. That took the good case from $24 to $26 and the plain one from $97 to $88.</p>
"""+head('Piece','Good','Plain','From where')+row('A wafer of 28 nm','$3,000','$3,500','<a href="https://www.vlsi.kr/en/how-foundries-price-wafers-en/">estimated price</a>, 2026; <a href="https://semiengineering.com/finfet-rollout-slower-than-expected/">cost of making</a> by Gartner, 2015')+row('Drawing steps in it','52','52','Gartner, the same article, 11 metal levels')+row('The average step',f'${E.STEPW[0]:.0f}',f'${E.STEPW[1]:.0f}','divided by us. A fine layer may cost more than the average')+row('Steps that one drawing of 20 nm lines counts as','3','3 + 1','double patterning at 3 times a single exposure, from an extract of a <a href="https://d1rbsgppyrdqq4.cloudfront.net/s3fs-public/c7/220511/Vashishtha_asu_0010E_19583.pdf">design study</a>; the 1 that cuts line ends is our guess')+row('Drawings for l layers','l + 1','l + 1','lines are shared by the cells above and below. <a href="https://www.linkedin.com/pulse/application-specific-lithography-20nm-flash-3d-xpoint-frederick-chen">An analyst</a> counts 5 for four layers that way')+END+f"""
<p><b>If each cell must be drawn by itself,</b> the same analyst counts 13 for four layers. Then the whole would cost about {d(trip)}. The measured cells above were pillars drawn by themselves, so this is a real risk. Etching the cells together with the lines avoids it.</p>
<p><b>The second number we replaced made things worse: the circuit that tells 0 from 1.</b> Extracts of papers give three layouts at 28 nm: 5.7, 14 and 24 um<sup>2</sup> (<a href="https://ieeexplore.ieee.org/document/11630624/">2026</a>, <a href="https://ieeexplore.ieee.org/document/10102270/">2023</a>). We had guessed 5 / 15 and now take the smallest and the largest. The plain case rose from $88 to $97. These circuits were made for other memories, and we read extracts, not the papers.</p>
<p><b>The third helped: the time to tell 0 from 1.</b> We had guessed 50 ns. A memory of 512 thousand bits, written once like ours, was <a href="https://ieeexplore.ieee.org/iel5/4/4359912/06407149.pdf">measured at 26 ns</a> with cells that give under 0.2 millionths of an ampere (2013, 90 nm; we read the abstract). Our plain case has 1 millionth, which is easier. The 26 ns hold the filling of its lines, and we add ours on top. The plain case is now {D(now[1])}.</p>
<h3 id="guesses">What in the plain case is still a guess?</h3>
<p><b>{gc[U.G]} of {len(gl)} numbers are guesses of ours.</b> {gc[U.P]} rest partly on public numbers, {gc[U.M]} on measurements of other cells, and {gc[U.C]} is our choice. Each row changes one number and keeps the rest. The one that moves the cost most is at the top.</p>
"""+head('Number','Good','Plain','At its good value','Worse by this much','What it rests on')+''.join(row(x['name'].replace('um2','um<sup>2</sup>').replace('mm2','mm<sup>2</sup>'),f"{x['v'][0]:,.3g}" if x['v'][0]<1000 else f"{x['v'][0]:,.0f}",f"{x['v'][1]:,.3g}" if x['v'][1]<1000 else f"{x['v'][1]:,.0f}",D(x['good'] or gnow),f"{x['f']:.3g} times: {D(x['bad'])}",'<b>guess</b>' if x['kind']==U.G else x['kind']+(('; '+x['note']) if x['note'] else '')) for x in gl)+END+f"""
<p>We replace them one by one, from the top. Three are done: the cost of a layer, and the size and the time of the circuit that tells 0 from 1. No single one brings the plain case to $40. A larger current alone does not help: it pulls the voltage of a long line down, so lines must be shorter.</p>
"""+SH.page()+"""
"""
# dates: S, Google Patents, read January 1, 2027
PAT=(('US7177181','resting voltage for reading','June 29, 2001','February 13, 2007','May 31, 2023'),('US6667900','lines left floating, reading','December 28, 2001','December 23, 2003','March 9, 2022'),('US6462984','lines left floating, writing','June 29, 2001','October 8, 2002','June 29, 2021'),('US6618295B2','two resting voltages','June 29, 2001','September 9, 2003','August 17, 2021'),
('US9741448B2','one plate for many layers','December 6, 2016','August 22, 2017','August 22, 2021, fee not paid; the full term would have run to August 30, 2032'),('US9190412B2','the same, earlier','August 30, 2012','November 17, 2015','November 17, 2019, fee not paid; full term to February 16, 2034'),('CN107978336B','the same, China','October 24, 2016','April 10, 2020','October 24, 2025, fee not paid; full term to October 24, 2036'))
PATENTS='<p><b>Dates of the old patents we lean on.</b> As Google Patents showed them on January 1, 2027. It marks all seven as expired. We give dates, not legal advice; the offices that granted them keep the official record. For the three that ended for an unpaid fee we tried those offices on the same day. Their pages refused our program, so these three dates still wait for a person to look them up.</p>\n'+T.F.head('Patent','What for','Filed','Granted','Ended')+''.join(T.F.row(f'<a href="https://patents.google.com/patent/{n}/en">{n}</a>',*x) for n,*x in PAT)+T.F.END+'\n'
CELL28=.066      # as in busy.py
if __name__=='__main__':
    for n,x in zip(('two switches, all lines lifted','lines rest, two switches','and one switch, guessed leak','measured leak, two resting voltages'),steps()): print(n,[round(y,1) for y in x])
    for e in e2: m=M(e); print({a:(round(b,2) if isinstance(b,float) else b) for a,b in m.items() if a!='t'},round(m['t']*1e9,1),'ns')
    print({k:round(v,1) for k,v in alone().items()})
    for e in e2: print({k:float(f'{v:.3g}') for k,v in floating(e).items()},'half write A',round(halfwrite(e),4))
