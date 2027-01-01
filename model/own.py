#!/usr/bin/env python3
"""Owning a big memory alone against sharing one: what one person pays for the whole machine over 5 years. CALCULATED, NEVER BUILT. (good end, plain end)
Floor term: bits held for each person (all of the weights if alone). Costs of making, not prices."""
import math,sys,json
import dc as X
e2=(0,1); MA=X.MA; YEAR=3.156e7; R=250; C=131072; N=(1,8,64,384,1024,4096)
WORDS=(10000,140000)          # a day, for each person: written, newly read. E, from the 3.2 million users of a coding assistant: 34 calls a day of 247 words (median) written; 14 read for each written as elsewhere here
DAY=8*3600.                   # s in which people are active, E
HOME=(.12,.30); CENTER=X.POWER    # $ a kWh, E: at home; in a data center with cooling
STAND=(.5,2.)                 # W, E: the small chip that waits for a person. Processors are off when nobody asks, on both sides
import subprocess,pathlib
MAIN=[dict(zip(('cost','W','n'),x)) for x in json.loads(subprocess.run([sys.executable,'-B','-c',"import ten as T,json; print(json.dumps([[T.cost(e,'once'),T.mach(e,'once',T.W0)['W']+T.part(e,sum(T.chat(e)[:2]),sum(T.chat(e)[2:]),'res')['W'],T.mach(e,'once',T.W0)['n']] for e in (0,1)]))"],cwd=pathlib.Path(__file__).parent,capture_output=True,text=True,check=True).stdout)]
for e,o in enumerate(MAIN): o['mem']=o['W']; o['mul']=X.ops(e,131072)*250.*X.I.PJ*1e-12; o['W']+=o['mul']+X.net(e,o['n'],1,250.)[0]        # multipliers and wires between chips; left out until January 1, 2027, though HBM's row had them
def slots(n,use=1):
    """people served at the same moment, so that fewer than 1 in 1,000 moments have more; each slot reads or writes R words a second"""
    m=n*use*sum(WORDS)/R/DAY
    if n==1: return 1,m
    k=0; q=math.exp(-m)
    while 1-q>1e-3: k+=1; q+=math.exp(k*math.log(m)-m-math.lgamma(k+1))      # in logs: exp(-m) alone is 0 for many people
    return max(1,min(n,k)),m
def person(side,e,n,use=1):
    k,_=slots(n,use); busy=n*use*sum(WORDS)/R/86400/k; kwh=(HOME if n==1 else CENTER)[e]
    X.Y=YEAR*min(1.,busy); X.FIVE=[busy*5*8766/1000*((HOME if n==1 else CENTER)[i]) for i in e2]; X.setup(); X.line.cache_clear(); best=None
    for kind,nd in ((('base','28'),('a','28'),('a','5')) if side=='ours' else (('hbm','28'),('hbm','5'))):
        o=X.at(kind,nd,e,R,k,C)
        if not o: continue
        if side=='ours' and n==1 and use==1:
            if kind!='base': continue
            o=MAIN[e]      # the machine of our main goal so that the page has one number for it
        idle=STAND[e]+(o['n']*36*MA.HI/141 if side=='hbm' else 0.); fl=0. if n==1 else n*X.D['kv']*(.032,.04)[e]*1.5; five=5*8766/1000*kwh
        z=dict(make=o['cost']+fl,run=o['W']*busy*five,rest=idle*(1-busy)*five,W=o['W'],idle=idle,k=k,busy=busy,name=kind+nd,n=o['n']); z['all']=z['make']+z['run']+z['rest']; z['off']=z['make']+z['run']+(z['rest'] if side=='ours' else STAND[e]*(1-busy)*five)      # HBM may be switched off and filled again from an SSD; the SSD is not counted
        if best is None or z['off']<best['off']: best=z
    return dict(best,**{x:best[x]/n for x in ('make','run','rest','all','off')})
two=lambda f:' / '.join(f(e) for e in e2); usd=lambda v:f'${v:,.0f}' if v>=9.95 else f'${v:.1f}' if v>=.95 else f'${v:.2f}'
def table(use=1):
    o=[]
    for s in ('ours','hbm'):
        for n in N:
            z=[person(s,e,n,use) for e in e2]; d=lambda k:two(lambda e:usd(z[e][k])); o.append(['Ours' if s=='ours' else 'HBM','alone' if n==1 else f'{n:,} share',two(lambda e:str(z[e]['k'])) if z[0]['k']!=z[1]['k'] else z[0]['k'],d('make'),d('run'),d('rest'),d('all'),'<b>'+d('off')+'</b>'])
    return X.T_(o,('Memory','People','Served at the same moment','Making, for each person','Electricity of working, 5 years','Electricity of waiting, 5 years','All','All, if HBM is switched off when nobody asks'))
def even(e,use=1):
    """how many people must share HBM before it costs each of them less than owning ours alone"""
    a=person('ours',e,1,use)['all']; return next((n for n in range(2,2000) if person('hbm',e,n,use)['off']<a),None)
GRID=sorted({round(2**(k/4)) for k in range(4,61)})      # 2 to 32,768 people in steps of a fifth
def turn(e,use=1,ours=None):
    """the smallest number of people on the grid from which HBM costs each person less; ours shared by as many, or by a fixed number"""
    f=person('ours',e,ours,use)['all'] if ours else None
    return next((n for n in GRID if n>=(ours or 2) and person('hbm',e,n,use)['off']<(f or person('ours',e,n,use)['all'])),None)
about=lambda n:'not up to 32,768' if n is None else f'about {float(f"{n:.2g}"):,.0f}'
def times():
    o=[]; x=lambda v:f'{v:.0f}' if v>=9.95 else f'{v:.1f}'
    for use,w in ((1,'Ordinary use'),(10,'Ten times the use')):
        r=[[person('hbm',e,n,use)['off']/person('ours',e,n,use)['all'] for e in e2] for n in N]; o.append([w]+[x(a)+' / '+x(b) for a,b in r]+[two(lambda e:about(turn(e,use)))])
    return X.T_(o,('How many times cheaper ours is, for each person','alone')+tuple(f'{n:,} share' for n in N[1:])+('HBM is cheaper from',))
def cross():
    o=[]
    for n in (1,64):
        a=[person('ours',e,n) for e in e2]; o.append(['alone' if n==1 else f'{n} share ours',two(lambda e:usd(a[e]['all']))]+[two(lambda e:usd(person('hbm',e,k)['off'])) for k in (384,1024,4096)]+[two(lambda e:f'{even(e)}' if n==1 else about(turn(e,1,n)))])
    return X.T_(o,('Ours','Ours, for each person','HBM, 384 share','HBM, 1,024 share','HBM, 4,096 share','HBM is cheaper when this many share it'))
RENT=2.99                     # $ an hour for one MI300X, the price the owner of this project paid (Dec 2026); 192 GB each (AMD data sheet), so V3.2 needs two
def hours(): return [[person('ours',e,1)['all']/(RENT*k) for e in e2] for k in (1,math.ceil(X.D['gb']/192))]
if __name__=='__main__':
    if sys.argv[1:]==['page']: print(json.dumps(dict(own=table(),heavy=table(10),times=times(),cross=cross(),hours=hours()))); sys.exit()
    print('hours of rent, one and two MI300X:',hours())
    for use in (1,10):
        print('use x%d: same number of people, HBM cheaper from'%use,[turn(e,use) for e in e2]); print('   against 64 who share ours',[turn(e,use,64) for e in e2])
        print('use x%d: HBM is cheaper for each when this many share:'%use,[even(e,use) for e in e2])
        h=person('hbm',0,384,use); print('HBM for each person when 384 share: %.1f GB'%(h['n']*36/384))
        for s in ('ours','hbm'):
            for n in N:
                for e in e2: z=person(s,e,n,use); print('use x%d'%use,s,n,e,' '.join(f'{k} {v:,.3g}' if isinstance(v,float) else f'{k} {v}' for k,v in z.items()))
