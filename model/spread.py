#!/usr/bin/env python3
"""Pressed film with crossing lines, 0.1 um: $1.9 with good assumptions, $103 with plain ones. Which assumption makes the spread, and what must be true? A range from a theory, not a design. CALCULATED, NEVER BUILT. (good end, plain end)"""
import itertools,math
import speed as P, scale as C, bits as B
e2=(0,1); K='rolls that press lines, 0.1 um'; VR=1.5              # E: V to read a cell
def val(sel): # everything plain but the names in sel
    g=lambda n,v:(v[0] if n in sel else v[1]); a=P.FAB[K]; o=P.RHO,P.LOST,P.SEL,P.ON; pair=lambda x:(x,x)
    P.RHO,P.LOST,P.SEL,P.ON=pair(g('metal',P.RHO)),pair(g('dead',P.LOST)),pair(g('switch',P.SEL)),pair(g('on',P.ON))
    try: x=P.bestfilm(1,K,**{k:pair(g(n,a[k])) for n,k in (('end','end'),('sense','sen'),('tft','tft'),('base','base'),('step','step'))})
    finally: P.RHO,P.LOST,P.SEL,P.ON=o
    return x
A={'switch':('Current of a chosen cell against a half-chosen one','1,000,000','10,000'),'end':('Side of the transistor that ends a line','8 um','15 um'),'tft':('Film transistors, for a m2','$50','$150'),
 'step':('A pressed layer, for a m2','$3','$45'),'dead':('Cells lost to shorts and breaks','10%','30%'),'on':('Current through a cell that is on','100 nA','10 nA'),'sense':('Side of a sensing circuit, in film','60 um','120 um'),'metal':('Resistance of the metal','3e-8 ohm m','6e-8 ohm m'),'base':('Film under everything, for a m2','$7','$20')}
SH=[C.shell(B.machine(e,1,1,1)) for e in e2]
def one(): return sorted(((val({k})['cost'],k) for k in A))
def least(target,shell=0.):
    for n in range(0,len(A)+1):
        g=[(x['cost']+shell,s) for s in itertools.combinations(A,n) if (x:=val(set(s))) and x['cost']+shell<=target]
        if g: return n,sorted(g)
    return None
def watts(e,x):
    """chosen lines alone, and all lines of the field lifted to half the voltage"""
    l=x['n']*2e-7*P.CAP; b=l*VR*VR; return [P.J[e]['Rb']*b*(1+x['n']/x['k']*f) for f in (0,.5)]
def solve(**kw):
    """side of a line end (um) at which the film alone costs the target, everything else good"""
def endfor(target,e=0,sel=None):
    a,b=.05,40.
    for _ in range(40):
        m=(a+b)/2; x=P.bestfilm(e,K,end=(m,m)); a,b=(m,b) if x and x['cost']<target else (a,m)
    return a
def table():
    F=B.F; w=val(set())['cost']; return F.head('Assumption','Good','Plain','Film alone if this one is good and the rest plain')+'\n'.join(F.row(*A[k],f'${c:.0f}') for c,k in one())+F.END
if __name__=='__main__':
    w=val(set()); g=val(set(A)); print(f'film alone: all good ${g["cost"]:.2f} (job of the plain end), all plain ${w["cost"]:.1f}; shell ${SH[0]:.1f} / ${SH[1]:.1f}')
    for c,k in one(): x=val({k}); print(f'  only "{A[k][0]}" good ({A[k][1]} not {A[k][2]}): ${c:.1f}; {x["n"]:.0f} cells a line')
    for n,t,s in (('our flash today, shell counted',81.3,SH[1]),('flash at its best point, shell counted',62.5,SH[1]),('film alone $10',10,0.),('film alone $5',5,0.),('film alone $2.5',2.5,0.),('film alone $1',1,0.)):
        r=least(t,s); print(f'  {n}: '+(f'{r[0]} good assumptions are enough: '+'; '.join(f'{"+".join(x)} ${c:.1f}' for c,x in r[1][:4]) if r else 'not with all nine good'))
    print('  ten dollars with the shell: '+str([(s0,least(10,s0)) and (round(s0,1),(least(10,s0) or [0])[0]) for s0 in SH]))
    print(f'  side of a line end for the film alone, all else good: $1 at {endfor(1):.1f} um, $0.60 at {endfor(.6):.1f} um; all else plain: $10 at {endfor(10,1):.1f} um, $39 (flash best less shell) at {endfor(62.5-SH[1],1):.1f} um')
    for v in (1e4,3e4,1e5,3e5,1e6):
        o=P.SEL; P.SEL=(v,v); print(f'  switch {v:.0e}, all else plain: ${P.bestfilm(1,K)["cost"]:.1f}'); P.SEL=o
    for e in e2: x=P.bestfilm(e,K); W=watts(e,x); print(f'  electricity of the film, {("good","plain")[e]}: {W[0]:.1f} W if just the chosen lines move, {W[1]:.0f} W if all lines of a field are lifted; total ${x["cost"]+SH[e]:.1f} with shell; one cell read {P.J[e]["pas"]*5*B.F.Y:.1e} times in 5 years')
    import bare as X
    print('two and three good at once. Film alone; with the shell; and with the chips that take the bits off the film (film transistors slow / fast)')
    for n in (2,3):
        for s in itertools.combinations(('switch','end','tft'),n):
            x=val(set(s))['cost']; out=[X.leave(e,P.J[1]['Rb'])[0] for e in (1,0)]; print('  ','+'.join(s),f'${x:.1f}; ${x+SH[1]:.1f}; ${x+SH[1]+out[0]:.0f} / ${x+SH[1]+out[1]:.1f}')
    x=val(set(A))['cost']; print(f'   all nine good, shell and wires plain: ${x+SH[1]+out[0]:.0f}; wires good: ${x+SH[1]+out[1]:.1f}')
    for e in e2: print('   as on the page with the wires:',round(P.bestfilm(e,K)['cost']+SH[e]+X.leave(e,P.J[e]['Rb'])[0],1))
