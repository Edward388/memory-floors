#!/usr/bin/env python3
"""The one table of machines on the page: DeepSeek 671B, one user; every memory gets weights of the same size. CALCULATED, NEVER BUILT. (good end, plain end)"""
import fifty as Q
H,F,P=Q.H,Q.F,Q.P; z=H.z
two=lambda f,s='':' / '.join(s+z(f(e)) for e in (0,1))
def same(a): return str(a[0]) if a[0]==a[1] else f'{a[0]} / {a[1]}'
def others(w,r):
    o=[]; g=H.GB
    with Q.form(w):
        H.GB=Q.FILE[w]
        for f,u in ((H.hbm,'stacks'),(H.ddr,'modules'),(H.ssd,'drives')): v=[f(e,r) for e in (0,1)]; o.append((two(lambda e:sum(v[e][0].values()),'$'),two(lambda e:v[e][1]+v[e][2]),same([x[3] for x in v])+' '+u))
    H.GB=g; return o
def ours(w,r,b=1):
    if w==8: v=[H.ours(e,r) for e in (0,1)]; return two(lambda e:sum(v[e][0].values()),'$'),two(lambda e:v[e][1]+v[e][2]),same([x[3] for x in v])+' tall stacks',' / '.join(F.z2(x[6]) for x in v)
    v=[Q.flat(e,w,b,16) for e in (0,1)]; return two(lambda e:sum(v[e][0].values()),'$'),two(lambda e:sum(Q.watts(e,w))+16*H.DI),same([x[1] for x in v])+' chips, no tall stack',' / '.join(F.z2(Q.life(P.BASE if b==1 else P.TWO,e,w)) for e in (0,1))
ROWS=((20,8,1,'8 bits, 685 GB','0.3 V lower'),(20,4,1,'about 4 bits, 405 GB','0.3 V lower'),(20,3,1,'about 3.6 bits, 302 GB','0.3 V lower'),(20,3,2,'about 3.6 bits, 302 GB','2 bits in a cell, today\'s voltage'),(50,8,1,'8 bits, 685 GB','3.8 V, with a stack of HBM'))
def nodram():
    """the machine without DRAM, a person's day; the other memories with the same controller and board"""
    import ruler as R,nodram as N
    z=N.person(); r=[]; m=R.DS
    for q in (20,50):
        v=[R.ours(m,e,q,zero=z) for e in (0,1)]; h,d,s=[[f(m,e,q) for e in (0,1)] for f in (R.hbm,R.ddr,R.ssd)]
        r.append(F.row(f'<b>{q}</b>' if q==20 else '50, the next target','about 3.6 bits, 302 GB','<b>none</b>',f'<b>{two(lambda e:v[e]["cost"],"$")}</b>; {two(lambda e:v[e]["watts"])} W; {same([x["n"] for x in v])} chips with more pins than are sold; 0.3 V lower',' / '.join(F.z2(x['life']) for x in v),f'{two(lambda e:h[e][0],"$")}; {two(lambda e:h[e][2])} W; {same([x[1] for x in h])} stacks',f'{two(lambda e:d[e][0],"$")}; {two(lambda e:d[e][3])} W; {same([x[1] for x in d])} modules',f'{two(lambda e:s[e][0],"$")}; {two(lambda e:s[e][2])} W; {same([x[1] for x in s])} drives'))
    return r
def table():
    r=[]
    for q,w,b,n,c in ROWS:
        u=ours(w,q,b); r.append(F.row(q if q==20 else '50, the next target',n,'16 GB' if w!=8 else '32 GB' if q==20 else '36 GB of HBM',f'<b>{u[0]}</b>; {u[1]} W; {u[2]}; {c}',u[3],*[f'{x[0]}; {x[1]} W; {x[2]}' for x in others(w,q)]))
    import shell as SH
    v=[Q.flat(e,3,1,16) for e in (0,1)]; r.insert(3,F.row(20,'about 3.6 bits, 302 GB, with the thin shell','16 GB','<b>'+' / '.join(f'${SH.tot(x):.0f}' for x in SH.last(16))+f'</b>; {two(lambda e:sum(Q.watts(e,3))+16*H.DI)} W; 8 chips with more pins than are sold; 0.3 V lower',' / '.join(F.z2(Q.life(P.BASE,e,3)) for e in (0,1)),*['as above']*3))
    return F.head('Words a second','Size of the weights','DRAM it uses','Ours: C8 flash','Its life, years','HBM3E','DDR5','Ordinary SSDs').replace('<table>','<table style="min-width:56em">')+'\n'.join(nodram()+r)+F.END
if __name__=='__main__':
    import re; print(re.sub('<[^>]+>','|',table()).replace('||','|'))
    for w in (8,4,3): print(w,'life without guessing ahead, 1 bit, 0.3 V lower:',end=' '); ctx=Q.form(w); ctx.__enter__(); print([round(F.lives(P.BASE,Q.D,e,20,1,False)[0],2) for e in (0,1)]); ctx.__exit__()
    print('check:',[(Q.hbm(e,w)[0],Q.ddr(e,w)[0]) for w in (4,3) for e in (0,1)])
