#!/usr/bin/env python3
"""No DRAM at all: the conversation in 1-bit flash, with a little SRAM in the circuit wafer. CALCULATED, NEVER BUILT. (good end, plain end)
Floor term changed: the DRAM part, $5.3 of the floor. It breaks the assumption that the conversation is in DRAM."""
import ruler as R
F,P,Q=R.F,R.P,R.Q; WORDS=131072; Y5=5*F.Y; END=(1.5e5,5e4)           # writes a cell of 1-bit flash bears when it must remember for a day: as in ai4.py
OLD=F.A.TURN                                                          # E, our old assumption: a whole new conversation every 10 / 2 minutes, for five years
HIT=(.956,.88)                                                        # S: part of the words sent again that was already there. TraceLab, 52 users of coding agents: 109.2 of 114.2 billion. Plain: one person's log (dev.to)
DAY=((317e3+25e3),(1.19e6+.396e6)); OUT=(25e3,.396e6)                 # S: new words in a day, in and out. Good: TraceLab, average over 52 users and 304 calendar days (D). Plain: one engineer's "normal day"
LAY={'DeepSeek 671B':61,'Kimi K3, 2.8 trillion':24}; PAGE=16384
SPOT,NSPOT=50.17/2,9.236/64*3                                         # PRICES, $ a GB, Dec 22 2026: DDR5 16 Gb chip $50.17, 512 Gb wafer of 3 bits $9.236 (TrendForce); flash used with 1 bit
def spare(m,e,new,active,cell=P.BASE,layers=1,r=20):
    """times the size of the conversation that five years take. new: GB written a day for new words; active: seconds of reading a day"""
    h=Q.wear(layers,e) if layers>1 else 1.; pas=R.traffic(m,e,r,R.ours(m,e,r)['spec'])[2]; g=R.gap(cell,e,pas/h); idle=F.KEEP[e]; re=(active/g+(86400-active)/idle)*m['kv']
    a,b=[x*365.25*5/(END[e]*m['kv']) for x in (new,re)]; return max(1.,a+b),a,b
def cases(m):
    kb=m['kv']/WORDS; full=lambda e:m['kv']*86400/OLD[e]
    return (('Never stopping, as we had assumed',full,lambda e:86400.,{}),('The same words are not written again',lambda e:full(e)*(1-HIT[e]),lambda e:86400.,{}),
      ('and 8 layers on one charge',lambda e:full(e)*(1-HIT[e]),lambda e:86400.,dict(layers=8)),('and pass voltage 3.8 V (not measured)',lambda e:full(e)*(1-HIT[e]),lambda e:86400.,dict(layers=8,cell=P.LOW)),
      ('What a person uses in a day',lambda e:DAY[e]*kb,lambda e:OUT[e]/20,{}))
def sram(m):
    """MB: two pages for each layer; the word-by-word pieces are smaller than a page"""
    n=LAY[m['name']]; kb=m['kv']*1e9/WORDS/n; return 2*n*PAGE/1e6,PAGE/kb
def table():
    m=R.DS; r=[]
    for n,w,a,k in cases(m):
        v=[spare(m,e,w(e),a(e),**k) for e in (0,1)]; c=[(R.ours(m,e,20,zero=[x[0] for x in v],layers=k.get('layers',1),cell=k.get('cell',P.BASE))) for e in (0,1)]
        r.append(F.row(n,' / '.join(f'{x[1]:.2g}' for x in v),' / '.join(f'{x[2]:.2g}' for x in v),'<b>'+' / '.join(f'{x[0]:.1f}' for x in v)+'</b>',' / '.join(f'${x["cost"]:.0f}' for x in c)))
    return F.head('How it is used, and what is done','From new words','From reading and keeping','Flash set aside, times the conversation','Whole machine, no DRAM')+'\n'.join(r)+F.END
def person(): return [spare(R.DS,e,DAY[e]*R.DS['kv']/WORDS,OUT[e]/20)[0] for e in (0,1)]
def moneys():
    z=person(); g=[9.2*x*Q.RES for x in z]; c=[P.cost(1,e)/P.WIDE[e]*g[e]*R.layer(e) for e in (0,1)]
    return dict(dram_make=16*F.S.DDR[0],dram_price=16*SPOT,flash_gb=g,flash_make=c,flash_price=[x*NSPOT for x in g])
if __name__=='__main__':
    import re; print(re.sub('<[^>]+>','|',table()).replace('||','|')); print(moneys())
    for m in (R.DS,R.K3):
        mb,w=sram(m); print(m['name'],f'SRAM for gathering {mb:.1f} MB; without it each page would be written {w:.0f} times')
    for m in (R.DS,R.K3):
        for r in (20,50):
            for n,k in (('16 GB or more',{}),('no DRAM',dict(zero=(1,2))),('no DRAM, 8 layers, 3.8 V',dict(zero=(1,1),layers=8,cell=P.LOW))):
                v=[R.ours(m,e,r,**k) for e in (0,1)]; print(m['name'],r,n,*[' / '.join(format(x[j],q) for x in v) for j,q in (('cost','.0f'),('life','.3g'),('watts','.0f'),('n','.0f'))],{a:round(b) for a,b in v[1]['o'].items()})
    st=.217*20*Y5; print(f'K3: state of .217 GB (16 bits, D) rewritten for each word: {st:.1e} GB in five years = {st/END[0]:,.0f} / {st/END[1]:,.0f} GB of flash to bear it')
