#!/usr/bin/env python3
"""Which code do our cells need, how large is its circuit, and is the small one enough? CALCULATED, NEVER BUILT. (good end, plain end)
Order: errors when a page is rewritten -> errors a word must be able to mend -> area at 65 and 28 nm -> cost of the machine."""
import math
import inflash as I, passv as V
R,Q=I.R,I.Q; e2=(0,1)
DATA=8192; M14=14; LOST=1e-12     # words of 1 KB; BCH costs 14 bits for each error mended. LOST E: one word in 1e12 may fail: about one an hour at 20 words a second. It is noticed, and read again from the SSD
RB=(1e-3,1e-3); BAD=2.5           # D: our own rule rewrites when 1 cell in 1,000 reads wrong (passv.py, Z). S: ordinary 1-bit writing on 160 3D chips, 10,000 cycles and a year: about 1e-3 on average, 8.6e-4 at best (2209.05566). BAD E: worst page against average
ESP=4.83e11                       # S: bits read without one error when writing takes 1.9 times as long (2209.05566, 48 layers). Reads by the million were not tested
# published circuits: mm2 and process, GB/s, pJ a bit, what they mend
G65,G28,FILL=1.44e-6,.49e-6,.7    # E: mm2 of a gate at 65 and 28 nm; share of the area that gates fill
CB=dict(a65=335e3*G65/FILL/(17.7/8),pj=2.74,ber=2.5e-3)                       # S (table 2 of Electronics 13:1392): two BCH codes, 8 KB, rate .93, 65 nm, 335,000 gates, 17.7 Gb/s, at 2.5 errors in 1,000
LD=dict(a65=5.365/(14.9/8))                                                   # S: LDPC, 4 KB, rate .889, 65 nm synthesis, 5.365 mm2, 14.9 Gb/s (SiPS 2015)
KV=dict(a65=I.EA[1],t=64); NV=dict(a28=I.EA[0],det=.082256/100,cor=.323608/100)        # S: NVLLM; what it mends is not stated
S65=(65/28)**2
def tail(n,p,t):
    """chance of more than t errors in n cells"""
    if p<=0: return 0.
    lp=math.log(p); lq=math.log1p(-p); s=0.
    for k in range(t+1,min(n,t+1+max(60,int(8*math.sqrt(n*p)+20)))): s+=math.exp(math.lgamma(n+1)-math.lgamma(k+1)-math.lgamma(n-k+1)+k*lp+(n-k)*lq)
    return s
def need(p):
    t=1
    while tail(DATA+M14*t,p,t)>LOST: t+=1
    return t
def most(t):
    lo,hi=1e-9,.05
    for _ in range(50): mid=math.sqrt(lo*hi); lo,hi=(mid,hi) if tail(DATA+M14*t,mid,t)<=LOST else (lo,mid)
    return lo
def share(p,t): return 1-(1-p)**(DATA+M14*t)                                   # words with at least one error: they need the mending circuit
def full28(t): return KV['a65']/S65*t/KV['t']                                   # mm2 for a GB/s, every word mended: area goes with the errors mended (E), from KVNAND
def small():
    """largest share of words the mending part of NVLLM can take, if its area buys as much speed as the best published circuit; and the error rate that gives"""
    q=NV['cor']/(CB['a65']/S65); return q,1-(1-q)**(1/(DATA+M14*8))
def careful(p,e):
    """write the cell higher so that errors fall to p: volts more, lowest pass voltage, current against now"""
    z=0.
    while V.Q(z)>p: z+=.01
    o=V.Z,V.cur(V.VREF[e]-V.BASE,1,e); a=V.levels(1,e)
    V.Z=z; b=V.levels(1,e); c=V.cur(V.VREF[e]-V.BASE,1,e); V.Z=o[0]; return z,b[0][1]-a[0][1],b[1],c/o[1]
def cost(a65,pj,r=20,sparse=1,nm=65):
    """plain end, inside and outside, with this mending circuit"""
    o=I.EA,I.EP,I.SC,I.SE; I.EA=(o[0][0],a65); I.EP=(o[1][0],pj)
    if nm==28: I.EA=(o[0][0],a65/S65); I.SC=(1.,1.); I.SE=(1.,1.)
    a=I.best(1,r,I.CTX,sparse); b=I.machine(1,r,I.CTX,sparse,False); I.EA,I.EP,I.SC,I.SE=o; return a,b
OPT=(('BCH, 64 errors in 1 KB (KVNAND)',KV['a65'],I.EP[1],'about {:.1f} in 1,000'.format(1e3*most(64)),'yes'),
     ('Two BCH codes, 8 KB (built for flash at 65 nm)',CB['a65'],CB['pj'],'2.5 in 1,000','yes'),
     ('LDPC, 4 KB (synthesis, 65 nm)',LD['a65'],9.43,'more; not stated where we read','yes'),
     ('The small one (NVLLM)',NV['a28']*S65,I.EP[0]*3,'not stated; we estimate {:.0f} in a million'.format(1e6*small()[1]),'no, {:.0f} times too small'.format(share(RB[1],need(RB[1]))/small()[0])))
def table():
    F=Q.F; r=[]
    for n,a,pj,b,y in OPT:
        x,o=cost(a,pj); w,_=cost(a,pj,nm=28); f=x['fl']*Q.CODE; r.append(F.row(n,b,y,f'{a*f:.0f}',f'{a/S65*w["fl"]*Q.CODE:.0f}',f'${x["cost"]:.0f}',f'${w["cost"]:.0f}'))
    return F.head('Circuit','Wrong bits it can mend','Enough for 1 in 1,000?','mm&sup2; at 65 nm','mm&sup2; at 28 nm','Machine, 65 nm','Machine, 28 nm')+'\n'.join(r)+F.END
def codes():
    F=Q.F; r=[]
    for p,n in ((2.5e-3,'2.5 in 1,000: our worst page'),(1e-3,'1 in 1,000: our rule for rewriting, and ordinary 1-bit flash as measured'),(1e-4,'1 in 10,000'),(1e-5,'1 in 100,000'),(1e-6,'1 in a million')):
        t=need(p); r.append(F.row(n,t,f'{100*M14*t/DATA:.1f}%',f'{100*share(p,t):.3g}%'))
    return F.head('Wrong bits','Errors to mend in 1 KB','Extra bits','Words of 1 KB with an error in them')+'\n'.join(r)+F.END
if __name__=='__main__':
    import re
    for t in (codes(),table()): print(re.sub('<[^>]+>','|',t).replace('||','|'),'\n')
    q,p=small(); print(f'small circuit: can mend {q:.1%} of the words, so at most {p:.1e} wrong bits; ours {RB[1]:.0e}: {RB[1]/p:.0f} times too many')
    print('mm2 for a GB/s at 65 nm:',{'KVNAND':round(KV['a65'],3),'two BCH':round(CB['a65'],3),'LDPC':round(LD['a65'],2),'NVLLM':round(NV['a28']*S65,4)})
    for pj in (1e-4,1e-5,5e-6,1e-6):
        for e in e2: a=careful(pj,e); print(f'written higher, errors {pj:.0e}, {("good","plain")[e]}: Z {a[0]:.2f}, {a[1]:.2f} V higher, lowest pass voltage {a[2]:.2f} V against {V.VREF[e]-V.BASE:.1f} used, current x{a[3]:.2f}')
    for n,a,pj,*_ in OPT: x,o=cost(a,pj); w,o2=cost(a,pj,nm=28); print(f'{n}: inside ${x["cost"]:.1f} W {x["W"]:.0f} mend {x["em"]:.0f} mm2 | at 28 nm ${w["cost"]:.1f} | outside ${o["cost"]:.1f} / {o2["cost"]:.1f}; energy {x["w"]["mend"]:.1f} W')
