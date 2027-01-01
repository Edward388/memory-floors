#!/usr/bin/env python3
"""The cheapest memory that gives a wanted speed (lean/Speed.lean), tried on real memories, then asked: what would $1 take? CALCULATED, NEVER BUILT. (good end, plain end)
Floor terms: cost >= N x cell + M x circuit, with M >= R x tau and M >= N / (cells on a line)."""
import math
import bits as B, v32 as V
R,Q,CI,S=V.R,V.Q,B.CI,V.S; D=R.D32; e2=(0,1)
def job(e,r=20):
    fl,dr,pas,need,ex=R.traffic(D,e,r); return dict(N=(D['gb']+D['kv'])*8e9*Q.CODE,Rb=(fl+dr)*8e9*Q.CODE,pas=pas,fl=fl+dr,ex=ex)
J=[job(e) for e in e2]; LAYERS=61; STEPS=3                     # S: layers of the model. D: reads that wait for one another in a layer: picking words and attention, choosing experts, the experts
def silicon(e): return CI.MM[e]/8192*CI.CW[e]/(S.A*CI.YC)       # $ of one flash sensing circuit, high voltage
# --- real memories: N bits (or cells) a unit, lines or heads that sense at once M, time for one read tau, delivered R bit/s. K: public data sheets as far as we know; E: our estimate
REAL=[ # name, cells, circuits that can sense, cells a line, tau s, R wanted from the unit, what decides
 ('DDR5 chip, 16 Gb',1.7e10,1.7e10/1024,1024,5e-8,5.6e9*8),
 ('1-bit fast flash chip, 128 Gb',1.4e11,16*4096*8,1.4e11/(16*4096*8),4e-6,16*4096*8/4e-6*.9),
 ('3-bit flash chip, 1 Tb',3.7e11,6*16384*8,3.7e11/(6*16384*8),5e-5/1,6*16384*8/5e-5*.9),
 ('tape, LTO-9, 18 TB',1.44e14,32,1.44e14/32,1e-8,400e6*8),
 ('hard disk, 30 TB',2.4e14,1,2.4e14,1/(285e6*8),285e6*8*.95),
 ('pressed disc, 25 GB',2e11,1,2e11,1/36e6,36e6)]
# --- film: lines that cross, a memory film between them, no transistor in the cell
RHO=(3e-8,6e-8); CAP=2e-10; DV=.1                               # ohm m, thin copper or aluminium E; F/m E; V that a circuit can tell, and that a line may lose
# A layer pays for its factory: display $20 / 28 a m2 (scale.py: price of a plant over its glass, 2.5 memory layers for a pass), rolls $1.9 / 33. The rest of a layer is E.
FAB={ # $/m2 under everything, $/m2 a layer (two sets of lines and a film), $/m2 of film transistors, side of a line end um, side of a sensing circuit um
 'display plant, lines of 1.5 um':dict(w=1.5e-6,base=(20.,75.),step=(30.,60.),tft=(50.,150.),end=(8.,15.),sen=(60.,120.),lmax=4),
 'rolls that press lines, 0.5 um':dict(w=5e-7,base=(7.,20.),step=(3.,45.),tft=(50.,150.),end=(8.,15.),sen=(60.,120.),lmax=8),
 'rolls that press lines, 0.1 um':dict(w=1e-7,base=(7.,20.),step=(3.,45.),tft=(50.,150.),end=(8.,15.),sen=(60.,120.),lmax=8)}
ON=(1e-7,1e-8); SEL=(1e6,1e4); LOST=(.1,.3)                      # E: A through a cell that is on; current on against half chosen; cells lost to shorts and breaks
def film(e,w,base,step,tft,end,sen,L,n,job=None,on=None,parts=False):
    j=job or J[e]; N=j['N']/(1-LOST[e]); p=2*w; r=RHO[e]/(w*w*2); l=n*p; i=on or ON[e]
    tau=.38*r*CAP*l*l*2+CAP*l*DV/i; M=j['Rb']*tau/.9
    if n>SEL[e]/3: return None                                   # leaks of the other cells on the line
    k=max(1.,M*n*n/N)                                            # cells read at once on one line
    if k>n or k*i*r*l/2>DV: return None                          # voltage lost along the line
    if tau>step_time(e)/2: return None
    area=N*p*p/L; ends=2*N/n*(end[e]*1e-6)**2; sens=min(M*(sen[e]*1e-6)**2*tft[e],M*silicon(e)/5)   # low voltage silicon taken as 5 times smaller than flash circuits, E
    c=(area*(base[e]+step[e]*L),ends*tft[e],sens); o=dict(cost=sum(c),c=c,tau=tau,M=M,area=area,L=L,n=n,ends=2*N/n,k=k); return o
# Every bit must leave the film through a wire that film transistors drive. Left out until Dec 31, 2026
BOND=(.05,.2)                     # $, E: one chip turned over and pressed on a film, with its bumps
CLOCK=(1e7,4e5)                    # S (search extracts): shift registers of film transistors: over 10 MHz (silicon film on steel), 0.417 MHz (oxide). One bit a wire for each step
PAD=(30e-6,45e-6)                  # m: pads of receiving chips on the film. S: 20 to 45 um in a single row today; a full field of them is E
def wires(e,Rb): return Rb/CLOCK[e]
def leave(e,Rb):
    """$ of old, cheap silicon that is nothing but pads, and putting it on the film in pieces of 80 mm2"""
    n=wires(e,Rb); mm=n*PAD[e]**2*1e6; return mm*CI.CW[e]/(S.A*CI.YC)+math.ceil(mm/80)*BOND[e],mm,n
def step_time(e): return 1/J[e]['pas']/LAYERS/STEPS
def bestfilm(e,f,on=None,**kw):
    a={k:v for k,v in dict(FAB[f],**kw).items() if k!='lmax'}; r=[film(e,L=L,n=2**(h/2),on=on,**a) for L in range(1,FAB[f]['lmax']+1) for h in range(8,44)]; r=[x for x in r if x]; return min(r,key=lambda x:x['cost']) if r else None
if __name__=='__main__':
    print('1. what the job asks for, 20 words, V3.2, 3.6 bits:')
    for e in e2:
        j=J[e]; f=B.F; q=[math.exp(f.SK[e]*x) for x in f.ZQ]; hot=max(q)/sum(q)*f.NX*j['ex']; y=5*B.F.Y
        print(f'   {("good","plain")[e]}: kept {j["N"]:.2e} bits, read {j["fl"]:.0f} GB/s = {j["Rb"]:.2e} bits/s; passes {j["pas"]:.1f} a second; a cell is read {j["Rb"]/j["N"]:.2f} times a second on average, {j["pas"]:.1f} if every word needs it, {j["pas"]*hot:.1f} in the most asked expert: {j["Rb"]/j["N"]*y:.1e}, {j["pas"]*y:.1e}, {j["pas"]*hot*y:.1e} in 5 years; one of {STEPS} steps in a layer must answer in {step_time(e)*1e3:.2f} ms; bits read at once at 1 / 4 / 100 us: '+' / '.join(f'{j["Rb"]*t:.1e}' for t in (1e-6,4e-6,1e-4)))
    print('2. the theory on real memories: circuits it asks for (R tau), lines asked for by the cells on a line, circuits there are')
    for n,N,M,l,t,r in REAL: a,b=r*t,N/l; print(f'   {n}: R tau {a:.3g}, lines {b:.3g}, there are {M:.3g}; there are {M/max(a,1e-9):.2g} times what speed asks; '+('speed decides' if M<3*a else 'the line decides, not the speed'))
    N,R_=3.7e11,REAL[2][5]; b=2e-12/REAL[2][3]*.3/1e-7; print(f'   square-root rule on the 3-bit chip: at least {math.sqrt(b*N*R_):.2e} circuits, it has {REAL[2][2]:.2e}')
    print('   the job on units one can buy: '+'; '.join(f'{n}: {max(1,math.ceil(J[0]["fl"]*8e9/r)):,} units for speed, {math.ceil(J[0]["N"]/Q.CODE/c/bb):,} for room' for (n,c,M,l,t,r),bb in zip(REAL,(1,1,3,1,1,1))))
    print('3. $1 backwards, memory alone without package, controller, board. Cells may cost 50 cents, circuits 50 cents')
    for e in e2:
        j=J[e]; print(f'   {("good","plain")[e]}: a cell at most ${.5/j["N"]:.1e} (our flash today ${(B.machine(e,1,1,1)["o"]["cells"])/j["N"]:.1e}); a flash circuit costs ${silicon(e):.1e}, so at most {.5/silicon(e):.1e} of them and a read of {.5/silicon(e)/j["Rb"]*1e9:.0f} ns; at 4 us a circuit may cost ${.5/(j["Rb"]*4e-6):.1e}, at 100 us ${.5/(j["Rb"]*1e-4):.1e}')
    print('   package, test, controller, board of our flash machine: '+' / '.join(f'${sum(v for k,v in B.machine(e,1,1,1)["o"].items() if k not in ("cells","reading circuits")):.1f}' for e in e2))
    print('4. film with crossing lines, cheapest number of layers and cells a line')
    for f in FAB:
        for e in e2:
            x=bestfilm(e,f); print(f'   {f}, {("good","plain")[e]}: '+(f'${x["cost"]:.2f} = lines and film ${x["c"][0]:.2f} + line ends ${x["c"][1]:.2f} + sensing ${x["c"][2]:.2f}; {x["L"]} layers, {x["n"]:.0f} cells a line, read {x["tau"]*1e6:.2f} us, {x["M"]:.1e} circuits, {x["ends"]:.1e} line ends, {x["area"]:.3f} m2, {x["k"]:.0f} at once on a line' if x else 'no point works'))
    print('   map, good end, $: line width um down, $/m2 a layer across (1, 3, 10, 30)')
    for w in (.05,.1,.2,.5,1,1.5): print(f'   {w}: '+' '.join((lambda x:f'{x["cost"]:.2f}' if x else '-')(bestfilm(0,'rolls that press lines, 0.1 um',w=w*1e-6,step=(s,s))) for s in (1,3,10,30))+'   | plain: '+' '.join((lambda x:f'{x["cost"]:.1f}' if x else '-')(bestfilm(1,'rolls that press lines, 0.1 um',w=w*1e-6,step=(s,s))) for s in (1,3,10,30)))
    print('   map, 0.1 um: side of a line end um down (1, 3, 8, 15), good / plain: '+'; '.join(f'{z}: '+' / '.join((lambda x:f'{x["cost"]:.2f}' if x else '-')(bestfilm(e,'rolls that press lines, 0.1 um',end=(z,z))) for e in e2) for z in (1,3,8,15)))
