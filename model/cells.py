#!/usr/bin/env python3
"""Cells and reading circuits of the 302 GB machine: why $2 and $16, 1.5 bits in a cell, bits by how often a place is read. CALCULATED, NEVER BUILT. (good end, plain end)
Floor terms changed: bits in a cell (cost of cells), and the sensing circuits, which the cost floor leaves out."""
import math
import shell as H, passv as V
Q,F,S,P=H.Q,H.F,H.S,H.P; W=3; D=P.D
CI=Q.CI
GB=Q.FILE[W]*Q.RES
E0={1:1.,1.5:math.sqrt(.3),2:.3}; R0={1:1.,1.5:math.sqrt(.7),2:.7}       # 2 bits: as in sieve.py. 1.5 bits (3 levels, two cells hold 3 bits): E, geometric mean
LV={1:2,1.5:3,2:4}
def lowest(b,e):
    """lowest pass voltage for so many levels"""
    v=[V.VE[e]]; v.append(max(v[0]+V.UP+V.LOSS[e]+2*V.Z*V.SIG[e],V.LOSS[e]+V.Z*V.SIG[e]))
    for _ in range(LV[b]-2): v.append(v[-1]+V.LOSS[e]+2*V.Z*V.SIG[e])
    z=3.
    while V.Q(z)*V.N/LV[b]>1e-4: z+=.01
    return v[-1]+z*V.SIG[e]
def drop(b,e,want=.3): return max(0.,min(want,V.VREF[e]-lowest(b,e)))
def groups(e):
    """(GB, full reads a second) of every place, weights of 302 GB; first the part read in every pass"""
    with Q.form(W):
        c=F.classes(D,e,20/F.M[D][5][e]); k=sum(g for g,_ in c)
    return [(g*GB/k,f) for g,f in c]
def name(b,e,v,m):
    """register a cell: b bits, v volts lower, harm divided by m"""
    n=f'cells {b} {v:.3f} {m:.2f}'; g=[dict(x) for x in F.W[P.ONE][0]]
    for x in g: x['E']*=E0[b]
    F.W[n]=(g,'series',332,1,tuple(R0[b]*m*(10**(V.DEC[i]*v)) for i in (0,1))); 
    return n
def plan(e,ba,bx,va=.3,vx=.3,m=1):
    """ba bits for the part always read, bx for the experts; every block shares the wear. m layers read on one charge"""
    c=groups(e); h=Q.wear(m,e) if m>1 else 1.; cells=u=sense=0
    for i,(g,f) in enumerate(c):
        b,v=(ba,va) if i==0 else (bx,vx); n=name(b,e,drop(b,e,v),h); cells+=g/b; u+=g/b/(F.cyc(n,e)*F.gap(n,e,f)); sense+=g*f*CI.T0[b]
    rd=Q.reads(e,W); tot=sum(g*f for g,f in c); slow=sense/tot; kb=CI.kb(e,rd,slow,h)
    arr=CI.array(cells); cir=kb*CI.MM[e]; one=P.cost(1,e)/P.WIDE[e]; cc=cells*one
    return dict(cells=cc,circ=CI.cost(e,cells,rd,cc,1,slow,h),life=cells/u/F.Y,kb=kb,arr=arr,cir=cir)
def rest(e,gb): a=H.last(gb)[e]; return H.tot(a)-a['cells']-a['reading circuits']
PLANS=(('1 bit everywhere',1,1,1),('1 bit everywhere, 8 layers read on one charge',1,1,8),('1.5 bits everywhere',1.5,1.5,1),('2 bits everywhere',2,2,1),('1 bit for the part always read, 1.5 for the experts',1,1.5,1),('1 bit for the part always read, 2 for the experts',1,2,1),('The same with 1.5, and 8 layers read on one charge',1,1.5,8),('The same with 2, and 8 layers read on one charge',1,2,8))
def rows(): return [(n,[plan(e,a,x,m=m) for e in (0,1)]) for n,a,x,m in PLANS]
def table():
    r=[]
    for n,v in rows(): r.append(F.row(n,' / '.join(f'${x["cells"]:.0f}' for x in v),' / '.join(f'${x["circ"]:.0f}' for x in v),' / '.join(F.z2(x['life']) for x in v),*('<b>'+' / '.join(f'${v[e]["cells"]+v[e]["circ"]+rest(e,g):.0f}' for e in (0,1))+'</b>' for g in (16,8))))
    return F.head('Bits in a cell','Cells, good / plain','Reading circuits','Life, years','Machine, 16 GB of DRAM','8 GB')+'\n'.join(r)+F.END
def need(b):
    """plain end, b bits everywhere: times less harm than at today's voltage for 5 years, and the volts for it"""
    x=5/plan(1,b,b,0,0)['life']; return x,math.log10(x)/V.DEC[1],drop(b,1,9)
if __name__=='__main__':
    import re
    print(re.sub('<[^>]+>','|',table()).replace('||','|'))
    for b in (1,1.5,2): print(b,'bits: plain end, harm must be %.1f times less = %.2f V lower; can go %.2f V lower'%need(b),'| life at today\'s voltage %.2f / %.2f'%tuple(plan(e,b,b,0,0)['life'] for e in (0,1)))
    for e in (0,1): x=plan(e,1,1); print(('good','plain')[e],{k:round(v,1) for k,v in x.items()},'machine',round(H.build(e,(16,20)[e])['reading circuits'],1),'rest 16/8 GB',round(rest(e,16),1),round(rest(e,8),1))
    o=(CI.MM,CI.TR,CI.CW,CI.STAIR); print('plain end, one assumption at a time set to its good value:')
    for i,n in enumerate(('circuit area','read time','cost of a circuit wafer','stairs')):
        t=[list(x) for x in o]; t[i][1]=t[i][0]; CI.MM,CI.TR,CI.CW,CI.STAIR=t; print(f'  {n}: ${plan(1,1,1)["circ"]:.1f}')
    CI.MM,CI.TR,CI.CW,CI.STAIR=o; print('least plain machine with 5 years:',min((v[1]['cells']+v[1]['circ']+rest(1,8),n) for n,v in rows() if v[1]['life']>=5))
