#!/usr/bin/env python3
"""The part of the page that shows where it ends: floors in layers, one picture, the far end, what is proved, counted, measured and guessed. Every number comes from the other programs. usage: endpage.py"""
import math,json,functools,sys
import twice as TW,twiceflash as FL,design1 as X1,lots1 as M
T,E,DN=X1.T,X1.E,X1.DN; R=FL.R; D_=TW.D_; H_,R_,END=T.F.head,T.F.row,T.F.END; e2=(0,1)
REPO='https://github.com/Edward388/memory-floors/blob/main/lean/'
MARK=dict(P=('proved','#1b7f4b'),C=('counted','#1a4fa0'),M=('measured','#8a3ffc'),G=('guessed','#b35c00'))
def m(*k): return ' '.join(f'<span style="white-space:nowrap;color:#fff;background:{MARK[x][1]};border-radius:4px;padding:0 .4em;font-size:.82em">{MARK[x][0]}</span>' for x in k)
lean=lambda f,t:f'<a href="{REPO}{f}.lean">{t}</a>'
@functools.lru_cache(None)
def way(a=None):
    """floor of this kind of memory: the layers alone, as many as you like; wafers, circuits, package for nothing. cells and price of a layer as in the design we aim at"""
    st=DN.split(X1.AIM)[2]; return tuple((lambda o:o['L']*o['cells']*E.DRAW[e]*st[e]/E.S.A if hasattr(E,'S') else o['L']*o['cells']*E.DRAW[e]*st[e]/R.S.A)(X1.pieces(X1.AIM,e)[0]) for e in e2)
@functools.lru_cache(None)
def val():
    t=FL.told(); v=next(x for x in t['table'] if x['name']=='V3.2' and x['r']==20); w=TW.told(); g=M.ends(); F=X1.T; import fewbits as B
    d=B.side((3.6,250)); return dict(hbm=v['hbm']['make'],ddr=v['ddr']['make'],ddr250=d['ddr'],flash=v['ours']['make'],new=[c[0] for c in w['rescore|now']['case']],aim=[c[0] for c in w['dense|printed layers']['case']],lots=[g[i]['all']-g[i]['five'] for i in (4,5)],far=[c[0] for c in w['dense|four states, printed layers, weights of 3 bits']['case']],way=way(),ffl=[sum(R.floor(R.D32,e,20,True)) for e in e2],
      r=dict(flash=t['shaken']['now']['make'],new=w['rescore|now']['make'],aim=w['dense|printed layers']['make'],lots=w['lots1|lots for the rows only, the switch of a block in film too']['make'],far=w['dense|four states, printed layers, weights of 3 bits']['make']))
MAT=(.0032,.0039); WALLC=(.6e-9,1.3e-9)      # floor3.py and onewall.py, 302 GB; web/check.py compares them with the page
COL=(('hbm','HBM','250',None),('ddr250','DDR5','250',None),('ddr','DDR5','20',None),('flash','Flash','20','flash'),('new','New,','250','new'),('aim','Design','250','aim'),('lots','Lots','250','lots'),('ffl','Floor,','20',None),('way','Floor,','250',None))
SUB=dict(new='today',aim='1.0',ffl='flash',way='new')
def pic():
    """cost upward in steps of ten; wide bar good to plain, thin line 9 of 10 draws, tick the middle"""
    v=val(); W,H=360,520; x0,y0,y1=36,24,360; lo,hi=math.log10(3),math.log10(5000); y=lambda c:y1-(math.log10(c)-lo)/(hi-lo)*(y1-y0); s=(W-x0-4)/len(COL); o=[f'<svg viewBox="0 0 {W} {H}" style="width:100%;max-width:620px" role="img" aria-label="Cost of making the memory for DeepSeek V3.2, on a scale of tens: HBM, DDR5, flash, our designs and the floors. The numbers are in the table below." font-family="inherit" fill="#111">']
    o.append(f'<text x="{x0}" y="13" font-size="10.5">Cost of making, $. Each line is a step of 2 or 5</text>')
    for c in (5,10,20,50,100,200,500,1000,2000,5000): b=c in (10,100,1000); o.append(f'<line x1="{x0}" x2="{W-2}" y1="{y(c):.1f}" y2="{y(c):.1f}" stroke="{"#9aa" if b else "#e3e6ec"}" stroke-width=".7"/><text x="{x0-4}" y="{y(c)+3.5:.1f}" font-size="10" text-anchor="end">{c:,}</text>')
    for g,l in ((50,'goal, plain $50'),(10,'goal, good $10')): o.append(f'<line x1="{x0}" x2="{W-2}" y1="{y(g):.1f}" y2="{y(g):.1f}" stroke="#b3261e" stroke-width="1.1" stroke-dasharray="4 3"/><text x="{x0+3}" y="{y(g)-3:.1f}" font-size="9.5" fill="#b3261e">{l}</text>')
    for i,(k,n,w,r) in enumerate(COL):
        x=x0+s*(i+.5); a,b=v[k]; col='#777' if k in ('hbm','ddr','ddr250') else '#1b7f4b' if k in ('way','ffl') else '#1a4fa0'
        if r: q=v['r'][r]; o.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{y(q["hi"]):.1f}" y2="{y(q["lo"]):.1f}" stroke="#111" stroke-width="1.3"/><line x1="{x-9:.1f}" x2="{x+9:.1f}" y1="{y(q["mid"]):.1f}" y2="{y(q["mid"]):.1f}" stroke="#111" stroke-width="2"/>')
        o.append(f'<rect x="{x-6:.1f}" y="{y(b):.1f}" width="12" height="{max(3,y(a)-y(b)):.1f}" rx="2" fill="{col}" fill-opacity=".75"/>')
        o.append(f'<text x="{x:.1f}" y="{y1+14}" font-size="10" text-anchor="middle">{n}</text><text x="{x:.1f}" y="{y1+26}" font-size="10" text-anchor="middle">{SUB.get(k,"")}</text><text x="{x:.1f}" y="{y1+39}" font-size="9.5" text-anchor="middle" fill="#555">{w}</text>')
    o.append(f'<text x="{x0}" y="{y1+52}" font-size="9.5" fill="#555">bottom row: words a second</text>')
    yy=y1+66; o.append(f'<path d="M{x0} {yy} l8 -5 l8 10 l8 -10 l8 10 l8 -5 H{W-4}" fill="none" stroke="#9aa"/><text x="{x0}" y="{yy+19}" font-size="10.5">Far below this picture:</text><text x="{x0}" y="{yy+35}" font-size="10.5" fill="#1b7f4b">material, cells of today: a third of a cent</text><text x="{x0}" y="{yy+51}" font-size="10.5" fill="#1b7f4b">material, cells at the wall: a billionth of a dollar</text>')
    o.append(f'<rect x="{x0}" y="{H-25}" width="12" height="8" rx="2" fill="#1a4fa0" fill-opacity=".75"/><text x="{x0+16}" y="{H-17}" font-size="10">good to plain</text><line x1="{x0+98}" x2="{x0+98}" y1="{H-29}" y2="{H-12}" stroke="#111" stroke-width="1.3"/><line x1="{x0+91}" x2="{x0+105}" y1="{H-21}" y2="{H-21}" stroke="#111" stroke-width="2"/><text x="{x0+110}" y="{H-17}" font-size="10">9 of 10 draws, and the middle</text>'); return '\n'.join(o)+'</svg>'
two=lambda a:' / '.join(D_(x) if x>=9.95 else f'${x:.1f}' for x in a)
def layers():
    v=val(); r=v['r']; rg=lambda k:f"middle {D_(r[k]['mid'])}; 9 of 10: {D_(r[k]['lo'])} to {D_(r[k]['hi'])}; worst {D_(r[k]['worst'])}"
    return H_('Layer','Cost of making, good / plain','What stands in the way','How we know')+''.join(R_(*x) for x in (
     ('<b>HBM today</b>',two(v['hbm']),'nine stacks are needed just to hold the model',m('C')+' from '+m('M')+' sizes and '+m('G')+' wafer costs'),
     ('<b>Our design today,</b> new memory, 250 words a second',two(v['new']),'layers and the wafers under them, multipliers, line ends',m('C','G')),
     ('<b>The design we aim at,</b> Design 1.0',two(v['aim'])+f' ({rg("aim")})','four things nobody has confirmed, below',m('C','G')),
     ('<b>Lines that draw lots,</b> our third chip',two(v['lots'])+f' ({rg("lots")})','lines that sort themselves; nobody has shown it running',m('C','G')),
     ('<b>The end of this way:</b> as many layers as you like, and wafers, circuits and package for nothing',two(v['way']),'each layer must still be laid down and printed. Getting lower needs more bits in a cell, smaller cells or a cheaper layer',m('P')+' '+lean('Floor','that no design of this kind gets under it')+'; '+m('G')+' price of a layer'),
     ('<b>Material alone,</b> cells of today','a third of a cent: $0.0032 / $0.0039','atoms must be there. Nothing is paid for putting them in place',m('C')),
     ('<b>The wall of physics:</b> cells as small as keeping a bit for three days allows','about a billionth of a dollar','a bit leaves by heat or through its wall, so the wall needs a height and a thickness',m('P')+' '+lean('OneWall','if the wall is square')+', and '+lean('Tower','for every memory within this definition, the height')+'; '+m('M')+' price of silicon')))+END
LOST=(('One film that is memory and switch','no2','its holes cannot be made deep enough, and reads wear it'),('Flash with a little DRAM, and three layers, for ordinary computers','no3','they ask for addresses that nobody can guess ahead'),('Ferroelectric cells','main','too little charge in a cell, and few layers: $40 / $2,484'),('Resistance cells for the model','main','half-chosen cells leak: $24 / $272'),('Contents printed in the plant','printed','a new set of plates for each model'),('A film as large as a table, for $1','dollar','$8.9 / $671, a range from a theory'),('A wave through 64 lines','waveleft','it stops in films that are as uneven as real ones'),('Lots for both directions','thirdcost','moving every crossing line takes 199 W'),('Random numbers in place of weights','seeds','at most a quarter of a bit for each weight can be won'),('Many people at once','center','with plain assumptions the conversations cost more than in HBM'))
def page():
    v=val(); r=v['r']; a=TW.told(); fa=a['dense|four states, printed layers, weights of 3 bits']['make']; w=a['design1|circuit that tells 0 from 1 at its worst']['make']; u=lambda k:a['design1|'+k]['make']['mid']
    import cross; s4=sorted((x for x in cross.rank() if 'four states' in x[0]),key=lambda x:x[1]); assert len(s4)==2 and all(x[3]['make']['u10']==0 and x[1]<10<50<x[2] for x in s4)
    far=lambda n,k,t:R_(n,'<b>'+(D_(v[k][0]))+'</b>',D_(v[k][1]),D_(r[k]['mid']),D_(r[k]['lo'])+' to '+D_(r[k]['hi']),D_(r[k]['worst']),t)
    return f"""<h2 id="end">Where does it end?</h2>
<p><b>How cheap can this memory become, and what stops it?</b> Each layer below asks for less than the one above it. DeepSeek V3.2, 303 GB, one person. No layer has been built. A floor is a limit, not a value that can be reached.</p>
<p>{m('P')} checked by a computer, if the named assumptions hold &middot; {m('C')} by our programs &middot; {m('M')} by others, in real devices &middot; {m('G')} our own estimate</p>
<div class="wide">{pic()}</div>
{layers()}
<h3 id="far">The far end: if every assumption is the good one</h3>
<p><b>{D_(s4[0][1])} to {D_(v['aim'][0])}. None of our 10,000 draws came that low in any of these designs.</b> The two lowest keep four states in a cell on a base of 14 nm; they are also on the <a href="#score">scoreboard</a>. The good case needs all its luck at once. So read it together with the range beside it. Those two are under $10 with good assumptions, but not under $50 with plain ones, so the goal is not reached. This table does not switch off bad parts; <a href="#score">with that</a> the lowest is {D_(min(x[1]['bad parts off'][0] for x in __import__('salvpage').rows()))}.</p>
"""+H_('Design','Everything good','Plain','Middle','9 of 10 land between','Worst','What it rests on')+far('Design 1.0','aim','<a href="#musttrue">four unconfirmed things</a>')+far('Lines that draw lots','lots','those, and <a href="#third">lines that sort themselves</a>')+far('Design 1.0, four states in a cell, weights of 3 bits','far','those, and a model that stays good at 3 bits. <a href="#fewbits">A sister model did not</a>')+''.join(R_(x[0].replace('1.0','Design 1.0',1),f'<b>${x[1]:.1f}</b>',D_(x[2]),D_(x[3]['make']['mid']),D_(x[3]['make']['lo'])+' to '+D_(x[3]['make']['hi']),D_(x[3]['make']['worst']),'those, lots where named, and four states in many cells') for x in s4)+END+f"""
<p>We chose the ranges, the shares are not chances, and a design that fails outright is not in them.</p>
<h3 id="true">What must be true</h3>
<ol>
<li><b>A circuit can tell 0 from 1 fast and small.</b> At its worst the middle of Design 1.0 goes from {D_(u('aim'))} to {D_(w['mid'])}. {m('G')}</li>
<li><b>A switch in a thin film holds 3 to 4 V.</b> If not: {D_(u('film switch fails'))}. {m('M')} for larger ones, {m('G')} at our size</li>
<li><b>A very small cell still passes enough current.</b> If not: {D_(u('small cells pass little current'))}. {m('G')}</li>
<li><b>Printing a layer is cheaper than exposing it.</b> If not: {D_(u('printing is no cheaper'))}. {m('G')} from a cost model of others</li>
<li><b>The oxide stands five years of reading.</b> If not, there is no such memory. {m('G')}</li>
</ol>
<p>Three experiments decide: <a href="#test">flash at 0.3 V less</a>, <a href="#testchip">a small test chip</a>, <a href="#filmtest">a film switch</a>. <a href="#threetests">What each needs and when it passes</a>.</p>
<h3 id="lost">Ways that did not work, and why</h3>
<ul>
"""+''.join(f'<li><a href="#{i}">{n}</a>: {t}.</li>\n' for n,i,t in LOST)+"""</ul>
<p>All details follow below. Many parts of this are the work of others; <a href="#others">they are named here</a>.</p>
"""
def power():
    """under the machine table: flash, HBM and DDR5 with five years of electricity, two ways of reading"""
    o=[]; p=lambda a:' / '.join(D_(x) for x in a)
    for x in FL.told()['table']: o.append(R_({'V3.2':'DeepSeek V3.2','K3':'Kimi K3'}[x['name']],x['r'],*['<b>'+p(x['ours'][k])+'</b>' for k in ('make','once','each')],*[p(x[s][k]) for s in ('hbm','ddr') for k in ('make','once','each')]))
    s=FL.told()['shaken']['now']; q=lambda k:f"{D_(s[k]['mid'])}, 9 of 10 between {D_(s[k]['lo'])} and {D_(s[k]['hi'])}"
    return f"""<h3 id="power">With five years of electricity</h3>
<p><b>It depends on how a question is read.</b> In one go, the weights are read once for all its words, and electricity hardly counts. Word by word, all of them are read again for each, and in the plain case electricity costs more than our memory. Goals are judged on making alone.</p>
"""+H_('Model','Words a second','Ours: making','question in one go','word by word','HBM3E: making','question in one go','word by word','DDR5: making','question in one go','word by word')+''.join(o)+END+f"""
<ul>
<li>Memory alone, good / plain. 10,000 words written and 140,000 read a day, $0.12 / $0.30 for a kWh. Nothing runs when nobody asks. The processor's electricity is left out for all three.</li>
<li><b>In the 10,000 draws</b> for V3.2 at 20 words: making {q('make')}; in one go {q('once')}; word by word {q('each')}. Here the watts stay at the plain end and the price of electricity moves. We chose the ranges, and the shares are not chances.</li>
<li>"In one go" leaves out the little that a question still needs: its conversation, and the weights read once.</li>
</ul>
"""
if __name__=='__main__': v=val(); print({k:x for k,x in v.items() if k!='r'}); print(len(page()),len(power()))
