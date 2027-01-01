#!/usr/bin/env python3
"""From 10 times above the floor to 2: what must be solved at each step. Plain assumptions; floor of the flash way for the 302 GB machine, $7.5 / 8.8. CALCULATED, NEVER BUILT.
Floor term: none is changed. Each step closes part of the distance to the same floor. A floor is not a value that can be reached."""
import math
import cells as C
Q,F,P,H,CI,S=C.Q,C.F,C.P,C.H,C.CI,C.S; W=3; GB=C.GB
FL=[Q.floor_cost(e,W,3,None)+Q.floor_dram(e,Q.H.KV) for e in (0,1)]
THREE='dense flash, 332 layers, 3 bits'; SLOW={1:1.,2:1.5,3:2.5}          # E: reading time with 3 bits
def machine(bits=1,gb=16,m=1,small=False,bad=False,shell=False,layers=332,fit=False,ctrl=False):
    """plain end. small: circuits at the good end (area, time); bad: 1 bad chip in 1,000 gets into a package; shell: shell at the good end; fit: circuits fit under the cells"""
    e=1; one=P.cost(1,e)/P.WIDE[e]; c=one*GB/bits*((1+S.STO['charge trap']['k'][1]*layers)/layers)/((1+S.STO['charge trap']['k'][1]*332)/332)
    h=Q.wear(m,e) if m>1 else 1.; o=(CI.MM,CI.TR)
    if small: CI.MM,CI.TR=(o[0][0],)*2,(o[1][0],)*2
    r=CI.STAIR[1]*c if fit else CI.cost(e,GB,Q.reads(e,W)*1.,c,1,SLOW[bits],h,layers) if bits==1 else max(0.,CI.kb(e,Q.reads(e,W),SLOW[bits],h)*CI.MM[1]-CI.array(GB/bits,layers))*CI.CW[1]/(S.A*CI.YC)+CI.STAIR[1]*c
    CI.MM,CI.TR=o; x=H.last(gb)[0 if shell else 1]; d=gb*S.DDR[1]; q={k:x[k] for k in ('packages','test','controller','board, power')}
    if ctrl: q['controller']=H.CMOS[0]
    b=(H.BAD[0] if bad or shell else H.BAD[1]); lost=(1/(1-b)**(8+gb/2)-1)*(c+r+d+q['packages']+q['test']); return c+r+d+sum(q.values())+lost
def harm(bits,m=8):
    """times less harm than today for 5 years, after reading m layers on one charge"""
    return 5/(Q.life({1:P.ONE,2:P.TWO,3:THREE}[bits],1,W)*Q.wear(m,1))
LAD=(('Now: 1 bit in a cell, thin shell',dict(),'Flash chips with about 80 data pins; a pass voltage 0.3 V lower'),
 ('$50',dict(bits=2,gb=8,m=8,small=True),None),
 ('5 times',dict(bits=2,gb=8,m=8,small=True,bad=True,ctrl=True),'Bad chips must be found before they go into a package: 1 in 1,000 may slip through, not 1 in 100. The controller takes a third of the area we allow now'),
 ('3 times',dict(bits=3,gb=8,m=8,shell=True,fit=True),None),
 ('2 times',dict(bits=3,gb=4,m=8,shell=True,fit=True,layers=1000),'About 1,000 layers in flash that is read this often, and a conversation in 4 GB of DRAM. That breaks an assumption of the floor, which keeps 128K words in DRAM'))
def table():
    r=[]
    for n,k,t in LAD:
        v=machine(**k); t=t or {'$50':f'2 bits in a cell that last five years: {harm(2):.1f} times less harm by reading, even with 8 layers read on one charge. Reading circuits at 0.30 mm&sup2; for 1 KB, not 0.51, and a read in 3 millionths of a second. 8 GB of DRAM','3 times':f'3 bits in a cell that last five years: {harm(3):.0f} times less harm. All reading circuits under the cells. Packages, test and controller at our good estimates'}[n]
        r.append(F.row('<b>'+n+'</b>',f'${v:.0f}',f'{v/FL[1]:.1f}',t))
    return F.head('Step','Cost, plain assumptions','Times above the floor of $8.8','What must be solved')+'\n'.join(r)+F.END
if __name__=='__main__':
    import re; print('floor',FL,'good now',H.tot(H.last(16)[0])/FL[0]); print(re.sub('<[^>]+>','|',table()).replace('||','|')); print('lines: 10, 5, 3, 2 times = $'+', '.join(f'{k*FL[1]:.0f}' for k in (10,5,3,2)),'; check now',machine(),H.tot(H.last(16)[1]))
