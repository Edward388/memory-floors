#!/usr/bin/env python3
"""Why ours loses when long questions are read, and two machines instead of one: one reads questions, one writes answers. Both sides may choose the same processors and the same split. CALCULATED, NEVER BUILT. (good end, plain end)
Floor term: multiplications for each word; the split changes none of them, it adds a second copy of the weights."""
import math,sys,json
import dc as X,people as P
e2=(0,1); E=X.E; MA=X.MA; R=50; NODES=('28','5')
BATCH=.37                # s of questions read together, E: then all weights are read once for each batch
DDR=.68; DDRPJ=15.       # S2, E: $ a GB as everywhere here; pJ a bit
def link(e,u,ask):
    """the words just read, sent to the machine that writes: GB/s, $, W"""
    g=u*R*ask*P.size(1)*1.; return g,2*X.CARD[e]*math.ceil(g/X.INTO[e]),g*8e-3*X.CABLE[e]
def reader(side,e,u,c,ask,node):
    """processors for reading and one more copy of the weights"""
    N=X.NODE[node]; x=X.extra(e,R,u,c,ask); W=x*N['pj'][e]*1e-12; gb=X.D['gb']; f=gb/BATCH; pr,k=X.chip(e,x/X.I.MMT,0 if side=='ours' else f/1200*1024*X.V.HPHY[e]/4,node)
    if side=='ours':
        m=min((z for z in (X.line(e,w,R,1e-6,f,1.05) for w in ('res','once')) if z),key=lambda z:X.full(z,e)); a=x/N['rate'][e]; return dict(cost=m['cost']+m['n']*X.T.MATE(e)+pr+E.JOIN[e]*a/E.WAF,W=W+m['W'],mem=m['cost']+m['n']*X.T.MATE(e),proc=pr,k=k)
    o=[dict(mem=gb*DDR,w=f*8e-3*DDRPJ)]; n=math.ceil(gb/36); o.append(dict(mem=n*(36*X.F.HBM+MA.STK[e]+X.H.LAY[e])+X.R.SHELL(e),w=f*8e-3*MA.HRD+n*36*MA.HI/141)); b=min(o,key=lambda z:z['mem']+X.FIVE[e]*z['w'])
    return dict(cost=b['mem']+pr,W=W+b['w'],mem=b['mem'],proc=pr,k=k)
def writer(side,e,u,c,ask,node):
    keep=X.extra; X.extra=lambda *a:0.; X.at.cache_clear()
    o=X.at('a' if side=='ours' else 'hbm',node,e,R,u,c,ask); X.extra=keep; X.at.cache_clear(); return o
import functools
@functools.lru_cache(None)
def machines(side,e,u,c,ask,nodes=NODES,split=True,base=True):
    o=[dict(X.at('a' if side=='ours' else 'hbm',n,e,R,u,c,ask),name='one, '+n+' nm') for n in nodes]
    if side=='ours' and base and '28' in nodes:
        z=X.at('base','28',e,R,u,c,ask); o+=[dict(z,name='one, under the cells')] if z else []
    if split and ask:
        g,d,w=link(e,u,ask)
        for a in nodes:
            v=writer(side,e,u,c,ask,a)
            for b in nodes: r=reader(side,e,u,c,ask,b); o.append(dict(cost=v['cost']+r['cost']+d,W=v['W']+r['W']+w,name=f'two, writes {a} reads {b}',r=r,v=v,link=(g,d,w)))
    return o
M=dict(money=lambda o,e:o['cost'],watt=lambda o,e:o['W'],five=X.full)
def best(side,m,e,u,c,ask,**k): return min(machines(side,e,u,c,ask,**k),key=lambda o:M[m](o,e))
HOW=(('Before: ours held to 5 nm, HBM free to choose',dict(nodes=('5',),split=False),dict(split=False)),('Both free to choose 28 or 5 nm',dict(split=False),dict(split=False)),('Both may also split reading from writing',dict(),dict()))
def loses(m,e,c,ask,a,b): return next((u for u in X.UU if M[m](best('ours',m,e,u,c,ask,**a),e)>M[m](best('hbm',m,e,u,c,ask,**b),e)),None)
two=lambda f:' / '.join(f(e) for e in e2); usd=lambda v:f'${v:,.0f}'
def setup(): X.setup(**P.STEPS[4][1]); machines.cache_clear()
def table():
    setup(); o=[]
    for c,ask,n in X.SIT:
        for w,a,b in HOW[:3 if ask else 2]: o.append([n,w]+[two(lambda e:X.ppl(loses(m,e,c,ask,a,b))) for m in M])
    return X.T_(o,('Use','What is allowed','Loses on cost of making','Loses on electricity','Loses on making and 5 years of electricity'))
def why(u=128):
    setup(); c,ask=8192,X.ASK; o=[]
    for s,k,n,t in (('ours','a','5','Ours, 5 nm (as it was counted)'),('ours','a','28','Ours, 28 nm'),('hbm','hbm','5','HBM, 5 nm'),('hbm','hbm','28','HBM, 28 nm (the one that beat us)')):
        x=[X.at(k,n,e,R,u,c,ask) for e in e2]; gl=[E.JOIN[e]*(z.get('mm',0)+X.extra(e,R,u,c,ask)/X.I.MMT)*X.I.MMT/X.NODE[n]['rate'][e]/E.WAF if k=='a' else 0. for e,z in zip(e2,x)]; d=lambda f:two(lambda e:f'{f(x[e],e):,.0f}')
        o.append([t,'$'+d(lambda z,e:z['mem']),'$'+d(lambda z,e:z['proc']-gl[e]),'$'+d(lambda z,e:gl[e]) if k=='a' else '&ndash;','$'+d(lambda z,e:z['idle']['cost']),'<b>$'+d(lambda z,e:z['cost'])+'</b>',d(lambda z,e:z['W']),'$'+d(X.full)])
    return X.T_(o,('128 people, short talks, 14 words read for each written','Memory','Processors','Gluing','Flash for conversations at rest','Cost of making','Watts','Making and 5 years of electricity'),60)
def parts():
    setup(); o=[]
    for c,ask,n in X.SIT[2:]:
        for u in (128,1024):
            for s in ('ours','hbm'):
                a=[best(s,'five',e,u,c,ask,split=False) for e in e2]; b=[min((z for z in machines(s,e,u,c,ask) if 'r' in z),key=lambda z:X.full(z,e)) for e in e2]
                o.append([n,f'{u:,}','Ours' if s=='ours' else 'HBM',two(lambda e:usd(a[e]['cost'])),two(lambda e:usd(b[e]['cost'])),two(lambda e:usd(b[e]['r']['mem'])),two(lambda e:f"{b[e]['link'][0]:,.0f}")])
    return X.T_(o,('Use','People','Memory of the machine','One machine','Two machines','Of it: second copy of the weights','Words sent over, GB a second'))
def page(): return dict(why=why(),when=table(),parts=parts())
if __name__=='__main__':
    if sys.argv[1:]==['page']: print(json.dumps(page())); sys.exit()
    setup()
    for c,ask,n in X.SIT[2:]:
        for u in (128,384,1024,4096):
            for e in e2:
                for m in M: a,b=best('ours',m,e,u,c,ask),best('hbm',m,e,u,c,ask); print(n,u,e,m,f"ours {M[m](a,e):,.0f} ({a['name']}) HBM {M[m](b,e):,.0f} ({b['name']}) ratio {M[m](b,e)/M[m](a,e):.2f}")
    import re
    for k,v in page().items():
        print('==',k)
        for r in re.findall('<tr>(.*?)</tr>',v): print(' | '.join(re.findall('<t[hd]>(.*?)</t[hd]>',r)))
