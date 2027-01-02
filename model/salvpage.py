#!/usr/bin/env python3
"""Page text for salvage.py and mix.py. The numbers come from results/salvage.txt, mix.txt and mix_draws.txt"""
import json,salvage as V,mix as X,cross as C,twice as W,wave14 as G
T=V.T; R_,H_,END=T.F.row,T.F.head,T.F.END; D=lambda v:f'${v:,.0f}'; D1=lambda v:f'${v:,.1f}'; D2=lambda v:f'${v:,.2f}'; pc=W.pc; MIXN='1.0 with lots, two kinds of layers, 14 nm'
WAVE='1.0 with waves of 2 lines, 14 nm'
def wave():
    """the wave on 14 nm: its point values, the 10,000 draws like all others, and 10,000 fresh ones"""
    d=[json.loads(l) for l in G.DRAWS.read_text().splitlines()]; a,b=[next(x for x in d if x['x'] is None and x['new'] is q) for q in (False,True)]; return next(x for x in G.told() if x['name']=='14 nm'),a,b
def tried():
    """how many different designs for 250 words we have counted: every row of our result files that is another design, not another assumption"""
    w=[x['name'].split('|')[1] for x in W.told().values() if 'case' in x] if isinstance(W.told(),dict) else []; n=set()
    for k in W.told():
        if k.startswith(('rescore|','dense|')) and ' words' not in k: n.add(k.split('|')[1])
        if k.startswith('lots1|') and not any(z in k for z in ('at worst','dead','dearest','widest','uneven','the target')): n.add(k.split('|')[1])
    n|={(x['name'],x['how']) for x in V.told() if x['how'] not in ('steps','every')}|{(x['name'],x['x']) for x in X.told() if 'cannot' not in x['name'] and 'drawn' not in x['name'] and 'two states' not in x['name']}|{(x['name'],x['x']) for x in G.told() if 'drawn' not in x['name'] and 'cannot' not in x['name'] and x['name']!='28 nm'}
    return len(n)
def rows():
    """(name, {way of counting: (good, plain)}, draws) for every design, parts off where we have it; the fewest dollars lacking first"""
    t={(x['name'],x['how']):x for x in V.told()}; o=[(n,{k:t[n,k]['case'] for k in ('every','bad parts off')},t[n,'bad parts off']) for n in dict.fromkeys(x['name'] for x in V.told())]
    m=next(x for x in X.told() if x['name']=='two kinds of layers' and x['x']==X.BEST); o.append((MIXN,{'bad parts off':m['case']},X.drawn()[0])); q,z,_=wave(); o.append((WAVE,{'bad parts off':q['case']},z)); return sorted(o,key=lambda x:C.lacks(*x[1]['bad parts off']))
def check():
    """without parts switched off the costs are those of the rest of the page; nobody passes"""
    old={x[0]:x for x in C.rank()}; C.check(list(old.values())); r=rows()
    for n,c,x in r:
        if n in old: assert all(abs(c['every'][e]-old[n][1+e])<.3 for e in (0,1)),n
        g,p=c['bad parts off']; assert not (g<10 and p<50 and x['make']['u50']>x['n']/2),('a design passes: try to break it twice first',n)
    return r
def table():
    f=lambda c:' / '.join(D1(v) for v in c) if c else ''; over=lambda g,p:'<b>reached</b>, '+D1(p-50)+' above $50' if g<10 and p>=50 else D1(g-10)+' above $10, <b>plain reached</b>' if p<50 and g>=10 else D1(g-10)+' and '+D1(p-50)
    return H_('Design','Cost','And bad parts switched off','What lacks','Middle of 10,000 draws','Under $50','Under $40, the old line','With electricity: middle','Under $50','Under $40')+''.join(R_(n,f(c.get('every')),'<b>'+f(c['bad parts off'])+'</b>',over(*c['bad parts off']),D(x['make']['mid']),pc(x['make']['u50']),pc(x['make']['u40']),D(x['all']['mid']),pc(x['all']['u50']),pc(x['all']['u40'])) for n,c,x in check())+END
def line(name):
    return [(int(x['name'].split()[-1][:-1]),x['case'][1]) for x in X.told() if x['name'].startswith('cannot be saved') and (x['x']=='two')==(name=='two')]
def cut(name):
    """the largest tried share of faults that no spare saves with a plain cost under $50"""
    return max([k for k,v in line(name) if v<50] or [0])
def pic():
    o=[]; x=lambda k:60+k/100*480; y=lambda v:200-(v-40)/30*160; col={'two':'#1a4fa0','mix':'#b35c00'}
    o.append(f'<rect x="{x(0)}" y="40" width="480" height="{y(50)-40:.1f}" fill="#b00020" fill-opacity=".05"/><line x1="{x(30)}" x2="{x(30)}" y1="40" y2="200" stroke="#888" stroke-dasharray="4 3"/><text x="{x(30)+5}" y="52" font-size="10.5" fill="#555">our guess, plain: 30%</text>')
    for v in range(40,71,5): o.append(f'<line x1="{x(0)}" x2="{x(100)}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="{"#111" if v==50 else "#e3e3e3"}"/><text x="{x(0)-6}" y="{y(v)+4:.1f}" text-anchor="end" font-size="10.5">${v}</text>')
    for k in range(0,101,20): o.append(f'<text x="{x(k)}" y="217" text-anchor="middle" font-size="10.5">{k}%</text>')
    o.append('<text x="300" y="235" text-anchor="middle" font-size="10.5" fill="#555">share of the faults that no spare part can save</text><text x="60" y="20" font-weight="600">Plain cost of making</text>')
    for n in ('two','mix'):
        P=[(x(k),y(v),k,v) for k,v in line(n)]; assert all(40<v<70 for *_,v in P); o.append(f'<polyline points="{" ".join("%.1f,%.1f"%q[:2] for q in P)}" fill="none" stroke="{col[n]}" stroke-width="2"/>'+''.join(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="4" fill="{col[n]}" stroke="#fff" stroke-width="1.5"><title>{D1(v)} at {k}%</title></circle>' for a,b,k,v in P))
    for i,n in enumerate(('two','mix')): o.append(f'<line x1="{60+i*200}" x2="{78+i*200}" y1="255" y2="255" stroke="{col[n]}" stroke-width="2"/><text x="{83+i*200}" y="259">{("two states in every cell","two kinds of layers")[i]}</text>')
    return '<svg viewBox="0 0 560 268" style="width:100%;min-width:480px;max-width:680px" role="img" aria-label="Plain cost against the share of faults that no spare part can save" font-family="inherit" font-size="12" fill="#111">'+''.join(o)+'</svg>'
def page():
    r={x[0]:x for x in check()}; t={(x['name'],x['how']):x for x in V.told()}; L='1.0 with lots, 14 nm'; two=t[L,'bad parts off']; ev=t[L,'every']['case']; pr=t[L,'both']['case']; h,d,h_,d_=V.others(); m=X.told(); g=lambda n,x:next(q['case'] for q in m if q['name']==n and q['x']==x); mx,md=X.drawn(); b=g('two kinds of layers',X.BEST); dr=g('two kinds of layers, drawn area',X.BEST); k2,km=cut('two'),cut('mix'); F=lambda c:' / '.join(D1(v) for v in c); y=two['machine']
    assert pr[0]<two['case'][0] and pr[1]>two['case'][1] and two['case'][1]<50<two['case'][0]*5 and two['make']['u50']<5000 and mx['make']['u50']<5000 and md['make']['u50']<5000 and b[0]>10 and b[1]>50 and dr[0]>10
    return f"""<h3 id="salvage">Must one bad spot throw away the whole chip?</h3>
<p><b>No. Switching off the bad part takes the nearest design from {F(ev)} to {F(two['case'])}. The plain line is reached there, the good one is not, and {pc(two['make']['u50'])} of the draws are under $50, less than half. So the goal is not reached.</b> We write each model once. So we can test before that, leave the bad parts out, and note in a table where they are. Graphics chips and wafer-size chips do this already; the idea is not ours.</p>
<ul>
<li><b>What a part is:</b> {V.T.ZONE[0]:.0f} / {V.T.ZONE[1]:.0f} mm2 of multipliers and sensing circuits, with all cells above it. Spare parts take over, so the speed stays. The best number of spares is {y[0]['spare']} / {y[1]['spare']} for each chip. Chips that run out of spares are thrown away.</li>
<li><b>In the cost:</b> the spares, switches for each part ({T.OFF[0]:.0%} / {T.OFF[1]:.0%} more circuit), the table, {T.MORE[0]} / {T.MORE[1]} times the testing, longer wires, and faults that come in clumps or hit the part next door ({T.NEXT[0]:.0%} / {T.NEXT[1]:.0%}).</li>
<li><b>Not saved:</b> shorts in the power lines, shared circuits, a whole layer. We guess {T.KILL[0]:.0%} / {T.KILL[1]:.0%} of all faults and found no published number. Up to {k2}% the plain cost stays under $50, as the picture shows.</li>
<li><b>The same help for the others:</b> HBM and DDR5 already repair their chips. We still take 15% off, as if none were thrown away: {D(h_[0])} / {D(h_[1])} for HBM and {D(d_[0])} / {D(d_[1])} for DDR5 at 250 words, memory alone.</li>
</ul>
<div class="wide">{pic()}</div>
<h4>Two ideas that stay out</h4>
<ul>
<li><b>Pressing two layers with one plate</b> helps the good case and hurts the plain one: {F(pr)} in place of {F(two['case'])}. More faults and larger cells eat the saving. It is also not ours: Western Digital holds <a href="https://patents.google.com/patent/US9812506B1/en">US 9812506</a> and <a href="https://patents.google.com/patent/US9929214B2/en">US 9929214</a>. Google lists both as active, with the last day on April 15 and April 13, 2036. We found no measured device in them.</li>
<li><b>Power from the computer</b> saves nothing. A slot gives 75 W and the plain machine needs more. The parts that turn 12 V into less than 1 V stay, wherever they sit.</li>
</ul>
<h3 id="mix">Two states where it is read most, four states elsewhere</h3>
<p><b>Close, but not under the lines: {F(b)}, and {pc(mx['make']['u50'])} of the draws are under $50.</b> About 4% of the weights are read for every word, and they make up about 40% of the reading. They stay in two states, and so do the {X.BEST:.0%} of the experts that are called most. The rest goes into four states, which takes half the cells.</p>
"""+H_('Experts in two states','In the same layers','In two kinds of layers','Two kinds, area as drawn, worst end')+R_('all',F(g('two states','two')),'',F(g('two states, drawn area','two')))+''.join(R_(f'{x:.0%}',F(g('same layers',x)) if any(q['name']=='same layers' and q['x']==x for q in m) else '','<b>'+F(b)+'</b>' if x==X.BEST else F(g('two kinds of layers',x)) if any(q['name']=='two kinds of layers' and q['x']==x for q in m) else '',F(g('two kinds of layers, drawn area',x)) if any(q['name']=='two kinds of layers, drawn area' and q['x']==x for q in m) else '') for x in (.8,.6,.55,.5,.45,.4,.3,.2,.1,0.))+R_('none, all in four states',F(g('four states','four')),'','')+END+f"""
<ul>
<li><b>Why two kinds of layers:</b> four states leak into each other on long lines, so their lines must be short. In the same layer that holds back the cells with two states too. The circuits below are shared.</li>
<li><b>In the cost:</b> the circuits are sized for the busiest moment and not for the average, the slower reading of four states, and circuits that read both ways ({T.MODES[0]:.0%} / {T.MODES[1]:.0%} more, our guess).</li>
<li><b>We broke it ourselves.</b> An earlier count gave $9.95 / $49.1, under both lines. Then we found that calls gathering on few experts had been counted in our favor in the plain case, and that layers had been split into fractions. With both corrected it is above the lines.</li>
<li><b>With the area as drawn</b> (<a href="#drawn">worst end</a>) it is {F(dr)}, and {pc(md['make']['u50'])} of the draws are under $50. Here the plain cost is lower, because we otherwise count no shrinking at all in the plain case.</li>
<li><b>It rests on</b> film switches, printed layers, lots, four states in small cells, and a guessed area at 14 nm. None of it is confirmed. How unevenly the experts of V3.2 are called has not been measured either; we use a sister model.</li>
<li>If more than about {km}% of the faults cannot be saved, this row gets further above $50; at {km}% it is still under it.</li>
</ul>"""
def page14():
    q,a,b=wave(); F=lambda c:' / '.join(D1(v) for v in c); t={(x['name'],x['x']):x for x in G.told()}; z=lambda n,x=None:t['14 nm'+n,x]['case']; bx=G.best(); m=q['machine']; two='14 nm, two kinds of layers'; y=t[two,bx]['case']; bad=z(', drawn bad end'); k=z(', 30% cannot be saved'); old=next(x for x in V.told() if x['name']=='1.0 with waves of 2 lines' and x['how']=='bad parts off'); mx=next((x for x in map(json.loads,G.DRAWS.read_text().splitlines()) if x['x'] is not None and not x['new']),None)
    assert q['case'][0]>10 and q['case'][1]<50 and bad[1]<50 and k[1]<50 and y[1]>50; half=lambda r:('more' if r['make']['u50']>r['n']/2 else 'less')+' than half'
    return f"""<h3 id="wave14">The newest: waves of 2 lines on a base of 14 nm</h3>
<p><b>{F(q['case'])}: the plain cost is under $50, the good one is {D1(q['case'][0]-10)} above $10. So it does not pass.</b> Each line wakes one other, then a real switch follows. Below it is a newer base, and bad parts are switched off. All three were there before; putting them together is new here. Calculated, not built.</p>
"""+H_('Design','Making, good / plain','With five years of electricity','Middle of 10,000 draws','Under $50','With electricity: under $50')+R_('Waves of 2 on 28 nm',F(old['case']),'',D(old['make']['mid']),pc(old['make']['u50']),pc(old['all']['u50']))+R_('<b>Waves of 2 on 14 nm</b>','<b>'+F(q['case'])+'</b>',F(q['all']),D(a['make']['mid']),pc(a['make']['u50']),pc(a['all']['u50']))+R_('The same, 10,000 draws that we had not used to choose anything','the same','the same',D(b['make']['mid']),pc(b['make']['u50']),pc(b['all']['u50']))+R_('The same with two kinds of layers, '+('just what every word reads in two states' if bx==0 else f'{bx:.0%} of the experts in two states'),F(y),F(t[two,bx]['all']),*((D(mx['make']['mid']),pc(mx['make']['u50']),pc(mx['all']['u50'])) if mx else ('draws still running','','')))+END+f"""
<ul>
<li><b>Draws:</b> {half(a)} come under $50, and {half(b)} of the fresh ones. 9 of 10 land between {D(a['make']['lo'])} and {D(a['make']['hi'])}, the worst is {D(a['make']['worst'])}. The ranges are ours, the shares are not chances, and a design that fails outright is not in them.</li>
<li><b>What stops the good case:</b> it wants more than {m[0]['L']} layers, and we allow no more. Its layers cost {D1(m[0]['layers'])}, package and test {D1(m[0]['shell'])}, the wafer below {D1(m[0]['base'])}.</li>
<li><b>It holds at the worst ends we had written down before:</b> with the area as drawn {F(bad)}, and with 30% of all faults beyond saving {F(k)}.</li>
<li><b>Two kinds of layers do not help here.</b> Short lines need many more starting points for waves, and each needs a circuit: {F(y)}.</li>
<li><b>It uses more electricity</b> than lots, because a clock moves many lines. Five years of it add {D1(q['all'][0]-q['case'][0])} / {D1(q['all'][1]-q['case'][1])} for one person.</li>
<li><b>Not confirmed:</b> film switches, films of 3 V that fire evenly enough, pressed layers, the current of a small cell, and how much the circuit that takes over from a film shrinks. We found no measurement of any of them at this size.</li>
</ul>"""
if __name__=='__main__': print(page())
