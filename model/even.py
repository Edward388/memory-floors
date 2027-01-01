#!/usr/bin/env python3
"""How evenly does the work of DeepSeek V3.2 lie over the fields of the memory? A program test of what ends.py needs. CALCULATED, NEVER BUILT.
Each matrix of V3.2 (sizes from its config) is laid over all fields. A field reads one piece at a time: one bit from each of its circuits. A step ends when its last field is done.
Experts are drawn as they were seen to be called on R1 (fewer.py), 16 in a pass: 8 for each of two words. Not measured on V3.2."""
import random,math,json,sys
import ten as T, endgame as E, ends as N, fewer as FW_, inflash as I
from concurrent.futures import ProcessPoolExecutor
H=I.HID; e2=(0,1)
SEEN=dict(order=.970,dead=.936,chance=.638)      # what this program found for the plain end (checked when it runs); ends.py prints them
def steps(A=5.,X=3.47,G=8.):
    """what is read in one layer, step by step, in bits: lists of matrices that work at the same moment. A: bits of a weight that is always read, X: of an expert's (fewbits.py), G: of the small one that picks experts; 'x' marks a matrix of each called expert"""
    q,kv=I.QR,I.KR+I.KP; hd=I.HD
    att=[[H*q*A,H*(I.KR+64)*A],[q*hd*(128+64)*A],[hd*I.VH*H*A]]          # down; query up; out. What makes keys and values from the short form is read while attending, in the step of the query
    att[1].append(I.KR*hd*(128+I.VH)*A); ind=[q*I.IDX[0]*I.IDX[1]*A,H*I.IDX[1]*A]; att[1]+=ind
    moe=[[H*256*G],[('x',I.FF*H*X)]*2+[I.FF*H*A]*2,[('x',I.FF*H*X),I.FF*H*A]]; dense=[[I.DF*H*A]*2,[I.DF*H*A]]
    return att,moe,dense
def run(z):
    """-> reading time if perfectly even / time of the slowest field, over `n` passes"""
    way,F,g,seed,n,bad=z; r=random.Random(seed); att,moe,dense=steps(); code=E.CODE; ideal=real=0.; worst=1.
    import array
    def step(ms,ex,lay):
        """load of every field, as steps in a running sum"""
        d=[0]*(F+1); base=0; tot=0.
        for m in ms:
            if isinstance(m,tuple): todo=[(m[1],('e',lay,x)) for x in ex]
            else: todo=[(m,('a',lay))]
            for bits,_ in todo:
                p=bits*code/g; tot+=p; q=int(p//F); rest=int(math.ceil(p-q*F)); base+=q
                if way=='laid out':                    # the next matrix begins where the one before it ended; experts begin anywhere
                    s=r.randrange(F) if _[0]=='e' else step.at; e=s+rest
                    if _[0]!='e': step.at=e%F
                    d[s]+=1
                    if e<=F: d[e]-=1
                    else: d[0]+=1; d[e-F]-=1
                elif way=='by chance': pass
        if way=='by chance':                          # each piece in any field: about a normal spread around the mean
            mean=tot/F; top=mean+math.sqrt(mean)*peak(F,r) if mean>30 else pois(mean,F,r); return tot,top
        c=top=0
        if bad:                                       # a piece whose line is dead is read from a spare line, one read more
            for i in range(F):
                c+=d[i]; v=base+c; 
                if r.random()<bad*v: v+=1+(r.random()<bad*v/2)
                if v>top: top=v
        else:
            for i in range(F):
                c+=d[i]
                if c>top: top=c
            top+=base
        return tot,top
    step.at=0
    for _ in range(n):
        for lay in range(I.LAY):
            sk=[r.lognormvariate(0,FW_.SK[1]) for _ in range(256)]; ex=set()
            for w in range(2):
                left=list(range(256)); w_=sk[:]
                for k in range(8):
                    j=r.choices(range(len(left)),w_)[0]; ex.add(left.pop(j)); w_.pop(j)
            for ms in att+(dense if lay<I.DENSE else moe):
                a,b=step(ms,ex,lay); ideal+=a/F; real+=b; worst=min(worst,a/F/b)
    return ideal,real,worst
def peak(F,r):
    """largest of F normal numbers"""
    u=r.random()**(1/F); lo,hi=0,9
    for _ in range(40):
        m=(lo+hi)/2; lo,hi=(m,hi) if .5*(1+math.erf(m/math.sqrt(2)))<u else (lo,m)
    return lo
def pois(mean,F,r):
    u=r.random()**(1/F); p=c=math.exp(-mean); k=0
    while c<u and k<500: k+=1; p*=mean/k; c+=p
    return k
def need(e):
    """fields, circuits that read together in one, share of them that must be at work in the time set aside for the weights"""
    f=N.floating(e); k=f['k']; g=64
    return int(f['fields']),k/g,f['used']
if __name__=='__main__':
    jobs=[]; 
    for e in e2:
        F,g,u=need(e); print(('good','plain')[e],'fields',F,'circuits at work together in a field',round(g,1),'needed',round(u,3))
        for way,bad in (('laid out',0.),('laid out',.01),('by chance',0.)):
            for s in range(3): jobs.append((e,(way,F,g,s,1,bad)))
    with ProcessPoolExecutor(8) as p: out=list(p.map(run,[j[1] for j in jobs]))
    d={}
    for (e,z),o in zip(jobs,out): d.setdefault((e,z[0],z[5]),[]).append(o)
    for k,v in d.items(): print(('good','plain')[k[0]],k[1],'dead pieces',k[2],'even:',[round(i/r,3) for i,r,_ in v],'worst step',round(min(x[2] for x in v),2))
    for n,k in (('order',(1,'laid out',0.)),('dead',(1,'laid out',.01)),('chance',(1,'by chance',0.))): assert abs(sum(i/r for i,r,_ in d[k])/3-SEEN[n])<.006,(n,d[k])
