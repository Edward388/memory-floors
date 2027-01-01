#!/usr/bin/env python3
"""Keeping a bit for less: more states in a cell written once, layers printed and not exposed, fewer bits for each weight; and flash with cheaper reading and a longer life. Each shaken 10,000 times like rescore.py. CALCULATED, NEVER BUILT.
Designs, ranges and the score were fixed in docs/dense.md before the run.
Floor terms changed: cells for a bit; price of a layer; bits for a weight; flash: circuits for speed, and reads for each cell."""
import math,random,sys
from concurrent.futures import ProcessPoolExecutor
import rescore as RS,ten as T,endgame as E,fewbits as FB,shake as SH,ruler as R
from ends import put
N=RS.N; SEED=RS.SEED; e2=(0,1); g=SH.g; D=R.D32; V=RS.V; S,CI,Q=R.S,R.CI,R.Q
# --- the new memory
S2_=dict(film=True,mm=(.5,.6))                       # design 2 of rescore.py
THREE=dict(bits=1.5,lv=2); FOUR=dict(bits=2,lv=3)     # three states, two cells for 3 bits; four states
STAMP=(312/586,494/586)          # S2: a layer printed against a layer exposed twice, for a good wafer of 3D NAND: $312 against $586 at best, $494 in its mean (a cost model of 2026, search extract). Not measured
DES=(('film, 4-bit multipliers',S2_),('now, four states',FOUR),('three states',{**S2_,**THREE}),('four states',{**S2_,**FOUR}),('printed layers',{**S2_,'stamp':True}),('weights of 3 bits',{**S2_,'wb':3.}),
 ('three states, weights of 3 bits',{**S2_,**THREE,'wb':3.}),('four states, weights of 3 bits',{**S2_,**FOUR,'wb':3.}),('printed layers, weights of 3 bits',{**S2_,'stamp':True,'wb':3.}),('three states, printed layers, weights of 3 bits',{**S2_,**THREE,'stamp':True,'wb':3.}),('printed layers, weights of 2.5 bits',{**S2_,'stamp':True,'wb':2.5}),
 ('four states, printed layers, weights of 3 bits',{**S2_,**FOUR,'stamp':True,'wb':3.}))      # the last one was added after the first run
OWN=('wb','stamp')
def small(wb):
    """the model with wb bits for a weight, as in fewbits.py"""
    if not wb: return {}
    m=FB.form(wb); return dict(N=E.N*m['gb']/D['gb'],PERWORD=[sum(R.traffic(m,i,1.)[:2])*1e9 for i in e2])
def split(a): return {k:v for k,v in a.items() if k not in OWN},small(a.get('wb')),(STAMP if a.get('stamp') else (1.,1.))
def table(a,w=250.):
    b,m,st=split(a)
    with put(E,DRAW=tuple(x*y for x,y in zip(E.DRAW,st)),**m): return RS.table(b,w)
MLX={'states in a cell':((T,'MLS',T.MLS[0],T.MLS[1]*2),(T,'MLC',1.,1.12))}
NEW=('states in a cell','printed layers')
def price(a,w,tab,u):
    b,m,st=split(a); x={}
    if a.get('bits'): x={n:(getattr(T,n)[0],SH.at(u['states in a cell'],lo,hi,'log')) for _,n,lo,hi in MLX['states in a cell']}
    z=SH.at(u['printed layers'],STAMP[0],1.,'log') if a.get('stamp') else 1.       # twice the plain value would be dearer than exposing, so 1
    rest={**SH.REST,'drawing and wafers':tuple((o,n,lo*z,hi*z) if n=='DRAW' else (o,n,lo,hi) for o,n,lo,hi in SH.REST['drawing and wafers'])}      # the price of a layer is drawn there, so it is made smaller there
    with put(T,**x),put(E,**m),put(SH,REST=rest): return RS.price(b,w,tab,u)
def draws(n=N):
    d=RS.draws(n); r=random.Random(SEED+2)
    for u in d: u.update({k:r.random() for k in NEW})
    return d
# --- flash
HALF=(.5,.6); HALFC=(.03,.06)        # E: harm to resting cells when half of the string is held apart by a gate in its middle; layers that gate and its neighbours take, share of all
FL=(('now',{}),('half strings',dict(half=True)),('always-read part in cells written once',dict(move=True)),('fill once, read four layers',dict(m=4)),('half strings, always-read part moved',dict(half=True,move=True)),('all three',dict(half=True,move=True,m=4)))
PARTX=2.                              # the part written once is counted in the plain case at its plain cost; shaken from its good cost to twice the plain one
def cells(e): return T.mach(e,'once',20.,mul=False,guest=True,bits_=D['a']*8e9*E.CODE,rb_=1.)
_P={}
def part(e,up):
    """$ of 12.5 GB of cells written once in the same package, read at the speed of 20 words"""
    k=(e,up)
    if k not in _P: _P[k]=T.mach(e,'once',20.,mul=False,guest=True,bits_=D['a']*8e9*E.CODE,rb_=D['a']*8e9*E.CODE*20/D['s'][e]*up)['cost']
    return _P[k]
def flash(a,e=1,**k):
    """as ruler.ours for V3.2, 20 words, no DRAM, with the changes in a; h: harm with half strings, hc: layers lost, p: $ of the part"""
    m=dict(D); h=k.pop('h',HALF[e]); hc=k.pop('hc',HALFC[e]); pc=k.pop('p',None)
    if a.get('move'): m.update(gb=D['gb']-D['a'],a=0.)
    f=R.layer; c0=(lambda e_,L=None:f(e_,L)*(1+hc)) if a.get('half') else f
    with put(R,layer=c0): o=R.ours(m,e,20,zero=k.get('zero') or V.z,**({'layers':a['m']} if a.get('m') else {}))
    o=dict(o); o['life']/=(h if a.get('half') else 1.)
    if a.get('move'): o['cost']+=part(e,o['up']) if pc is None else pc
    return o
FX={'half strings':((None,'h',.5,1.),(None,'hc',HALFC[0],HALFC[1]*2)),'part written once':((None,'p',0,0),),'filling a string':((Q,'T0',Q.T0[0],Q.T0[1]/2),)}        # the last: less time for filling means less gain
def fprice(a,u):
    """the draws of rescore.fprice, and the new numbers"""
    x={}; q={}
    if a.get('half'): x.update(h=SH.at(u['half strings'],.5,1.,'log'),hc=SH.at(u['half strings'],*FX['half strings'][1][2:],'log'))
    if a.get('m'): q['T0']=(Q.T0[0],SH.at(u['filling a string'],*FX['filling a string'][0][2:],'log'))
    if a.get('move'): x['p']=SH.at(u['part written once'],part(0,1.5),part(1,1.1)*PARTX,'log')
    o0=R.ours
    def ours(m,e,r,zero=None,**k):
        with put(R,ours=o0): return flash(a,e,zero=zero,**x)
    with put(Q,**q),put(R,ours=ours): return RS.fprice(u)
FNEW=tuple(FX)
def fdraws(n=N):
    d=RS.fdraws(n); r=random.Random(SEED+3)
    for u in d: u.update({k:r.random() for k in FNEW})
    return d
def chunk(j): return [fprice(j[1],u) for u in j[2]] if j[0]=='flash' else [price(*j[1],u) for u in j[2]]
# --- closed before the run, by one calculation each
def closed():
    """layers with lines drawn by one exposure: 40 nm lines, a cell four times larger, a layer at a third of the price. An older base: 40 nm, circuits twice as large, wafers from the same public list as 28 nm (S2, CSET 2020: $2,274 against $2,891)"""
    t=[T.cost(e,'once') for e in e2]
    with put(E,FLAT=E.FLAT*4,DRAW=(E.STEPW[0],E.STEPW[1]*2)): a=[T.cost(e,'once') for e in e2]
    with put(T,NODE={**T.NODE,'40':(2.,3000*2274/2891)}): b=[T.cost(e,'once',node='40') for e in e2]
    return t,a,b
def check():
    RS.check(); d=draws(3); p_=DES[4][1]; tp=table(p_)[0]; assert all(price(p_,250.,tp,u)<price(S2_,250.,tp,u) for u in d); f=fdraws(3); t=table(S2_)[0]
    assert all(abs(price(S2_,250.,t,u)-RS.price(S2_,250.,t,u))<1e-9 for u in d); assert all(fprice({},u)==RS.fprice(u) for u in f)
def main(n=N,only=None):
    """only: names of designs of the new memory, to run again without the rest"""
    DES=[x for x in globals()['DES'] if not only or x[0] in only]; FL=() if only else globals()['FL']
    fix=[table(a) for _,a in DES]; d=draws(n); fd=fdraws(n); Z=('10','40','1123')
    print('closed: now %s | lines of 40 nm, one exposure %s | base of 40 nm %s'%tuple(' / '.join(f'{x:.1f}' for x in v) for v in closed()))
    with ProcessPoolExecutor(8) as p:
        fu=[[p.submit(chunk,('new',(a,250.,fix[i][0]),d[j::16])) for j in range(16)] for i,(_,a) in enumerate(DES)]; ff=[[p.submit(chunk,('flash',a,fd[j::16])) for j in range(16)] for _,a in FL]
        for i,(nm,a) in enumerate(DES):
            c=[0.]*n
            for j in range(16): c[j::16]=fu[i][j].result()
            s=RS.sums(c,(10,40,1123)); b=split(a)[0]; s_,x=RS.groups(b,250.,fix[i][0]); ks=[*s_,*x,*(['states in a cell'] if a.get('bits') else []),*(['printed layers'] if a.get('stamp') else [])]
            print(f'{nm} | good {fix[i][1][0]:.1f} plain {fix[i][1][1]:.1f} |',' '.join(f'{k} {v:.4g}' for k,v in s.items())); print('   ',' | '.join(f'{k} {t:.0%}' for t,k in sorted(((SH.tie([u[k] for u in d],c),k) for k in ks),reverse=True)[:5]),flush=True)
        for i,(nm,a) in enumerate(FL):
            c=[0.]*n
            for j in range(16): c[j::16]=ff[i][j].result()
            m=[x[0] for x in c]; y=sorted(x[1] for x in c); s=RS.sums(m,(30,50,62.6)); q=[flash(a,e) for e in e2]
            print(f"flash, {nm} | good {q[0]['cost']:.1f} plain {q[1]['cost']:.1f} life {q[0]['life']:.3g} {q[1]['life']:.3g} |",' '.join(f'{k} {v:.4g}' for k,v in s.items()),'| years: middle %.1f 9 of 10 %.1f to %.1f under five %d | under $62.6 and five years or more %d'%(y[n//2],y[n//20],y[-n//20],sum(x<5 for x in y),sum(x[1]>=5 and x[0]<62.6 for x in c)))
            print('   ',' | '.join(f'{k} {t:.0%}' for t,k in sorted(((SH.tie([u[k] for u in fd],m),k) for k in fd[0]),reverse=True)[:4]),flush=True)
def told():
    """what the run printed, kept in results/dense.txt"""
    import pathlib,re; o={}; L=(pathlib.Path(__file__).resolve().parent.parent/'results/dense.txt').read_text().splitlines(); o['closed']=[x.split()[-3:] for x in L[0].split(' | ')]
    for l,t in zip(L[1::2],L[2::2]):
        p=l.split(' | '); w=p[2].split(); v={w[i]:float(w[i+1]) for i in range(0,len(w)-1,2)}; q=p[1].split(); v['case']=float(q[1]),float(q[3])
        if p[0][:5]=='flash': y=re.findall(r'[\d.]+',p[3]); v.update(life=float(q[6]),y=[float(y[i]) for i in (0,3,4)],short=float(y[5]),both=float(p[4].split()[-1]))
        v['tie']=[(x.strip().rsplit(' ',1)[0],float(x.strip().rsplit(' ',1)[1][:-1])) for x in t.split('|')]; o[p[0]]=v
    return o
_D=lambda v:f'${v:,.0f}'; _pc=lambda v:'none' if v==0 else f'{v/N:.2%}' if v<N/100 else f'{v/N:.1%}'
SAY=('Step 2 of the table above','Our design now, four states in a cell','Three states, two cells for 3 bits','Four states, 2 bits','Layers printed, not exposed','Weights of 3 bits*','Three states, and 3 bits*','Four states, and 3 bits*','Printed layers, and 3 bits*','Three states, printed layers, and 3 bits*','Printed layers, and 2.5 bits*','Four states, printed layers, and 3 bits*')
def page():
    t=told(); H_,R_,END=T.F.head,T.F.row,T.F.END; n=[x for x,_ in DES]; a=t[n[0]]; q=lambda i:t[n[i]]; c=t['closed']
    return f"""<h3 id="dense">Keeping a bit for less: more states in a cell, printed layers, fewer bits</h3>
<p><b>Not reached. More states in a cell help with luck and hurt without it. Printing the layers helps in every draw: {_pc(q(4)['u40'])} come under $40, before it was {_pc(a['u40'])}.</b> With weights of 3 bits as well it is {_pc(q(8)['u40'])}, but nobody has shown that V3.2 stays good at 3 bits. {RS.WARN}</p>
"""+H_('On top of step 2','Good / plain','Middle','9 of 10 land between','Worst','Under $40')+''.join(R_(s,_D(x['case'][0])+' / '+_D(x['case'][1]),_D(x['mid']),_D(x['lo'])+' to '+_D(x['hi']),_D(x['worst']),'<b>'+_pc(x['u40'])+'</b>') for s,x in zip(SAY,(t[i] for i in n)))+END+f"""
<p>* Quality not confirmed. At 3.0 bits a sister model, V3.1, <a href="#fewbits">lost 5.8 to 9.4 points in code</a>. These rows are never our number. All rows rest on the switch in a film, which is not measured at our size. The last row was added after the run.</p>
<ul>
<li><b>Has anyone measured more than two states in a film that breaks?</b> Yes. Macronix broke a film of 1.5 nm step by step and <a href="https://patents.google.com/patent/US7180123B2/en">told four states apart at 4, 12 and 21 uA</a>; it says that reading and heat did not change them, but writing took tens of seconds. SanDisk tells of <a href="https://patents.google.com/patent/US9472301B2/en">four states from 0.5 nA to 20 uA in a film with a diode</a>, like ours. We found no number of cells and no spread, and SanDisk says that earlier cells jumped from one state to the next.</li>
<li><b>Why more states lose in the plain case:</b> the steps between them are small. Then leaks allow fewer cells on a line and each read takes longer. The worst draw goes from {_D(a['worst'])} to {_D(q(3)['worst'])}.</li>
<li><b>Printed layers:</b> a cost model of 2026 puts a good wafer of 3D flash at <a href="https://www.researchgate.net/publication/416979357_When_Can_Nanoimprint_Compete_Process-Specific_Total_Cost_Yield_Risk_and_the_Adoption_of_Canon_Nanoimprint_Lithography_Relative_to_ASML_Deep-Ultraviolet_and_Extreme-Ultraviolet_Lithography">$312 with printing and $586 with exposing twice, $494 in its mean</a>. We read a search extract. It is a model, not a price, and not for our layers.</li>
<li><b>Closed by one calculation each:</b> wider lines drawn with one exposure, ${' / $'.join(c[1][::2])}, and a base of 40 nm, ${' / $'.join(c[2][::2])}. Both are dearer than what we have.</li>
<li><b>What is left with printed layers:</b> telling 0 from 1, wires and multipliers, and the price of layers hold about a fifth of the spread each.</li>
</ul>
"""
FSAY=('Our machine now','Each string cut in the middle by a gate','<b>The part read for every word moved to cells written once</b>','A string filled once, four layers read','Cut, and that part moved','All three')
def fpage():
    t=told(); H_,R_,END=T.F.head,T.F.row,T.F.END; x=[t['flash, '+n] for n,_ in FL]; a,b,c,d,f,g_=x; dd=R.ddr(D,1,20)[0]
    return f"""<h3 id="flashlife">Flash: cheaper reading, and the {a['short']/N:.0%} that wear out early</h3>
<p><b>One change helps both. 4% of the weights are read for every word. If those {D['a']:.1f} GB move to cells written once, {c['short']/N:.1%} of the draws last under five years, not {a['short']/N:.0%}, and the middle falls from {_D(a['mid'])} to {_D(c['mid'])}.</b> That is {dd/c['mid']:.1f} times under DDR5. {c['both']/N:.1%} of the draws are under $62.6 and last five years, before it was {a['both']/N:.1%}. {RS.WARN}</p>
"""+H_('Flash machine, 20 words','Good / plain','Middle','9 of 10 land between','Years, plain','Years, 9 of 10','Under five years','Under $62.6 and five years or more')+''.join(R_(s,' / '.join(_D(flash(w,e)['cost']) for e in e2),_D(v['mid']),_D(v['lo'])+' to '+_D(v['hi']),f"{v['life']:.0f}",f"{v['y'][1]:.1f} to {v['y'][2]:.0f}",_pc(v['short']),'<b>'+_pc(v['both'])+'</b>') for s,v,(_,w) in zip(FSAY,x,FL))+END+f"""
<ul>
<li><b>The price:</b> it puts a small new memory, not made by anyone at our size, into a machine that otherwise needs flash alone. A new model then needs new cells for that part, counted at {_D(part(0,1.5))} to {_D(part(1,1.1)*PARTX)}. So our number above does not change.</li>
<li><b>Without a new cell:</b> cutting the strings ends most early wear but costs more, because the gate takes layers. Filling once and reading four layers saves money, and lasts longer if the harm goes with time.</li>
<li><b>All three together never fall under five years in {N:,} draws,</b> and the circuits that read hold {dict(g_['tie'])['circuits that read']:.0f}% of the spread, before it was {dict(a['tie'])['circuits that read']:.0f}%. But they are not the cheapest.</li>
<li><b>What is left:</b> the price of the flash cells themselves, {dict(c['tie'])['price of flash cells']:.0f}% of the spread.</li>
</ul>
"""
if __name__=='__main__':
    check()
    if 'check' in sys.argv: print('ok'); sys.exit()
    if 'fixed' in sys.argv:
        print('closed',closed()); print('part',[part(e,x) for e,x in zip(e2,(1.5,1.1))])
        for nm,a in DES: t,c=table(a); print(nm,[round(x,1) for x in c])
        for nm,a in FL: print('flash',nm,[(round(o['cost'],1),float('%.3g'%o['life']),o['up'],{k:round(v,1) for k,v in o['o'].items() if k in('cells','reading circuits')}) for o in (flash(a,e) for e in e2)])
        sys.exit()
    main(only=[n for n,a in DES if a.get('stamp')] if 'printed' in sys.argv else None)
