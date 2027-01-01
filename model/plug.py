#!/usr/bin/env python3
"""The new memory plugged into an ordinary computer: what passes the plug, what the CPU does, and whether whole numbers are enough for the base. V3.2, 250 words a second. CALCULATED, NEVER BUILT. (good end, plain end)
Floor term: none. It removes the separate processor chip."""
import json,sys
import ten as T,inflash as I,ruler as R
e2=(0,1); w=T.W0; LOOK=2; P=[w/s for s in T.STEP]                # passes a second; words looked at in each pass
LAY,HID,VH,KEEP,CTX=I.LAY,I.HID,128,I.IDX[2],T.CTX; HEADS=128; VOC=I.VOC
# how much there is of each, numbers a second
N={'softmax':[HEADS*KEEP*LAY*LOOK*p for p in P],'pick':[CTX*LAY*LOOK*p for p in P],'norm':[(2*HID+1536+512+128)*LAY*LOOK*p for p in P],'silu':[((LAY-3)*9*2048+3*18432)*LOOK*p for p in P],'gate':[256*(LAY-3)*LOOK*p for p in P],'logits':[VOC*LOOK*p for p in P]}
B=(2,4)                      # bytes of a number sent to the CPU, E
# the plug. A: all in the base, CPU gets the 64 best words; B: CPU gets every score of the last step; C: CPU does softmax, picking, norms; GB/s
A=[64*8*LOOK*p/1e9 for p in P]; ALL=[N['logits'][e]*4/1e9 for e in e2]
C=[(2*N['softmax'][e]+N['pick'][e]+2*N['norm'][e])*B[e]/1e9+ALL[e] for e in e2]
TRIPS=6                      # E: times a layer waits for the CPU in C: pick, softmax, norms before and after
PLUG=(('USB 2.0',.04,100.),('USB 3.2, 10 Gb/s',1.,66.),('USB4, 40 Gb/s',4.,66.),('PCIe 4.0, 4 lanes',7.,2.),('PCIe 5.0, 16 lanes',55.,2.))        # GB/s that arrive E (below the line rate); microseconds there and back: 66 measured between two machines over USB4 (one forum test), the rest E
def slow(gbs,trips,plug,e): return trips*plug[2]*1e-6*P[e]+gbs/plug[1]        # share of all the time that the plug takes
# room in the base for what is not a product is in timing.py (odd) since the same day; the guess made here, 0.6 / 52 mm2, was far too large in the plain case
# exact sums in int32: the longest row, products of int8
LONG=max(18432,I.HD*I.VH); BIG=LONG*128*127
FLASH=[sum(R.traffic(R.D32,e,20,True)[:2]) for e in e2]
def table():
    import dc as X
    two=lambda f:' / '.join(f(e) for e in e2); o=[]; pc=lambda v:'too slow' if v>1 else 'under 1%' if v<.01 else f'{v:.0%}'
    for n,g,t in PLUG: o.append([n]+[two(lambda e:pc(slow(x[e],k,(n,g,t),e))) for x,k in ((A,1),(ALL,1),(C,TRIPS*LAY))])
    return X.T_(o,('Plug','All in the base; 64 best words go out','All in the base; every score of the last step goes out','CPU does softmax, picking and norms'))
if __name__=='__main__':
    if sys.argv[1:]==['page']: print(json.dumps(dict(plug=table()))); sys.exit()
    print('passes a second',P,'\nnumbers a second',{k:[f'{x:.2g}' for x in v] for k,v in N.items()})
    print('GB/s out: 64 best',A,'every score',ALL,'CPU does the rest',C)
    print('largest sum of int8 products',BIG,'int32 holds',2**31-1,'times',(2**31-1)/BIG); print('flash, GB/s to the processor at 20 words',FLASH)
    import re
    for r in re.findall('<tr>(.*?)</tr>',table()): print(' | '.join(re.findall('<t[hd]>(.*?)</t[hd]>',r)))
