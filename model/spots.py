#!/usr/bin/env python3
"""Which spot wears out first, and does storing rarely read experts with 2 bits pay? DeepSeek 671B. CALCULATED, NEVER BUILT. (good end, plain end)"""
import math,heapq
import fewer as F
F.lowpass(); S=F.S; Y=F.Y; D='DeepSeek 671B, 128K'; TAU=F.M[D][5]; ONE='C8, 332 layers, 1 bit'; BASE='C8, 1 bit, 0.3 V less'; LOW='C8, 1 bit, pass voltage 3.8 V'; TWO='C8, 332 layers, 2 bits'
# cost of flash from Sandisk's wafers, fiscal 2025 (flashcost.py): $0.032 per GB sold, average of generations
WIDE=S.READ['wide']['a']         # E 1.1 / 1.5: area for many reading circuits
def real(b,e,wide=True): return S.paid(b,e,WIDE[e] if wide else 1)
def cost(b,e): return F.W[ONE if b==1 else TWO][0][e]['cost']   # good: newest 332 layers, our model; plain: what Sandisk really paid, if lower
def simulate(n,e,rate,blocks=600,spare=.02,scale=20.):
    """event by event, endurance cut by `scale`: share of the ideal swapped life that is reached"""
    cl=F.classes(D,e,rate/TAU[e]); tot=sum(g for g,_ in cl); ev=[]; worn=[]; i=0
    for g,f in cl:
        for _ in range(max(1,round(g/tot*blocks))): x=F.gap(n,e,f); heapq.heappush(ev,(x*(.5+.5*((i*.618)%1)),i,x)); worn.append(0); i+=1
    N=i; loc=list(range(N)); k=max(2,int(N*spare)); worn+=[0]*k; free=[(0,j) for j in range(N,N+k)]; E=F.cyc(n,e)/scale; ideal=E/(sum(1/x for _,_,x in ev)/(N+k))
    while True:
        t,i,g=heapq.heappop(ev); _,b=heapq.heappop(free); old=loc[i]; worn[b]+=1; loc[i]=b; heapq.heappush(free,(worn[old],old)); heapq.heappush(ev,(t+g,i,g))
        if worn[b]>=E: return t/ideal
def mix(e,rate,top,one,sk):
    """always-read part and the `top` most-read experts with 1 bit, the rest with 2. Blocks change between 1 and 2 bits at a rewrite, so all blocks share the wear."""
    cl=F.classes(D,e,rate/TAU[e],sk=sk); x=sorted(cl[1:],key=lambda z:-z[1]); c=round(top*len(x)); cells=u=0; L=[]
    for n,b,part in ((one,1,cl[:1]+x[:c]),(TWO,2,x[c:])):
        k=sum(g/b for g,_ in part); q=sum(g/b/(F.cyc(n,e)*F.gap(n,e,f)) for g,f in part); cells+=k; u+=q; L.append(k/q/Y if q else 1e9)
    return cells/u/Y,min(L),cells*cost(1,e)/sum(g for g,_ in cl)
def rest(e,rate): o=F.ours(D,LOW,e,rate); return o['k']+o['d']+.01*671*S.DDR[0]/680.2
def least(e,rate,one,sk):        # smallest 1-bit share that lasts 5 years
    for i in range(0,257):
        v=mix(e,rate,i/256,one,sk)
        if v[0]>=5: return i/256,v
    return None,mix(e,rate,1.,one,sk)
TB=332*4*4096*1.                 # E: one block: 332 layers, 4 groups of strings, pages of 4 KB, 1 bit
def moving(e,rate,n,stacks=3):
    """rewriting while reading: bytes a second rewritten, share of a plane's time, chance that an expert waits, size of the table"""
    P=rate/TAU[e]; cl=F.classes(D,e,P); pl=stacks*16*128; by=sum(g*1e9/F.gap(n,e,f) for g,f in cl); tp,te=(2e-4,4e-4)[e],(3e-3,1e-2)[e]
    b=by/4096/pl*(tp+te/(332*4)); tr=F.W[n][0][e]['first']; rd=sum(g*f for g,f in cl)*1e9/4096/pl*tr; nb=685e9*1.02/TB; return by,b,1-(1-b)**min(pl,44e6/4096),rd,nb,nb*8
if __name__=='__main__':
    p=lambda f:'/'.join(f(e) for e in (0,1))
    print('1. cost from real purchases, $ per GB: ordinary chip: '+', '.join(f'{b} bit {p(lambda e:"%.3f"%real(b,e,False))}' for b in (1,2,3))+' | with many reading circuits: '+', '.join(f'{b} bit {p(lambda e:"%.3f"%real(b,e))}' for b in (1,2))+' | our model: '+', '.join(f'{b} bit {p(lambda e:"%.3f"%F.W[n][0][e]["cost"])}' for b,n in ((1,ONE),(2,TWO)))+' | used: '+', '.join(f'{b} bit {p(lambda e:"%.3f"%cost(b,e))}' for b in (1,2)))
    print('2. life of the most-read spot: data stays | swapped')
    for c,n in (('today',ONE),('3.8 V',LOW),('2 bits',TWO)):
        for r in (20,50): v=[F.lives(n,D,e,r/TAU[e]) for e in (0,1)]; print(f'  {c}, {r}: {v[0][1]:.3g}/{v[1][1]:.3g} | {v[0][0]:.3g}/{v[1][0]:.3g}  gain x{v[0][0]/v[0][1]:.1f}/x{v[1][0]/v[1][1]:.1f}; simulated share of ideal at the plain end {simulate(n,1,r):.2f}')
    print('3. 1 bit for the most-read, 2 bits for the rest. plain end (and good). skew none = topics change so that no expert stays popular')
    for one,nm in ((ONE,'1-bit part at today\'s voltage'),(LOW,'1-bit part at 3.8 V, not tested')):
        for r in (20,50):
            for sk,sn in ((0.,'none'),(.65,'30% get 55%'),(1.05,'30% get 70%')):
                t,v=least(1,r,one,sk); w=v[2]+rest(1,r); print(f'  {nm}, {r} words, skew {sn}: '+(f'2 bits for {1-t:.0%} of the experts; life {v[0]:.1f} y (kept apart: {v[1]:.1f}); weights ${v[2]:.3f}, whole ${w:.3f} = x{w/F.TEN:.2f} the line' if t is not None else f'no share lasts 5 years; all in 1 bit {v[0]:.1f} y'))
    for e in (0,1): print(f'  {("good","plain")[e]}, all 1 bit: whole x{(cost(1,e)*685/680.2+rest(e,20))/F.TEN:.2f}; all 2 bits x{(cost(2,e)*685/680.2+rest(e,20))/F.TEN:.2f}, life {F.lives(TWO,D,e,20/TAU[e])[0]:.2g} y')
    print('4. moving data while reading, 3 stacks')
    for c,n in (('today',ONE),('3.8 V',LOW)):
        for r in (20,50): print(f'  {c}, {r}: '+' | '.join((lambda v:f'{v[0]/1e6:.0f} MB/s rewritten; a plane is busy writing {v[1]:.2%} of the time, reading {v[3]:.0%}; an expert meets a busy plane {v[2]:.0%}; {v[4]:,.0f} blocks, table {v[5]/1e6:.1f} MB')(moving(e,r,n)) for e in (0,1)))
