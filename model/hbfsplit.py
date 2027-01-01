#!/usr/bin/env python3
"""HBF is put at $0.64 a gigabyte by an analyst. What is in it that we do not use? CALCULATED, NEVER BUILT. (good end, poor end)
No report we could open splits the $0.64 or the 6.5. The split below is ours."""
import ruler as R, nodram as N
S,Q,P,F=R.S,R.Q,R.P,R.F; e2=(0,1); TLC=S.PAID
HBF,TIMES=.64,6.5          # S2: Bernstein, as told by Investing.com (Nov 8, 2026), Wccftech, Business Post: cost to make, 8 chips high; wafers for each bit against 3-bit flash. Reasons named: 1 bit in a cell, more silicon area, packaging
STACK8=8*32                # GB: 256 Gb... the fact sheet gives 512 GB for 16 chips
HBM4=(6.,7.); HALF=.5      # S2: Bernstein as told in a post: $6-7 a GB for HBM4, "nearly half" of a 32 GB stack is base die, packaging and test
ONE=S.MIX                  # bits in a cell of the flash behind $0.032: one bit takes 3.0 / 3.3 times the wafers
z=N.person(); D=R.DS; gb=[(D['gb']+D['kv']*x)*Q.RES for x in z]; us=[R.ours(D,e,20,zero=z) for e in e2]
W=('cells','reading circuits'); rest=lambda e:sum(v for k,v in us[e]['o'].items() if k not in W)
def times(e): return [us[e]['o'][k]/(TLC*gb[e]) for k in W]                     # wafers of 3-bit flash, in money, for each GB
def again(e,cells=None,circ=None):
    """the machine with other wafer money"""
    o=us[e]['o']; c=o['cells'] if cells is None else cells; r=o['reading circuits'] if circ is None else circ
    b=c+r+o['packages']+o['test']; n=us[e]['n']; packs=max(1,round(n/20)); return b*(1/(1-R.H.BAD[e]))**(n/packs)+o['controller']+o['board, power']
def bought(e):
    """cells at what 1-bit flash costs as bought today: never below 3.0 / 3.3 times"""
    c=max(us[e]['o']['cells'],TLC*ONE[e]*gb[e]); return c,us[e]['o']['reading circuits']+R.CI.STAIR[e]*(c-us[e]['o']['cells'])
def rows():
    a=[again(e) for e in e2]; t=[bought(e) for e in e2]; b=[again(e,*t[e]) for e in e2]; c=[again(e,TIMES*TLC*gb[e],0.) for e in e2]
    d=[HBF*gb[e]+us[e]['o']['controller']+us[e]['o']['board, power'] for e in e2]; m=[sum(t[e])/(TLC*gb[e]) for e in e2]
    return (('As on this page',[sum(times(e)) for e in e2],a),('Cells at no less than 1-bit flash costs when bought today',m,b),('HBF\'s 6.5 times the wafers, our flat packages',[TIMES]*2,c),('HBF\'s whole $0.64 a gigabyte',None,d))
def table():
    dd=[R.ddr(D,e,20)[0] for e in e2]; hh=[R.hbm(D,e,20)[0] for e in e2]; f=lambda v,k='.0f',s='$':' / '.join(s+format(x,k) for x in v)
    return F.head('If this is right','Wafers, times 3-bit flash','Our machine, no DRAM','Times cheaper than DDR5','Times cheaper than HBM')+'\n'.join(F.row(n,'&ndash;' if m is None else f(m,'.1f',''),'<b>'+f(v)+'</b>',f([dd[e]/v[e] for e in e2],'.1f',''),f([hh[e]/v[e] for e in e2],'.1f','')) for n,m,v in rows())+F.END
def pieces():
    w=TIMES*TLC; one=[TLC*x for x in ONE]; f=lambda v:' / '.join(f'${x:.2f}' for x in v); u=lambda k:[us[e]['o'][k]/gb[e] for e in e2]
    return F.head('Piece, $ for a gigabyte','HBF, our split','Ours, good / poor')+'\n'.join((F.row('Flash cells with 1 bit',f(one),f(u('cells'))),F.row('More silicon: small blocks, reading circuits, room for the vertical wires',f([w-x for x in one]),f(u('reading circuits'))+' (no vertical wires)'),
      F.row('Vertical wires, tall stack, base chip, packaging, test, losses',f'${HBF-w:.2f}',f([rest(e)/gb[e] for e in e2])+' (flat; no base chip)'),F.row('<b>All</b>',f'<b>${HBF:.2f}</b>','<b>'+f([us[e]['cost']/gb[e] for e in e2])+'</b>')))+F.END
if __name__=='__main__':
    import re
    for t in (pieces(),table()): print(re.sub('<[^>]+>','|',t).replace('||','|'),'\n')
    print('check again():',[round(again(e)-us[e]['cost'],2) for e in e2])
    print(f'HBF: not wafers ${HBF-TIMES*TLC:.2f} a GB x {STACK8} GB = ${(HBF-TIMES*TLC)*STACK8:.0f} a stack; HBM4 32 GB: {HALF*32*HBM4[0]:.0f}-{HALF*32*HBM4[1]:.0f} for base die, packaging, test')
    print('reading for each GB kept: HBF 1600/512 =',1600/512,' ours',[round(us[e]['fl']/gb[e],2) for e in e2],' more than 1 bit: HBF',[round(TIMES/x,2) for x in ONE],'ours',[round(sum(times(e))/times(e)[0],2) for e in e2])
