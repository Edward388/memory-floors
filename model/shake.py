#!/usr/bin/env python3
"""The main goal when all guesses move at the same time: where does the cost land? CALCULATED, NEVER BUILT.
Ranges, groups, lines and the rule for the order of measuring were fixed in docs/shake.md before the run.
Floor term changed: none; this asks how sure the count is."""
import math,random,sys
from concurrent.futures import ProcessPoolExecutor
import ten as T, endgame as E
from ends import put
N=10000; SEED=20270101; K='once'
LINES=(('the goal, good','below',10.),('the goal, plain','below',40.),('HBM, memory alone, good','above',1123.))
# group: (name, module, attribute, good, worst). One draw moves a whole group. Values are fixed here, not read from the results
g=lambda o,n,f=2.:(o,n,getattr(o,n)[0],getattr(o,n)[1]*f)
def groups():
    GUESS={'switches at line ends':(g(T,'SWITCH'),g(E,'DRV')),
     'lines':(g(E,'CC'),g(T,'RL')),
     'telling 0 from 1':(g(E,'TAU'),g(E,'DV')),
     'faults':(g(E,'LOSS'),g(E,'YL')),
     'package and test':(g(T.M,'TEST'),g(T.Q,'WIRE'),g(T.H,'BIG'),g(T.H,'POWER')),
     'resistance cells':(g(E,'CELL'),g(E,'FIX'))}
    b=T.TABLE['busy']; w=T.V.work(0,T.W0)/T.V.work(1,T.W0); l=T.TABLE['link']
    REST={'current of a small cell':((E,'ION',E.ION[0],1.56e-7),),
     'leak of half-chosen cells':((T,'DIODE',T.DIODE[0],T.DIODE[1]/2),),
     'drawing and wafers':(g(E,'DRAW'),(T,'NODE',1.,1.15)),
     'multipliers and wires':((T,'busy',b[0]*w,b[1]*1.5),(T,'link',l[0],l[1]*2))}
    REST={**REST,'telling 0 from 1':(g(E,'SA'),)}
    return GUESS,REST
GUESS,REST=groups()
def sets(run):
    """A: the guesses; B: everything that is not known for our cell"""
    if run=='A': return GUESS
    return {k:GUESS.get(k,())+REST.get(k,()) for k in list(GUESS)+[k for k in REST if k not in GUESS]}
def at(u,a,b,how): return a+(b-a)*u if how=='even' else a*(b/a)**u
def price(run,us,how='log'):
    """us: {group: number from 0 to 1}, or {(group, i): number} when each thing moves alone"""
    by={}; node=T.NODE; tab=dict(T.TABLE)
    for k,v in sets(run).items():
        for i,(o,n,a,b) in enumerate(v):
            x=at(us[(k,i)] if (k,i) in us else us[k],a,b,how)
            if n=='NODE': node={m:(s,w*(x if m=='28' else 1)) for m,(s,w) in T.NODE.items()}
            elif o is T and n in ('busy','link'): tab[n]=(tab[n][0],x)
            else: by.setdefault(o,{})[n]=(getattr(o,n)[0],x)
    by.setdefault(T,{}).update(NODE=node,TABLE=tab); c=[put(o,**d) for o,d in by.items()]
    for x in c: x.__enter__()
    try: return T.cost(1,K)
    finally:
        for x in reversed(c): x.__exit__(None,None,None)
def draws(run,alone=False,n=N,seed=SEED):
    r=random.Random(seed); s=sets(run)
    return [({(k,i):r.random() for k in s for i in range(len(s[k]))} if alone else {k:r.random() for k in s}) for _ in range(n)]
def chunk(a): return [price(a[0],u,a[2]) for u in a[1]]
def rank(v):
    o=sorted(range(len(v)),key=lambda i:v[i]); r=[0]*len(v)
    for p,i in enumerate(o): r[i]=p
    return r
def tie(a,b):
    """squared rank correlation: the share of the spread that goes with this group"""
    a,b=rank(a),rank(b); m=(len(a)-1)/2; c=sum((x-m)*(y-m) for x,y in zip(a,b)); d=sum((x-m)**2 for x in a); return (c/d)**2
def run(r,how='log',alone=False,n=N):
    d=draws(r,alone,n); parts=[d[i::8] for i in range(8)]
    with ProcessPoolExecutor(8) as p: q=list(p.map(chunk,[(r,x,how) for x in parts]))
    c=[0]*n
    for i in range(8): c[i::8]=q[i]
    s=sorted(c); z=lambda f:s[min(n-1,int(f*n))]
    o=dict(mid=z(.5),lo=z(.05),hi=z(.95),worst=s[-1],best=s[0],none=sum(x==math.inf for x in s)/n,over=sum(x>T.cost(1,K) for x in s)/n)
    o.update(goal10=sum(x<10 for x in s)/n,goal40=sum(x<40 for x in s)/n,hbm=sum(x>1123 for x in s)/n,sorted=s)
    if not alone: o['tie']=sorted(((tie([u[k] for u in d],c),k) for k in sets(r)),reverse=True)
    return o
def check():
    """with every number at the plain value the cost must be the plain case, before anything is shaken"""
    with put(E,LOSS=E.LOSS):
        for r in 'AB':
            us={}
            for k,v in sets(r).items():
                for i,(o,n,a,b) in enumerate(v):
                    plain={'NODE':1.,'busy':T.TABLE['busy'][1],'link':T.TABLE['link'][1]}.get(n) or getattr(o,n)[1]; us[(k,i)]=math.log(plain/a)/math.log(b/a)
            assert abs(price(r,us)-T.cost(1,K))<1e-6*T.cost(1,K),(r,price(r,us),T.cost(1,K))
def told():
    """what the run printed, kept in results/shake.txt: {(run, how): {name: number}}, with bins and ties"""
    import pathlib; o={}; L=(pathlib.Path(__file__).resolve().parent.parent/'results/shake.txt').read_text().splitlines(); k=None
    for l in L:
        w=l.split()
        if 'corners' in l: o[w[0],'corners']=(float(w[7].strip(',')),float(w[-1])); continue
        if w and w[0] in 'AB' and w[1] in ('log','even'):
            a='alone' if 'alone' in l else 'groups'; k=(w[0],w[1],a); v=w[4:] ; o[k]={v[i]:float(v[i+1]) for i in range(0,len(v)-1,2)}
        elif 'bins' in l: o[k]['bins']=[int(x) for x in l.split(':')[1].split()]
        elif '|' in l: o[k]['tie']=[(x.strip().rsplit(' ',1)[0],float(x.strip().rsplit(' ',1)[1][:-1])) for x in l.split('|')]
    return o
def picture(o,now):
    b=o['bins']; n=max(i for i,x in enumerate(b) if x)+1; W,H,x0,y0=760,300,54,250; w=(W-x0-16)/n; top=max(b); X=lambda v:x0+v/10*w; h=lambda c:c/top*190
    s=f'<div class="wide"><svg viewBox="0 0 {W} {H}" style="width:100%;min-width:560px;max-width:800px" role="img" aria-label="How often each cost came out when all unknown numbers moved at the same time" font-family="inherit" font-size="13" fill="#111">'
    s+=f'<rect x="{X(o["lo"]):.1f}" y="40" width="{X(o["hi"])-X(o["lo"]):.1f}" height="{y0-40}" fill="#5b6770" opacity=".12"/><text x="{X(o["hi"])+6:.1f}" y="56" fill="#555">9 of 10 land in the grey part</text>'
    s+=''.join(f'<rect x="{X(10*i)+1:.1f}" y="{y0-h(c):.1f}" width="{w-2:.1f}" height="{h(c):.1f}" fill="#2a78d6"><title>${10*i} to ${10*i+10}: {c:,} of {sum(b):,}</title></rect>' for i,c in enumerate(b[:n]) if c)
    s+=f'<line x1="{x0}" y1="{y0}" x2="{W-16}" y2="{y0}" stroke="#999"/>'+''.join(f'<text x="{X(v):.1f}" y="{y0+18}" text-anchor="middle" fill="#555">${v}</text>' for v in range(0,10*n+1,50))
    for v,t,y in ((50,'our goal, plain: $50',20),(now,f'our plain case: ${now:.0f}',36)): s+=f'<line x1="{X(v):.1f}" y1="{y+4}" x2="{X(v):.1f}" y2="{y0}" stroke="#111" stroke-dasharray="4 3"/><text x="{X(v)+5:.1f}" y="{y}">{t}</text>'
    return s+f'<text x="{x0}" y="{H-12}" fill="#555">Cost of the whole memory. HBM for the same job, $1,123, lies far off to the right.</text></svg></div>\n'
NAME={'current of a small cell':'Current of a small cell','leak of half-chosen cells':'Leak of half-chosen cells','telling 0 from 1':'Telling 0 from 1: size of the circuit, its time, the step it needs','switches at line ends':'Switches at the ends of lines','drawing and wafers':'Price of drawing layers and of wafers','multipliers and wires':'Multipliers and wires between chips','faults':'Faults','package and test':'Package and test','lines':'Charge and resistance of lines','resistance cells':'Cells for the conversation'}
def page():
    t=told(); a,b=t['A','log','groups'],t['B','log','groups']; [x.update(goal50=sum(x['bins'][:5])/N) for x in (a,b)]; ae,be=t['A','even','groups'],t['B','even','groups']; aa,ba=t['A','log','alone'],t['B','log','alone']; now=T.cost(1,K); D=lambda v:f'${v:,.0f}'; pc=lambda v:'none' if v==0 else f'{v:.2%}' if v<.01 else f'{v:.0%}'; R,H_,END=T.F.row,T.F.head,T.F.END
    c=t['B','corners'][0]; ta=dict(a['tie']); m=lambda *v:f'{D(min(v))} to {D(max(v))}'
    return f"""<h3 id="shake">How sure is the plain case? All guesses moved at the same time</h3>
<p><b>Our plain case is not the worst case.</b> We drew all numbers we do not know for our cell {N:,} times. Half of the costs came out under {D(b['mid'])}, and 9 of 10 between {D(b['lo'])} and {D(b['hi'])}. The dearest was {D(b['worst'])}. The plain case, {D(now)}, lies near the middle: {pc(b['over'])} came out dearer. Just {b['goal40']*N:.0f} of {N:,} came under $40, which was our goal until January 1, 2027, and {b['goal50']*N:.0f} under $50, which is our goal now. None cost more than HBM. So the goal needs better numbers than we have, or a better design.</p>
"""+picture(b,now)+H_('What moved','Middle','9 of 10 land between','Dearest','Under $10','Under $50','Under $40, the old line','Dearer than HBM, $1,123')+R('The 14 numbers we had guessed',D(a['mid']),f"{D(a['lo'])} to {D(a['hi'])}",D(a['worst']),pc(a['goal10']),pc(a['goal50']),pc(a['goal40']),pc(a['hbm']))+R('<b>All that is not known for our cell: 21 numbers</b>','<b>'+D(b['mid'])+'</b>',f"<b>{D(b['lo'])} to {D(b['hi'])}</b>",D(b['worst']),pc(b['goal10']),pc(b['goal50']),pc(b['goal40']),pc(b['hbm']))+END+f"""
<ul>
<li><b>The ranges were written down before the run,</b> and we did not touch them after it. Each number goes from its good value to twice its plain one, and a few of the published ones less far. For the current of a cell we went further, down to the case where its resistance lies in the silicon.</li>
<li><b>Things that belong together move together:</b> the switch and the circuit that drives a line, the charge and the resistance of a line, and so on.</li>
<li><b>These shares are not chances.</b> Nobody knows which value in a range is more likely. We drew each factor equally often. If each amount is drawn equally often, the middle is {D(be['mid'])} and 9 of 10 land between {D(be['lo'])} and {D(be['hi'])}. If nothing moves together: {D(ba['mid'])}, and {D(ba['lo'])} to {D(ba['hi'])}.</li>
<li><b>Even with all of them at the good end it is {D(c)}, not {D(T.cost(0,K))}.</b> Our good case is also kinder in things we did not move here, such as the voltage and the bytes read for a word.</li>
<li><b>Not in it:</b> a way in which the design fails outright, such as a film that breaks while it is read.</li>
<li>HBM is taken at its good value and without processors. Ours has its multipliers in it, so the comparison leans to HBM.</li>
</ul>
<h3 id="measure">What to measure, by how much it moves the cost</h3>
"""+H_('Group','Share of the spread, all 21 move','When the 14 guesses move','Can a chip measure it?')+''.join(R(NAME[k],f'{v:.0f}%',f'{ta[k]:.0f}%' if k in ta else '&ndash;',{'telling 0 from 1':'<b>yes, 1</b>','switches at line ends':'<b>yes, 2</b>','drawing and wafers':'no; a maker has to name a price','current of a small cell':'<b>yes, 3</b>','multipliers and wires':'in part; a drawing program can count them','faults':'no; a maker knows it','package and test':'no; an offer would tell','lines':'in part; lines of 20 nm are not on our chip','leak of half-chosen cells':'yes, on the same chip','resistance cells':'not on this chip'}[k]) for k,v in b['tie'])+END+"""
<p>So the <a href="#testchip">test chip</a> starts with the circuit that tells 0 from 1, then the switch, then the current of a small cell. Whether the film stands five years of reading is not a question of money, but without it nothing works. It is on the same chip.</p>
"""
if __name__=='__main__':
    check()
    if 'check' in sys.argv: print('all at the plain value gives the plain case: ok'); sys.exit()
    for r in 'AB': print(r,'corners: all at the good end %.1f, all at the worst end %.1f'%tuple(price(r,{k:u for k in sets(r)}) for u in (0.,1.)))
    for r in 'AB':
        for how,alone in (('log',False),('even',False),('log',True)):
            o=run(r,how,alone); print(r,how,'each alone' if alone else 'in groups',' '.join(f'{k} {v:.4g}' for k,v in o.items() if k not in('sorted','tie')))
            if how=='log' and not alone: print('   bins of $10 from 0:',*[sum(10*i<=x<10*i+10 for x in o['sorted']) for i in range(40)])
            if not alone: print('   ',' | '.join(f'{k} {t:.0%}' for t,k in o['tie']))
