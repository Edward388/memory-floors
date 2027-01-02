#!/usr/bin/env python3
"""The main goal: a new memory, V3.2 as a whole, one person, 250 words a second, package and test included, under $10. Three cells on the same base: resistance, written once, ferroelectric. CALCULATED, NEVER BUILT. (good end, plain end)
Floor terms: area for a bit, circuits for speed. Multipliers are under the cells and in this cost; the small chip that runs the program is not ($1.3 / 3.8)."""
import functools,math,itertools
import endgame as E,firstcost as FC
R,Q,S,F,M,H,V,I,D=E.R,E.Q,E.S,E.F,E.M,E.H,E.V,E.I,E.D; e2=(0,1); AIM=(10.,50.); WAS=40.; W0=250.; BITS=E.N*E.CODE      # AIM: $ of making; the plain line was WAS until January 1, 2027
STIFF=(False,False)      # how large the circuit that tells 0 from 1 stays on a smaller base: False as logic, True or 1 not smaller, or a factor; used in cross.py and sense.py
NODE={'28':(1.,3000.),'14':(.35,5000.),'7':(.12,10000.)}          # size of circuits against 28 nm, $ a bought wafer; as in endgame.py
DIODE=(1e5,1e4)         # chosen against half-chosen current of a cell written once. Since Jan 1, 2027 from two measured curves (leak.py, which checks these numbers): a half-chosen cell gets 0.3 V, not half the reading voltage. At half it would be 1,000 to 2,450 at 1 V and 175 at 1.5 V; that was our mistake until then. At 0.3 V the curves give 234,000 / 46,900 for our weak cell; we count less, since nobody measured them hot
SWING=(1.4,1.6); BACKW=(.0203,7.74); AGAIN=(.0022,.19)      # the price of that, for such cells: chosen lines move further; W that leak backward through all resting cells; share of the time in which the circuits set resting lines again
# ferroelectric capacitor in the wall of a hole; one transistor for the cells of a pillar. Reading empties it, so each read writes it back
PR=(50e-2,20e-2)         # C/m2, both ways. good S: "typically 50 uC/cm2" (arXiv 2504.09713); plain E
SWITCH=(.08,.25)       # um2 at 28 nm, E: one switch for each line; `share` lines use one circuit. Jan 1, 2027: the second one, which held a line at rest, is gone. A line not chosen is set to its rest voltage through the same switch and left floating (S, patents US6667900, US6462984); ends.py checks how long it stays there
RL=(3.,6.)             # E: ohm of a line for each cell: 20 x 40 nm, 40 nm long, 6e-8 / 12e-8 ohm m. SAG: share of the reading voltage that may be lost along a line. Lines are fed at their middle, so half the length counts
FILM=(.05,.5)          # um2 of film for the switch of one line, made in a layer over the base and not in silicon. S: 15 uA in one upright transistor of indium gallium zinc oxide for DRAM cells (Kioxia, IEDM 2024; its page gives neither size nor volts). E: 80 nm apart, 8 or 78 of them side by side, for the writing current of 50 uA with room to spare, or of 1 mA
FILMC=(3*3000/52,5*3500/52)      # $ a wafer for one such layer: 3 / 5 average drawing steps, E
MLS=(1.,2.); MLC=(1.,1.06)   # more than two states in a cell. MLS, E: how much closer than evenly the two nearest states lie; the smallest step then limits leaks and fills the line more slowly. PREM (US7180123) sets even steps by checking after each pulse; SanDisk (US9472301) tells of four states a factor of ten apart. MLC, E: spare bits more than for one bit
SLOWI=2e-7               # S2: the 26 ns were measured with cells under 0.2 uA; a smaller step takes longer in proportion, E
BARE=((.05,.2),(1.,3.))           # $, E: placing a bare chip; the film or board under all of them
SAG=.1; FREE=.8         # FREE, E: share of the circuits at line ends that may be at work at the same moment
AR=(6.6e-15,2e-15)       # E: m2 of film for a cell: 70 nm hole x 30 nm; 32 x 20
CLIN=(1.7e-16,8e-17)     # E: F of that film when nothing switches, 10 nm thick
VF=(1.2,2.0)             # S2: 1.2 V, 22 nm array (CEA, slide in a search extract); 2.0 V in a 2021 array (extract)
TF=(20e-9,100e-9)        # read and write back. S2: each under 10 ns and 16 ns in small arrays; twice that; plain E
DVF=(.05,.1); LF=(64,8)  # E: V to tell; layers tried. Made: two (32 Gb, one capacitor for each transistor)
PT=(0.,.06)              # um2 of base for the transistor of a pillar; good: a film transistor in the pillar itself. E
FERE=1e10                # S2: write cycles shown in a 22 nm array (same slide); over 1e12 in single capacitors (the review)
HOT=200.                 # W: the most for the memory, as asked for the last goal. hv: circuits at line ends must stand the writing voltage, so the plain end does not let them shrink with the base
TABLE=dict(busy=(0.8331,0.7197),link=(6.819,63.75),peak=(3.315,2.826),die=(100.0,100.0)); MATE=lambda e:(.05,.2)[e]+Q.WIRE[e]+M.TEST[e]*H.QUICK     # from the timetable of busy.py (checked there): mm2 of multipliers against the old guess; mm2 of wires between chips and to the small conversation chip on each; how much faster than the average weights must be read
NO=dict(cost=math.inf,circ=math.inf,store=math.inf,shell=math.inf,L=0,k=0,area=0,cells=0,lines=0,sense=0,mult=0,mend=0,n=0,W=0,t=0)
# docs/salvage.md, all E. Off unless salvage.py switches them on. Each (good, plain)
FINE=True                      # look at every number of layers, not at steps of a half. Since Jan 1, 2027 everywhere; before, in steps
SAVE=False; KILL=(.1,.3); ZONE=(1.,2.); OFF=(.02,.05); NEXT=(.1,.3); CLUMP=(2.,2.); MORE=(1.25,1.5)      # faults that no spare saves; mm2 of a part that can be switched off; its switches, share of the circuits; a fault kills the next part too; clustering; more testing
TWO=False; PAIR=(.65,.9); PFLT=(1.5,2.); PROOM=(1.,1.2); PSIG=(1.1,1.3)      # one plate for two layers: price against two plates; faults of a layer; room of a cell; signal
def works(e,a,l,parts_mm2,yl):
    """share of chips that work over (1 + spare), for models with a search of their own: a mm2 of one chip, l layers, yl lost for each"""
    fa=a*E.LOSS[e]; fl=-l*math.log(1-yl); pa=max(1.,a/parts_mm2); z,_=keeps(float('%.3g'%fa),float('%.3g'%fl),float('%.4g'%pa),KILL[e],NEXT[e],CLUMP[e]); return .9*z/(1+(1-KILL[e])*fl/pa/l)
@functools.lru_cache(200000)
def keeps(a,lay,parts,kill,nxt,alpha):
    """(share of chips that work) / (1 + spare parts), best number of spares. a, lay: mean faults of the area and of the layers on one chip"""
    lam=(1-kill)*a; dead=math.exp(-kill*(a+lay)); best=0.
    for al in (alpha,1e6):
        p=[(1+lam/al)**-al]
        for i in range(1,13): p.append(p[-1]*(al+i-1)/i*lam/(al+lam))
        q=[]                                        # q[j]: chance that j parts are dead, each fault takes 1 or 2
        for j in range(13): q.append(sum(p[n]*math.comb(n,j-n)*nxt**(j-n)*(1-nxt)**(2*n-j) for n in range((j+1)//2,j+1)))
        c=0.; b=(0.,0)
        for j in range(13):
            c+=q[j]; b=max(b,(c*parts/(parts+j),j))
        if not best or b[0]<best[0]: best=b
    return dead*best[0],best[1]
# docs/mix.md. MIX: None, or for (good, plain) the share of the stored bits kept in two states and the share of what is read from them; the rest is in four
APART=False      # docs/mix.md, 4: two kinds of layers, long lines for two states and short ones for four
MIX=None; MODES=(.03,.08)       # E: room for a circuit that reads both ways
STEPS=(1,2,4,8,12,16,24,32,48,64,96,128,192,256,384)
def layers(cap,best,STEPS=STEPS):
    """numbers of layers to try: the steps, and with FINE then every number between the neighbors of the best step"""
    yield from (z for z in STEPS if z<=cap)
    b=best()
    if FINE and b: i=STEPS.index(b['L']); yield from (z for z in range(STEPS[i-1]+1 if i else 1,(STEPS+(385 if len(STEPS)>9 else 129,))[i+1]) if z<=cap and z!=b['L'])
def mach(e,kind='res',w=W0,mul=True,bits=1,cell=1.,lmax=None,bare=False,mm=1.,share=64,node='28',nl=None,good=(),bits_=None,rb_=None,guest=False,die=None,sx=None,dio=False,film=False,lv=None):
    """the cheapest. good: names of things taken from the good end. bits_, rb_: another amount to keep and bits to read a second; guest: it shares the package and power chip of a larger memory; die: mm2 of a chip at most; sx: how much faster than the average bits must be read"""
    BITS=(bits_ or E.N*E.CODE)*(MLC[e] if bits>1 else 1.)
    dio=dio or kind=='once'        # cells with a diode, drawn or in a hole: lines rest at two voltages
    x=lambda n,t:t[0] if n in good else t[e]
    sz,base=NODE[node]; hv=sz if (e==0 or 'HV' in good) else max(sz,1.); rb=rb_ or E.PERWORD[e]*w*8*E.CODE; u_=0 if 'USE' in good else e; tab=mul and sx is None; sx=sx or (TABLE['peak'][u_] if tab else 1.); die=die or (TABLE['die'][u_] if tab else 100.); mult=((V.work(u_,w)*mm*(TABLE['busy'][u_] if tab else 1.)+(TABLE['link'][u_]*w/W0 if tab else 0.)) if mul else 0.)*sz; mend=rb/E.CODE/8e9*E.MEND*sz; lv=lv or 2**bits-1; rb*=MLC[e] if bits>1 else 1.; ML=lv*MLS[e] if bits>1 else 1.; best=None
    DR=x('DRV',E.DRV); drv=DR/share+(x('SW',SWITCH) if share>1 else 0.)        # E: a small switch for each line when `share` lines use one circuit
    c0=x('CELL',E.CELL) if kind!='once' else E.FLAT; cap=lmax or (x('LF',LF) if kind=='fer' else x('LMAX',E.LMAX)); r=nl or x('NLIN',E.NLIN if kind=='res' else DIODE); top=r/3/(lv if kind=='fer' else ML); top=top if kind=='fer' else min(top,SAG*x('VR',E.VR)/(x('ION',E.ION)*x('RL',RL)/2))
    on=1+x('OFF',OFF) if SAVE else 1.; two=TWO and kind=='once'; sig=x('PSIG',PSIG) if two else 1.
    if two: c0*=x('PROOM',PROOM)
    mix=MIX[e] if MIX and mul and bits>1 and kind=='once' else None; all_=BITS/bits; raw=rb/MLC[e] if mix else 0.
    if mix: all_=E.N*E.CODE*(mix[0]+(1-mix[0])*MLC[e]/bits)          # cells
    for l in layers(cap,lambda:best):
        if best and kind!='fer' and all_*c0*cell*1e-6/l*(base+((l+1)*x('DRAW',E.DRAW)*(x('PAIR',PAIR) if two and l>1 else 1.) if kind=='once' else x('FIX',E.FIX)+l*x('STEP',E.STEP)))/E.WAF/.9>=best['cost']: continue        # the cells alone, with no fault, already cost more
        ks=[2**i for i in range(4,15)]+([1536,2560,3072,3333]+[top] if kind!='fer' else []); top1=min(r/3,SAG*x('VR',E.VR)/(x('ION',E.ION)*x('RL',RL)/2)) if mix else 0
        for k,k1 in ([(a,b) for a in ks if 200<a<=top for b in [1024,1536,2048,2560,3072,4096,top1] if a<=b<=top1] if mix and APART and l>1 else [(a,a) for a in ks]):
            if kind=='fer':
                q=x('PR',PR)*x('AR',AR)/lv; c=k*x('CC',E.CC)+l*x('CLIN',CLIN)
                if q/c<x('DVF',DVF): continue
                t=x('TF',TF); ends=BITS/bits/(l*k)*(1+1/8)+BITS/bits/8192*1.; pj=(c+q/x('VF',VF))*x('VF',VF)**2*2*1e12/bits          # read and write back
                pt=BITS/bits/l*x('PT',PT)
            else:
                if k>top: continue
                t=x('TAU',E.TAU)*(max(1.,SLOWI*ML/x('ION',E.ION)) if ML>1 else 1.)+k*x('CC',E.CC)*x('DV',E.DV)*sig*ML/x('ION',E.ION)+.19*x('RL',RL)*x('CC',E.CC)*k*k; ends=((E.N*E.CODE*(mix[0]/k1+(1-mix[0])*MLC[e]/bits/k)) if mix else all_/k)*(1+1/8); pt=0.; pj=(k*x('CC',E.CC)*x('VR',E.VR)**2*(1+E.REST(k))*(SWING[e] if dio else 1.)+x('ION',E.ION)*x('VR',E.VR)*t+x('SENSE',E.SENSE))*1e12
            sh_=share; m=rb*t/bits; gm=1.
            if mix:
                t1=x('TAU',E.TAU)+k1*x('CC',E.CC)*x('DV',E.DV)*sig/x('ION',E.ION)+.19*x('RL',RL)*x('CC',E.CC)*k1*k1; a1=raw*mix[1]*t1; a2=raw*(1-mix[1])*MLC[e]*t/bits; w_=None; fa=a1/(a1+a2*lv); fb=mix[1]
                for i in range(7):        # share of the time given to what is in two states: the best lies between the share that levels the sensing circuits and the one that levels the multipliers
                    f=min(.999,max(.001,fa+(fb-fa)*i/6)); g=max(mix[1]/f,(1-mix[1])/(1-f)); cs=max(a1/f,a2*lv/(1-f)); u=cs*x('SA',E.SA)*(sz if STIFF[e] is False else float(STIFF[e]))*sx*(1+x('MODES',MODES))+mult*1e6*g
                    if w_ is None or u<w_[0]: w_=(u,cs,g,max(a1/f,a2/(1-f)),a1/f,a2/(1-f))
                m=w_[3]; gm=w_[2]; comp=w_[1]*(1+x('MODES',MODES)); pj=(pj*(1-mix[1])*MLC[e]+mix[1]*(k1*x('CC',E.CC)*x('VR',E.VR)**2*(1+E.REST(k1))*(SWING[e] if dio else 1.)+x('ION',E.ION)*x('VR',E.VR)*t1+x('SENSE',E.SENSE))*1e12)/MLC[e]
            if mix and APART: n1=E.N*E.CODE*mix[0]; one1=w_[4]*sx*k1*k1/n1; one=w_[5]*sx*k*k/(all_-n1) if all_>n1*1.0001 else 0.
            else: one=m*sx*k*k/all_; one1=0.
            one_=one; one=max(one,one1*k/k1)                       # one: cells read at once in a field of k x k on one layer, if the data lie evenly over all fields
            while kind!='fer' and sh_>1 and one>(FREE-(AGAIN[e] if dio and sh_>1 else 0))*k/sh_: sh_/=2       # fewer lines to a circuit where much is read at once
            drv=DR/sh_+(x('SW',SWITCH)*(2 if kind=='fer' else 1) if sh_>1 and not film else 0.)        # ferroelectric: still two, a floating line may disturb a cell that reading empties; not studied
            if kind!='fer' and (one_*x('ION',E.ION)*x('RL',RL)*k/8>SAG*x('VR',E.VR) or (mix and APART and one1*x('ION',E.ION)*x('RL',RL)*k1/8>SAG*x('VR',E.VR))): continue      # each circuit reads one line of its group; the current of a word line, which up to 8 layers share as one switch, must not pull it down
            cells=(min(max(n1/i,(all_-n1)/(l-i)) for i in {max(1,min(l-1,int(l*n1/all_)+j)) for j in (0,1)}) if mix and APART and l>1 and all_>n1*1.0001 else all_/l)*c0*cell*1e-6; lines=(ends*drv+pt)*1e-6*hv; sense=(comp if mix else m*lv)*x('SA',E.SA)*sx*1e-6*(sz if STIFF[e] is False else float(STIFF[e])); lines,sense,mult_,mend_=lines*on,sense*on,mult*gm*on,mend*on; area=max(cells,lines+sense+mult_+mend_)
            nf=math.ceil(ends*x('FILM',FILM)*1e-6/area) if film and sh_>1 else 0; top_=((l+1)*x('DRAW',E.DRAW)*(x('PAIR',PAIR) if two and l>1 else 1.) if kind=='once' else x('FIX',E.FIX)+l*x('STEP',E.STEP))+nf*x('FILMC',FILMC); n=max(1,math.ceil(area/die)); yl=min(.5,x('YL',E.YL)*(x('PFLT',PFLT) if two and l>1 else 1.)); sp=0; y=.9*math.exp(-area/n*x('LOSS',E.LOSS))*(1-yl)**l*(1-x('YL',E.YL))**nf
            if SAVE:
                fa=area/n*x('LOSS',E.LOSS); fl=-l*math.log(1-yl)-nf*math.log(1-x('YL',E.YL))
                if best and best['cost']<1e9 and area*(base+top_)/E.WAF/(.9*math.exp(-x('KILL',KILL)*(fa+fl)))>=best['cost']: continue        # not even with every other fault saved
                pa=max(1.,area/n/x('ZONE',ZONE)); z_,sp=keeps(float('%.3g'%fa),float('%.3g'%fl),float('%.4g'%pa),x('KILL',KILL),x('NEXT',NEXT),x('CLUMP',CLUMP)); z_/=1+(1-x('KILL',KILL))*fl/pa/l; y=.9*z_
            s=lambda a,u:a*u/E.WAF/y; she=0 if 'SHE' in good else e; tst=x('MORE',MORE) if SAVE else 1.
            sh=n*(BARE[0][she]+M.TEST[she]*H.QUICK*tst)+BARE[1][she]+H.POWER[she] if bare else n*(Q.WIRE[she]+M.TEST[she]*H.QUICK*tst)+H.BIG[she]+H.POWER[she]        # bare E: placing, and one film or board of its own, $1 / 3
            if tab: sh+=n*MATE(she)
            if guest: sh-=BARE[1][she]+H.POWER[she] if bare else H.BIG[she]+H.POWER[she]
            used=lines+sense+mult_+mend_; o=dict(circ=s(used,base),store=s(area-used,base)+s(area,top_),shell=sh,L=l,k=k,k1=k1,area=area,cells=cells,lines=lines,sense=sense,mult=mult_,mend=mend_,spare=sp,y=y,n=n,nf=nf,W=(pj+E.LOC[e]*(1+sp/max(1.,area/n/x('ZONE',ZONE)) if SAVE else 1.))*1e-12*rb+(BACKW[e]*BITS/(E.N*E.CODE) if dio else 0.),t=t); o['cost']=o['circ']+o['store']+sh
            if o['W']<=HOT and (best is None or o['cost']<best['cost']*(1-1e-9) or (o['cost']<=best['cost']*(1+1e-9) and o['W']<best['W'])): best=o
    return best or NO
CTX=131072; STEP=(1.9,1.85); BYTE=(1,2)      # words of conversation; words won for each pass, two looked at (ruler.py); bytes a number: 8 bits good E, 16 bits plain, as the model keeps it
def chat(e,w=W0,ctx=None):
    """GB of index keys, GB of the rest, GB/s of each. keys: 128 bytes a word and layer, all read in each pass; rest: 576 numbers, read for the 2,048 words picked (config.json of V3.2)"""
    c=ctx or CTX; p=w/STEP[e]; return 128*c*61/1e9,576*BYTE[e]*c*61/1e9,128*c*61*p/1e9,2*576*BYTE[e]*min(c,2048)*61*p/1e9
def part(e,gb,gbs,kind='res',**k):
    """a memory of its own circuits, in the package of the weights"""
    return mach(e,kind,mul=False,guest=True,bits_=gb*8e9*E.CODE,rb_=gbs*8e9*E.CODE,**k)
def homes(e,w=W0,**k):
    a=chat(e,w); return {n:part(e,a[0]+a[1],a[2]+a[3],x,**k)['cost'] for n,x in (('resistance','res'),('ferroelectric','fer'))}
def extra(e,w=W0,**k): return homes(e,w,**k)['resistance']      # until Dec 31, 2026 we charged it the whole memory's cost by its share of the reads; most of the cost goes with the bits kept
def cost(e,kind,w=W0,**k): return mach(e,kind,w,**k)['cost']+(extra(e,w,**{a:b for a,b in k.items() if a!='mul'}) if kind=='once' else 0.)
KIND=(('res','Resistance'),('once','Written once'),('fer','Ferroelectric'))
STORE=(('More layers, up to 384 / 128',dict(lmax=(384,128))),('2 bits in a cell',dict(bits=2)),('3 bits in a cell',dict(bits=3)),('Cells half as large',dict(cell=.5)),('No package',dict(bare=True)))
CIRC=(('Multipliers for weights of 4 bits, exact',dict(mm=(.5,.6))),('A circuit for each line, as before (a loss)',dict(share=1)),('Base of 14 nm class',dict(node='14')),('Base of 7 nm',dict(node='7')))
def pick(k,e): return {a:(v[e] if isinstance(v,tuple) else v) for a,v in k.items()}
ALL=dict(lmax=(384,128),cell=.5,bare=True,mm=(.5,.6),share=64)
def together(kind='res'):
    """best of bits and base with every saving"""
    return [min(((cost(e,kind,**pick(dict(ALL,bits=b,node=n),e)),b,n) for b in (1,2,3) for n in NODE)) for e in e2]
def same(kind='res'):
    """one design for both ends: bits and base chosen by the plain end"""
    c=min(((cost(1,kind,**pick(dict(ALL,bits=b,node=n),1)),b,n) for b in (1,2,3) for n in NODE)); return [cost(0,kind,**pick(dict(ALL,bits=c[1],node=c[2]),0)),c[0],c[1],c[2]]
GROUP={ # what is plain, taken together by cause
 'A chosen cell against half-chosen ones':('NLIN',),'Circuits at the ends of lines: size, and that they do not shrink':('DRV','SW','HV'),'Drawing each layer':('DRAW',),'Reading voltage and current, which make heat':('VR','SENSE'),'Faults on each mm2 and for each layer':('LOSS','YL'),'Multipliers: 16-bit numbers, dear attention, and wires between chips':('USE',),
 'Package, test, power chip':('SHE',),'Size of a cell':('CELL',),'Charge of a cell':('PR','AR','CLIN'),'A transistor in the base for each pillar':('PT',),'Smallest voltage a circuit can tell':('DVF',),'Holes, stairs, layers':('FIX','STEP','LMAX','LF'),'Time of a read':('TAU','TF','CC','SA')}
def block(kind='res',n=5,savings=True):
    b,node=(together(kind)[1][1:] if savings else (1,'28')); a=pick(dict(ALL,bits=b,node=node),1) if savings else {}; got=[]; g=(); o=[(None,cost(1,kind,**a))]
    alone=sorted((cost(1,kind,good=v,**a),x) for x,v in GROUP.items())
    while len(got)<n: v,x=min((cost(1,kind,good=g+GROUP[x],**a),x) for x in GROUP if x not in got); got.append(x); g+=GROUP[x]; o.append((x,v))
    return alone,o
# --- a new model for the machine
PJW=(6*5e-5*5e-6,8*1e-3*5e-5)            # E: J to break one film through: 6 V, 50 uA, 5 us; 8 V, 1 mA, 50 us
def writing(e,watt=100.): j=BITS/2*PJW[e]; return j/watt,watt/(PJW[e]/(5e-6,5e-5)[e])        # s, films at once. half of the bits are written
def swap(e,**k):
    """$ of a board to change: all with multipliers; or cells alone with pins to a processor that stays (its W)"""
    a=mach(e,'once',W0,**k)['cost']; b=mach(e,'once',W0,False,**k)['cost']+2*E.PERWORD[e]*W0/1e9*V.HPHY[e]*E.BASE/E.WAF/.8+(1.,3.)[e]; return a,b,E.PERWORD[e]*W0*8e-12*E.B.MA.WAY[e]
SHARE=1e7; HIGH={'28':FC.total(1),'14':None,'7':[222e6+2*10e6+1.1e6+2*FC.WEEBIT+2e6,249e6+4*15e6+6e6+6*FC.WEEBIT+20e6]}        # S2: design $222-249 M, masks $10-15 M a set at 7 nm (press)
d=lambda v:' / '.join('none' if math.isinf(x) else f'${x:,.0f}' if x>=19.95 else f'${x:.1f}' for x in v)
def best28(kind,e,bits=(1,2,3)): return min((cost(e,kind,**pick(dict(ALL,bits=b),e)),b) for b in bits)
def page():
    row,head,END=F.row,F.head,F.END; now={k:[cost(e,k) for e in e2] for k,_ in KIND}; al={k:together(k) for k,_ in KIND}; r=[mach(e,'res') for e in e2]; o=now['once']; oa=[x[0] for x in al['once']]; h=[homes(e) for e in e2]; sw=[swap(e) for e in e2]; wr=[writing(e) for e in e2]
    full={k:[cost(e,k,E.WORDS[e],mul=False) for e in e2] for k,_ in KIND}; slow={k:[cost(e,k,20,mul=False) for e in e2] for k,_ in KIND}; ft=FC.total(1); g7=HIGH['7'][0]/(AIM[0]-oa[0])
    def three(k): a,b=block(k); return '<br>'.join(f'{i+1}. {x}: then {d([v])}' for i,(x,v) in enumerate(b[1:4]))
    lev=lambda g:'\n'.join(row(a,*[d([cost(e,k,**pick(b,e)) for e in e2]) for k,_ in KIND]) for a,b in g)
    return f'''<h3 id="main">The main goal: a new memory at 250 words, $10 good and $50 plain</h3>
<p><b>Not reached. The closest of three cells costs {d(o)} on paper, good / plain. The goal is under $10 / under $50.</b> So it is {o[0]/AIM[0]:.1f} / {o[1]/AIM[1]:.1f} times too dear. Until January 1, 2027 the plain line was $40; against that it is {o[1]/WAS:.1f} times. We moved the line; the design did not get better by that. DeepSeek V3.2 as a whole, one person, 250 words a second, no DRAM, with package and test and with the multipliers under the cells. The small chip that runs the program is not in it ($1.3 / $3.8). Calculated, not built.</p>
<p>The {d([o[1]])} also has a limit of use. Its conversation is in resistance cells, and with plain ones, which stand 10,000 writes, they last 5 years up to about 700,000 words a day. One person stays far below that; a machine that never stops does not.</p>
'''+head('Cell','Today, on paper','Goal','If every saving below worked','Plain case: what blocks the goal, largest at the top, with the savings').replace('<table>','<table style="min-width:60em">')+'\n'.join(row(f'<b>{n}</b>' if k=='once' else n,('<b>%s</b>' if k=='once' else '%s')%d(now[k]),'under $10 / $50',d([x[0] for x in al[k]]),three(k)) for k,n in KIND)+END+f'''
<ul>
<li><b>We choose the cell that is written once.</b> It is the closest with good assumptions and with plain ones. It does not need the cell that leaks little to be rewritable. Its faults: a new model needs a new memory, and the layers are drawn one by one. <a href="#printed">Printing the contents instead</a> is below.</li>
<li><b>Even with every saving the plain case is {oa[1]:,.0f} dollars, {oa[1]/AIM[1]:.1f} times the goal.</b> Three of its causes at our good estimates still leave it at {d([block('once')[1][3][1]])}. We did not make the plain assumptions milder to get there.</li>
<li><b>The $8 in the good case needs a base of 7 nm and 3 bits in a cell.</b> On our 28 nm base it is {d([best28('once',0)[0]])}, over $10. A <a href="https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/7830697">patent</a> describes three or four states in such a cell. <a href="#dense">What others measured, and why more states do not help our plain case</a>.</li>
</ul>
<p><b>Where the money is,</b> resistance cells at 250 words: {d([x['circ'] for x in r])} for circuits and multipliers with the base they fill, {d([x['store'] for x in r])} for keeping the bits, {d([x['shell'] for x in r])} for package, test and power.</p>
<p><b>Savings on keeping, and then on circuits,</b> each one alone:</p>
'''+head('Saving',*[n for _,n in KIND])+row('None',*[d(now[k]) for k,_ in KIND])+lev(STORE)+lev(CIRC)+END+f'''
<ul>
<li><b>More bits in a cell make the plain case dearer.</b> The states lie closer, so leaks allow fewer cells on a line, each read takes longer, and more circuits are needed. Until January 1, 2027 we had not counted the longer read.</li>
<li><b>Of the savings on circuits, 64 lines to one circuit does most</b> for two of the three. Smaller multipliers, 4 bits by 8, give exactly the same answer, because the weights have at most 4 bits for the most part.</li>
<li><b>A newer base brings little.</b> Circuits at line ends must stand the writing voltage. In the plain case we do not let them shrink. Then 14 nm saves a few dollars, and 7 nm costs more.</li>
<li><b>The package is no longer the problem.</b> Without it we save less than $1 in the good case.</li>
</ul>
<p><b>Written once: where does the conversation go?</b> It changes with each word, so it needs cells that can be rewritten. We give it resistance cells with circuits of their own, {d([h[e]['resistance'] for e in e2])}, and they are in every sum here. No DRAM. <a href="#talk">Flash with a small SRAM is compared below.</a></p>
<p><b>A new model:</b></p>
<ul>
<li><b>Change the whole board:</b> {d([x[0] for x in sw])} each time, and the conversation part stays. <b>Or leave the multipliers in the machine</b> and change cells alone: {d([x[1] for x in sw])}, but then all bits cross the plug, for {sw[0][2]:.0f} / {sw[1][2]:.0f} W more. So we change the whole board. One new model a year for 5 years costs five boards.</li>
<li><b>Writing takes {wr[0][0]:.0f} seconds / {wr[1][0]/3600:.1f} hours</b> at 100 W, if half of the bits need a film broken through. The voltages, currents and times are our guess; we found no published writing time.</li>
<li><b>Cells written wrong</b> cannot be taken back. Each line is read after writing. A film that did not break is hit again. A film that broke by mistake, or a dead cell, is mended by the 6% of extra bits; a line with too many goes to a spare line, and a list keeps its place.</li>
</ul>
<p><b>Does it stay as written for 5 years of reading?</b> Not known. One seller says of its flat kind that <a href="https://www.synopsys.com/articles/reliable-secure-otp-ip.html">current did not shift</a> in tests with heat and that data stays 10 years. It also says that reading stresses the cells that were not written. We found no count of reads. <b>So that is the experiment:</b> unwritten and written cells, read voltage held on for 210 seconds, which equals 21 billion reads of 10 ns. Then at two higher voltages, to see how the time to failure falls. It fails if more than 1 in 1,000 changes.</p>
<p><b>The three cells against the three goals.</b> $30 and $1 are for the memory alone. Two numbers are under their line: resistance cells and cells written once, $30, and that with good assumptions alone. With plain ones they are {full['res'][1]/30:.0f} and {full['once'][1]/30:.1f} times over.</p>
'''+head('Cell','$30: all of HBM4, 18 TB a second','$10 / $50: 250 words','The same, starting cost shared by 10 million','$1: 20 words')+'\n'.join(row(n,d(full[k]),d(now[k]),d([now[k][e]+ft[e]/SHARE for e in e2]),d(slow[k])) for k,n in KIND)+END+f'''
<ul>
<li><b>No number of machines brings any of them under $10 today.</b> With every saving, and $307 million of starting cost at 7 nm, the good case gets under $10 after {g7/1e6:.0f} million machines. The plain case never does, and never gets under $50.</li>
<li><b>Ferroelectric cells lose their bit when read,</b> in the kind that can be packed most densely: <a href="https://arxiv.org/html/2504.09713v1">the charge is read by emptying it</a>, and each read must write it back. In 5 years that is {E.PERWORD[0]*W0/303e9*E.Y/1e9:.1f} / {E.PERWORD[1]*W0/303e9*E.Y/1e9:.1f} billion times on average, and 21 billion in the part that each word needs. Over 10 billion was shown in a 22 nm array, by a slide we read in an extract. So at 250 words it holds if data change places, and at the full speed of HBM4 it is at the edge.</li>
<li><b>Others work on that kind.</b> <a href="https://www.keplercompute.com/">Kepler</a> says it stacks ferroelectric memory on 28 nm logic and that a line was made ready in eight months. It announces samples for the end of 2026. Cost, layers, number of writes and way of reading are not published, so we do not compare.</li>
<li><b>What would narrow the plain case of the cell we chose?</b> A line-end circuit of 28 nm that stands the writing voltage, serves 64 lines, with one small switch for each. <a href="#lineend">What drawing solved, and what must be measured</a>. A price from a maker for drawing one more layer. Whether keys and attention can do with 8 bits, which a program can show without any chip. And the leak of 3,000 half-chosen cells on one line.</li>
</ul>
'''
if __name__=='__main__':
    f=lambda o:f'${o["cost"]:.1f} = circuits and multipliers {o["circ"]:.1f} + storing {o["store"]:.1f} + package, test, power {o["shell"]:.1f}; L{o["L"]} k{o["k"]:.0f} {o["area"]:.0f} mm2 [cells {o["cells"]:.0f} lines {o["lines"]:.0f} sense {o["sense"]:.1f} mult {o["mult"]:.0f} mend {o["mend"]:.0f}] {o["n"]} chips {o["W"]:.0f} W'
    print('check with endgame.py:',[round(E.new(e,W0,True)['cost'],1) for e in e2])
    for k,n in KIND:
        print(n,*['\n  '+f(mach(e,k)) for e in e2]); print('   with conversation:',[round(cost(e,k),1) for e in e2])
        for g,nm in ((STORE,'store'),(CIRC,'circuits')):
            for a,b in g: print('    ',nm,a,[round(cost(e,k,**pick(b,e)),1) for e in e2])
        for g,nm in ((dict(lmax=(384,128),cell=.5,bare=True,bits=2),'storing together, 2 bits'),(dict(mm=(.5,.6),share=64),'circuits together, 28 nm')): print('    ',nm,[round(cost(e,k,**pick(g,e)),1) for e in e2],[{q:round(mach(e,k,**pick(g,e))[q],1) for q in ('circ','store','shell')} for e in e2])
        print('     all:',together(k),'one design:',same(k)); print('     28 nm only:',[min((round(cost(e,k,**pick(dict(ALL,bits=b),e)),1),b) for b in (1,2,3)) for e in e2])
        for e in e2: b=together(k)[e]; print('      ',f(mach(e,k,**pick(dict(ALL,bits=b[1],node=b[2]),e))))
        print('     blocks:',block(k))
        for w,mu,nm in ((None,False,'18 TB/s, memory alone, goal 30'),(20,False,'20 words, goal 1')): print('    ',nm,[round(cost(e,k,w or E.WORDS[e],mul=mu),1) for e in e2],'all savings',[min(round(cost(e,k,w or E.WORDS[e],mul=mu,**pick(dict(ALL,bits=b,node=n),e)),1) for b in (1,2,3) for n in NODE) for e in e2])
    print('ferroelectric write-backs in 5 years, average and always-read part:',[(w,[f'{E.PERWORD[e]*w/303e9*E.Y:.1e}' for e in e2],[f'{w/D["s"][e]*E.Y:.1e}' for e in e2]) for w in (20,250,1000)],'shown',FERE)
