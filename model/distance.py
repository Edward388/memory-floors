#!/usr/bin/env python3
"""Distance to the floor, chips and whole machines, with the same ruler. CALCULATED. (good end, plain end)"""
import sys,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','share'))
import importlib.util as I
_s=I.spec_from_file_location('ruler',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','share','distance.py')); R=I.module_from_spec(_s); _s.loader.exec_module(R)
import fifty as Q, shell as H
F,S,P=Q.F,Q.S,Q.P; E2=('good','plain'); W=3
K=S.STO['charge trap']
FL=[R.floor(**R.RULER[e]) for e in E2]
OWN={'dram':[8*S.WAFER[e]/(S.A*S.D1B) for e in (0,1)],3:[8*S.WAFER[e]*((.8,1.)[e]+K['k'][e]*332)/(S.A*K['d']*3*332) for e in (0,1)]}; OWN[1]=[3*x for x in OWN[3]]
CHIPS=(('HBM3E, chips alone',[Q.F.HBM]*2,'dram'),('DDR5',list(S.DDR),'dram'),('Flash as sold, 3 bits in a cell',[S.PAID]*2,3),('Our flash, 1 bit in a cell',[P.cost(1,e) for e in (0,1)],1))
def machines():
    v=[Q.floor_cost(e,W,3,None)+Q.floor_dram(e,Q.H.KV) for e in (0,1)]; import onetable as O
    g=Q.H.GB; Q.H.GB=Q.FILE[W]
    with Q.form(W): ssd=[sum(Q.H.ssd(e,20)[0].values()) for e in (0,1)]
    Q.H.GB=g
    rows=(('HBM3E',[Q.hbm(e,W)[0] for e in (0,1)]),('Ordinary SSDs',ssd),('DDR5',[Q.ddr(e,W)[0] for e in (0,1)]),('Ours',[H.tot(H.build(e,(16,20)[e])) for e in (0,1)]),('Ours with the thin shell',[H.tot(x) for x in H.last(16)]))
    return v,rows
z=lambda x:f'{x:.0f}' if x>=9.95 else f'{x:.1f}'
def table():
    v,m=machines(); r=[]
    for n,c,o in CHIPS: r.append(F.row(n,' / '.join(f'${x:.3g}' for x in c)+' a GB','<b>'+' / '.join(z(x/y) for x,y in zip(c,FL))+'</b>',' / '.join(z(x/y) for x,y in zip(c,OWN[o]))))
    for n,c in m: r.append(F.row('Machine: '+n,' / '.join(f'${x:,.0f}' for x in c),'<b>'+' / '.join(z(x/y) for x,y in zip(c,v))+'</b>','&ndash;'))
    return F.head('Memory','Cost to make, good / plain','Distance to the floor, times','Distance to the floor of its own cells')+'\n'.join(r)+F.END
def dram(y): c=OWN['dram'][0]/y; return c,c/OWN['dram'][0],[c/x for x in FL]       # DDR5 with a share y of good chips
def yields(): return F.head('Share of good DRAM chips','Cost of a GB','Distance to the shared floor, good / plain','To the floor of its own cells')+'\n'.join(F.row(f'{y:.0%}'+(', as assumed' if y==.85 else ''),f'${c:.2f}',' / '.join(z(x) for x in d),f'{o:.2f}') for y in (.7,.8,.85,.95) for c,o,d in (dram(y),))+F.END
def steps():
    r=[]
    for n,k in (('half','.5'),('as assumed','1'),('twice','2')):
        k=float(k); f=[x*k for x in FL]; r.append(F.row(f'0.{round(25*k*10):03d}%'.rstrip()if k<1 else f'{.25*k:.2f}%',f'{.4*k:.1f}%',n,*(' / '.join(z(x/y) for x,y in zip(c,f)) for _,c,_ in CHIPS)))
    return F.head('One layer, good','Plain','','HBM3E','DDR5','Flash as sold','Our flash, 1 bit')+'\n'.join(r)+F.END
def public(n0=162,w0=2000*(.8+.0025*162)):
    """s from 'each generation adds 10 to 15% to the cost of a wafer' (Mark Webb, 2020, quoted by others). $ for one layer of a wafer, when a wafer of n0 layers costs w0 (fits Sandisk's purchases; n0 is E)"""
    o=[]
    for a,b in ((64,96),(96,128),(128,176),(176,232)):
        for g in (.1,.15):
            for base in (.8,1.): x=g*base/(b-a-g*a); o.append((x,w0*x/(base+x*n0)))
    return [f(x[i] for x in o) for i in (0,1) for f in (min,max)]
if __name__=='__main__':
    import re; print('floor $/GB',FL,'own',OWN,'machine',machines()[0]); print(re.sub('<[^>]+>','|',table()).replace('||','|'))
    print(re.sub('<[^>]+>','|',yields()+steps()).replace('||','|')); q=public(); print(f'public: one layer {q[0]:.2%} to {q[1]:.2%} of W; $ {q[2]:.1f} to {q[3]:.1f} for a layer of a wafer; ours $5.0 / $8.0')
