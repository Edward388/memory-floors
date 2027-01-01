#!/usr/bin/env python3
"""A memory that is not drawn: fine wires grow where they like, coarse wires touch them by chance, a map is made afterwards. CALCULATED, NEVER BUILT. (good end, plain end)
Floor assumptions broken: `room` (every cell sits at a drawn, known place) and the part of `price` that pays for drawing (lean/Floor.lean)."""
import math
import fifty as Q, shell as H
S=Q.S; d=S.STO['charge trap']['d']; K=S.STO['charge trap']['k']; W=3
BITS=Q.FILE[W]*8e9
# --- material alone
CELL=1e6/(d*1e9/1e6)*40.           # nm3 of stack for one cell: area of a cell in one layer (with today's lost area) x 40 nm
SI,WO=2.33,19.3; PSI,PW=(1.43,3.05),(118.,142.)          # g/cm3; $/kg, December 2026: silicon metal China / North America; tungsten powder / metal, China. Seen in search extracts
def mass(rho,share=1.): return CELL*1e-21*BITS*rho*share     # g
PLATE=.5*.85                        # D: half of each layer is metal, 15% of it is hole
def material(): 
    si=mass(SI); w=mass(WO,PLATE); return si,[si*1e-3*x for x in PSI],w,[w*1e-3*x for x in PW]
def wafer():
    v=S.A*1e-2*40e-7*332; w=v*WO*PLATE; sub=706.9*.0775*SI; raw=[(w*PW[e]+(sub+v*(1-PLATE)*2.2)*PSI[e])*1e-3 for e in (0,1)]; cost=[S.WAFER[e]*((.8,1.)[e]+K[e]*332) for e in (0,1)]; return w,sub,raw,cost
# --- names by chance
def wires(N,lost): return math.log(N/lost)/math.log(4/3)            # M with N (3/4)^M = lost: share of fine wires that are shadowed. lean/RandomNames.one_pair
def allgood(N): return 2*math.log(N)/math.log(4/3)                  # N^2 (3/4)^M = 1: threshold for all of them
P=(40.,80.)                         # E: pitch of the coarse, drawn wires, nm
RHO=5e-7; DROP=.1; I=1e-6            # E: 50 uOhm cm in so thin a metal wire; at most 0.1 V lost at 1 uA; wires twice as high as wide
def array(p,e,lost=.01):
    """largest array of fine wires at pitch p (nm), share of its area that is cells, Gb/mm2 of one layer, map"""
    L=DROP/I/(RHO/(p*p/2*1e-18)); N=L*1e9/p; M=wires(N,lost); a=(N*p/(N*p+M*P[e]))**2*(1-lost)**2; return dict(N=N,M=M,eta=a,D=a/p**2*1e3,map=2*M/N)
STEP=(.05,.1)                       # E: a layer whose coarse wires must be drawn, in units of a flat wafer; a layer of 3D flash is not drawn and costs .0025 / .004
def cost(p,e,n,u=1.): return 8*S.WAFER[e]*((.8,1.)[e]+STEP[e]*n)/(S.A*array(p,e)['D']*n*u)
FLASH=[8*S.WAFER[e]*((.8,1.)[e]+K[e]*332)/(S.A*d*332*3) for e in (0,1)]; TLC=.032
if __name__=='__main__':
    si,a,w,b=material(); print(f'0. one cell takes {CELL:.3g} nm3; all {BITS:.3g} cells as silicon: {si*1e3:.1f} mg, ${a[0]:.1e} to ${a[1]:.1e} (at $10 a kg ${si*1e-2:.1e}); metal plates of tungsten: {w*1e3:.0f} mg, ${b[0]:.4f} to ${b[1]:.4f}')
    w,sub,raw,c=wafer(); print(f'1. a wafer: {w:.1f} g of tungsten, {sub:.0f} g of silicon under it; raw material ${raw[0]:.2f} / ${raw[1]:.2f} of ${c[0]:.0f} / ${c[1]:.0f}: {raw[0]/c[0]:.3%} / {raw[1]/c[1]:.3%}; steps that do not depend on layers {.8/(c[0]/S.WAFER[0]):.0%} / {1/(c[1]/S.WAFER[1]):.0%}')
    print('2. coarse wires: N, fewest (log2 N), 10% lost, 1% lost, all good:'); 
    for N in (64,400,1000,10000): print(f'   {N}: {math.log2(N):.1f}, {wires(N,.1):.0f}, {wires(N,.01):.0f}, {allgood(N):.0f} = {allgood(N)/math.log2(N):.2f} log2 N; share shadowed with 20 / 30 / 40 wires: '+' / '.join(f'{1-(1-.75**M)**(N-1):.2g}' for M in (20,30,40)))
    print('3. one layer: pitch nm | fine wires, coarse wires, cells share of area, Gb/mm2, map share | cost, $/GB, all cells good | usable share needed against our 3-bit flash | against $0.032')
    for p in (33,20,14,10,7,5,4,3):
        v=[array(p,e) for e in (0,1)]; print(f'   {p}: '+' / '.join(f'{x["N"]:.0f}, {x["M"]:.0f}, {x["eta"]:.0%}, {x["D"]:.1f}, {x["map"]:.0%}' for x in v)+' | '+' / '.join(f'{cost(p,e,1):.4f}' for e in (0,1))+' | '+' / '.join(f'{cost(p,e,1)/FLASH[e]:.0%}' for e in (0,1))+' | '+' / '.join(f'{cost(p,e,1)/TLC:.0%}' for e in (0,1)))
    print('   flash today, same assumptions: $%.4f / %.4f; its density with 3 bits %.1f, 1 bit %.1f Gb/mm2'%(*FLASH,d*332*3,d*332))
    print('   layers needed and usable share, pitch 7 nm:',*[f'{n}: '+' / '.join(f'{cost(7,e,n)/FLASH[e]:.0%}' for e in (0,1)) for n in (1,2,4,8,16)])
    x=array(7,0); arrays=BITS/x['N']**2; par=16384; print(f'4. map: {arrays:.3g} arrays, {2*x["N"]*x["M"]*1e-6*arrays/par:.0f} s to find all names at 1 us a try and {par} arrays at once; reading every cell once at 300 GB/s {BITS/8/3e11:.0f} s; names {2*x["N"]*x["M"]*arrays/8e9:.0f} GB')
    u=.9; print(f'   map of each cell if {u:.0%} work: {-(u*math.log2(u)+(1-u)*math.log2(1-u))/u:.2f} bits for a good bit; with coding known to the writer alone: none needed, {u:.0%} of the bits stay')
    for n,f in (('now',[H.build(e,(16,20)[e]) for e in (0,1)]),('thin shell',H.last(16)),('thin shell, 8 GB',H.last(8))): print(f'5. cells free, {n}: '+' / '.join(f'${H.tot(x)-x["cells"]:.0f}' for x in f)+'; circuits free too: '+' / '.join(f'${H.tot(x)-x["cells"]-x["reading circuits"]:.0f}' for x in f))
