#!/usr/bin/env python3
"""Design 1.0: what we count today, the design we aim at, and what must be true for it. Also Kimi K3 and the best point of flash, shaken 10,000 times like the rest. CALCULATED, NEVER BUILT.
Rules were fixed in docs/design1_ranges.md before the run. Floor term changed: none; no new design here."""
import math,random,sys
from concurrent.futures import ProcessPoolExecutor
import dense as DN,rescore as RS,ten as T,endgame as E,shake as SH,ruler as R,bits as B
from ends import put
N=RS.N; SEED=RS.SEED; e2=(0,1); V=RS.V
NOW={}; AIM=dict(film=True,mm=(.5,.6),stamp=True); NOFILM=dict(mm=(.5,.6),stamp=True)
CUR='current of a small cell'; SEN='telling 0 from 1'; STP='printed layers'; FLM='film switches'
# name, design, groups held at one end: 1 is the worst end, 0 the good one
FALSE=(('aim',AIM,{}),('film switch fails',NOFILM,{}),('small cells pass little current',AIM,{CUR:1.}),('printing is no cheaper',AIM,{STP:1.}),('circuit that tells 0 from 1 at its worst',AIM,{SEN:1.}),('all four',NOFILM,{CUR:1.,STP:1.,SEN:1.}),
 ('film switch at its best',AIM,{FLM:0.}),('current at its best',AIM,{CUR:0.}),('printing at its best',AIM,{STP:0.}),('circuit at its best',AIM,{SEN:0.}),('all four at their best',AIM,{FLM:0.,CUR:0.,STP:0.,SEN:0.}))
def one(a,hold):
    """the plain case with the same things held: a new timetable"""
    b,m,st=DN.split(a); k={}
    ends={n:(getattr(o,n) if n!='NODE' else None,lo,hi,o) for g in hold if g in SH.sets('B') for o,n,lo,hi in SH.sets('B')[g]}
    for n,(old,lo,hi,o) in ends.items():
        g=[x for x in hold if x in SH.sets('B') and any(q[1]==n for q in SH.sets('B')[x])][0]; k.setdefault(o,{})[n]=(old[0],hi if hold[g] else lo)
    if STP in hold: st=(st[0],1. if hold[STP] else DN.STAMP[0])
    if hold.get(FLM)==0.: k.setdefault(T,{}).update(FILM=(T.FILM[0],)*2,FILMC=(T.FILMC[0],)*2)
    c=[put(o,**d) for o,d in k.items()]+[put(E,DRAW=tuple(x*y for x,y in zip(E.DRAW,st)),**m)]
    for q in c: q.__enter__()
    try: return RS.table(b,250.)[1][1]
    finally:
        for q in reversed(c): q.__exit__(None,None,None)
def pieces(a,e):
    b,m,st=DN.split(a); t,c=DN.table(a); k=RS.arg(b,e)
    with put(T,TABLE=t),put(E,DRAW=tuple(x*y for x,y in zip(E.DRAW,st))): o=T.mach(e,'once',250.,**k); return o,T.extra(e,250.)
# --- flash: K3, and the best point
K3=R.K3; BEST=(1,1.5,2,.3); BL=96
WORSE='1.5 and 2 bits in a cell'         # read time, writes, harm: from what we count to twice as bad, together. Our own estimates, both ends alike until now
KR=B.kept(BL)[1]/V.z[1]                 # fixed here once: inside a draw it would keep the numbers of the draw that asked first
def best(u=None,zero=None,e=1):
    f=2**u if u is not None else 1.; h=lambda d,x:{b:([y*x for y in v] if isinstance(v,list) else v*x) if b in (1.5,2) else v for b,v in d.items()}
    z=[V.z[0],(zero or V.z)[1]*KR]
    with put(B,kept=lambda *a:z,TIME=h(B.TIME,f),CYC=h(B.CYC,1/f),HURT=h(B.HURT,1/f)): return B.machine(e,*BEST,L=BL)
def fprice(which,u,**k):
    o0=R.ours
    def ours(m,e,r,zero=None,**kk):
        with put(R,ours=o0): return o0(K3,e,r,zero=zero) if which=='K3' else best(u[WORSE] if u else 0.,zero)
    with put(R,ours=ours): return RS.fprice(u,**k)
def fdraws(n=N):
    d=RS.fdraws(n); r=random.Random(SEED+4)
    for u in d: u[WORSE]=r.random()
    return d
def chunk(j): return [fprice(j[1],u) for u in j[2]] if j[0]=='flash' else [DN.price(*j[1],u) for u in j[2]]
FL=('K3','best point')
def plain(w): return [R.ours(K3,e,20,zero=V.z) if w=='K3' else best(e=e) for e in e2]
def check():
    DN.check()
    for w in FL: a=plain(w)[1]; b=fprice(w,None,ends=RS.fends()); assert abs(a['cost']-b[0])<1e-6*a['cost'] and abs(a['life']-b[1])<1e-6*a['life'],(w,a['cost'],a['life'],b)
    assert abs(one(AIM,{})-DN.table(AIM)[1][1])<1e-9
def main(n=N):
    tab={k:DN.table(a)[0] for k,a in (('aim',AIM),('nofilm',NOFILM))}; d=DN.draws(n); fd=fdraws(n)
    with ProcessPoolExecutor(8) as p:
        ONE=[p.submit(one,a,h) for _,a,h in FALSE]; fu=[[p.submit(chunk,('new',(a,250.,tab['nofilm' if a is NOFILM else 'aim']),[{**u,**h} for u in d[j::16]])) for j in range(16)] for _,a,h in FALSE]; ff=[[p.submit(chunk,('flash',w,fd[j::16])) for j in range(16)] for w in FL]
        for i,(nm,a,h) in enumerate(FALSE):
            c=[0.]*n
            for j in range(16): c[j::16]=fu[i][j].result()
            s=RS.sums(c,(40,1123)); print(f'{nm} | plain {ONE[i].result():.1f} |',' '.join(f'{k} {v:.4g}' for k,v in s.items()),flush=True)
        for i,w in enumerate(FL):
            c=[0.]*n
            for j in range(16): c[j::16]=ff[i][j].result()
            m=[x[0] for x in c]; y=sorted(x[1] for x in c); q=plain(w); M=K3 if w=='K3' else R.D32; dd=[R.ddr(M,e,20)[0] for e in e2]; hb=[R.hbm(M,e,20)[0] for e in e2]; s=RS.sums(m,(50,dd[1]/10,dd[0],hb[0]))
            print(f"flash, {w} | good {q[0]['cost']:.1f} plain {q[1]['cost']:.1f} life {q[0]['life']:.3g} {q[1]['life']:.3g} |",' '.join(f'{k} {v:.4g}' for k,v in s.items()),f"| dearer than plain {sum(x>q[1]['cost'] for x in m)} | years: middle {y[n//2]:.1f} 9 of 10 {y[n//20]:.1f} to {y[-n//20]:.1f} under five {sum(x<5 for x in y)} | DDR5 {dd[0]:.0f} {dd[1]:.0f} HBM {hb[0]:.0f} {hb[1]:.0f}",flush=True)
            print('   ',' | '.join(f'{k} {t:.0%}' for t,k in sorted(((SH.tie([u[k] for u in fd],m),k) for k in fd[0]),reverse=True)[:4]))
def told():
    """what the run printed, kept in results/design1.txt"""
    import pathlib; o={}
    for l in (pathlib.Path(__file__).resolve().parent.parent/'results/design1.txt').read_text().splitlines():
        p=l.split(' | ')
        if len(p)<3 or l[0]==' ': continue
        fl=p[0].startswith('flash'); w=p[2].split(); v={w[i]:float(w[i+1]) for i in range(0,len(w)-1,2)}; q=p[1].split()
        if fl: y=p[4].split(); v.update(case=(float(q[1]),float(q[3])),life=(float(q[5]),float(q[6])),more=int(p[3].split()[-1]),ymid=float(y[2]),ylo=float(y[6]),short=int(y[-1]),ddr=tuple(float(x) for x in p[5].split()[1:3]))
        else: v['plain']=float(q[1])
        o[p[0].replace('flash, ','')]=v
    return o
EL='0.57%'      # results/lots1.txt; checked in web/check.py
_D=lambda v:f'${v:,.0f}'; _pc=lambda v:'none' if v==0 else f'{v/N:.2%}' if v<N/100 else f'{v/N:.1%}'
NAME={'aim':'The design we aim at','film switch fails':'The film switch breaks at 3 to 4 V: switches go back into silicon','small cells pass little current':'Small cells pass just 0.16 uA','printing is no cheaper':'A printed layer costs as much as a drawn one','circuit that tells 0 from 1 at its worst':'The circuit that tells 0 from 1 is large, slow and coarse','all four':'All four are false'}
BEST_OF={'film switch fails':'film switch at its best','small cells pass little current':'current at its best','printing is no cheaper':'printing at its best','circuit that tells 0 from 1 at its worst':'circuit at its best','all four':'all four at their best'}
ORDER=('circuit that tells 0 from 1 at its worst','film switch fails','small cells pass little current','printing is no cheaper','all four')
INK,MUTE,BLUE,PALE='#1a1a1a','#5c5c5c','#2a78d6','#e9eef5'
def cut():
    """the chip cut through, not to scale"""
    o=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 372" style="width:100%;min-width:600px;max-width:800px" role="img" aria-label="The chip of design 1.0 cut through: circuits at the bottom, film switches over them, layers of crossing lines on top" font-family="inherit" font-size="13" fill="'+INK+'">']
    t=lambda x,y,s,c=INK,a='start',b='': o.append(f'<text x="{x}" y="{y}" fill="{c}" text-anchor="{a}"{b}>{s}</text>'); r=lambda x,y,w,h,c,e='': o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"{e}/>')
    for i in range(5):                          # layers of lines with cells between them
        y=34+i*30; r(30,y,400,9,'#8fa3b8',' rx="2"')
        if i<4:
            for j in range(13): r(40+j*30,y+11,12,17,BLUE if (i*5+j*3)%7<3 else PALE,f' stroke="{BLUE}" stroke-width="1"')
    r(30,196,400,26,'#f6dfb0',' rx="2"')
    for j in range(5): r(52+j*76,203,46,12,'#c98500',' rx="2"')
    r(30,240,400,82,'#dfe3e8',' rx="2"')
    for x,w,n in ((40,118,'tell 0 from 1'),(164,166,'multiply, add'),(336,84,'mend')): r(x,250,w,40,'#ffffff',' stroke="#8a8f98"'); t(x+w/2,275,n,a='middle')
    t(230,311,'base: a plain 28 nm wafer',MUTE,'middle')
    for y in (224,): o.append(f'<path d="M80 222v28M230 222v28M378 222v28" stroke="#8a8f98" stroke-width="2"/>')
    for y,a,b in ((60,'Layers of crossing lines: 64 good, 12 plain','Lines 20 nm wide, printed, not exposed'),(112,'A cell where two lines cross','1 nm of oxide and a diode. Broken means 1'),(206,'One or two layers of film switches','One switch for each line; 64 lines share a circuit'),(268,'The base reads, multiplies and mends','So little leaves the chip')): t(450,y,a,b=' font-weight="600"'); t(450,y+18,b,MUTE)
    t(30,352,'Not to scale. One chip with good, four with plain assumptions, and a small one for the conversation.',MUTE); o.append('</svg>'); return ''.join(o)
def rows(): u=told(); return [('Design today',dict(mid=RS.told()['now']['mid'],lo=RS.told()['now']['lo'],hi=RS.told()['now']['hi'],plain=None)),('Design we aim at',u['aim'])]+[({'circuit that tells 0 from 1 at its worst':'0-or-1 circuit at its worst','film switch fails':'film switch fails','small cells pass little current':'small cells pass little','printing is no cheaper':'printing not cheaper','all four':'all four false'}[k],u[k]) for k in ORDER]
def chart():
    X=lambda v:210+v*1.85; R0=rows(); h=60+len(R0)*34; o=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 {h+34}" style="width:100%;min-width:600px;max-width:800px" role="img" aria-label="Cost of the new memory if one of four things is false: middle and 9 of 10 draws" font-family="inherit" font-size="13" fill="{INK}">']
    for v in (0,50,100,150,200,250): o.append(f'<path d="M{X(v):.0f} 34V{h-8}" stroke="#e4e4e4"/><text x="{X(v):.0f}" y="{h+10}" text-anchor="middle" fill="{MUTE}">${v}</text>')
    o.append(f'<path d="M{X(40):.0f} 26V{h-8}" stroke="{INK}" stroke-dasharray="4 3"/><text x="{X(40):.0f}" y="18" text-anchor="middle">goal $40</text>')
    for i,(n,v) in enumerate(R0):
        y=52+i*34; c=BLUE if i else '#6b7280'; o.append(f'<g><title>{n}: middle {_D(v["mid"])}, 9 of 10 {_D(v["lo"])} to {_D(v["hi"])}</title><text x="200" y="{y+4}" text-anchor="end"{" font-weight=\"600\"" if i<2 else ""}>{n}</text><path d="M{X(v["lo"]):.1f} {y}H{X(v["hi"]):.1f}" stroke="{c}" stroke-width="2"/><circle cx="{X(v["mid"]):.1f}" cy="{y}" r="5" fill="{c}" stroke="#fff" stroke-width="2"/><text x="{X(v["hi"])+8:.1f}" y="{y+4}" fill="{MUTE}">{_D(v["mid"])}</text></g>')
    o.append(f'<text x="210" y="{h+28}" fill="{MUTE}">Dot: middle of 10,000 draws. Line: 9 of 10 draws. Cost to make, dollars.</text></svg>'); return ''.join(o)
def split(a):
    """$ by piece, good and plain. circuits by their area"""
    o=[]
    for e in e2: m,t=pieces(a,e); s=m['lines']+m['sense']+m['mult']+m['mend']; o.append({**{k:m['circ']*m[k]/s for k in ('lines','sense','mult','mend')},'store':m['store'],'shell':m['shell'],'talk':t,'sum':m['cost']+t})
    return o
PIECE=(('store','Layers and the wafer area for them'),('mult','Multipliers, and wires between chips'),('sense','Circuits that tell 0 from 1'),('mend','Mending'),('lines','Line ends in silicon'),('shell','Package, test, power'),('talk','The conversation'),('sum','<b>Sum</b>'))
def page():
    u=told(); H_,R_,END=T.F.head,T.F.row,T.F.END; a=u['aim']; n=split(NOW); g=split(AIM); w=u['circuit that tells 0 from 1 at its worst']; ab=u['all four at their best']; now=RS.told()['now']; c2=lambda x,k:_D(x[0][k])+' / '+_D(x[1][k])
    return f"""<h2 id="design1">Design 1.0: what we have, and what must be true</h2>
<p><b>The design we aim at rests on things nobody has confirmed, and it does not reach the goal. Its middle is {_D(a['mid'])}, 9 of 10 draws land between {_D(a['lo'])} and {_D(a['hi'])}, the worst is {_D(a['worst'])}, and {_pc(a['u40'])} come under $40.</b> Electricity is not in these sums; with five years of it {EL} come under $40 (<a href="#third">counted below</a>). Our design today, $26 / $89, stays our number. Both are for DeepSeek V3.2, one person, 250 words a second, no DRAM, with package and test. Calculated, never built; good / plain assumptions. {RS.WARN}</p>
<h3 id="design1pic">What it looks like</h3>
<div class="wide">{cut()}</div>
<p><b>How to make it:</b></p>
<ol>
<li>A plain 28 nm wafer with the circuits that read, multiply and mend. Any plant with that process can do it.</li>
<li>One or two layers of film transistors on top, one for each line. The line ends then leave the silicon.</li>
<li>Lines, about 1 nm of oxide, a diode, then crossing lines. Again and again, 64 times with good and 12 times with plain assumptions. The lines are printed with a stamp, not exposed.</li>
<li>Cut, and test the circuits. A small chip of resistance cells for the conversation goes into the same package.</li>
<li>Write the model once: 3 to 4 V break the oxide where a 1 belongs. Read all of it back. What is wrong goes onto a map of bad places.</li>
</ol>
<h3 id="design1cost">Where the money goes</h3>
"""+H_('Piece','Today','Design we aim at')+''.join(R_(s,c2(n,k),c2(g,k)) for k,s in PIECE)+END+f"""
<p>Good / plain. Steps taken: <a href="#rescore">film switches and multipliers for 4 bits</a>, then <a href="#dense">printed layers</a>.</p>
<h3 id="musttrue">What must be true</h3>
<p><b>The circuit that tells 0 from 1 matters most, more than the film switch. At its worst the middle is {_D(w['mid'])} and {int(w['u40'])} of 10,000 draws come under $40.</b> In each row one thing is held at its worst, and all else moves as before. The last column holds the same thing at its best. We fixed these rules before the run.</p>
<div class="wide">{chart()}</div>
"""+H_('If this is false','Plain','Middle','9 of 10 land between','Worst','Under $40','Under $40 if it is at its best')+''.join(R_(NAME[k],_D(u[k]['plain']),_D(u[k]['mid']),_D(u[k]['lo'])+' to '+_D(u[k]['hi']),_D(u[k]['worst']),'<b>'+_pc(u[k]['u40'])+'</b>',_pc(u[BEST_OF[k]]['u40']) if k in BEST_OF else '') for k in ('aim',)+ORDER)+END+f"""
<ul>
<li><b>One thing has no price:</b> the oxide must stand five years of reading. If it does not, there is no such memory.</li>
<li><b>Even with all four at their best,</b> {_pc(ab['u40'])} of the draws come under $40 and the middle is {_D(ab['mid'])}. So these four are needed and not enough.</li>
<li><b>Closed:</b> three or four states in a cell, which cost more in the plain case; wide lines drawn with one exposure, $31 / $109; a base of 40 nm, $32 / $126. We open more states again if someone measures many cells and finds the states well apart.</li>
</ul>
<h3 id="threetests">Three experiments, one page each</h3>
"""+H_('Experiment','What it decides','Pass','Money','Time')+''.join(R_(*x) for x in (('<a href="#test">1. Flash, 0.3 V less</a>','whether the flash machine lasts five years','cells at the lower voltage last at least 2.0 times as long','known parts $222 to $315; socket, board and hot plate not in it','one day for a trial, one to two weeks for all'),('<a href="#testchip">2. Test chip</a>','the circuit that tells 0 from 1, the small cell, five years of reading','see its table','&euro;12,189 to &euro;12,864, and $680 to $1,360','about 12 weeks in the plant; with drawing and measuring 6 to 9 months, our guess'),('<a href="#filmtest">3. Film switch</a>','all the cheaper designs','holds 4 V a million times and passes 50 uA in at most 0.5 um<sup>2</sup>','about $5,800 in a university, $12,200 for a company; the hours are our guess','6 to 10 weeks, our guess')))+END+"""
<p>We have not done any of them, and we have asked nobody. A failure helps as much as a success.</p>
<h3 id="filmtest">The third experiment: does a small film switch hold 4 V?</h3>
<p><b>Why:</b> each cheaper design moves the switch of a line into a film. Film transistors with a long gate <a href="https://archive.vlsisymposium.org/12web/technology/tec_pdf/session14.htm">held about 60 V</a>. We found no measurement of one as small as ours.</p>
<ol>
<li><b>Make</b> on a silicon wafer with oxide: a metal gate, about 5 nm of aluminium or hafnium oxide, 3 to 5 nm of indium oxide or indium gallium zinc oxide, two metal contacts. Gate 50, 100 and 200 nm long; the far contact 0, 50 or 100 nm away from it; 50 to 500 nm wide. Draw these lines with an electron beam. Stay under 400 &deg;C. Twenty of each kind.</li>
<li><b>On:</b> measure the current at 1 V and at 4 V between the contacts.</li>
<li><b>Off:</b> raise the voltage from 1 to 8 V. Write down the leak at 1, 3 and 4 V and where it breaks.</li>
<li><b>Wear:</b> 4 V for 10 millionths of a second, a million times, with the gate off. Measure again. In use a switch sees about 164,000 such pulses while its 64 lines are written once.</li>
<li><b>Heat:</b> all of it at 25 and 85 &deg;C, and again after an hour at 85 &deg;C.</li>
</ol>
<p><b>Pass:</b> with at most 0.5 um<sup>2</sup> for a line it passes 50 uA, stands 4 V a million times, and leaks under 0.1 nA at 1 V and 85 &deg;C, so that a line at rest stays where it is for 0.1 thousandths of a second. 0.05 um<sup>2</sup> is the best we can use. <b>Fail:</b> it breaks under 3 V, or needs over 1 um<sup>2</sup>. <b>Send back</b> sizes, films, all currents, and how many of the twenty worked.</p>
<p><b>Money:</b> 20 hours of electron beam at <a href="https://labweave.co/blog/cleanroom-nanofabrication-cost">$72 to $210 an hour</a> (read second hand, December 2026), 40 hours of clean room, 10 hours each for two film machines, 40 hours of a needle station. Wafers, metals and wages are not in it.</p>
"""
def rest():
    """K3 and the best point, shaken"""
    u=told(); k,b=u['K3'],u['best point']; f=RS.told()['flash']; H_,R_,END=T.F.head,T.F.row,T.F.END; dd=R.ddr(R.D32,1,20)[0]
    ln=lambda n,c,v,l,s,d:R_(n,c,_D(v['mid']),_D(v['lo'])+' to '+_D(v['hi']),_D(v['worst']),l,s,f"{d/v['mid']:.1f}")
    return f"""<h3 id="shakerest">Kimi K3 and the best point of flash, shaken too</h3>
<p><b>The best point saves little and wears out early: its middle is {_D(b['mid'])} against {_D(f['mid'])} for our machine, and {b['short']/N:.0%} of the draws last under five years, against 12%.</b> So our machine with 160 layers and 1 bit stays at the top of this page. K3, with 2.8 trillion weights, has its middle at {_D(k['mid'])}, and {k['short']/N:.0%} last under five years. {RS.WARN}</p>
"""+H_('Flash, 20 words, memory alone','Good / plain','Middle','9 of 10 land between','Worst','Years, plain','Under five years','Times under DDR5, in the middle')+ln('V3.2, our machine','$54 / $75',f,'12','12%',dd)+ln('V3.2, the best point','$46 / $64',b,f"{b['life'][1]:.1f}",f"{b['short']/N:.0%}",b['ddr'][1])+ln('Kimi K3','$204 / $266',k,f"{k['life'][1]:.0f}",f"{k['short']/N:.0%}",k['ddr'][1])+END+f"""
<p>{k['more']/N:.0%} of the draws for K3 and {b['more']/N:.0%} for the best point cost more than the plain case. As before, plain is not the worst case. For the best point we also moved how fast and how long cells with 1.5 and 2 bits work, up to twice as bad as we count, since nobody measured that for this use.</p>
"""
if __name__=='__main__':
    check()
    if 'check' in sys.argv: print('ok'); sys.exit()
    if 'svg' in sys.argv:
        import pathlib; d=pathlib.Path(__file__).resolve().parent.parent/'docs'; f=lambda x:x.replace('font-family="inherit"','font-family="sans-serif"'); (d/'design_1_0_cut.svg').write_text(f(cut())+'\n'); (d/'design_1_0_cost.svg').write_text(f(chart())+'\n'); print(page()+rest()); sys.exit()
    if 'fixed' in sys.argv:
        for w in FL: print(w,[(round(x['cost'],1),float('%.3g'%x['life']),x.get('D')) for x in plain(w)])
        for a in (NOW,AIM): print([{k:(round(v,1) if isinstance(v,float) else v) for k,v in pieces(a,e)[0].items()}|{'talk':round(pieces(a,e)[1],1)} for e in e2])
        sys.exit()
    main()
