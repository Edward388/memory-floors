#!/usr/bin/env python3
"""Does a wave run along lines that nobody can address? A circuit simulation, many rows at once.
Lines stand in a row. Each has capacitance C0 to the rest and CC to each neighbour, and a bleed resistor to ground.
One threshold film joins every line to one clock node, and the node is fed through one resistor for the whole row.
Film: works both ways. Off until the voltage across it passes its own threshold; then a drop VH and a resistance RON; off again when the current stops.
Clock: up (the next line fires and is read), then down (only the line that is up sees enough to fire the other way; it falls and pulls its neighbours down, so they are first at the next beat).
Right after it goes off its threshold is lower by DROP and comes back with time TREC.
Dead line: its film never fires, the metal is still there.
Nothing here is fitted to a measured film. What we put in is written in docs/wave_sim.md.
usage: wave.py check | one key=value ... | scan INDEX COUNT"""
import sys,itertools,json
import numpy as np
P=dict(g=.25,      # lift of a floating line when one neighbour moves by 1 V
 sig=.03,          # V, spread of thresholds from line to line
 jit=.01,          # V, spread from one firing to the next
 drop=.1,trec=30., # V, ns
 x=1.,             # time on, in bleed times
 vth=1.5,vh=.5,ron=10.,   # V, V, kohm
 c=.2,cb=.3,rs=30.,       # pF a line, pF clock node, kohm for the whole row
 top=0.,           # V, highest clock level against the mean threshold
 ton=100.,ramp=20.,gap=12.,neg=.75,   # ns on, ns for the last .6 V, ns between beats, V of the clock between beats
 dead=0.,asym=0.,  # share of dead lines; asym: the neighbour ahead gets (1+asym) of the lift, the one behind (1-asym)
 lines=100,rows=16,reps=4,dt=.1,seed=1)   # reps: the same lines again, with other small noise
def run(**k):
    p={**P,**k}; L,K,N=p['lines'],p['rows'],p['reps']; M=K*N; r=np.random.default_rng(p['seed']); dt=p['dt']
    cc=p['g']*p['c']; A=np.eye(L)*p['c']
    for i in range(L-1): A[i+1,i]-=cc*(1+p['asym']); A[i,i+1]-=cc*(1-p['asym'])     # row: the line that is lifted
    Q=np.linalg.inv(A).T; G=p['ton']/p['x'] and p['c']/(p['ton']/p['x'])             # mS (pF/ns)
    same=lambda a: np.repeat(a,N,0); th=same(p['vth']+p['sig']*r.standard_normal((K,L))); dead=same(r.random((K,L))<p['dead']); dead[:,0]=False; th[dead]=99.
    v=np.zeros((M,L)); b=np.zeros(M); on=np.zeros((M,L)); off=np.full((M,L),-1e9); t=0.; ron=p['ron']; top=p['vth']+p['top']
    beats=L; go_=np.ones(M,bool); path=[[] for _ in range(M)]; why=np.zeros(M,int)
    nr,no,ng=(int(round(q/dt)) for q in (p['ramp'],p['ton'],p['gap']))
    for n in range(beats):
        jt=th+p['jit']*r.standard_normal((M,L)); hit=np.zeros((M,L),bool); down=np.zeros((M,L),bool); two=np.zeros(M,bool)
        for s in range(no+ng):
            V=(top-.6*(p['vth']-p['vh'])*(1-min(1.,s/nr))) if s<no else -p['neg']
            d=b[:,None]-v; lim=jt-p['drop']*np.exp(-np.minimum((t-off)/p['trec'],50.))
            if n==0 and s<no: lim=lim.copy(); lim[:,0]=np.minimum(lim[:,0],.5); lim[:,1:]=99.   # the start contact fires the first line
            new=np.where((on==0)&(np.abs(d)>lim),np.sign(d),0.); on+=new; hit|=new>0; down|=new<0
            i=np.where(on!=0,(d-on*p['vh'])/ron,0.); stop=(on!=0)&(i*on<=1e-4); on[stop]=0.; off[stop]=t; i[stop]=0.
            v+=dt*((i-G*v)@Q); tot=i.sum(1); cond=np.abs(on).sum(1)/ron+1/p['rs']
            # the clock node is stiff: step it exactly with the lines held for dt
            goal=(V/p['rs']+((v+p['vh']*on)*np.abs(on)).sum(1)/ron)/cond; b=goal+(b-goal)*np.exp(-dt*cond/p['cb']); t+=dt
            if s==nr+int(20/dt): two=(on!=0).sum(1)>1
        for m in np.flatnonzero(go_):
            h=np.flatnonzero(hit[m]); last=path[m][-1] if path[m] else -1
            if len(h)==1 and h[0]>last: path[m].append(int(h[0]))      # a line that is jumped every time does no harm: it is jumped when we write, too
            else: go_[m]=False; why[m]=(0 if last>=L-3 else 1) if len(h)==0 else 2 if len(h)>1 else 3     # end or stopped, two at once, backward
        if not go_.any(): break
    use=[]; far=[]
    for k in range(K):
        q=path[k*N:k*N+N]; n=0
        while all(len(z)>n for z in q) and len({z[n] for z in q})==1: n+=1
        use.append(q[0][:n]); far.append(q[0][n-1] if n else -1)
    part=lambda T: float(np.mean([sum(x<T for x in u)/T for u in use]))        # lines we can use, of the first T
    return dict(through=float(np.mean([f>=L-3 for f in far])),far=float(np.median(far))+1,end=round(float(np.mean([all(x in u for x in np.flatnonzero(~dead[k*N])) for k,u in enumerate(use)])),4),**{f'use{T}':round(part(T),4) for T in (2,4,8,16,32,64,100) if T<=L},stop=int((why==1).sum()),two=int((why==2).sum()),back=int((why==3).sum()))
def go(k): return run(**k)
if __name__=='__main__':
    a=sys.argv[1:]
    if a[0]=='check':
        import time; t=time.time(); print([run(rows=1,reps=1,sig=0.,jit=0.,g=.35,x=1.5,top=-.05,neg=.45,lines=n) for n in (12,100)],round(time.time()-t,1),'s')
    if a[0]=='short':                                     # a wave cut short: every T lines a real switch starts it again
        from concurrent.futures import ProcessPoolExecutor
        clocks=[dict(x=x,top=t,neg=m,ramp=w) for x in (.75,1.,1.5,2.) for t in (-.3,-.2,-.1,-.05,0.,.05) for m in (.35,.4,.45,.5,.55,.6) for w in (20.,40.)]
        with ProcessPoolExecutor(int(a[1]) if len(a)>1 else 8) as p:
            for T,q,v,g,b,d in itertools.product((2,4,8,16),(.01,.02,.03),(1.5,3.),(.25,.35),(0.,.5),(0.,.05)):
                f=dict(lines=T,sig=q,jit=q/3,vth=v,g=g,asym=b,dead=d); o=list(p.map(go,[{**f,**c,'rows':8,'seed':1} for c in clocks],chunksize=4)); k_=f'use{T}'; j=max(range(len(o)),key=lambda i:(o[i][k_],-i))
                e=list(p.map(go,[{**f,**clocks[j],'rows':32,'seed':100+i} for i in range(8)])); m=lambda k: round(float(np.mean([z[k] for z in e])),4)
                print(json.dumps({**f,**clocks[j],'end':m('end'),'use':m(k_)}),flush=True)
        print('END'); sys.exit()
    if a[0]=='scan':                                      # the grid of docs/wave_sim.md. The clock is chosen on one set of rows and judged on other rows
        from concurrent.futures import ProcessPoolExecutor
        films=[dict(vth=v,g=g,asym=b,sig=q,jit=q/3,drop=d,dead=x) for v in (1.5,3.) for g in (.15,.25,.35,.45) for b in (0.,.5) for q in (.01,.02,.03,.05,.1) for d in (.1,.3) for x in (0.,.05)]
        i,n=int(a[1]),int(a[2]); clocks=[dict(x=x,top=t,neg=m,ramp=w) for x in (.75,1.,1.5,2.) for t in (-.3,-.2,-.1,-.05,0.,.05) for m in (.35,.4,.45,.5,.55,.6) for w in (20.,40.)]
        with ProcessPoolExecutor(int(a[3]) if len(a)>3 else 8) as p:
            for f in films[i::n]:
                q=list(p.map(go,[{**f,**c,'rows':6,'seed':1} for c in clocks])); b=max(range(len(q)),key=lambda j:(q[j]['through'],q[j]['use16'],-j))
                e=list(p.map(go,[{**f,**clocks[b],'rows':16,'seed':100+j} for j in range(8)])); k_=[k for k in e[0] if k[:3]=='use' or k=='through']
                print(json.dumps({**f,**clocks[b],'works':sum(z['through']==1 for z in q),**{k:round(float(np.mean([z[k] for z in e])),4) for k in k_},'far':float(np.median([z['far'] for z in e])),**{k:sum(z[k] for z in e) for k in ('stop','two','back')}}),flush=True)
        print('END'); sys.exit()
    if a[0]=='one': print(json.dumps(run(**{q.split('=')[0]:float(q.split('=')[1]) if '.' in q else int(q.split('=')[1]) for q in a[1:]})))
