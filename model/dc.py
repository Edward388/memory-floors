#!/usr/bin/env python3
"""Many users at once: DeepSeek V3.2 on new memory, flash and HBM, whole machines with multipliers. CALCULATED, NEVER BUILT. (good end, plain end)
Floor term: circuits for speed are shared by all users of one read; the conversations are not shared and grow with the users."""
import math,functools,sys
import ten as T,timing as TI,nodram as N_
E=T.E; R,I,H,M,Q,S,F,V=E.R,E.I,E.H,E.M,E.Q,E.S,E.F,E.V; CI=R.CI; MA=R.MA; e2=(0,1); D=R.D32; T.HOT=math.inf; Y=3.156e7
POWER=(.06*1.2,.10*1.4)                 # E: $ for a kWh times what cooling adds
FIVE=[x*5*8766/1000 for x in POWER]       # $ that one watt costs in five years
# how conversations are kept; the defaults are the tables of this file, people.py changes them
CFG0=dict(row=None,share=0.,hold=(1.,1.),turn=(math.inf,math.inf),hot=False,idle=None); CFG=dict(CFG0)      # row: bytes of a word beside its key; share: part that is one copy for all; hold: kept / being answered; turn: s of answering before a place gets another conversation; hot: only keys and lately used words in the fast memory; idle: function for the conversations at rest
def setup(**k):
    CFG.clear(); CFG.update(CFG0,**k)
    for f in (homes,at): f.cache_clear()
small=lambda e:(128+(CFG['row'] or 1152))/1280*CFG['hold'][e]*(1-CFG['share'])
def rest(o,e,r,u,c,ask):
    if CFG['idle']:
        i=CFG['idle'](e,r,u,c,ask,o.get('where','').endswith('+flash')); o=dict(o,cost=o['cost']+i['cost'],W=o['W']+i['W'],idle=i)
    return o
def full(o,e): return o['cost']+FIVE[e]*o['W']      # every memory is built for the lowest sum of making and five years of electricity
HOP=(.54,5.)          # pJ a bit between chips. good S: NVIDIA's wire at 28 nm, as in busy.py; plain E: a board
GS=(1,4,16,61)        # groups of chips; 61: a layer each
UPS=(1.05,1.2,1.5,2.,3.,5.); CTXS=(131072,8192)
# processors: pJ for a multiplication of 8 bits with all around it, multiplications a second on 1 mm2, $ a bought wafer. Same numbers beside HBM and beside ours.
# 5/4 nm S2: two dies of about 750 mm2, 5e15 operations of 8 bits a second, 1,000 W. 3 nm S2: 17.5e15 operations at 1,800 W (plain: 16e15), two dies of at most 858 mm2, plain end E. 7 nm: between 28 and 5, E. Wafers S2: press reports, the makers do not publish them
NODE={'28':dict(pj=(I.PJ,)*2,rate=(I.MMT,)*2,wafer=(I.FAB,)*2),'7':dict(pj=(.5,.7),rate=(1e12,)*2,wafer=(1e4,1e4)),'5':dict(pj=(.4,.4),rate=(1.7e12,)*2,wafer=(16000.,20000.)),'3':dict(pj=(.206,.25),rate=(5.1e12,3.4e12),wafer=(20000.,27000.))}
SIDE=(.54,1.1); EDGE=(659.,56.); ONE=60.      # b: pJ a bit from the 28 nm base to the chip beside it, good S as HOP, plain E twice; GB/s for 1 mm of edge S2: 3 nm links measured, dense package / plain board; mm of edge of one processor used for it E
CABLE=(5.,10.); CARD=(30.,80.); INTO=(1800.,900.); SERD=.05      # c, all E: pJ a bit through a cable; $ of board, connectors and cable for a card; GB/s into one card; mm2 for a GB/s
def model(u,e,c,page):
    """u users, c words of conversation each. page: bytes that must be read for each picked word"""
    a,o=(1+(D['n'][e]-1)*(1-F.OV[e])),F.OV[e]; n=1+(u*a-1)/(1-o); nn=[1,1]; nn[e]=n
    return dict(D,kv=D['kv']*u*c/131072*small(e),kvr=u*(128*c+(1 if page else 2)*min(c,2048)*(page or CFG['row'] or 576*T.BYTE[e]))*61/1e9,n=tuple(nn))
def parts(m,e,r,u,c):
    """GB/s of weights, of conversations; GB a pass (weights, keys, picked)"""
    f,d,*_=R.traffic(m,e,r); s=D['s'][e]; k=u*128*c*61/1e9; return f,d,(f*s/r,k,max(0.,d*s/r-k))
def mult(e,r,u,c,B,tau,d,B2=None):
    x=TI.need(e,r,B,tau,d=d_(d,1),B2=B2,ctx=c,key=None) if u==1 else None
    return x if u==1 else many(e,r,u,c,B,tau,d,B2)
d_=lambda d,k:tuple(x/k for x in d)
def many(e,r,u,c,B,tau,d,B2): x=TI.need(e,r,B,tau,d=d,B2=B2,ctx=c); return None if x is None else x*u       # u times the multiplications, the same timetable
def chip(e,mm,pins,node='28',least=1):
    """$ and number of processors. mm: counted at 28 nm; pins: mm2 that do not shrink"""
    N=NODE[node]; a=mm*I.MMT/N['rate'][e]+pins; n=max(least,math.ceil(a/750)); return a*N['wafer'][e]/(S.A*CI.YC)+n*(I.PKG[e]+M.TEST[e]),n
def ops(e,c): return sum(I.macs(c,True,e))*(D['n'][e]/D['s'][e])      # multiplications for each word kept: words guessed wrongly count
def extra(e,r,u,c,ask): return ask*sum(I.macs(c,True,e))*u*r      # multiplications a second to read `ask` new words for each word written
def hbm(e,r,u,c,node='28',ask=0.):
    """HBM3E at 1,200 GB/s or HBM4 at 3,050 for a stack, each at the cost of HBM3E; as many stacks as are best"""
    m=model(u,e,c,0); f,d,g=parts(m,e,r,u,c); best=None; x=extra(e,r,u,c,ask); N=NODE[node]
    for bw,pins in ((1200,1024),(3050,2048)):
        n0=max(math.ceil((D['gb']+m['kv'])/36),math.ceil((f+d)/bw))
        for n in sorted({math.ceil(n0*z) for z in (1,1.1,1.25,1.5,2)}):
            mm=mult(e,r,u,c,n*bw,TI.DRAMT,g)
            if mm is None: continue
            mem=n*(36*F.HBM+MA.STK[e]+H.LAY[e])+R.SHELL(e); pr,k=chip(e,mm+x/I.MMT,n*pins*V.HPHY[e],node); W=(f+d)*8e-3*MA.HRD+n*36*MA.HI/141; P=(ops(e,c)*u*r+x)*N['pj'][e]*1e-12; X=net(e,max(math.ceil(n/8),k),u,r)[0]
            o=dict(mem=mem,proc=pr,cost=mem+pr,W=W+P+X,mW=W,pW=P,net=X,n=n,life=math.inf)
            if best is None or full(o,e)<full(best,e): best=o
    return best
def flash(e,r,u,c,node='28',ask=0.):
    m=model(u,e,c,16384); best=None; s=D['s'][e]; pas=r/s; cell=R.P.BASE; x=extra(e,r,u,c,ask); N=NODE[node]
    w=m['kv']*86400/N_.OLD[e]*(1-N_.HIT[e]); w=max(w,u*r*(1+ask)*86400*m['kv']/(u*c)) if ask else w; g=R.gap(cell,e,pas); z=[1.,1.]; z[e]=max(1.,(w+86400/g*m['kv'])*365.25*5/(N_.END[e]*m['kv'])); f,d,g3=parts(m,e,r,u,c)        # never idle; words known from before are not written again
    for up in UPS:
        o=R._ours(m,e,r,zero=z,up=up); mm=mult(e,r,u,c,(f+d)*up,CI.TR[e]*R.slow(e),g3)
        if mm is None: continue
        k=max(0,math.ceil(o['watts']/30)-max(1,round(o['n']/20)))*H.BIG[e]; mem=o['cost']+k; pr,q=chip(e,mm+x/I.MMT,o['n']*80*I.PHY[e]+(f+d)*Q.CODE*I.EA[e]/I.SC[e]*I.MMT/N['rate'][e],node); P=(ops(e,c)*u*r+x)*N['pj'][e]*1e-12; X=net(e,q,u,r)[0]
        q=dict(mem=mem,proc=pr,cost=mem+pr,W=o['watts']+P+X,mW=o['watts'],pW=P,net=X,n=o['n'],life=o['life'])
        if best is None or full(q,e)<full(best,e): best=q
    return best
BURST=3.               # E: wires work a third of the time
LINES=(48,96,192,384,1e3,3e3,3e4)
def cheap(e,f): return min((x for x in (f(3*k) for k in LINES) if x['cost']<math.inf),key=lambda x:full(x,e),default=None)      # how many cells on a line: fewer take less electricity
@functools.lru_cache(None)
def line(e,kind,r,mm,f,up): top=(E.NLIN if kind=='res' else T.DIODE)[e]; return cheap(e,lambda nl:T.mach(e,kind,r,True,mm=mm,bits_=D['gb']*8e9*E.CODE,rb_=f*8e9*E.CODE,sx=up,nl=min(nl,top)))
# --- where the conversation lives: it must last 5 years of writing without a pause
END=dict(res=(1e6,1e4),fer=(T.FERE,)*2); EVEN=.97       # writes a cell stands: resistance as in rram_pc.py; ferroelectric: array at 22 nm, and 1e10 in an array of 41 nm (S2); its reads count as writes. EVEN S: as in rram_pc.py
hotrows=lambda e,c:min(c,2048*(1+9*(1-(.914,.849)[e])))      # words used in the last 10 steps, as in talk.py
BLOCK=4e6; DIST=(1e6,1e5)                               # E: bytes of a block of fast flash, page reads of a block until it must be written again
HOTS=(1,3,10,30,100,300,1e3,3e3,1e4,math.inf)
def cells_(e,kind,gb,gbs):
    if kind=='res': return cheap(e,lambda nl:T.part(e,gb,gbs,nl=min(nl,E.NLIN[e])))
    o=[]
    for h in HOTS:
        T.HOT=h; x=T.part(e,gb,gbs,'fer'); o.append(x)
    T.HOT=math.inf; return min((x for x in o if x['cost']<math.inf),key=lambda x:full(x,e),default=None)
@functools.lru_cache(None)
def homes(e,r,u,c,up,ask=0.,safe=True):
    """every way to keep the conversations: name, $, W, chips, spare, s to wait"""
    import talk as K
    m=model(u,e,c,0); d=parts(m,e,r,u,c)[2]; p=r/D['s'][e]; kv=m['kv']; keys=u*128*c*61/1e9*CFG['hold'][e]*(1-CFG['share']); wr=(r*(1+ask)*5*Y/c+5*Y/CFG['turn'][e]/CFG['hold'][e])/EVEN; rd=p*5*Y/EVEN; o=[]
    spare=lambda k:max(1.,(wr+(rd if k=='fer' else 0))/END[k][e]) if safe else 1.
    for k in ('res','fer'):
        a=cells_(e,k,kv*spare(k),(d[1]+d[2])*p*up)
        if a: o.append(dict(where=k,cost=a['cost'],W=a['W'],n=a['n'],spare=spare(k),t=0.,life=5*END[k][e]*spare(k)/(wr+(rd if k=='fer' else 0))))
        hr=u*hotrows(e,c)*61*(CFG['row'] or 1152)/1e9 if CFG['hot'] else 0.; b=cells_(e,k,(keys+hr)*spare(k),(d[1]+(d[2] if CFG['hot'] else 0))*p*up); h=K.CHIP['fast flash, 128 Gb']; io=2*min(c,2048)*61*p*u*(1-K.HIT[e] if CFG['hot'] else 1); worn=io*5*Y/DIST[e]*BLOCK+u*r*(1+ask)*5*Y*(kv-keys)*1e9/(u*c)
        if b:
            n=math.ceil(max((kv-keys)/h['gb'],io*h['t'][e]/h['pl'][e]/.6,worn/(h['gb']*1e9*h['cyc'][e]) if safe else 0)); W=io*4096*8*(MA.CELL[e]+MA.WAY[e])*1e-12      # E: pages of 4 KB, planes busy 60% of the time
            o.append(dict(where=k+'+flash',cost=b['cost']+n*(h['c'][e]+Q.WIRE[e]+M.TEST[e]*H.QUICK),W=b['W']+W,n=b['n']+n,spare=spare(k),t=h['t'][e],life=5*n*h['gb']*1e9*h['cyc'][e]/worn))
    return o
def fresh(e,r,u,c,way='base',node='28',ask=0.,kind=None,G=None,safe=True):
    """new memory. base: multipliers at 28 nm under the cells. a: processors of `node` glued on. b: processors beside it in the package; the base reads and looks through the keys. c: as b, on cards with cables, more cards for more people"""
    if kind is None: return min((x for x in (fresh(e,r,u,c,way,node,ask,k,g,safe) for k in ('res','once') for g in (GS if way in('base','a') else (1,)) if g<=u) if x),key=lambda x:full(x,e),default=None)
    m=model(u,e,c,0); _,d,g=parts(m,e,r,u,c); f=R.traffic(model(u/G,e,c,0),e,r)[0]*G; g=(f*D['s'][e]/r,g[1],g[2]); best=None; base=V.work(e,r); N=NODE[node]; x0=extra(e,r,u,c,ask); wk=TI.work(e,c); look=wk[1]/sum(wk); O=ops(e,c)*u*r
    for up in UPS:
        for h in homes(e,r,u,c,up,ask,safe):
            mm=mult(e,r,u,c,f*up,(.011,.055)[e]*1e-6+h['t'],g,d*up)
            if mm is None: continue
            far=cross=crate=0.; under=mm+x0/I.MMT; nc=0; P=(O+x0)*N['pj'][e]*1e-12
            if way=='a': far,nc=chip(e,under,0,node); area=under*I.MMT/N['rate'][e]; far+=E.JOIN[e]*area/E.WAF; under=0.; 
            if way in 'bc':
                peak=f*up+max(0.,d-g[1]*r/D['s'][e])*up; crate=f+max(0.,d-g[1]*r/D['s'][e]); heavy=under-mm*look; under=mm*look; P=((O+x0)-O*look)*N['pj'][e]*1e-12+O*look*I.PJ*1e-12
                if way=='b': least=math.ceil(peak/EDGE[e]/ONE); far,nc=chip(e,heavy,peak/EDGE[e]*1.5,node,least); under+=peak/EDGE[e]*1.5; cross=crate*8e-3*SIDE[e]; far+=(MA.STK[e]*nc if e==0 else 0)      # E: 1.5 mm deep along the edge on both sides; the dense package costs as for a stack of HBM
                else: least=math.ceil(peak/INTO[e]); far,nc=chip(e,heavy,peak*SERD,node,least); under+=peak*SERD; cross=crate*8e-3*CABLE[e]; far+=nc*CARD[e]
            n=8
            for _ in range(12):                 # chips and the wires between them must agree
                w=net(e,n,u,r,G) if way in('base','a') else net(e,nc,u,r); lk=w[1]*BURST/E.LINK[e]*2*I.PHY[e]*n if way in('base','a') else 0.; x=line(e,kind,r,(under+lk)/base,f,up)
                if x is None or x['n']<=n or way in 'bc': break
                n=x['n']
            else: x=None
            if x is None: continue
            mem=x['cost']+x['n']*T.MATE(e)+h['cost']; q=dict(mem=mem,proc=far+E.ctl(e),cost=mem+far+E.ctl(e),W=x['W']+h['W']+P+w[0]+cross,mW=x['W']+h['W'],wW=x['W'],hW=h['W'],pW=P,net=w[0]+cross,cross=cross,tb=crate/1e3,n=x['n']+h['n'],nc=nc,life=h['life'],mm=mm,conv=h['cost'],where=h['where'],spare=h['spare'],x=x,kind=kind,area=x['area'],reads=r/D['s'][e]*5*Y,heat=P/(mm*I.MMT/N['rate'][e]+x0/N['rate'][e]))
            if best is None or full(q,e)<full(best,e): best=q
    return best
def net(e,n,u,r,G=1):
    """(W, GB/s in and out of one chip) of the wires between n chips in G groups; each group keeps its own layers, and inside a group every matrix is cut over all its chips"""
    k=max(1,math.ceil(n/G)); i,o=I.out(e,k,True,sparse=True)[:2]; b=(i+o)*(D['n'][e]/D['s'][e])*u*r; return (k>1 or G>1)*b*k*8*HOP[e]*1e-12,b/G/1e9

US=(1,8,64,256,384,1024,4096); WAYS=('base','a','b','c'); ASK=14.       # S2: words read for each word written in one report of six billion requests (35.8 and 2.5 trillion)
@functools.lru_cache(None)
def at(k,node,e,r,u,c,ask=0.):
    o=at_(k,node,e,r,u,c,ask); return o and rest(o,e,r,u,c,ask)
def at_(k,node,e,r,u,c,ask):
    return hbm(e,r,u,c,node,ask) if k=='hbm' else flash(e,r,u,c,node,ask) if k=='flash' else fresh(e,r,u,c,k,'28' if k=='base' else node,ask)
METER=dict(money=lambda o,w,e:w/o['cost'],watt=lambda o,w,e:w/o['W'],five=lambda o,w,e:w/full(o,e))
sg=lambda x:f'{x:,.0f}' if x>=9.95 else f'{x:.1f}' if x>=.95 else f'{x:.2f}'
SIT=((8192,0.,'Short talks, 8K'),(131072,0.,'Long talks, 128K'),(8192,ASK,'Short talks, and 14 new words read for each word written'),(131072,ASK,'Long talks, and 14 new words read for each word written'))
UU=(1,8,32,64,128,256,384,512,1024,2048,4096)
def best_hbm(m,nodes,e,r,u,c,ask): return max(METER[m](at('hbm',n,e,r,u,c,ask),u*r,e) for n in nodes)
def ratio(k,node,m,e,r,u,c,ask=0.,against=None):
    """ours over the best HBM machine with a processor of 28 nm or of the same node (or of the nodes `against`)"""
    o=at(k,node,e,r,u,c,ask); return 0. if o is None else METER[m](o,u*r,e)/best_hbm(m,against or ('28',node),e,r,u,c,ask)
def loses(k,node,m,e,r,c,ask=0.,against=None): return next((u for u in UU if ratio(k,node,m,e,r,u,c,ask,against)<1),None)
WAY=(('base','28','All at 28 nm, as it was'),('a','5','<b>a.</b> Processor glued on the memory'),('b','5','<b>b.</b> Processor beside it'),('c','5','<b>c.</b> Processor cards on cables'),('flash','5','Flash'))
T_=lambda rows,head,w=56:f'<div class="wide"><table style="min-width:{w}em">\n<tr>'+''.join(f'<th>{h}</th>' for h in head)+'</tr>\n'+'\n'.join('<tr>'+''.join(f'<td>{x}</td>' for x in r)+'</tr>' for r in rows)+'\n</table></div>'
two=lambda f:' / '.join(f(e) for e in e2)
def meter(m,r=50):
    o=[]
    for c,ask,n in SIT:
        for u in US:
            h=[best_hbm(m,('28','5'),e,r,u,c,ask) for e in e2]; v=[[(lambda x:0. if x is None else METER[m](x,u*r,e))(at(k,nd,e,r,u,c,ask)) for e in e2] for k,nd,_ in WAY]; b=lambda x,e:f'<b>{sg(x)}</b>' if x>h[e] else sg(x)
            o.append([n,f'{u:,}']+[two(lambda e:b(z[e],e)) for z in v]+[two(lambda e:sg(h[e]))])
    return T_(o,['Use','People']+[n for *_,n in WAY]+['HBM, the better of 28 and 5 nm'])
ppl=lambda u:'not up to 4,096' if u is None else 'from 1' if u==1 else f'by {u:,}'
def nodes():
    o=[]
    for nd in ('7','5','3'):
        for c,ask,n in SIT:
            o.append([nd+' nm',n]+[two(lambda e:ppl(loses('a',nd,m,e,50,c,ask))) for m in ('money','watt')]+[two(lambda e:ppl(loses('a',nd,'watt',e,50,c,ask,('28','7','5','3'))))])
    return T_(o,('Processor of ours','Use','Loses on words for $1','Loses on words for 1 W','On words for 1 W, if HBM has 3 nm'))
def fast():
    o=[]
    for r in (20,50,100,250):
        for c,ask,n in SIT[:2]: o.append([r,n]+[two(lambda e:ppl(next((u for u in UU if max(ratio('a',nd,m,e,r,u,c,ask,('28','5')) for nd in ('28','5'))<1),None))) for m in METER])      # both sides may take 28 or 5 nm
    return T_(o,('Words a second for each person','Use','Loses on words for $1','Loses on words for 1 W','Loses on making and 5 years of electricity'))
def split():
    """where the electricity and the cost of the 28 nm design go, 384 people"""
    o=[]
    for c,ask,n in SIT[:2]:
        for w,k,nd in (('Ours, all at 28 nm','base','28'),('HBM with 5 nm','hbm','5')):
            x=[at(k,nd,e,50,384,c,ask) for e in e2]; z=lambda f:two(lambda e:f'{f(x[e]):,.0f}')
            o.append([n,w,z(lambda a:a['pW'])]+([z(lambda a:a['wW']),z(lambda a:a['hW'])] if k=='base' else [z(lambda a:a['mW']),'in the last column'])+[z(lambda a:a['net']),z(lambda a:a['W']),two(lambda e:f"${x[e]['cost']:,.0f}"),two(lambda e:f"${x[e]['conv']:,.0f}") if k=='base' else '&ndash;'])
    return T_(o,('Use','Machine','Multipliers, W','Reading weights, W','Conversations, W','Wires between chips, W','All, W','Cost of making','Of it: conversations')).replace('in the last column','with the weights')
def wear():
    o=[]
    for c,ask,n in SIT:
        w=50*(1+ask)*5*Y/c/EVEN; x=[at('a','5',e,50,384,c,ask) for e in e2]; rd=[50/D['s'][e]*5*Y/EVEN for e in e2]; f=lambda v:f'{v/1e6:.2f} million' if v<1e7 else f'{v/1e6:,.0f} million'
        o.append([n,f(w),two(lambda e:f"{min(99.9,5*END['res'][e]/w):.2g}"),two(lambda e:f"{x[e]['life']:.0f}"),two(lambda e:dict(fer='ferroelectric',res='resistance').get(x[e]['where'],x[e]['where'])),two(lambda e:f"${x[e]['conv']:,.0f}")])
    return T_(o,('Use','Writes to each place in 5 years','Life in resistance cells, years','Life where it lives now, years','Lives in','Cost of that, 384 people'))
def page(): return dict(split=split(),money=meter('money'),watt=meter('watt'),nodes=nodes(),fast=fast(),wear=wear())
if __name__=='__main__':
    import json
    if sys.argv[1:]==['page']: print(json.dumps(page())); sys.exit()
    for c,ask,n in SIT:
        for u in US:
            for k,nd in [(k,nd) for k,nd,_ in WAY]+[('hbm','28'),('hbm','5')]:
                print(n,'|',u,k,nd,' | '.join('none' if x is None else f"${x['cost']:,.0f} W {x['W']:,.0f} (mult {x['pW']:,.0f} mem {x['mW']:,.0f} net {x['net']:,.0f}) n {x['n']} life {x['life']:.1f} {sg(u*50/x['cost'])}/$ {sg(u*50/x['W'])}/J 5y {full(x,e):,.0f}"+(f" conv {x['conv']:,.0f} {x['where']} x{x['spare']:.1f} proc {x['proc']:,.0f} nc {x['nc']} TB/s {x['tb']:.1f} heat {x['heat']:.2f}" if 'conv' in x else '') for e,x in ((e,at(k,nd,e,50,u,c,ask)) for e in e2)))
