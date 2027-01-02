#!/usr/bin/env python3
"""The designs that come near both new lines, $10 good and $50 plain, on a base of 14 nm; and two tries to break the one that crosses them. Rule: docs/cross.md, written before the run. CALCULATED, NEVER BUILT. usage: cross.py [draws], cross.py again"""
import sys,json,pathlib
import twice as W,lots1 as M,dense as DN,design1 as X1,ten as T
from concurrent.futures import ProcessPoolExecutor
from ends import put
FOUR={k:v for k,v in dict(DN.DES)['four states'].items() if k not in DN.S2_}
A14={**X1.AIM,'node':'14'}; B14={**A14,**FOUR}
DES=(('base of 14 nm','new',A14),('lots, base of 14 nm','lots',A14),('four states, base of 14 nm','new',B14),('lots and four states, base of 14 nm','lots',B14))
OUT=pathlib.Path(__file__).resolve().parent.parent/'results/cross.txt'
def point(a):
    """[good, plain] of the target and of lots for the rows, making alone"""
    with put(X1,AIM=a): o=getattr(M.ends,'__wrapped__',M.ends)()
    return [[o[i]['all']-o[i]['five'] for i in p] for p in ((0,1),(4,5))]
def tabof(a,stiff):
    with put(T,STIFF=stiff): return DN.table(a)[0]
def work(j):
    how,a,stiff,tab,us=j
    with put(T,STIFF=stiff),put(X1,AIM=a): return [W.pair('lots','film',250.,tab,u) if how=='lots' else W.pair('new',a,250.,tab,u) for u in us]
def sums(c): s=sorted(c); n=len(s); z=lambda f:s[min(n-1,int(f*n))]; return dict(mid=z(.5),lo=z(.05),hi=z(.95),worst=s[-1],**{f'u{x}':sum(v<x for v in s) for x in (10,40,50)})
def main(n):
    f=open(OUT,'w'); put_=lambda o:(f.write(json.dumps(o)+'\n'),f.flush(),print(o,flush=True))
    for nm,st in (('as counted',(False,False)),('circuit that tells 0 from 1 does not shrink, plain',(False,True)),('the same, good and plain',(True,True))):
        with put(T,STIFF=st): a,b=point(A14),point(B14)
        put_(dict(point=nm,**dict(zip([d[0] for d in DES],(a[0],a[1],b[0],b[1])))))
    st=(False,True); us=M.draws(n); keys=sorted(us[0]); last=DES[3]
    with ProcessPoolExecutor(8) as p:
        runs=[(nm,h,a,{}) for nm,h,a in DES]+[(last[0]+'; at its dearest: '+k,last[1],last[2],{k:1.}) for k in keys]; tabs=[tabof(a,st) for a in (A14,B14)]
        m=n//5 if n>=1000 else n         # one guess held at its end: a fifth of the draws is enough for the middle
        fu=[[p.submit(work,(h,a,st,tabs[a is B14],[{**u,**o} for u in (us[:m] if o else us)[i::16]])) for i in range(16)] for _,h,a,o in runs]
        for (nm,h,a,o),g in zip(runs,fu):
            c=[x for q in g for x in q.result()]; put_(dict(name=nm,n=len(c),make=sums([x[0] for x in c]),all=sums([x[1] for x in c])))
def told(): return [json.loads(l) for l in OUT.read_text().splitlines()]
def both(r):
    """(good, plain), making alone. 'case' holds (making, with electricity) for the good and then for the plain case"""
    return [c[0] for c in r['case']]
def lacks(g,p): return max(0.,g-10)+max(0.,p-50)
def rank():
    """every design that is left, by how much it lacks: (name, good, plain, sums for making, sums with electricity, note)"""
    w=W.told(); o=getattr(M.ends,'__wrapped__',M.ends)(); g=lambda i:o[i]['all']-o[i]['five']; tab=DN.table(X1.AIM)[0]
    with put(T,TABLE=tab): wv=[M.waved(e,tab,None,True)['cost'] for e in (0,1)]
    r=[('Our design today',*both(w['rescore|now']),w['rescore|now'],''),('Film switches, multipliers for 4 bits',*both(w['dense|film, 4-bit multipliers']),w['dense|film, 4-bit multipliers'],''),('The design we aim at, 1.0',g(0),g(1),w['design1|aim'],''),
     ('1.0 with lines that draw lots',g(4),g(5),w['lots1|lots for the rows only, the switch of a block in film too'],''),('1.0 with waves of 2 lines',*wv,w['lots1|wave of 2 lines in both directions, film as uneven as measured'],'')]
    t=told(); st=t[1]; names=dict(zip([d[0] for d in DES],('1.0 on a base of 14 nm','1.0 with lots, 14 nm','1.0 with four states in a cell, 14 nm','1.0 with lots and four states, 14 nm')))
    r+=[(names[x['name']],*st[x['name']],x,'') for x in t if x.get('name') in names]
    return sorted(r,key=lambda x:lacks(x[1],x[2]))
def check(r):
    """the costs here are those that the rest of the page gives for the same design; plain is never below good"""
    d={x[0]:x for x in r}
    e={'Our design today':[T.cost(i,'once') for i in (0,1)],'Film switches, multipliers for 4 bits':DN.told()['film, 4-bit multipliers']['case'],'The design we aim at, 1.0':[d['The design we aim at, 1.0'][1],X1.told()['aim']['plain']]}
    for k,v in e.items(): assert all(abs(d[k][1+i]-v[i])<.5 for i in (0,1)),(k,d[k][1:3],v)
    assert all(x[2]>x[1]*1.5 for x in r),[x[:3] for x in r]
def page():
    R_,H_,END=T.F.row,T.F.head,T.F.END; D=lambda v:f'${v:,.0f}'; D1=lambda v:f'${v:,.1f}'; r=rank(); t=told(); q={x['name']:x for x in t if 'name' in x}; a,b=t[0][DES[3][0]],t[1][DES[3][0]]; z=q[DES[3][0]]; pc=W.pc; lack=lambda v,g:'<b>reached</b>' if v<g else D1(v-g)
    hold={k.split('dearest: ')[1]:x for k,x in q.items() if 'dearest' in k}; n=sorted(hold.items(),key=lambda x:-x[1]['make']['mid'])[:2]
    _,wc,wv=next(x for x in __import__('salvpage').rows() if x[0]=='1.0 with waves of 2 lines'); wc=wc['bad parts off']; assert wv['make']['u50']>wv['n']/2 and wc[0]>10 and wc[1]>50
    assert b[1]>50 and z['make']['u50']<5000 and all(x[1]>10 or x[2]>50 for x in r)
    SP=__import__('salvpage'); m2=sum(x[2]['make']['u50']>x[2]['n']/2 for x in SP.rows())
    return f"""<h3 id="score">Scoreboard: how far is each design from both lines?</h3>
<p><b>None is under both. The goal is a making cost under $10 with good and under $50 with plain assumptions.</b> V3.2, one person, 250 words a second, no DRAM. From December 31, 2026 to January 1, 2027 the plain line was $40; that line stays in the table. Sorted by the dollars above the lines added up, the fewest at the top. Calculated, not built.</p>
<p><b>We have counted {SP.tried()} designs for this goal, and show the nearest ones. Picking the best of many makes the best look better than it is.</b> The right column of costs adds <a href="#salvage">bad parts that are switched off</a>, and the draws are for that one.</p>
"""+__import__('salvpage').table()+f"""
<ul>
<li><b>One of them was under both lines, and we broke it.</b> Lots and four states on a base of 14 nm came to {D1(a[0])} / {D1(a[1])}. We had counted that the circuit which tells 0 from 1 shrinks as much as the multipliers. It works with small currents, and such circuits often do not shrink. If it stays as large as at 28 nm in the plain case, the sum is {D1(b[0])} / {D1(b[1])}. That is how all rows with 14 nm are counted here. (These numbers are without switching parts off.)</li>
<li><b>The second try broke it too.</b> We had written down that more than half of the draws must be under $50. It was {pc(z['make']['u50'])}. With the current of a small cell at its worst the middle is {D(hold['current of a small cell']['make']['mid'])}, and with the circuit that tells 0 from 1 at its worst {D(hold['telling 0 from 1']['make']['mid'])}.</li>
<li><b>Even the rows that reach $10 rest on things nobody has confirmed:</b> film switches, printed layers, lots, and four states in many cells. If all were confirmed, no row would be under both lines.</li>
<li><b>{'Two rows have' if m2==2 else 'One row has' if m2==1 else f'{m2} rows have'} more than half of the draws under $50,</b> both with waves of 2 lines. On 28 nm it is {pc(wv['make']['u50'])}. Its two costs are {D1(wc[0])} / {D1(wc[1])}, so that row is above both lines. It also uses more electricity; with that, {pc(wv['all']['u50'])} are under $50.</li>
<li>5 or 6 companies make chips of the 14 nm class. The ranges are ours, the shares are not chances, and a design that fails outright is not in them.</li>
</ul>"""
if __name__=='__main__' and 'again' in sys.argv:
    t=told(); ok=True
    for i,st in enumerate(((False,False),(False,True))):
        with put(T,STIFF=st): x,y=point(A14),point(B14)
        ok=ok and all(abs(t[i][d[0]][e]-v[e])<1e-6 for d,v in zip(DES,(x[0],x[1],y[0],y[1])) for e in (0,1))
    print('ok' if ok else 'OFF'); sys.exit(not ok)
if __name__=='__main__': main(int(sys.argv[1]) if len(sys.argv)>1 else 10000)
