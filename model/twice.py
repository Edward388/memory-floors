#!/usr/bin/env python3
"""Two sums for the same machine: its making alone, and with five years of electricity. Every design whose share under $40 we show, in the same 10,000 draws as before, so the sum for making must come out as it did.
Goals ($10 / $50, until January 1, 2027 $10 / $40, and the others) are judged on making alone. Electricity: 150,000 words a day for one person, each at the full cost of a word (own.py); $0.12 / 0.30 for a kWh, shaken up to 0.60. usage: twice.py [again]"""
import sys,json,functools
import lots1 as M,design1 as X1,dense as DN,rescore as RS,ten as T,third as H
from concurrent.futures import ProcessPoolExecutor
from ends import put
N=RS.N; O=M.O; OUT=M.L.R_/'twice.txt'; BOX=[]
LIST=[('rescore|'+nm,'new',a,250.,{}) for nm,a in RS.DES]+[(f'rescore|{RS.DES[i][0]} at {w:.0f} words','new',RS.DES[i][1],w,{}) for i in (0,3) for w in RS.SPEED if w!=250.]+[('dense|'+nm,'new',a,250.,{}) for nm,a in DN.DES]+[('design1|'+nm,'new',a,250.,h) for nm,a,h in X1.FALSE]+[('lots1|'+nm,'lots',l,250.,h) for nm,l,h in M.CASES]
def watts(o,e,w): return o['W']+T.part(e,sum(T.chat(e,w)[:2]),sum(T.chat(e,w)[2:]),'res')['W']+O.X.ops(e,131072)*w*O.X.I.PJ*1e-12+O.X.net(e,o['n'],1,w)[0]
def hours(w): return 5*8766*sum(O.WORDS)/w/86400
def cost(kwh):
    def f(a,w,tab,e=1,**o):
        k=RS.arg(a,e); k.update(o); kind=k.pop('kind',RS.K)
        if kind!=RS.K: k['nl']=T.DIODE[e]
        with put(T,W0=w,TABLE=tab): m=T.mach(e,kind,w,**k); c=m['cost']+T.extra(e,w); BOX[:]=[c,c+watts(m,e,w)/1e3*hours(w)*kwh]
        return c
    return f
def keep(f):
    def g(*a,**k): o=f(*a,**k); BOX[:]=[o['all']-o.get('five',0.),o['all']]; return o
    return g
def pair(how,a,w,tab,u):
    """(making, with electricity) of one draw"""
    if how=='lots':
        with put(M,full=keep(M_full),both=keep(M_both),waved=keep(M_waved)): M.price(a,tab,u)
    else:
        with put(RS,cost=cost(RS.SH.at(u['price of electricity'],M.KWH[0],M.KWH[2],'log'))): DN.price(a,w,tab,u)
    return tuple(BOX)
M_full,M_both,M_waved=M.full,M.both,M.waved
def chunk(j): return [pair(*j[0],u) for u in j[1]]
def two(how,a,w,tab):
    """(making, with electricity) at the good and the plain end"""
    o=[]
    if how=='lots': return None
    b,m,st=DN.split(a)
    with put(M.E,DRAW=tuple(x*y for x,y in zip(M.E.DRAW,st)),**m):
        for e in (0,1): cost(M.KWH[e])(b,w,tab,e); o.append(tuple(BOX))
    return o
def run(n,proc=8):
    tabs={}; d=M.draws(n)
    with ProcessPoolExecutor(proc) as p:
        t=list(p.map(tabof,[(('lots' if h=='lots' else 'new'),X1.AIM if h=='lots' else a,w) for _,h,a,w,_ in LIST])); fu=[[p.submit(chunk,((h,a,w,tb),[{**u,**hold} for u in d[j::20]])) for j in range(20)] for (_,h,a,w,hold),tb in zip(LIST,t)]
        for (nm,h,a,w,hold),tb,f in zip(LIST,t,fu):
            c=[None]*n
            for j,q in enumerate(f): c[j::20]=q.result()
            yield nm,([] if hold else two(h,a,w,tb)),c
def tabof(j): return DN.table(j[1],j[2])[0]
def main(proc):
    with OUT.open('w') as f:
        for nm,c2,c in run(N,proc): s=[{k:round(v,3) for k,v in RS.sums([x[i] for x in c],(10,40,50,1123)).items()} for i in (0,1)]; f.write(json.dumps(dict(name=nm,case=c2,make=s[0],all=s[1],first=round(sum(x[0]+x[1] for x in c[:100]),3)))+'\n'); f.flush()
@functools.lru_cache(None)
def told(): return {r['name']:r for r in map(json.loads,OUT.read_text().splitlines())}
# --- the page: both sums side by side
D_=lambda v:f'${v:,.0f}'
def pc(v): return 'none' if v==0 else f'{v/N:.2%}' if v<N/100 else f'{v/N:.1%}'
COLS=('Middle: making','with electricity','9 of 10: making','with electricity','Worst: making','with electricity','Under $50: making','with electricity','Under $40, the old line: making','with electricity')
CASE=('Good / plain: making','with electricity')
def cells(nm,case=True):
    """the cells of a row: making, and with five years of electricity, next to each other"""
    r=told()[nm]; a,b=r['make'],r['all']; rg=lambda x:D_(x['lo'])+' to '+D_(x['hi'])
    return ([' / '.join(D_(c[i]) for c in r['case']) for i in (0,1)] if case else [])+[D_(a['mid']),D_(b['mid']),rg(a),rg(b),D_(a['worst']),D_(b['worst']),'<b>'+pc(a['u50'])+'</b>',pc(b['u50']),'<b>'+pc(a['u40'])+'</b>',pc(b['u40'])]
RULER='<p>Two sums stand side by side. <b>Making</b> is the machine alone, and our goals of $10 / $50 are judged on it. Until January 1, 2027 the plain goal was $40, so both lines are shown. <b>With electricity</b> adds five years of it for one person who has 10,000 words written and 140,000 read a day, at $0.12 / $0.30 for a kWh.</p>'
if __name__=='__main__':
    if 'again' in sys.argv: bad=[nm for nm,_,c in run(100) if abs(told()[nm]['first']-sum(x[0]+x[1] for x in c))>.01]; print('ok' if not bad else 'OFF '+', '.join(bad)); sys.exit(bool(bad))
    main(int(sys.argv[1]) if len(sys.argv)>1 else 8)
