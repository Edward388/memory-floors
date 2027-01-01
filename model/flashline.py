#!/usr/bin/env python3
"""The goal ladder: a tenth of DDR5 (pass), then the making cost of today's flash (final). How far is each design? CALCULATED, NEVER FABRICATED.
Flash cost is OUR ESTIMATE: announced density (332 layers) on our wafer cost. Good is compared with good, plain with plain."""
import math
import sieve as S, goal as G, som as M, ladder100 as LH, first as Q, c8_fair as F, kv, ladder as LA
def flash():
    o=[]
    for d in (37.,29.): o.append([8*S.WAFER[e]*((.8,1.)[e]+S.STO['charge trap']['k'][e]*332+S.BOND['fix'][e])/(S.A*d*(.9,.8)[e]) for e in (0,1)])
    return o                                     # [4 bits],[3 bits]; each good, plain
FL=flash(); f=lambda x:max(1.,x)
def rows():
    w1=(('charge trap','ladder','native',128,2,'wide',0,1,'strong+check','leading'),2); k1=Q.FE(64,1,2); a,b=Q.M['70B']
    n1=[(a*Q.cost(w1,e)+b*Q.cost(k1,e))/(a+b) for e in (0,1)]
    c4=LA.K['C4'][4:6]; hb=[M.parts(64,1,e)[0]/64 for e in (0,1)]
    r2=[S.score('charge trap','series','native',332,2,'wide',0,1,'strong','leading',e)['cost']+.05*S.DDR[e] for e in (0,1)]
    return [('DDR5 today',S.DDR),('C8, flash rewritten often',[x['cost'] for x in F.c8(200)]),('Ladder flash, 128 layers, 1 bit',[S.score(*LA.lad(128,1),e)['cost'] for e in (0,1)]),
      ('No. 1, ladder flash + ferroelectric ladder',n1),('No. 2, one film, 64 layers, 1 bit',hb),('Flash + 5% DRAM',r2),('C4, oxide transistors',[LA.eff(z) for z in c4])]
def glass():
    si=[w/(math.pi*.15**2) for w in S.WAFER]; PAN=(150.,700.); LAY=(2.,8.); O=S.ECC['strong+check']['o']
    def gc(p,L,b,e,y=(.9,.7)): return (PAN[e]+LAY[e]*L)/(1e12/p**2*L*b/8e9/(1+O)*y[e])
    print('glass: line width needed (half of the spacing)')
    for L,b in ((64,1),(128,1),(128,2)):
        for nm,t in (('a tenth of DDR5',[x/10 for x in S.DDR]),('flash, 4 bits',FL[0]),('flash, 3 bits',FL[1])):
            p=[M.solve(lambda p:gc(p,L,b,e)<=t[e],.02,20,.02)/2 for e in (0,1)]; print(f'  {L} layers {b} bit, {nm:<16}: {p[0]*1e3:.0f} nm good, {p[1]*1e3:.0f} nm plain')
    print('  with lines of 1.0 um (Canon FPA-8000iW, Nikon DSP-100, panels of 510 x 515 mm): '+'; '.join(f'{L} layers {b} bit ${gc(2,L,b,0):.3f}-{gc(2,L,b,1):.2f}, {f(gc(2,L,b,0)/S.DDR[0]*10):.1f} and {f(gc(2,L,b,1)/S.DDR[1]*10):.1f} short of the tenth, {f(gc(2,L,b,0)/FL[0][0]):.1f} and {f(gc(2,L,b,1)/FL[0][1]):.1f} of flash' for L,b in ((64,1),(128,1),(128,2))))
    a=.51*.515; print(f'  one print on the Nikon: {50*a:.0f} m2 an hour; at $300 an hour [E] ${300/(50*a):.0f} a m2')
    print('can the cells of one layer carry 128 layers on glass?')
    for w in (1.0,.75):
        k=w*1e3/60; i=1e-9*k; h=i*math.exp(.4/8.617e-5*(1/298-1/358)); print(f'  one film in a hole {w} um wide: wall {k:.0f} times larger, so a half-chosen cell leaks {i*1e9:.0f} nA, {h*1e9:.0f} nA at 85 C: at most {1+.1*1e-5/i:.0f} layers, {1+.1*1e-5/h:.0f} at 85 C')
    s=2e8; tf=128*45e-9; ts=.7e-3; R=96e9*ts*ts/(6*s*tf); print(f'  128 layers = {tf*1e6:.1f} um of film; at 200 MPa of stress [E] on 0.7 mm glass a panel of 515 mm bends {.515**2/8/R*1e3:.1f} mm; the Canon tool takes 10 mm')
    print('  two bits: the window needed is 1.26 V, shown 1.0 V in arrays (som.md); no two-bit array on glass was found')
if __name__=='__main__':
    print(f'flash, our estimate: 4 bits ${FL[0][0]:.4f}-{FL[0][1]:.4f}, 3 bits ${FL[1][0]:.4f}-{FL[1][1]:.4f} per GB; {S.DDR[0]/FL[0][0]:.0f} (good) to {S.DDR[1]/FL[1][1]:.0f} (plain) times cheaper than DDR5')
    print(f'{"":<46}{"$/GB":>16}{"short of 1/10 DDR5":>22}{"short of flash, 4 bits":>26}{"3 bits":>14}')
    for n,c in rows(): print(f'{n:<46}{c[0]:>8.3f}-{c[1]:<7.2f}{f(c[0]/S.DDR[0]*10):>10.1f} {f(c[1]/S.DDR[1]*10):>8.1f}{f(c[0]/FL[0][0]):>14.1f} {f(c[1]/FL[0][1]):>8.1f}{f(c[0]/FL[1][0]):>10.1f} {f(c[1]/FL[1][1]):>8.1f}')
    print('design No. 2 family, what would reach flash (4 bits):')
    for e in (0,1):
        for L,b in ((64,1),(128,1),(332,1),(332,2)): p=M.solve(lambda p:LH.cost(L,b,e,p)<=FL[0][e],10,200,10); print(f'  {("good","plain")[e]} {L} layers {b} bit: ${LH.cost(L,b,e):.3f}, {LH.cost(L,b,e)/FL[0][e]:.1f}x short; spacing needed {p:.0f} nm')
    glass()
