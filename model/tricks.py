#!/usr/bin/env python3
"""Ten times cheaper than DDR5 with poor assumptions: which unmeasured tricks would it take? DeepSeek V3.2, 20 words, 3.6 bits. CALCULATED, NEVER BUILT. Poor end unless said.
Every set of tricks is a whole machine counted again, so a gain shared by two tricks is counted once. No poor assumption is changed.
Floor terms: reads for a word (share), circuits for speed (layers); the others change no term of the floor."""
import itertools,math
import v32 as V
R,N,I,Q,F,S,H=V.R,V.N,V.I,V.Q,V.F,V.S,V.R.H; D=R.D32; KEYS=('share','volt','layers','good')     # the fifth trick, the conversation in flash, is in every set unless taken out
NAME=dict(share='Guess words whose experts are being read anyway',volt='Pass voltage 3.8 V',layers='Charge the lines once, read 8 layers',good='Find bad chips before packing: 1 in 1,000 slips through, not 1 in 100',flash='Conversation in flash, no DRAM')
def ours(t,e=1,r=20,flash=True):
    """(memory alone, processor, years, W, pieces, chips)"""
    c=R.P.LOW if 'volt' in t else R.P.BASE; L=8 if 'layers' in t else 1; z=None
    if flash: z=[N.spare(R.DS,x,N.DAY[x]*R.DS['kv']/N.WORDS,N.OUT[x]/20,c,L)[0] for x in (0,1)]
    b=H.BAD
    if 'good' in t: H.BAD=(.001,.001)
    v=R.ours(D,e,r,cell=c,layers=L,share=.332 if 'share' in t else None,zero=z); H.BAD=b
    p=(V.work(e,r)+v['fl']*Q.CODE*I.EA[e]/I.SC[e]+v['n']*80*I.PHY[e])*I.FAB/(S.A*R.CI.YC)+I.PKG[e]+R.M.TEST[e]; return v['cost'],p,v['life'],v['watts'],v['o'],v['n']
def ddr(t,e=1,r=20):
    """DDR5 with the tricks it can use as well: guesses that share experts; and, if cheaper, its conversation in flash (cells alone are charged, in its favour)"""
    o=F.OV
    if 'share' in t: F.OV=(.332,)*2
    best=R.ddr(D,e,r)[:2]
    fl,dr,_,need,_=min((R.traffic(D,e,r,s) for s in (True,False)),key=lambda x:x[0]+x[1]); F.OV=o
    c,n,_g=R.MA.modules(e,D['gb']+1,fl); z=N.person()[e]*D['kv']*Q.RES; c+=R.SHELL(e)+R.P.cost(1,e)*z/R.P.WIDE[e]
    if c<best[0]: best=(c,n)
    return best[0],V.proc(e,r,'ddr',None,best[1]),best[1]
def sets(e=1,r=20): return {t:(ours(t,e,r),ddr(t,e,r)) for k in range(5) for t in itertools.combinations(KEYS,k)}
def times(x): (c,p,*_),(d,q,_n)=x; return d/c,(d+q)/(c+p)
def least(e=1):
    """smallest sets that reach ten times"""
    s=sets(e); ok=[t for t in s if times(s[t])[0]>=10]; return [t for t in ok if not any(set(u)<set(t) for u in ok)]
ALL=KEYS
def pieces():
    a=ours(())[4]; b=ours(ALL)[4]; say=dict(cells='Cells, 1 bit',packages='Packages and wires',test='Test',controller='Controller in the circuit wafer'); say.update({'reading circuits':'Circuits that read','thrown away':'Thrown away for a bad chip','board, power':'Power chip'})
    how=dict(cells='&ndash;',packages='fewer chips: 8, not 12',test='fewer chips',controller='&ndash;'); how.update({'reading circuits':'8 layers on one charge; fewer reads for a word','thrown away':'bad chips found before packing','board, power':'&ndash;'}); r=[]
    for k in sorted((k for k in a if k!='DRAM'),key=lambda k:-a[k]): r.append(F.row(say[k],f'${a[k]:.1f}',f'${b[k]:.1f}',f'${max(0,a[k]-b[k]):.1f}',how[k]))
    r.append(F.row('<b>All</b>',f'<b>${sum(a.values()):.1f}</b>',f'<b>${sum(b.values()):.1f}</b>',f'<b>${sum(a.values())-sum(b.values()):.1f}</b>','')); return F.head('Piece, poor assumptions','Now','With all tricks','Saved','By what')+'\n'.join(r)+F.END
ORDER=(('share','Software alone: run the model on ordinary text and count how many experts neighbouring words share, and how many guesses are still right','none to buy; a large computer for days'),
       ('flash','Write and erase 1-bit flash 50,000 times, keep each page for a day, count wrong bits','one chip and a test board; weeks'),
       ('volt','<a href="#test">Our experiment</a>, down to 3.8 V','the same board; 1 to 2 weeks; perhaps the maker\'s command'),
       ('layers','Keep the unread lines charged while 8 layers are read in turn; see if harm goes with time, and if the eighth read is as clean as one alone','the maker\'s test mode'),
       ('good','Test thousands of chips before packing and see how many fail after it','a production line'))
def table():
    r=[]; a,d=ours(()),ddr(()); al,dl=ours(ALL),ddr(ALL)
    f=lambda c,d:f'${c:.1f}; {d/c:.1f}'
    for i,(k,m,w) in enumerate(ORDER,1):
        if k=='flash': one='(in all rows)'; x,y=ours(ALL,flash=False),dl
        else: o,q=ours((k,)),ddr((k,)); one=f(o[0],q[0]); t=tuple(j for j in ALL if j!=k); x,y=ours(t),ddr(t)
        r.append(F.row(i,NAME[k],one,f(x[0],y[0]),m,w))
    r.append(F.row('','<b>None of 1, 3, 4, 5: today</b>',f'<b>{f(a[0],d[0])}</b>','','','')); r.append(F.row('','<b>All five</b>',f'<b>{f(al[0],dl[0])}</b>','','',''))
    return F.head('Order','Trick','Alone: cost; times cheaper than DDR5','If this one is wrong and the rest hold','What to measure','What it takes').replace('<table>','<table style="min-width:56em">')+'\n'.join(r)+F.END
if __name__=='__main__':
    import re
    for t in (pieces(),table()): print(re.sub('<[^>]+>','|',t).replace('||','|'),'\n')
    for e in (1,0):
        print('poor' if e else 'good'); s=sets(e)
        for t,x in sorted(s.items(),key=lambda u:-times(u[1])[0]): print(f'  {"+".join(t) or "none":<26} ours ${x[0][0]:.2f} + {x[0][1]:.1f}, {x[0][2]:.1f} y, {x[0][3]:.0f} W, {x[0][5]} chips | DDR5 ${x[1][0]:.1f} + {x[1][1]:.1f}, {x[1][2]} modules | memory {times(x)[0]:.2f}, whole {times(x)[1]:.2f} times')
    print('smallest sets that reach 10:',least()); a,b=ours(()),ours(ALL); sm=sum(a[0]-ours((k,))[0] for k in KEYS); print(f'saved one by one, added up ${sm:.1f}; together ${a[0]-b[0]:.1f}')
