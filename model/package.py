#!/usr/bin/env python3
"""Can 12 flat flash chips with 80 data pins each feed one person's machine? DeepSeek 671B, no DRAM. CALCULATED, NEVER BUILT. (good end, plain end)"""
import math
import ruler as R, nodram as N
e2=(0,1); D=R.DS; Q=R.Q; CI=R.CI; z=N.person(); PAD=80
PIN=dict(sold=3.6,shown=4.8)   # Gb/s a pin. S: 4.8 shown by Kioxia in its own test set-up (Aug 4, 2026); 3.6 D: 4.8 is 33% more than its 8th generation
TODAY=6*16                     # KB a chip senses at once today: 6 planes of 16 KB (as in circ.py)
HOT=30.                        # W a package may give off, as assumed in arXiv 2603.01175
# data pins, GB/s, for one chip or one package
NEAR=(('Ordinary flash chip, newest (Kioxia)','8','4.8','speed shown in the maker\'s own test set-up; chip announced','wires'),
      ('Phone DRAM, one package (LPDDR5X)','64','76.8','sold','flat, soldered'),
      ('zNAND-O, 4 flash chips high (Samsung)','not given','200, about 50 a chip','announced, aimed at 2028; the speed is from a study','vertical wires through the chips'),
      ('HBS, flash and DRAM up to 16 high (SK hynix)','not given','not given','reported, not confirmed','vertical wires beside the chips, none through them'))
def need(r=20): return [R.ours(D,e,r,zero=z) for e in e2]
def use(r,n,pin,pads=PAD): return [o['fl']*Q.CODE/(n*pads*pin/8) for o in need(r)]       # share of the top speed of the pins that is needed, with the extra bits of the code
def sense(r,n): return [CI.kb(e,o['fl'])/n for e,o in enumerate(need(r))]                # KB a chip must sense at once
def cool(r,loss=None):
    """cost with enough packages for the heat; chips shared evenly"""
    out=[]
    for e,o in enumerate(need(r)):
        p=max(1,math.ceil(o['watts']/HOT)); n=math.ceil(o['n']/p)*p if p<=o['n'] else p; x=dict(o['o']); x['packages']=p*R.H.BIG[e]+n*Q.WIRE[e]; x['test']=n*R.M.TEST[e]*R.H.QUICK
        x['thrown away']=((1/(1-R.H.BAD[e]))**(n/p)-1)*sum(x[k] for k in ('cells','reading circuits','DRAM','packages','test')); out.append((p,n,sum(x.values()),o['cost']))
    return out
def table():
    F=Q.F; f=lambda v,k='.0f',s='':' / '.join(format(x,k)+s for x in v); r=[]
    for w in (20,50):
        o=need(w); n=o[0]['n']; c=cool(w)
        r.append(F.row(w,f([x['fl']*Q.CODE for x in o])+' GB/s',n,f([100*x for x in use(w,n,PIN['shown'])],s='%'),f([100*x for x in use(w,n,PIN['sold'])],s='%'),f([x/TODAY for x in sense(w,n)],'.1f')+' times',f([x['watts'] for x in o])+' W',f([x[0] for x in c]),f'${c[0][2]:.0f} / ${c[1][2]:.0f}'))
    return F.head('Words a second','Needed from flash, with its code','Chips','Pins busy at 4.8 Gb/s','at 3.6 Gb/s','Read at once in a chip, against today','Heat','Packages at 30 W each','Machine with that many packages')+'\n'.join(r)+F.END
def near():
    F=Q.F; u=use(20,12,4.8)
    return F.head('What exists','Data pins','GB/s','State','How it is connected')+'\n'.join(F.row(*r) for r in NEAR)+'\n'+F.row('<b>Ours, one chip</b>',f'<b>{PAD}</b>',f'<b>{PAD*4.8/8:.0f}</b> at most; {u[0]*48:.0f} / {u[1]*48:.0f} needed','on paper','flat, in an ordinary package')+F.END
def fewer(pads,pin=4.8,r=20):
    """same cells, more chips: what the machine costs if a chip has fewer data pins. At most 16 chips and 30 W in a package. Edges of smaller chips are not counted, so this is a lower figure."""
    out=[]
    for e,o in enumerate(need(r)):
        n=max(12,math.ceil(o['fl']*Q.CODE*8/pin/pads)); p=max(math.ceil(n/16),math.ceil(o['watts']/HOT)); n=math.ceil(n/p)*p; x=dict(o['o']); x['packages']=p*R.H.BIG[e]+n*Q.WIRE[e]; x['test']=n*R.M.TEST[e]*R.H.QUICK
        x['thrown away']=((1/(1-R.H.BAD[e]))**(n/p)-1)*sum(x[k] for k in ('cells','reading circuits','DRAM','packages','test')); out.append((n,sum(x.values())))
    return out
if __name__=='__main__':
    import re
    for t in (table(),near()): print(re.sub('<[^>]+>','|',t).replace('||','|'),'\n')
    print('data pins of 12 chips:',12*PAD,'; Mac Studio M5 Ultra 1,228 GB/s at 9.6 Gb/s a pin =',round(1228*8/9.6),'data pins (D)')
    print('cool():',cool(20),cool(50)); print('fewest pins at 20 words, 4.8 Gb/s:',[math.ceil(o['fl']*Q.CODE/12*8/4.8) for o in need(20)])
    for w in (80,64,32,16,8): print(f'{w} data pins a chip, 20 words:',[(n,round(c,1)) for n,c in fewer(w)])
    print('packages, $ each:',R.H.BIG,'wires, $ a chip:',Q.WIRE,'chips of DRAM:',[o['o'].get('DRAM') for o in need(20)])
