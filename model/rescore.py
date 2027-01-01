#!/usr/bin/env python3
"""Each change of the design, each speed, and our flash machine, shaken in the same way. The score is the share of 10,000 draws under the goal. CALCULATED, NEVER BUILT.
Designs, ranges and lines were fixed in docs/rescore.md before the run.
Floor term changed: circuits that follow the number of bits (line switches leave the silicon)."""
import math,random,sys
from concurrent.futures import ProcessPoolExecutor
import ten as T, endgame as E, busy as B, shake as SH, ruler as R, v32 as V
from ends import put
N=SH.N; SEED=SH.SEED; K='once'; g=SH.g; e2=(0,1)
HOLES=dict(kind='res',dio=True,cell=.5,lmax=48)          # holes through all layers, cut in two; as in busy.py
DES=( # name, arguments (good, plain)
 ('now',{}),
 ('film',dict(film=True)),
 ('film, 4-bit multipliers',dict(film=True,mm=(.5,.6))),
 ('film, 4-bit multipliers, no package',dict(film=True,mm=(.5,.6),bare=True)),
 ('film, 4-bit multipliers, no package, holes',dict(film=True,mm=(.5,.6),bare=True,**HOLES)),
 ('film, 4-bit multipliers, no package, base of 14 nm',dict(film=True,mm=(.5,.6),bare=True,node='14')))
SPEED=(50.,100.,250.)
def arg(a,e): return {k:(v[e] if isinstance(v,tuple) else v) for k,v in a.items()}
def plan(a,w=250.,e=1):
    k=arg(a,e); kind=k.pop('kind',K); k.pop('dio',0)
    if kind!=K: k['dio']=True
    with put(B,W=w),put(T,W0=w):
        if kind!=K: k['nl']=T.DIODE[e]
        return B.plan(e,kind=kind,**k)
def table(a,w=250.):
    """the timetable of this design, as ten.TABLE. mm is in it"""
    p=[plan(a,w,e) for e in e2]; f=[arg(a,e).get('mm',1.) for e in e2]
    return dict(busy=tuple(x['m']/T.V.work(e,w)/f[e] for e,x in enumerate(p)),link=tuple(x['pin']+x['own']+x['oddmm'] for x in p),peak=tuple(x['Tp']/x['tw'] for x in p),die=tuple(float(x['die']) for x in p)),[x['cost'] for x in p]
def cost(a,w,tab,e=1,**o):
    k=arg(a,e); k.update(o); kind=k.pop('kind',K); mm=k.get('mm',1.)
    if kind!=K: k['nl']=T.DIODE[e]
    with put(T,W0=w,TABLE=tab): m=T.mach(e,kind,w,**k); return m['cost']+T.extra(e,w)
def groups(a,w,tab):
    s={k:tuple(v) for k,v in SH.sets('B').items()}; b=tab['busy']; l=tab['link']; r=T.V.work(0,w)/T.V.work(1,w)
    s['multipliers and wires']=((T,'busy',b[0]*r,b[1]*1.5),(T,'link',l[0],l[1]*2)); x={}
    if a.get('film'): x['film switches']=(g(T,'FILM'),g(T,'FILMC'))
    if a.get('mm'): x['4-bit multipliers']=((None,'mm',.5,1.),)          # twice .6 would be worse than none at all, so 1
    if a.get('bare'): x['no package']=(('BARE',0,T.BARE[0][0],T.BARE[0][1]*2),('BARE',1,T.BARE[1][0],T.BARE[1][1]*2))
    return s,x
def price(a,w,tab,us):
    s,x=groups(a,w,tab); by={}; node=T.NODE; t=dict(tab); mm={}; bare=list(T.BARE); nd=arg(a,1).get('node','28')
    for k,v in {**s,**x}.items():
        for o,n,lo,hi in v:
            z=SH.at(us[k],lo,hi,'log')
            if n=='NODE': node={m:(q,c*(z if m==nd else 1)) for m,(q,c) in T.NODE.items()}
            elif o is T and n in ('busy','link'): t[n]=(t[n][0],z)
            elif n=='mm': mm=dict(mm=z)
            elif o=='BARE': bare[n]=(bare[n][0],z)
            else: by.setdefault(o,{})[n]=(getattr(o,n)[0],z)
    by.setdefault(T,{}).update(NODE=node,BARE=tuple(bare)); c=[put(o,**d) for o,d in by.items()]
    for q in c: q.__enter__()
    try: return cost(a,w,t,1,**mm)
    finally:
        for q in reversed(c): q.__exit__(None,None,None)
NEW=('film switches','4-bit multipliers','no package')
def draws(n=N):
    """the same draws as in shake.py for the numbers that were there; the new ones from a second row, so that designs can be compared draw by draw"""
    d=SH.draws('B',n=n); r=random.Random(SEED+1)
    for u in d: u.update({k:r.random() for k in NEW})
    return d
# --- our flash machine: V3.2, 20 words, 160 layers, no DRAM
CI,H,M,S,Q,P,F=R.CI,R.H,R.M,R.S,R.Q,R.P,R.F; CT=S.STO['charge trap']; XR=F.W[P.BASE][4]
SL=(.0003,.001)               # chips lost for each layer, as in ruler.layer
MIXH=.64/(S.PAID*(R.layer(1)))      # bits in a cell at which a GB of our cells costs what an analyst says of HBF
def fgroups(hbf=False):
    return {'price of flash cells':((None,'MIX',S.MIX[0],MIXH if hbf else S.MIX[1]*2),),'what a layer costs':((None,'k',CT['k'][0],CT['k'][1]*2),(None,'sl',SL[0],SL[1]*2)),
     'circuits that read':(g(CI,'MM'),g(CI,'TR'),(CI,'USE',.95,.70)),'a wafer of circuits':(g(CI,'CW'),),'edge of the cells':(g(CI,'STAIR'),),'bad chips in a package':(g(H,'BAD'),),
     'package and test':(g(M,'TEST'),g(Q,'WIRE'),g(H,'BIG'),g(H,'CMOS'),g(H,'POWER')),'conversation in flash':((None,'zero',V.z[0],V.z[1]*2),g(R,'SRAM')),
     'wear':((None,'E',CT['E'][0],CT['E'][1]/2),(None,'R',CT['R'][0]*S.VP2*XR[0],CT['R'][1]*XR[1]/2))}
def fprice(us,hbf=False,ends=None):
    """-> $, years"""
    by={}; z_={}
    for k,v in fgroups(hbf).items():
        for i,(o,n,lo,hi) in enumerate(v):
            z=ends[k,i] if ends else SH.at(us[k],lo,hi,'log')
            if o is None: z_[n]=z
            else: by.setdefault(o,{})[n]=(getattr(o,n)[0],z)
    wa=lambda L:1.+z_['k']*L; lay=lambda e,L=None:wa(L or R.LAYERS)/wa(332)*332/(L or R.LAYERS)*math.exp(z_['sl']*((L or R.LAYERS)-332)); c0=P.cost; c=[put(o,**d) for o,d in by.items()]+[put(R,layer=lay),put(P,cost=lambda b,e:c0(b,e)*z_['MIX']/S.MIX[e])]; r0=CT['R']
    for q in c: q.__enter__()
    CT['R']=(r0[0],z_['R']/XR[1])
    try: o=R.ours(R.D32,1,20,zero=(V.z[0],z_['zero'])); return o['cost'],o['life']*z_['E']/CT['E'][1]
    finally:
        CT['R']=r0
        for q in reversed(c): q.__exit__(None,None,None)
def fends():
    """every number at its plain value"""
    p={'MIX':S.MIX[1],'k':CT['k'][1],'sl':SL[1],'zero':V.z[1],'E':CT['E'][1],'R':CT['R'][1]*XR[1]}
    return {(k,i):p[n] if o is None else getattr(o,n)[1] for k,v in fgroups().items() for i,(o,n,_,_) in enumerate(v)}
def fdraws(n=N): r=random.Random(SEED); return [{k:r.random() for k in fgroups()} for _ in range(n)]
# --- runs
def chunk(j):
    w=j[0]
    if w=='flash': return [fprice(u,j[1]) for u in j[2]]
    return [price(*j[1],u) for u in j[2]]
def sums(c,lines):
    s=sorted(c); n=len(s); z=lambda f:s[min(n-1,int(f*n))]; return dict(mid=z(.5),lo=z(.05),hi=z(.95),worst=s[-1],best=s[0],**{f'u{x:g}':sum(v<x for v in s) for x in lines})
def check():
    SH.check(); t,c=table({}); assert abs(c[1]-T.cost(1,K))<.01*c[1],(c,T.cost(1,K)); a=R.ours(R.D32,1,20,zero=V.z); b=fprice(None,ends=fends()); assert abs(a['cost']-b[0])<1e-6 and abs(a['life']-b[1])<1e-6,(a['cost'],a['life'],b)
    d=draws(3); q=T.TABLE; assert all(abs(price({},250.,q,u)-SH.price('B',u))<1e-9 for u in d)
def main(n=N):
    jobs=[(nm,a,250.) for nm,a in DES]+[(f'{DES[i][0]} at {w:.0f} words',DES[i][1],w) for i in (0,3) for w in SPEED if w!=250.]
    tabs=[(T.TABLE if i==0 else None) for i in range(len(jobs))]; fix=[table(a,w) for _,a,w in jobs]; d=draws(n); fd=fdraws(n)
    with ProcessPoolExecutor(8) as p:
        fu=[[p.submit(chunk,('new',(a,w,tabs[i] or fix[i][0]),d[j::16])) for j in range(16)] for i,(_,a,w) in enumerate(jobs)]; ff=[[p.submit(chunk,('flash',h,fd[j::16])) for j in range(16)] for h in (False,True)]
        for i,(nm,a,w) in enumerate(jobs):
            c=[0.]*n
            for j in range(16): c[j::16]=fu[i][j].result()
            s=sums(c,(10,40,1123)); s_,x=groups(a,w,fix[i][0]); tie=sorted(((SH.tie([u[k] for u in d],c),k) for k in {**s_,**x}),reverse=True)
            print(f'{nm} | good {fix[i][1][0]:.1f} plain {fix[i][1][1]:.1f} |',' '.join(f'{k} {v:.4g}' for k,v in s.items())); print('   ',' | '.join(f'{k} {t:.0%}' for t,k in tie[:6]),flush=True)
        for h in (0,1):
            c=[0.]*n
            for j in range(16): c[j::16]=ff[h][j].result()
            m=[x[0] for x in c]; y=sorted(x[1] for x in c); now=R.ours(R.D32,1,20,zero=V.z)['cost']; s=sums(m,(30,50,62.6,411,1123)); print('flash'+(', cells up to the price of HBF' if h else ''),f'| plain {now:.1f} |',' '.join(f'{k} {v:.4g}' for k,v in s.items()),'dearer than plain %d'%sum(x>now for x in m),'| years: middle %.1f, 9 of 10 %.1f to %.1f, under five %d, under five or over 50 %d'%(y[n//2],y[n//20],y[-n//20],sum(x<5 for x in y),sum(x[1]<5 or x[0]>=50 for x in c)))
            print('   ',' | '.join(f'{k} {t:.0%}' for t,k in sorted(((SH.tie([u[k] for u in fd],m),k) for k in fgroups() if k!='wear'),reverse=True)))
def told():
    """what the run printed, kept in results/rescore.txt: {name: {key: number}}"""
    import pathlib,re; o={}; k=None
    for l in (pathlib.Path(__file__).resolve().parent.parent/'results/rescore.txt').read_text().splitlines():
        if not l.startswith(' '):
            a,b,c=l.split(' | ',2); k=a; w=c.split(' | ')[0].split(); o[k]={w[i]:float(w[i+1]) for i in range(0,16 if a[:5]!='flash' else 20,2)}; f=[float(x) for x in re.findall(r'[\d.]+',b)]; o[k]['case']=f
            if a[:5]=='flash': y=re.findall(r'[\d.]+',c.split('| years:')[1]); o[k].update(over=float(c.split('dearer than plain ')[1].split()[0]),y=[float(y[i]) for i in (0,3,4)],short=float(y[5]))
        else: o[k]['tie']=[(x.strip().rsplit(' ',1)[0],float(x.strip().rsplit(' ',1)[1][:-1])) for x in l.split('|')]
    return o
TAG=lambda m,lo,hi,w:f'<span class="rng"> (middle ${m:.0f}; 9 of 10: ${lo:.0f} to ${hi:.0f}; worst ${w:.0f})</span>'
def _rest():
    import design1 as X; u=X.told(); g=lambda n:TAG(*[u[n][k] for k in ('mid','lo','hi','worst')]); return {'$204 / $266':g('K3'),'$46 / $64':g('best point'),'$45.8 / $64.2':g('best point')}
def tags():
    """what stands beside the two costs wherever a part of the page names them"""
    t=told(); return {f"${t['now']['case'][0]:.0f} / ${T.cost(1,K):.0f}":TAG(*[t['now'][k] for k in ('mid','lo','hi','worst')]),'$54 / $75':TAG(*[t['flash'][k] for k in ('mid','lo','hi','worst')]),**_rest()}
WARN='We chose the ranges, the shares are not chances, and a design that fails outright is not in them.'
SAY=('Our design now','1. Line switches in a film over the base, not in silicon','2. And multipliers for weights of 4 bits, same answer','3. And no package','4. Like 3, with holes through 48 layers','5. Like 3, on a base of 14 nm')
def page():
    t=told(); D=lambda v:f'${v:,.0f}'; pc=lambda v:'none' if v==0 else f'{v/N:.2%}' if v<N/100 else f'{v/N:.1%}'; R_,H_,END=T.F.row,T.F.head,T.F.END; n=[x for x,_ in DES]; a,b=t[n[0]],t[n[2]]; z=t[n[1]]; tie=dict(b['tie'])
    line=lambda nm,x,case=True:R_(nm,*([D(x['case'][0])+' / '+D(x['case'][1])] if case else []),D(x['mid']),D(x['lo'])+' to '+D(x['hi']),D(x['worst']),'<b>'+pc(x['u40'])+'</b>')
    sp=[('Our design now',0),('With steps 1 to 3',3)]; row=lambda w,i:t[n[i] if w==250 else f'{n[i]} at {w:.0f} words']
    return f"""<h3 id="rescore">Changing the design for $40: each change shaken again</h3>
<p><b>Not reached. Moving the line switches off the silicon brings the middle from {D(a['mid'])} to {D(z['mid'])}, and smaller multipliers to {D(b['mid'])}. Then {pc(b['u40'])} of 10,000 draws come under $40, before it was {pc(a['u40'])}.</b> The same draws, the same ranges, and a new timetable for each design. Designs, ranges and the score were written down before the run. {WARN}</p>
"""+H_('Design','Good / plain','Middle','9 of 10 land between','Worst','Under $40')+''.join(line(x,t[k]) for x,k in zip(SAY,n))+END+f"""
<ul>
<li><b>Why the switches come before the rest:</b> in the plain case the circuits take 645 mm<sup>2</sup> and the cells above them 514, so circuits set the size of the chips. 230 of the 645 are line ends.</li>
<li><b>The switch in a film is the idea of others.</b> A <a href="https://patents.google.com/patent/US9853053B2/en">patent from 2012</a> chooses the lines of such a memory with film transistors. We add the count for this memory. One upright film transistor made by <a href="https://kioxia.com/en-jp/rd/technology/topics/topics-77.html">Kioxia for DRAM</a> passes 15 uA; we need 8 to 78 of them for a line.</li>
<li><b>Not known: whether a film transistor as small as ours stands the 3 to 4 V of writing.</b> Larger ones do: <a href="https://archive.vlsisymposium.org/12web/technology/tec_pdf/session14.htm">one in the copper wires of a chip held about 60 V</a>, with its gate set 0.1 um away from the drain (2012, summary). Another, 0.1 um long, passes <a href="https://arxiv.org/pdf/2608.09508">1,000 uA for each um of width</a>. We found no small one measured for both. If it does not hold, all rows but the top one fall. So it is now on the <a href="#testchip">test chip</a>, and we keep {D(a['case'][0])} / {D(a['case'][1])} as our number.</li>
<li><b>Taking the package away does not help here,</b> and holes through 48 layers make it dearer. 14 nm helps the middle and not the share under $40, and fewer makers have it.</li>
<li><b>What is left:</b> the price of drawing layers and of wafers now holds {tie['drawing and wafers']:.0f}% of the spread. That is the next thing to change.</li>
</ul>
<p><b>Speed and cost,</b> in the same way:</p>
"""+H_('Design','Words a second','Good / plain','Middle','9 of 10 land between','Worst','Under $40')+''.join(R_(nm,f'{w:.0f}',D(x['case'][0])+' / '+D(x['case'][1]),D(x['mid']),D(x['lo'])+' to '+D(x['hi']),D(x['worst']),'<b>'+pc(x['u40'])+'</b>') for nm,i in sp for w in SPEED for x in (row(w,i),))+END+"""
<p>Going slower helps, but not enough: most of the cost is for keeping the bits, not for reading them.</p>
"""
def fpage():
    t=told(); a,b=t['flash'],t['flash, cells up to the price of HBF']; D=lambda v:f'${v:,.0f}'; pc=lambda v:'none' if v==0 else f'{v/N:.1%}'; R_,H_,END=T.F.row,T.F.head,T.F.END; dd=R.ddr(R.D32,1,20)[0]; tie=a['tie']
    line=lambda nm,x:R_(nm,D(x['mid']),D(x['lo'])+' to '+D(x['hi']),D(x['worst']),pc(x['u50']),pc(x['u62.6']),pc(N-x['u411']))
    return f"""<h3 id="shakeflash">How sure is the $75? All that we do not know moved at the same time</h3>
<p><b>The plain case of our flash machine is on the lucky side: {a['over']/N:.0%} of 10,000 draws came out dearer than $75.</b> The middle is {D(a['mid'])}, 9 of 10 land between {D(a['lo'])} and {D(a['hi'])}, and the worst is {D(a['worst'])}. Against DDR5 with plain assumptions, {D(dd)}, the middle is {dd/a['mid']:.1f} times cheaper, not {dd/a['case'][0]:.1f}. All 10,000 are cheaper than DDR5 and HBM with good assumptions. {WARN}</p>
"""+H_('What moved','Middle','9 of 10 land between','Worst','Under our goal of $50','Under $62.6, a tenth of DDR5','Dearer than DDR5 at its good $411')+line(f'All that is not known, {sum(len(v) for v in fgroups().values())} numbers',a)+line('The same, and a gigabyte of cells may cost up to the $0.64 an analyst says of HBF',b)+END+f"""
<ul>
<li><b>Life:</b> the middle is {a['y'][0]:.0f} years, 9 of 10 land between {a['y'][1]:.1f} and {a['y'][2]:.0f}, and <b>{a['short']/N:.0%} last under five years.</b> That fails our goal.</li>
<li><b>What moves the cost most:</b> the circuits that read hold {tie[0][1]:.0f}% of the spread and the price of flash cells {tie[1][1]:.0f}%. If the cells may cost as much as is said of HBF, their price holds {b['tie'][0][1]:.0f}%.</li>
<li><b>Same rule as for <a href="#shake">the new memory</a>:</b> from the good value to twice the plain one, fixed in writing before the run. DDR5 and HBM were not moved.</li>
<li><b>Why we no longer say "poor":</b> the word sounded like the worst case. It is a case without luck, and more draws are dearer than it. So it is now "plain", here and in older entries.</li>
</ul>
"""
if __name__=='__main__':
    check()
    if 'ranges' in sys.argv:
        for k,v in groups(DES[3][1],250.,T.TABLE)[1].items(): print(k,[(n,round(a,4),round(b,4)) for _,n,a,b in v])
        for k,v in fgroups().items(): print(k,[(n,float('%.4g'%a),float('%.4g'%b)) for _,n,a,b in v])
        print('HBF: MIX up to %.1f'%MIXH); sys.exit()
    if 'check' in sys.argv: print('ok'); sys.exit()
    main()
