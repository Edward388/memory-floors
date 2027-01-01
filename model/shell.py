#!/usr/bin/env python3
"""The shell around the cells of the 302 GB machine: packages, test, controller, board. Floor term changed: none (no floor holds them). CALCULATED, NEVER BUILT. (good end, plain end)"""
import math
import fifty as Q, floor3 as T
H,F,S,M,P=Q.H,Q.F,Q.S,Q.M,Q.P; W=3
BIG=(1.,2.)            # E: one large package with two piles of chips, against .3 / .8 for a small one
CMOS=(1.,3.)           # E: what is left of a controller when it sits in the circuit wafer under the cells: its area, no package, no test, no separate chip
POWER=(2.,3.)          # E: power chip alone, soldered next to the processor
QUICK=.25              # E: part of a full test that stays: contacts, leaks, a short run. No public split found
BAD=(.001,.01)         # E: chips that pass the quick test and still spoil a package
LAY=(30.,40.)          # D: the share of a silicon interposer under one HBM stack: 121 of 2,500 mm2 of $590-800 (Silicon Analysts, an estimate, seen in a search extract)
NAMES=('cells','reading circuits','DRAM','packages','test','thrown away','controller','board, power')
def build(e,n=20,gb=16,cmos=False,one=False,solder=False,quick=False):
    c=P.cost(1,e)*Q.FILE[W]*Q.RES/P.WIDE[e]; d=gb/2; k=n+d
    o={'cells':c,'reading circuits':Q.CI.cost(e,Q.FILE[W]*Q.RES,Q.reads(e,W),c),'DRAM':gb*S.DDR[e]}
    o['packages']=(BIG[e] if one else (math.ceil(n/4)+math.ceil(d/4))*M.PACK[e])+k*Q.WIRE[e]
    o['test']=k*M.TEST[e]*(QUICK if quick else 1); o['controller']=CMOS[e] if cmos else H.CTRL[e]; o['board, power']=POWER[e] if solder else M.BOARD[e]; o['thrown away']=0.
    if quick:
        per=k if one else 4; lost=1/(1-BAD[e])**per-1; o['thrown away']=lost*sum(o[x] for x in ('cells','reading circuits','DRAM','packages','test'))
    return o
STEPS=(('As above: 16 / 20 flash chips, 8 DRAM chips',{}),('8 flash chips with more pins',dict(n=8)),('Controller in the circuit wafer under the cells',dict(cmos=True)),('Flash and DRAM in one package',dict(one=True)),('No board of its own, soldered beside the processor',dict(solder=True)),('Quick test in the factory, the rest by itself in use',dict(quick=True)),('8 GB of DRAM: about 65,000 words of conversation',dict(gb=8)))
def chain():
    a={}; r=[]
    for n,k in STEPS:
        a.update(k); r.append((n,[build(e,**({'n':(16,20)[e]}|a)) for e in (0,1)]))
    return r
tot=lambda d:sum(d.values())
def table():
    r=[]; old=None
    for n,v in chain():
        t=[tot(x) for x in v]; r.append(F.row(n,' / '.join(f'${x:.0f}' for x in t),'&ndash;' if old is None else ' / '.join(f'{y-x:+.1f}'.replace('-','&minus;').replace('+','') if abs(y-x)>.05 else '0' for x,y in zip(old,t)),f'${t[1]-50:.0f}')); old=t
    return F.head('Step, each on top of the last','Cost, good / plain','Change, $','Above $50, plain')+'\n'.join(r)+F.END
def last(gb=16): return [build(e,n=8,gb=gb,cmos=True,one=True,solder=True,quick=True) for e in (0,1)]
def pieces():
    a=[build(e,(16,20)[e]) for e in (0,1)]; b=last(16); say={'cells':'Cells','reading circuits':'Circuits that read them','DRAM':'16 GB of DRAM','packages':'Packages','test':'Test','thrown away':'Packages thrown away for one bad chip','controller':'Controller','board, power':'Board and power'}
    f=lambda v,k:' / '.join(f'${x[k]:.0f}' for x in v)
    return F.head('Piece','Now, good / plain','With the thin shell')+'\n'.join(F.row(say[k],f(a,k),f(b,k)) for k in NAMES)+'\n'+F.row('<b>All</b>',*['<b>'+' / '.join(f'${tot(x):.0f}' for x in v)+'</b>' for v in (a,b)])+F.END
def scope():
    """the same pieces on both sides. HBM's line never had a controller or a board"""
    o={}
    for e in (0,1):
        a=build(e,(16,20)[e]); h,n=Q.hbm(e,W); o[e]=dict(ours=tot(a),core=tot(a)-a['controller']-a['board, power'],hbm=h,hbmall=h+n*LAY[e]+H.CTRL[e]+M.BOARD[e])
    return o
def even(): 
    """share of bad chips at which the quick test stops paying, one package of 16 chips, plain"""
    a=build(1,n=8,cmos=True,one=True,solder=True); k=16; save=a['test']*(1-QUICK); v=sum(a[x] for x in ('cells','reading circuits','DRAM','packages'))+a['test']*QUICK; return 1-(1+save/v)**(-1/k)
if __name__=='__main__':
    import re
    for n,v in chain(): print(f'{n}: ${tot(v[0]):.1f} / ${tot(v[1]):.1f} | '+', '.join(f'{k} {v[0][k]:.1f}/{v[1][k]:.1f}' for k in NAMES))
    print(re.sub('<[^>]+>','|',pieces()).replace('||','|')); print('same scope',scope())
    b=[build(e,(16,20)[e]) for e in (0,1)]; print('no shell at all:',[round(x['cells']+x['reading circuits']+x['DRAM'],1) for x in b],'with 8 GB:',[round(x['cells']+x['reading circuits']+x['DRAM']/2,1) for x in b]); print(f'quick test pays below {even():.2%} bad chips, plain')
    print('floor',[round(T.Q.floor_cost(e,3,1,332)+T.Q.floor_dram(e,H.KV),1) for e in (0,1)]); print('chip area mm2 with 8 and 20 chips',[[round(Q.FILE[W]*Q.RES*8*Q.CODE/(S.STO['charge trap']['d']*332/P.WIDE[e])/n) for e in (0,1)] for n in (8,20)])
    for q in (.001,.003,.01,.03): BAD=(q,q); print('bad',q,'thrown away, one package, 16 chips: $%.1f'%build(1,n=8,cmos=True,one=True,solder=True,quick=True)['thrown away'])
