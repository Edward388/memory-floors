#!/usr/bin/env python3
"""Numbers sent into the multipliers: 16 bits, whole numbers of 8 bits, floating numbers of 8 bits. DeepSeek V3.2, 250 words, the memory written once. CALCULATED. (good end, plain end)
Floor term: multipliers for speed."""
import contextlib
import busy as Y, timing as TI
T,I=Y.T,Y.I; e2=(0,1)
FP=(1.53,2.83)          # S: gates of an FP8 (E4M3) multiplier against whole numbers of 8 bits, sums kept in 16 / 32 bits floating (Qualcomm, arXiv 2303.17951; counted, not measured)
@contextlib.contextmanager
def use(fw,fs=None,aw=None,fk=None):
    o=I.FW,I.FS,I.AW,I.FK; I.FW=(fw,)*2; I.FS=(fs,)*2 if fs else o[0]; I.AW=(aw,)*2 if aw else None; I.FK=(fk,)*2 if fk else o[3]; TI.need.cache_clear()
    try: yield
    finally: I.FW,I.FS,I.AW,I.FK=o; TI.need.cache_clear()
CASES=(('16-bit whole numbers',I.wide(16,8,40),I.wide(16,8,32),2,None),('8-bit floating, sums in 16 bits',FP[0],I.wide(16,8,32),1,None),('8-bit floating, sums in 32 bits',FP[1],I.wide(16,8,32),1,None),('8-bit whole numbers',1.,I.wide(16,8,32),1,None),('8-bit whole numbers for the keys as well',1.,1.,1,None),('the same, and attention with 8 bits on one side',1.,1.,1,I.wide(16,8,32)))
def rows():
    o=[]
    for n,fw,fs,aw,fk in CASES:
        with use(fw,fs,aw,fk): o.append((n,[Y.plan(e) for e in e2]))
    return o
if __name__=='__main__':
    for n,p in rows(): print(f'{n:45}',[(round(x['cost'],1),round(x['m']),round(x['pin']+x['own'])) for x in p])
