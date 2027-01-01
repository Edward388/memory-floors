#!/usr/bin/env python3
"""Many users at once: DeepSeek V3.2 on new memory, flash and HBM, whole machines with multipliers. CALCULATED, NEVER BUILT. (good end, poor end)
Floor term: circuits for speed are shared by all users of one read; the conversations are not shared and grow with the users."""
import math,functools,sys
import ten as T,timing as TI,nodram as N
E=T.E; R,I,H,M,Q,S,F,V=E.R,E.I,E.H,E.M,E.Q,E.S,E.F,E.V; CI=R.CI; MA=R.MA; e2=(0,1); D=R.D32; T.HOT=math.inf; Y=3.156e7
POWER=(.06*1.2,.10*1.4)                 # E: $ for a kWh times what cooling adds
FIVE=[x*5*8766/1000 for x in POWER]       # $ that one watt costs in five years
def full(o,e): return o['cost']+FIVE[e]*o['W']      # every memory is built for the lowest sum of making and five years of electricity
HOP=(.54,5.)          # pJ a bit between chips. good S: NVIDIA's wire at 28 nm, as in busy.py; poor E: a board
GS=(1,4,16,61)        # groups of chips; 61: a layer each
US=(1,8,64,256); RS=(20,50,100,250); UPS=(1.05,1.2,1.5,2.,3.,5.); CTXS=(131072,8192)
# processor: pJ for a multiplication of 8 bits with all around it, $ for 1e12 of them a second. 28 nm as everywhere; 4 nm D from S: two dies of about 750 mm2, 5e15 operations of 8 bits a second, 1,000 W with its HBM; $20,000 a wafer
NEW=dict(pj=.4,rate=1.7e12,wafer=20000.)
def model(u,e,c,page):
    """u users, c words of conversation each. page: bytes that must be read for each picked word"""
    a,o=(1+(D['n'][e]-1)*(1-F.OV[e])),F.OV[e]; n=1+(u*a-1)/(1-o); nn=[1,1]; nn[e]=n
    return dict(D,kv=D['kv']*u*c/131072,kvr=u*(128*c+(1 if page else 2)*min(c,2048)*(page or 576*T.BYTE[e]))*61/1e9,n=tuple(nn))
def parts(m,e,r,u,c):
    """GB/s of weights, of conversations; GB a pass (weights, keys, picked)"""
    f,d,*_=R.traffic(m,e,r); s=D['s'][e]; k=u*128*c*61/1e9; return f,d,(f*s/r,k,max(0.,d*s/r-k))
def mult(e,r,u,c,B,tau,d,B2=None):
    x=TI.need(e,r,B,tau,d=d_(d,1),B2=B2,ctx=c,key=None) if u==1 else None
    return x if u==1 else many(e,r,u,c,B,tau,d,B2)
d_=lambda d,k:tuple(x/k for x in d)
def many(e,r,u,c,B,tau,d,B2): x=TI.need(e,r,B,tau,d=d,B2=B2,ctx=c); return None if x is None else x*u       # u times the multiplications, the same timetable
def chip(e,mm,pins,new=False):
    """$ of processors beside the memory"""
    if new: mm=mm*I.MMT/NEW['rate']; w=NEW['wafer']
    else: w=I.FAB
    a=mm+pins; n=max(1,math.ceil(a/750)); return a*w/(S.A*CI.YC)+n*(I.PKG[e]+M.TEST[e])
def ops(e,c): return sum(I.macs(c,True,e))*(D['n'][e]/D['s'][e])      # multiplications for each word kept: words guessed wrongly count
def hbm(e,r,u,c,new=False):
    """HBM3E at 1,200 GB/s or HBM4 at 3,050 for a stack, each at the cost of HBM3E; as many stacks as are best"""
    m=model(u,e,c,0); f,d,g=parts(m,e,r,u,c); best=None
    for bw,pins in ((1200,1024),(3050,2048)):
        n0=max(math.ceil((D['gb']+m['kv'])/36),math.ceil((f+d)/bw))
        for n in sorted({math.ceil(n0*x) for x in (1,1.1,1.25,1.5,2)}):
            mm=mult(e,r,u,c,n*bw,TI.DRAMT,g)
            if mm is None: continue
            mem=n*(36*F.HBM+MA.STK[e]+H.LAY[e])+R.SHELL(e); pr=chip(e,mm,n*pins*V.HPHY[e],new); W=(f+d)*8e-3*MA.HRD+n*36*MA.HI/141; P=ops(e,c)*u*r*(NEW['pj'] if new else I.PJ)*1e-12
            X=net(e,max(math.ceil(n/8),math.ceil(mm*(I.MMT/NEW['rate'] if new else 1)/750)),u,r)[0]; o=dict(mem=mem,proc=pr,cost=mem+pr,W=W+P+X,mW=W,pW=P,net=X,n=n,life=(math.inf))
            if best is None or full(o,e)<full(best,e): best=o
    return best
def flash(e,r,u,c,new=False):
    m=model(u,e,c,16384); best=None; s=D['s'][e]; pas=r/s; cell=R.P.BASE
    w=m['kv']*86400/N.OLD[e]*(1-N.HIT[e]); g=R.gap(cell,e,pas); z=[1.,1.]; z[e]=max(1.,(w+86400/g*m['kv'])*365.25*5/(N.END[e]*m['kv'])); f,d,g3=parts(m,e,r,u,c)        # never idle; words known from before are not written again
    for up in UPS:
        o=R._ours(m,e,r,zero=z,up=up); mm=mult(e,r,u,c,(f+d)*up,CI.TR[e]*R.slow(e),g3)
        if mm is None: continue
        k=max(0,math.ceil(o['watts']/30)-max(1,round(o['n']/20)))*H.BIG[e]; mem=o['cost']+k; pr=chip(e,mm+(f+d)*Q.CODE*I.EA[e]/I.SC[e],o['n']*80*I.PHY[e],new); P=ops(e,c)*u*r*(NEW['pj'] if new else I.PJ)*1e-12
        X=net(e,math.ceil((mm*(I.MMT/NEW['rate'] if new else 1)+o['n']*80*I.PHY[e])/750),u,r)[0]; q=dict(mem=mem,proc=pr,cost=mem+pr,W=o['watts']+P+X,mW=o['watts'],pW=P,net=X,n=o['n'],life=o['life'])
        if best is None or full(q,e)<full(best,e): best=q
    return best
BURST=3.               # E: wires work a third of the time
LINES=(48,96,192,384,1e3,3e3,3e4)
def cheap(e,f): return min((x for x in (f(3*k) for k in LINES) if x['cost']<math.inf),key=lambda x:full(x,e),default=None)      # how many cells on a line: fewer take less electricity
@functools.lru_cache(None)
def line(e,kind,r,mm,f,up): top=(E.NLIN if kind=='res' else T.DIODE)[e]; return cheap(e,lambda nl:T.mach(e,kind,r,True,mm=mm,bits_=D['gb']*8e9*E.CODE,rb_=f*8e9*E.CODE,sx=up,nl=min(nl,top)))
def part(e,gb,gbs): return cheap(e,lambda nl:T.part(e,gb,gbs,nl=min(nl,E.NLIN[e])))
def talked(e,r,u,c,m,d,up,rows):
    if not rows: return part(e,m['kv'],d*up) or dict(cost=math.inf)
    import talk as K
    k=128*c*61*u/1e9; p=r/D['s'][e]; a=part(e,k,k*p*up); h=K.CHIP['fast flash, 128 Gb']; io=2*min(c,2048)*61*p*u; n=math.ceil(max((m['kv']-k)/h['gb'],io*h['t'][e]/h['pl'][e]/.6)); W=io*4096*8*(MA.CELL[e]+MA.WAY[e])*1e-12      # E: pages of 4 KB, planes busy 60% of the time
    return dict(a,cost=a['cost']+n*(h['c'][e]+Q.WIRE[e]+M.TEST[e]*H.QUICK),W=a['W']+W,n=a['n']+n)
def fresh(e,r,u,c,kind=None,talk=True,glue=False,rows=False,G=None):
    """new memory, multipliers under the cells at 28 nm. kind: resistance, or weights written once. talk False: conversations for nothing. glue: multipliers on a wafer of 4 nm joined to the memory. rows: picked words in fast flash chips, keys in resistance cells"""
    if kind is None: return min((x for x in (fresh(e,r,u,c,k,talk,glue,rows,g) for k in ('res','once') for g in GS if g<=u) if x),key=lambda x:full(x,e),default=None)
    m=model(u,e,c,0); _,d,g=parts(m,e,r,u,c); f=R.traffic(model(u/G,e,c,0),e,r)[0]*G; g=(f*D['s'][e]/r,g[1],g[2]); best=None; base=V.work(e,r)
    for up in UPS:
        t=(.011,.055)[e]*1e-6; conv=talked(e,r,u,c,m,d,up,rows) if talk else dict(cost=0.,W=0.,n=0); mm=mult(e,r,u,c,f*up,t,g,d*up)
        if mm is None or conv['cost']==math.inf: continue
        if glue: far=chip(e,mm,0,True)+(E.JOIN[e]*mm*I.MMT/NEW['rate'])/E.WAF; mm=0.
        else: far=0.
        n=8
        for _ in range(12):                 # chips and the wires between them must agree
            w=net(e,n,u,r,G); lk=w[1]*BURST/E.LINK[e]*2*I.PHY[e]*n; x=line(e,kind,r,(mm+lk)/base,f,up)
            if x is None or x['n']<=n: break
            n=x['n']
        else: x=None
        if x is None: continue
        P=ops(e,c)*u*r*(NEW['pj'] if glue else I.PJ)*1e-12; mem=far+x['cost']+x['n']*T.MATE(e)+conv['cost']; q=dict(mem=mem,proc=E.ctl(e),cost=mem+E.ctl(e),W=x['W']+conv['W']+P+w[0],mW=x['W']+conv['W'],pW=P,net=w[0],G=G,link=lk,n=x['n']+conv['n'],life=math.nan,mm=mm,conv=conv['cost'],x=x,kind=kind,area=x['area'],reads=r/D['s'][e]*5*Y)
        if best is None or full(q,e)<full(best,e): best=q
    return best
def net(e,n,u,r,G=1):
    """(W, GB/s in and out of one chip) of the wires between n chips in G groups; each group keeps its own layers, and inside a group every matrix is cut over all its chips"""
    k=max(1,math.ceil(n/G)); i,o=I.out(e,k,True,sparse=True)[:2]; b=(i+o)*(D['n'][e]/D['s'][e])*u*r; return (k>1 or G>1)*b*k*8*HOP[e]*1e-12,b/G/1e9
KIND=(('new',fresh),('flash',flash),('HBM',hbm),('HBM, 4 nm',lambda *a:hbm(*a,new=True)))
BETTER=(('as it is',{}),('multipliers at 4 nm, joined',dict(glue=True)),('picked words in fast flash',dict(rows=True)),('both',dict(glue=True,rows=True)))
UU=(1,2,4,8,16,32,48,64,96,128,192,256,384,512,1024,2048,4096)
ASK=14.       # S2: words read for each word written in one report of six billion requests (35.8 and 2.5 trillion)
@functools.lru_cache(None)
def at(k,e,r,u,c):
    return {'new':fresh,'flash':flash,'HBM':hbm,'HBM4':lambda *a:hbm(*a,new=True),'joined':lambda *a:fresh(*a,glue=True)}[k](e,r,u,c)
def asked(k,e,r,u,c):
    """the same machine when it also reads ASK new words for each one it writes, none of them known from before: more multiplications, no more reads of weights. (cost, W)"""
    o=at(k,e,r,u,c); new=k in('HBM4','joined')
    x=ASK*sum(I.macs(c,True,e))*u*r; return o['cost']+chip(e,x/I.MMT,0,new),o['W']+x*(NEW['pj'] if new else I.PJ)*1e-12
METER=dict(money=lambda o,w,e:w/o['cost'],watt=lambda o,w,e:w/o['W'],five=lambda o,w,e:w/full(o,e))
def ratio(k,m,e,r,u,c):
    """ours over the better of the two HBM machines"""
    o=at(k,e,r,u,c); g=METER[m]; return 0. if o is None else g(o,u*r,e)/max(g(at(h,e,r,u,c),u*r,e) for h in('HBM','HBM4'))
def loses(k,m,e,r,c): return next((u for u in UU if ratio(k,m,e,r,u,c)<1),None)
NAME=(('new','New memory'),('flash','Flash'),('HBM','HBM, processor at 28 nm'),('HBM4','HBM, processor at 4 nm'))
sg=lambda x:f'{x:,.0f}' if x>=9.95 else f'{x:.1f}' if x>=.95 else f'{x:.2f}'
def big(r=50):
    o=[]
    for c in CTXS:
        for u in US:
            for k,n in NAME:
                v=[at(k,e,r,u,c) for e in e2]; t=lambda f:' / '.join(f(x) for x in v)
                o.append(f"<tr><td>{'128K' if c>9000 else '8K'}</td><td>{u}</td><td>{n}</td><td>{t(lambda x:'$'+format(x['cost'],',.0f'))}</td><td>{t(lambda x:sg(u*r/x['cost']))}</td><td>{t(lambda x:format(x['W'],',.0f'))}</td><td>{t(lambda x:sg(u*r/x['W']))}</td></tr>")
    return '<div class="wide"><table style="min-width:50em">\n<tr>'+''.join(f'<th>{h}</th>' for h in('Conversation','Users','Memory','Whole machine','Words a second for $1','Watts','Words a second for 1 W'))+'</tr>\n'+'\n'.join(o)+'\n</table></div>'
def lost():
    f=lambda k,m,r,c:' / '.join((lambda u:'not up to 4,096' if u is None else 'from 1' if u==1 else f'by {u:,}')(loses(k,m,e,r,c)) for e in e2)
    o=[f"<tr><td>{n}</td><td>{'128K' if c>9000 else '8K'}</td><td>{r}</td><td>{f(k,'money',r,c)}</td><td>{f(k,'watt',r,c)}</td><td>{f(k,'five',r,c)}</td></tr>" for k,n in(('new','New memory'),('joined','New memory, multipliers at 4 nm joined to it'),('flash','Flash')) for c in CTXS for r in(50,250)]
    return '<div class="wide"><table style="min-width:50em">\n<tr>'+''.join(f'<th>{h}</th>' for h in('Ours','Conversation','Words a second for each person','Loses on words for $1','Loses on words for 1 W','Loses on making and 5 years of electricity together'))+'</tr>\n'+'\n'.join(o)+'\n</table></div>'
if __name__=='__main__' and sys.argv[1:]==['page']: print(big()); print(lost()); sys.exit()
if __name__=='__main__':
    show=lambda u,r,n,v,o='':print(f'{u:5} {r:4} {n:28}',' | '.join('none' if x is None else f"${x['cost']:,.0f} {x['W']:,.0f} W (mem {x['mW']:,.0f} net {x['net']:,.0f}) n {x['n']} life {x['life']:.1f} -> {u*r/x['cost']:.3g} w/s/$ {u*r/x['W']:.3g} w/J, 5 years ${full(x,e):,.0f} {u*r/full(x,e):.3g}"+(f" conv {x['conv']:.0f} L {x['x']['L']} k {x['x']['k']:.0f} G {x['G']} link {x['link']:.0f}mm2 {x['kind']} {x['W']/x['area']:.2f} W/mm2" if 'conv' in x else '') for e,x in enumerate(v)))
    for c in CTXS:
        print('conversation',c)
        for u in US+(1024,):
            for r in (20,50,250):
                for n,f in KIND: show(u,r,n,[f(e,r,u,c) for e in e2])
            if u>=64:
                for n,k in BETTER[1:]: show(u,50,n,[fresh(e,50,u,c,**k) for e in e2])
    print('what the new memory is made of, 50 words a second')
    for c in CTXS:
        for u in US:
            for e in e2:
                x=at('new',e,50,u,c); print(c,u,'good' if e==0 else 'poor',f"$ {x['cost']:,.0f}: conversations {x['conv']/x['cost']:.0%}; W {x['W']:,.0f}: multipliers {x['pW']/x['W']:.0%} memory {x['mW']/x['W']:.0%} wires {x['net']/x['W']:.0%}; reads of a cell in 5 years {x['reads']:.3g}")
    print('reading 14 new words for each word written: $ and W')
    for c in CTXS[1:]:
        for u in US:
            for k in('new','joined','flash','HBM','HBM4'): print(c,u,k,' | '.join('$%s %s W %s w/s/$ %s w/J'%(format(a,',.0f'),format(b,',.0f'),sg(50*u/a),sg(50*u/b)) for a,b in(asked(k,e,50,u,c) for e in e2)))
    print('ours over the better HBM (good, poor) at 1, 8, 64, 256, 1024 users')
    for k in('new','joined','flash'):
        for c in CTXS:
            for r in(20,50,250):
                for m in METER: print(k,c,r,m,' | '.join(' '.join(f'{ratio(k,m,e,r,u,c):.2f}' for u in US+(1024,)) for e in e2),'loses',[loses(k,m,e,r,c) for e in e2])
