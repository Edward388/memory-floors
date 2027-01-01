#!/usr/bin/env python3
"""Ten times cheaper than DDR5 with plain assumptions: what do the tricks that nobody has measured add? DeepSeek V3.2, 20 words, 3.6 bits; at 160 layers with 1 bit, and at the best point of flash. CALCULATED, NEVER BUILT. Plain end unless said.
Every set of tricks is a whole machine counted again, so a gain shared by two tricks is counted once. No plain assumption is changed.
Floor terms: circuits for speed (layers); the others change no term of the floor."""
import itertools,math
import bits as B
V=B.V; R,N,I,Q,F,S,H=V.R,V.N,V.I,V.Q,V.F,V.S,V.R.H; D=R.D32; KEYS=('volt','layers','good')     # the fourth, the conversation in flash, is in every set unless taken out
# Dec 31, 2026: 'guess words whose experts are being read anyway' is no longer counted. EcoSpec (arXiv 2607.12696, tables 1 and 3) did it on DeepSeek-V3.1: 31.4 -> 31.2 different experts for a layer and step, 2.85 -> 2.79 words kept
SHARE=dict(before=31.4,after=31.2,kept=(2.85,2.79),n=5)
NAME=dict(volt='Pass voltage 3.8 V',layers='Charge the lines once, read 8 layers',good='Find bad chips before packing: 1 in 1,000 slips through, not 1 in 100',flash='Conversation in flash, no DRAM')
PLAN={'160':((1,1,1),160),'best':((1,1.5,2,.3),96)}
def natural():
    """part of the experts that neighbouring words share by themselves in V3.1, read from 31.4: 5 words checked at once (four guesses and the word before; with four words even chance would give less than 31.4)"""
    n=D['N']; k=math.log(1-SHARE['before']/256)/math.log(1-1/n); return 1-(k-1)/(SHARE['n']-1),[256*(1-(1-1/n)**w) for w in (4,5)]
def ours(t,e=1,r=20,at='160',flash=True,share=None):
    """(memory alone, processor, years, W, pieces, chips)"""
    pl,L=PLAN[at]; v=B.machine(e,*pl,L=L,t=t,r=r,share=share); o=dict(v['o']); n=v['n']; k=n
    if not flash:            # back to 16 GB of DRAM: its chips, their places, their test; the flash that held the conversation goes
        m=16*S.DDR[e]; z=D['kv']*B.kept(L)[e]; c=R.P.cost(1,e)/R.P.WIDE[e]*R.layer(e,L)*z*Q.RES; k=n+8; bad=.001 if 'good' in t else H.BAD[e]; o['cells']-=c; o['DRAM']=m; o['packages']=max(1,round(k/20))*H.BIG[e]+k*Q.WIRE[e]; o['test']=k*R.M.TEST[e]*H.QUICK; o['thrown away']=((1/(1-bad))**(k/max(1,round(k/20)))-1)*sum(o[x] for x in ('cells','reading circuits','DRAM','packages','test'))
    p=V.chip(e,v['mm'],v['fl'],n*80); return sum(o.values()),p,v['life'],v['W'],o,n
def ddr(e=1,r=20):
    """DDR5 with the one trick it can use as well: its conversation in flash, if cheaper (cells alone are charged, in its favour)"""
    import timing as T
    b=R.ddr(D,e,r,True); best=(b['cost'],b['n'],V.proc(e,r,'ddr',D,b['n'],B=None if b['mm'] is None else sum(R.traffic(D,e,r)[:2])*b['up'])); fl,dr=min((R.traffic(D,e,r,s)[:2] for s in (True,False))); z=N.person()[e]*D['kv']*Q.RES; more=R.SHELL(e)+R.P.cost(1,e)*z/R.P.WIDE[e]*R.layer(e)
    def f(up): c,n,_=R.MA.modules(e,D['gb']+1,fl*up); return dict(cost=c+more,n=n)
    o=T.choose(f,e,r,D,fl,T.DRAMT,dr)
    if o['cost']<best[0]: best=(o['cost'],o['n'],T.price(o['mm'])+V.proc(e,r,'ddr',D,o['n'],B=1e9)-T.price(T.need(e,r,1e9,T.DRAMT,d=T.data(e,D))))
    return best[0],best[2],best[1]
def sets(e=1,r=20,at='160'): return {t:ours(t,e,r,at) for k in range(4) for t in itertools.combinations(KEYS,k)}
def times(c,x): return x[0]/c[0],(x[0]+x[1])/(c[0]+c[1])
ALL=KEYS
ORDER=(('volt','<a href="#test">Our experiment</a>, down to 3.8 V','a board with raw commands; 1 to 2 weeks; perhaps the maker\'s command'),
       ('flash','Write and erase 1-bit flash 50,000 times, keep each page for a day, count wrong bits','one chip and a test board; weeks'),
       ('layers','Keep the unread lines charged while 8 layers are read in turn; see if harm goes with time, and if the eighth read is as clean as one alone','the maker\'s test mode'),
       ('good','Test thousands of chips before packing and see how many fail after it','a production line'))
def table():
    x=ddr(); f=lambda c:f'${c[0]:.1f}; {x[0]/c[0]:.1f}; {F.z2(c[2])}'; r=[]
    for k,m,w in ORDER:
        one=['in all rows' if k=='flash' else f(ours((k,),at=a)) for a in PLAN]; no=[f(ours(ALL,at=a,flash=False) if k=='flash' else ours(tuple(j for j in ALL if j!=k),at=a)) for a in PLAN]; r.append(F.row(NAME[k],one[0],no[0],one[1],no[1],m,w))
    a=[ours((),at=q) for q in PLAN]; b=[ours(ALL,at=q) for q in PLAN]; r.insert(0,F.row('<b>As on this page: no trick but the conversation in flash</b>',f'<b>{f(a[0])}</b>','',f'<b>{f(a[1])}</b>','','','')); r.append(F.row('<b>All four</b>',f'<b>{f(b[0])}</b>','',f'<b>{f(b[1])}</b>','','',''))
    return F.head('Trick','160 layers, 1 bit: alone','160 layers: if this one fails and the rest hold','Best point: alone','Best point: if this one fails','What to measure','What it takes').replace('<table>','<table style="min-width:62em">')+'\n'.join(r)+F.END
def page():
    return '''<h3 id="ten">Ten times cheaper than DDR5, with plain assumptions too?</h3>
<p><b>Not yet: 8.3 times today. If four tricks are confirmed it is 9.7 times with our machine of 160 layers, and 11.7 times with the best point of flash.</b> The aim is $63 for the memory alone, a tenth of DDR5. Our machine is at $75. We changed no plain assumption to get there. Calculated, not built. Each box gives the cost, the times cheaper than DDR5, and the years of life, with plain assumptions.</p>
'''+table()+'''
<ul>
<li><b>Our machine does not reach ten, even with all four:</b> $64. The <a href="#best">best point</a>, with 96 layers and 1 to 2 bits in a cell, is at 9.7 today, a little short of ten, and its 1.5 bits are not measured. With all four it is $53.</li>
<li><b>Each set of tricks is a whole machine counted again,</b> so a gain that two tricks share is counted once.</li>
<li><b>Dropped: guess words whose experts are being read anyway.</b> Almost no effect on DeepSeek. <a href="https://arxiv.org/abs/2607.12696">EcoSpec</a> did it on DeepSeek-V3.1: 31.4 different experts for a layer became 31.2, and the words kept fell from 2.85 to 2.79. Other models gain more: 23.7 to 20.5 with Qwen3-235B, 11.6 to 10.6 with GPT-OSS. None of this was measured on V3.2. We had counted $59.8 and 10.4 times with this trick and 332 layers. Without it that was $63.4, so we take 10.4 back.</li>
<li><b>Neighbouring words do share some experts by themselves.</b> From the same 31.4 we work out about 22% for DeepSeek-V3.1, if five words are checked at once. We still count 3%, pure chance, in the plain case. With 22% our machine would cost $74. We do not count that until it is measured on V3.2.</li>
<li><b>We counted it ourselves on two small public models, not on V3.2.</b> In DeepSeek-V2-Lite the next word shares 26 to 31% of its experts, and 11 to 15% would be chance. Five words in a row ask for about 20 different experts of 30. In OLMoE it is 36 to 47%, and 21 to 24 of 40. Five kinds of text, 6,144 words each.</li>
<li><b>If the conversation cannot stay in flash,</b> the tricks that are left give 7.9 times with our machine and 9.3 with the best point. With no trick at all, and the conversation in DRAM, it is 6.4 and 7.3 times.</li>
<li><b>DDR5 gets the same tricks.</b> It can keep the conversation in flash as well. That does not make it cheaper here, because it needs its modules, 7 / 10 of them, for their size and speed. It is not charged for bad chips at all.</li>
<li><b>The whole machine, with its processor:</b> 6.6 times cheaper today, 7.6 with all four, and 8.8 with all four at the best point. The processor costs us $19 to $21 and it hardly shrinks.</li>
<li><b>Good assumptions</b> give 7.7 times with our machine. Fewer layers help the plain case and cost more in the good one.</li>
</ul>
'''
if __name__=='__main__':
    import re
    print(re.sub('<[^>]+>','|',table()).replace('||','|')); x=ddr(); print('DDR5',x,'a tenth',x[0]/10); print('experts shared by themselves in V3.1, D:',natural())
    for at in PLAN:
        for e in (1,0):
            print(at,'plain' if e else 'good')
            for t,c in sorted(sets(e,at=at).items(),key=lambda u:u[1][0]): print(f'  {"+".join(t) or "none":<18} ${c[0]:.2f} + {c[1]:.1f}, {c[2]:.1f} y, {c[3]:.0f} W, {c[5]} chips | memory {times(c,ddr(e))[0]:.2f}, whole {times(c,ddr(e))[1]:.2f} times')
        a,b=ours((),at=at),ours(ALL,at=at); print(f'  no trick at all, conversation in DRAM: ${ours((),at=at,flash=False)[0]:.1f} = {x[0]/ours((),at=at,flash=False)[0]:.1f} times; if neighbours share as in V3.1: ${ours((),at=at,share=natural()[0])[0]:.1f}; the dropped trick, .332: ${ours((),at=at,share=.332)[0]:.1f}')
        g=[(B.machine(1,*p,L=L,t=ALL),p,L) for p in B.SAME+B.MIX for L in B.LAY]; g=[y for y in g if y[0]['life']>=5]; y=min(g,key=lambda y:y[0]['cost'])
    print('best point searched again with all tricks:',round(y[0]['cost'],1),round(y[0]['life'],1),y[1],y[2])
