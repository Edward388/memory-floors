#!/usr/bin/env python3
"""The wall for the second seed: how many dollars can a cleverer way to choose weights save, when the model is already trained?
1. Any code at the same mean squared error saves at most 1/2 log2(2 pi e / 12) = 0.2546 bits a weight against even steps with a perfect entropy code (Gish and Pierce 1968; for many steps). Checked here for bell-shaped weights at few steps too, against the exact limit 1/2 log2(variance / error).
2. What an entropy code would still save in the files of V3.2: results/slack.txt (measured). usage: slackcost.py"""
import math,json,sys
import fewbits as F
WALL=.5*math.log2(2*math.pi*math.e/12)
def gauss(d,n=400):
    """even steps of width d, middle step at zero: entropy, squared error, limit at that error"""
    ph=lambda x:math.exp(-x*x/2)/math.sqrt(2*math.pi); P=lambda x:.5*math.erfc(-x/math.sqrt(2)); h=e=0.
    for k in range(-int(8/d)-1,int(8/d)+2):
        a,b=(k-.5)*d,(k+.5)*d; p=P(b)-P(a)
        if p<1e-300: continue
        m1=ph(a)-ph(b); m2=p+a*ph(a)-b*ph(b); c=m1/p; h-=p*math.log2(p); e+=m2-2*c*m1+c*c*p      # each step stands for the mean of its weights
    return h,e,.5*math.log2(1/e)
def at(b):
    """gap at entropy b bits"""
    lo,hi=.05,8.
    for _ in range(60): d=(lo+hi)/2; lo,hi=(d,hi) if gauss(d)[0]>b else (lo,d)
    h,_,r=gauss(d); return h-r
def slack():
    """bits a weight an entropy code saves in the 3.8-bit file of V3.2"""
    L=[l for l in open(F.R.F.R_/'slack.txt' if hasattr(F.R.F,'R_') else __import__('pathlib').Path(__file__).parent.parent/'results/slack.txt')]
    sh=eval(next(l for l in L if l.startswith('UD-Q3_K_XL')).split('type ',1)[1]); return sum(sh[x['type']]*x['saved'] for x in map(json.loads,(l for l in L if l[0]=='{')) if x['file']=='UD-Q3_K_XL')
def main():
    print(f'wall {WALL:.4f} bits; bell-shaped weights:',{b:round(at(b),3) for b in (1,1.5,2,2.5,3,3.6,4,5)}); s=slack(); print(f'entropy code in the file of V3.2: {s:.3f} bits')
    c={b:[F.main((b,e,None))[0] for e in (0,1)] for b in (3.,3.35,3.54,3.5999)}; b0=c[3.5999]
    for b,x in c.items(): print(b,[round(v,2) for v in x],'saved',[round(a-v,2) for a,v in zip(b0,x)])
if __name__=='__main__': main()
