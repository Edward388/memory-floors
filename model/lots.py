#!/usr/bin/env python3
"""The third chip counted again: dead lines, a real switch for every block of T lines, experts that need only a few lines, draws that must be repeated.
Two ways to find a line without naming it: a short wave, and drawing lots. Shares come from measure/wave (results/wave_short.txt, results/lots_sim.txt).
Rules, ranges and pass line: docs/wave_sim.md, committed before the run. usage: lots.py [again|svg]"""
import sys,math,json,random,pathlib,functools
import third as H,endgame as E,ten as T,dense as DN,design1 as X1
from concurrent.futures import ProcessPoolExecutor
from ends import put
R_=pathlib.Path(__file__).resolve().parent.parent/'results'; RS,SH=H.RS,H.SH; N=RS.N; W=H.W; TS=(2,4,8,16); SIG=(.01,.03,.05); G=(.15,.25,.35); EXPERTS=58*256; NAME=16; LIFT,LINE=50e-9,20e-9
@functools.lru_cache(None)
def table(kind):
    o={}
    for l in (R_/('wave_short.txt' if kind=='wave' else 'lots_sim.txt')).read_text().splitlines():
        if l[0]!='{': continue
        r=json.loads(l)
        if kind=='lots': k=(r['T'],r['sig'],r['g'],r['v']); x=(r['lines'],r['beats'])
        elif r['dead']==0.: k=(r['lines'],r['sig'],r['g'],0.); x=(r['use'],1.)        # the best film and the best clock for it; dead lines are counted below
        else: continue
        o[k]=max(o.get(k,(0,1)),x,key=lambda z:z[0])
    return o
def share(kind,Tn,s,g,v):
    """share of the living lines that is read, and beats for each; straight lines between the simulated points"""
    o=table(kind); ax=lambda i: sorted({k[i] for k in o}); z=[1.,0.,0.]
    def near(a,x,f=lambda q:q):
        x=min(max(x,a[0]),a[-1])
        for p,q in zip(a,a[1:]):
            if x<=q: w=(f(x)-f(p))/(f(q)-f(p)); return ((p,1-w),(q,w))
        return ((a[0],1.),)
    u=b=0.
    for s_,a in near(ax(1),s,math.log):
        for g_,c in near(ax(2),g):
            for v_,d in near(ax(3),v): q=o[(Tn,s_,g_,v_)]; u+=a*c*d*q[0]; b+=a*c*d*q[1]
    return u,b
def reach(a,T_):                                     # a short wave stops at the first dead line: share of the block it reaches, lines alive
    return (1-a)*(1-(1-a)**T_)/a/T_ if a>0 else 1.
NODE='28'; SNAPS=None; MIX=None      # docs/wave14.md: the base; how much is left of the circuit that takes over from the film, (good, plain), None: as the node for the good case and all of it for the plain one; what is kept in two states, as ten.MIX
def one(kind,e,tab,v=None,w=W,bits=1.,only=None):
    sz,wafer=T.NODE[NODE]; base=E.BASE*wafer/T.NODE['28'][1]; sn=1. if NODE=='28' else (SNAPS or (sz,1.))[e]; mix=MIX[e] if MIX else None; ML=3*T.MLS[e]
    x=lambda n:v[n] if v and n in v else H.P[n][e]; sg=v['SIG'] if v and 'SIG' in v else SIG[e]; gg=v['G'] if v and 'G' in v else G[e]
    rb=E.PERWORD[e]*w*8*E.CODE*bits; mult=T.V.work(e,w)*(.5,.6)[e]*tab['busy'][e]+tab['link'][e]; mult*=sz; mend=rb/E.CODE/8e9*E.MEND*sz; best=None; a=x('DEAD'); n_=H.BITS*bits*(1+H.A4*(x('COPY')-1)); S=H.S
    use={}
    for Tn in TS:
        u,b=share(kind,Tn,sg,gg,E.VR[e]); use[Tn]=(u*(reach(a,Tn) if kind=='wave' else 1-a),b)
    uc,bc=use[min(4,max(use)) if kind=='wave' else 8]      # crossing lines: a wave does best in blocks of 4, since a dead line stops it
    for l in T.layers(E.LMAX[e],lambda:best,(4,8,12,16,24,32,48,64,96)):
        for k in (256,512,1024,1536,2048,2560,4096):
            if mix:
                o=mixed(kind,e,l,k,x,tab,rb,n_,use,uc,bc,S,mix,ML,sz,sn,base,mult,mend,w)
                if o and (best is None or o['cost']<best['cost']): best=o
                continue
            t=E.TAU[e]+k*E.CC[e]*x('SWING')/E.ION[e]+.19*T.RL[e]*E.CC[e]*k*k+x('STEP')*1e-9
            if k>T.DIODE[e]/3 or E.ION[e]*T.RL[e]*k/2*k/S>T.SAG*E.VR[e]*k/8: continue
            lift=(LIFT+LINE*8)*(1.5 if kind=='lots' else 0.)                          # charging a group again; half of the groups need a second time
            row=S*t*bc+lift
            for Tn in TS:
                u,b=use[Tn]
                if u<.02 or uc<.02: continue
                each=row+(b-1)*t+b*LIFT+((LIFT+LINE*Tn)*1.5/(Tn*u) if kind=='lots' else 0.); c=max(rb*each/S*tab['peak'][e],n_/(k*S*l))
                need=.96*n_/EXPERTS/(c*S)/(Tn*u); c*=math.ceil(need-1e-9)/need if need<1 else min(2.,math.ceil(need-1e-9)/need)   # an expert takes whole blocks
                cells=n_*E.FLAT*1e-6/l*(1+x('CHAIN')/(k*.04))**2/(u*uc)*k/(k-NAME); start=n_/(k*Tn*u*uc*l)*x('SNAP')*1e-6; start*=sn; take=c*x('SNAP')*1e-6*sn; circ=(take+start+mult+mend)*(1+T.OFF[e] if T.SAVE else 1.); area=max(cells,circ); n=max(1,math.ceil(area/tab['die'][e]))
                y=T.works(e,area/n,l,T.ZONE[e],E.YL[e]) if T.SAVE else .9*math.exp(-area/n*E.LOSS[e])*(1-E.YL[e])**l; q=lambda A,U:A*U/E.WAF/y; lay=q(area,(l+1)*x('LAYER')); sh=n*(T.Q.WIRE[e]+T.M.TEST[e]*T.H.QUICK*(T.MORE[e] if T.SAVE else 1.)+T.MATE(e))+T.H.BIG[e]+T.H.POWER[e]; tk=T.extra(e,w)
                o=dict(cost=q(area,base)+lay+sh+tk,base=q(area,base),layers=lay,shell=sh,talk=tk,L=l,k=k,T=Tn,use=u,cols=uc,beats=b,n=n,area=area,cells=cells,start=start,take=take,mult=mult,mend=mend,ns=each*1e9,plain_ns=S*t*1e9,fires=H.rep()['expert'][1]*2*b*max(1.,1/need))
                if best is None or o['cost']<best['cost']*(1-1e-9) or (o['cost']<=best['cost']*(1+1e-9) and o['k']<best['k']): best=o
    return best or dict(cost=9999.)
def mixed(kind,e,l,k1,x,tab,rb,n_,use,uc,bc,S,mix,ML,sz,sn,base,mult,mend,w):
    """long lines with two states in some layers, short lines with four in the others. k1: cells on a long line. A film tells only above from below, so four states are read twice, 2 bits"""
    if l<2 or k1>T.DIODE[e]/3 or E.ION[e]*T.RL[e]*k1/2*k1/S>T.SAG*E.VR[e]*k1/8: return None
    tm=lambda k,m:E.TAU[e]*(max(1.,T.SLOWI*m/E.ION[e]) if m>1 else 1.)+k*E.CC[e]*x('SWING')*m/E.ION[e]+.19*T.RL[e]*E.CC[e]*k*k+x('STEP')*1e-9
    t1=tm(k1,1.); best=None; q0,q1=mix; c1=n_*q0; c2=n_*(1-q0)*T.MLC[e]/2; l1=min((z for z in {max(1,min(l-1,int(l*c1/(c1+c2))+j)) for j in (0,1)}),key=lambda z:max(c1/z,c2/(l-z))); l2=l-l1
    for k2 in (128,256,384,512,768,1024,1536,2048):
        if k2>min(k1,T.DIODE[e]/3/ML) or E.ION[e]*T.RL[e]*k2/2*k2/S>T.SAG*E.VR[e]*k2/8: continue
        t2=tm(k2,ML)
        for Tn in TS:
            u,b=use[Tn]
            if u<.02 or uc<.02: continue
            lift=(LIFT+LINE*8)*(1.5 if kind=='lots' else 0.); each=lambda t:S*t*bc+lift+(b-1)*t+b*LIFT+((LIFT+LINE*Tn)*1.5/(Tn*u) if kind=='lots' else 0.)
            a1=rb*q1*each(t1)/S; a2=rb*(1-q1)*T.MLC[e]*each(t2)/S          # 2 reads for 2 bits
            fa=a1/(a1+a2); fb=q1
            for i in range(5):
                f=min(.999,max(.001,fa+(fb-fa)*i/4)); g=max(q1/f,(1-q1)/(1-f)); c=max(max(a1/f,a2/(1-f))*tab['peak'][e],c1/(k1*S*l1),c2/(k2*S*l2))
                need=.96*(c1+c2)/EXPERTS/(c*S)/(Tn*u); c*=math.ceil(need-1e-9)/need if need<1 else min(2.,math.ceil(need-1e-9)/need)
                fl=lambda c_,k,l_:c_*E.FLAT*1e-6/l_*(1+x('CHAIN')/(k*.04))**2/(u*uc)*k/(k-NAME); cells=max(fl(c1,k1,l1),fl(c2,k2,l2)); start=(c1/k1/l1+c2/k2/l2)/(Tn*u*uc)*x('SNAP')*1e-6*sn; take=c*x('SNAP')*1e-6*sn*(1+T.MODES[e])
                mu=mult*g; circ=(take+start+mu+mend)*(1+T.OFF[e] if T.SAVE else 1.); area=max(cells,circ); n=max(1,math.ceil(area/tab['die'][e])); y=T.works(e,area/n,l,T.ZONE[e],E.YL[e]) if T.SAVE else .9*math.exp(-area/n*E.LOSS[e])*(1-E.YL[e])**l
                q=lambda A,U:A*U/E.WAF/y; lay=q(area,(l+1)*x('LAYER')); sh=n*(T.Q.WIRE[e]+T.M.TEST[e]*T.H.QUICK*(T.MORE[e] if T.SAVE else 1.)+T.MATE(e))+T.H.BIG[e]+T.H.POWER[e]; tk=T.extra(e,w); o=dict(cost=q(area,base)+lay+sh+tk,base=q(area,base),layers=lay,shell=sh,talk=tk,L=l,k=k1,k2=k2,T=Tn,use=u,cols=uc,beats=b,n=n,area=area,cells=cells,start=start,take=take,mult=mu,mend=mend,ns=each(t2)*1e9)
                if best is None or o['cost']<best['cost']*(1-1e-9) or (o['cost']<=best['cost']*(1+1e-9) and o['k']<best['k']): best=o
    return best
OWN={**H.OWN,'spread of thresholds':('SIG',),'pull between lines':('G',)}
P_=None
def price(kind,tab,u):
    by={}; t=dict(tab); w=1.
    for k,v in SH.sets('B').items():
        for o,n,a,b in v:
            if n=='NODE': w=SH.at(u[k],a,b,'log'); continue
            if n=='busy': r=T.V.work(0,W)/T.V.work(1,W); t[n]=(tab[n][0],SH.at(u[k],tab[n][0]*r,tab[n][1]*1.5,'log')); continue
            if n=='link': t[n]=(tab[n][0],SH.at(u[k],tab[n][0],tab[n][1]*2,'log')); continue
            by.setdefault(o,{})[n]=(getattr(o,n)[0],SH.at(u[k],a,b,'log'))
    by.setdefault(E,{})['BASE']=E.BASE*w; mm=SH.at(u['4-bit multipliers'],.5,1.,'log')/.6; t['busy']=(t['busy'][0],t['busy'][1]*mm); by.setdefault(T,{})['TABLE']=t
    P=P_ or {**H.P,'SIG':SIG,'G':G}; v={n:SH.at(u[g],P[n][0],P[n][2],'log') for g,ns in OWN.items() for n in ns}; c=[put(o,**d) for o,d in by.items()]
    for q in c: q.__enter__()
    try: return one(kind,1,t,v)['cost']
    finally:
        for q in reversed(c): q.__exit__(None,None,None)
def draws(n):
    d=H.draws(n); r=random.Random(RS.SEED+8)
    for u in d: u.update({k:r.random() for k in OWN if k not in H.OWN})
    return d
CASES=(('drawing lots','lots',{}),('short wave','wave',{}),('drawing lots, layers cost as much as drawn ones','lots',{'layers that sort themselves':1.}),('drawing lots, lines pull each other most','lots',{'pull between lines':1.}),('drawing lots, thresholds spread most evenly','lots',{'spread of thresholds':0.}),('drawing lots, one in ten lines dead','lots',{'lines that are skipped':1.}))
def chunk(a): return [price(a[0],a[1],u) for u in a[2]]
def run(n,cases=CASES,proc=8):
    tab=DN.table(X1.AIM)[0]; d=draws(N)[:n]
    with ProcessPoolExecutor(proc) as p:
        for nm,kind,hold in cases:
            dd=[{**u,**hold} for u in d]; c=[0.]*n
            for j,q in enumerate(p.map(chunk,[(kind,tab,dd[j::40]) for j in range(40)])): c[j::40]=q
            yield nm,kind,c,d
def main():
    tab=DN.table(X1.AIM)[0]
    with put(T,TABLE=tab): g={k:[one(k,e,tab) for e in (0,1)] for k in ('lots','wave')}
    for k in g:
        for e in (0,1): print(k,('good','plain')[e],{a:(round(b,2) if isinstance(b,float) else b) for a,b in g[k][e].items()})
    for nm,kind,c,d in run(N):
        s=RS.sums(c,(11,40,62,1123)); print(f'{nm} | good {g[kind][0]["cost"]:.1f} plain {g[kind][1]["cost"]:.1f} |',' '.join(f'{k} {v:.4g}' for k,v in s.items()),'|',H.first(c),flush=True)
        if nm in ('drawing lots','short wave'): print('   ',' | '.join(f'{k} {t:.0%}' for t,k in sorted(((SH.tie([u[k] for u in d],c),k) for k in d[0]),reverse=True)[:7]))
if __name__=='__main__':
    if 'again' in sys.argv:
        L=(R_/'lots.txt').read_text().splitlines(); bad=[nm for nm,k,c,d in run(200) if not any(l.startswith(nm+' |') and l.endswith(H.first(c)) for l in L)]; print('ok' if not bad else 'OFF '+', '.join(bad)); sys.exit(bool(bad))
    main()
