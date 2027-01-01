#!/usr/bin/env python3
"""The short wave once more, with the spread of firing that was measured on one film (Im et al., arXiv 2010.10986): 0.032 to 0.1 V wide, a standard deviation of 0.06 to 0.18 V from one firing to the next. At 3 V: .06 V if the width stays, .11 and .2 V if it grows with the threshold (2 to 4 percent). usage: short_real.py [PROCESSES] [VOLTS]"""
import sys,json,itertools
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from wave import go
if __name__=='__main__':
    clocks=[dict(x=x,top=t,neg=m,ramp=w) for x in (.75,1.,1.5,2.) for t in (-.3,-.2,-.1,-.05,0.,.05) for m in (.35,.4,.45,.5,.55,.6) for w in (20.,40.)]
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv)>1 else 4) as p:
        for v,T,j,b,g in [(1.5,T,j,b,.25) for T in (2,4) for j in (.06,.12) for b in (0.,.5)]+[(3.,T,j,.5,.35) for T in (2,4,8,16) for j in (.06,.11,.2)]:      # 3 V: the best film of wave_short.txt
            if len(sys.argv)>2 and v!=float(sys.argv[2]): continue
            f=dict(lines=T,sig=.03,jit=j,vth=v,g=g,asym=b,dead=0.); k=f'use{T}'; o=list(p.map(go,[{**f,**c,'rows':8,'seed':1} for c in clocks],chunksize=4)); i=max(range(len(o)),key=lambda q:(o[q][k],-q))
            e=list(p.map(go,[{**f,**clocks[i],'rows':32,'seed':100+q} for q in range(4)])); print(json.dumps({**f,**clocks[i],'end':round(float(np.mean([z['end'] for z in e])),4),'use':round(float(np.mean([z[k] for z in e])),4)}),flush=True)
    print('END')
