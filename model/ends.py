#!/usr/bin/env python3
"""Circuits at the ends of lines, main goal: what design alone takes away, and what has to be measured. CALCULATED, NEVER BUILT. (good end, poor end)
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
both=lambda f=C,**k:[f(e,**k) for e in e2]
def steps():
    """one design change after the other"""
    o=[]
    with put(T,**TWO),put(E,REST=LIFT): o.append(both())
    with put(T,**TWO): o.append(both())
    o.append(both()); return o
def alone():
    """each thing that must be measured, alone at the value of the good end, or at a stated value; poor case"""
    r={}
    for v in (.16,.12,.08,.04):
        with put(T,SWITCH=(.08,v)): r['sw',v]=C(1)
    for v in (1e3,3e3,3e4,1e5):
        with put(T,DIODE=(1e5,v)): r['nl',v]=C(1)
    for v in (1.,2.): 
        with put(E,VR=(1.,v)): r['vr',v]=C(1)
    with put(T,SWITCH=(.08,.08),DIODE=(1e5,1e5)): r['both']=C(1)
    with put(T,SWITCH=(.0001,.0001)): r['none']=C(1)
    for v in (.6,.4,.25):
        with put(T,FREE=v): r['free',v]=C(1)
    for v in (4.,16.):
        with put(T,RL=(3.,6.*v)): r['rl',v]=C(1)
    r['cell']=C(1,cell=.5); r['hv']=C(1,good=('HV',)); return r
# the floating line. S/E: leak of a switch that is off, A: 1 pA good, 10 pA poor at 85 C, E. WV: writing voltage; OFF: S, patent US6618295: lines not chosen stand 0.5 to 2 V from the chosen level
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
def page():
    row,head,END,d=T.F.row,T.F.head,T.F.END,T.d; s=steps(); a=alone(); f=[floating(e) for e in e2]; h=[halfwrite(e) for e in e2]; now=s[2]; was=(28.67,133.97); D=lambda v:d([v])
    with put(T,SWITCH=(.08,CELL28)): thin=C(1)
    return f"""<h3 id="lineend">Circuits at the ends of lines: what drawing solves, and what must be measured</h3>
<p><b>Without any test chip the poor case falls from {D(was[1])} to {D(now[1])}, and the good one from {D(was[0])} to {D(now[0])}. The goal is still not reached: $40 and $10.</b> The rest of this part needs a chip that is measured. Main goal, 250 words a second, calculated, not built.</p>
<p><b>What held us back was electricity, not leaks.</b> For each read we had lifted all lines of a field to half the reading voltage and let them down again. That cost so much that lines had to stay short, and short lines need many ends.</p>
"""+head('Solved by drawing','What changes','Whole memory, good / poor')+row('Before','every line has two switches; all lines move for each read',d(was))+row('1. Lines rest at half the reading voltage','just the chosen lines move. Two lines at the same voltage put none on a cell, so nothing leaks while it rests. Lines are fed at their middle and can hold up to 4,096 / 3,333 cells, not 4,096 / 2,048',d(s[1]))+row('<b>2. One switch for each line, not two</b>','a line that is not chosen is set through the same switch and then left alone. The second switch, which held it, goes away','<b>'+d(now)+'</b>')+END+f"""
<ul>
<li><b>Neither is new.</b> A patent of 2001 keeps the lines of a memory with diodes at <a href="https://patents.google.com/patent/US7177181">a resting voltage</a> and moves the chosen ones. Two others leave the lines that are not chosen floating, in <a href="https://patents.google.com/patent/US6667900">reading</a> and in <a href="https://patents.google.com/patent/US6462984">writing</a>. We found no measured data in what we read of them. We add what it does to the cost.</li>
<li><b>How long may a line be left alone?</b> If an open switch leaks 1 / 10 millionths of a millionth of an ampere, our guess, the line moves by 5% in {f[0]['ms']:.0f} / {f[1]['ms']:.1f} thousandths of a second. Setting all 64 lines of a group again takes about {f[0]['turn']:.0f} / {f[1]['turn']:.0f} millionths. So there is time, and it takes almost no electricity.</li>
<li><b>What the poor case now leans on.</b> At the busiest moment {f[1]['used']*100:.0f}% of the circuits at line ends read at once. So the model must lie evenly over all fields. If just 40% or 25% of them can work together, fewer lines share a circuit, and it is {D(a['free',.4])} or {D(a['free',.25])}. A program can test this; no chip is needed.</li>
</ul>
<p><b>Tried, and lost.</b> Half the writing voltage on each side, so that a switch has to stand just half. Cells already written would then pass {h[0]*1e3:.0f} / {h[1]*1e3:.0f} thousandths of an ampere for each line, and one switch gives 0.05. A newer base does not help the poor case either, because these switches must stand the writing voltage and do not shrink.</p>
"""+head('What a chip must tell','What we assume, poor','If it is otherwise','Whole memory, poor')+row('<b>Leak of a half-chosen cell</b>, on a long line','10,000 times less than a chosen one','3,000 times<br>1,000 times<br>100,000 times',f"<b>{D(a['nl',3e3])}</b><br><b>{D(a['nl',1e3])}</b><br>{D(a['nl',1e5])}")+row('Size of the one switch, which stands the writing voltage','0.25 um<sup>2</sup>','0.16 um<sup>2</sup><br>0.08 um<sup>2</sup><br>smaller still',f"{D(a['sw',.16])}<br>{D(a['sw',.08])}<br>{D(a['sw',.04])}")+row('Resistance of a 20 nm line','6 ohm for each cell','4 times more',D(a['rl',4.]))+row('Leak of an open switch at 85 degrees','10 millionths of a millionth of an ampere','100 times more','the line must be set again every 12 millionths of a second, close to the '+f"{f[1]['turn']:.0f} that one round takes")+row('A film that breaks at 3 V and stands reading','not assumed','it works; a small switch is then enough',D(thin))+END+f"""
<p><b>So measure the leak before the rest.</b> It can do the most harm: with 1,000 times the poor case is {D(a['nl',1e3])}. Smaller switches come second and bring at most ${now[1]-a["sw",.08]:.0f}. Even if the ends of lines took no room at all, the poor case would be {D(a['none'])}. So this part alone cannot reach $40.</p>
<p><b>On the size:</b> we found no measured size of a 28 nm transistor that stands 6 to 8 V. At a lower voltage small ones are known: a whole <a href="https://www.researchgate.net/publication/352010305_16kbit_1T1R_OxRAM_arrays_embedded_in_28nm_FDSOI_technology_demonstrating_low_BER_high_endurance_and_compatibility_with_core_logic_transistors">resistance cell with its transistor</a> takes {CELL28} um<sup>2</sup>. We read that in an extract. A thinner film that breaks at about 3 V would allow such a switch.</p>
"""
CELL28=.066      # as in busy.py
if __name__=='__main__':
    for n,x in zip(('two switches, all lines lifted','lines rest, two switches','and one switch'),steps()): print(n,[round(y,1) for y in x])
    for e in e2: m=M(e); print({a:(round(b,2) if isinstance(b,float) else b) for a,b in m.items() if a!='t'},round(m['t']*1e9,1),'ns')
    print({k:round(v,1) for k,v in alone().items()})
    for e in e2: print({k:float(f'{v:.3g}') for k,v in floating(e).items()},'half write A',round(halfwrite(e),4))
