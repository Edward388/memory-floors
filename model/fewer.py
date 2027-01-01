#!/usr/bin/env python3
"""Reading the weights less often: guessing ahead (speculative decoding) and sharing one read among users. CALCULATED, NEVER BUILT.
Two different numbers: tau = words for each full read (sets wear); speedup = how much faster in a real test, drafting time included (sets the speed the memory must have)."""
import io,contextlib,math
with contextlib.redirect_stdout(io.StringIO()): import ai4 as A
S=A.S; TEN=A.TEN; Y=A.Y; HBM=2.04; FH=1.2e12/36e9; FD=.0056e12/2e9          # full reads a second: an HBM3E stack 33, one 16 Gb DDR5 chip 2.8
KEEP=(3*86400.,86400.)                                                       # S: 2.7 times more writes was shown when data is kept 3 days; S2: 24 h at 85 C
def sc(w,L,b,vp,keep='minutes'): return [S.score('charge trap',w,keep,L,b,'wide',vp,1,'strong','leading',e) for e in (0,1)]
# name: scores, wiring, layers, bits, extra read life
W={'dense flash, 332 layers, 3 bits':(sc('series',332,3,1),'series',332,3,(1,1)),'C8, 332 layers, 1 bit':(sc('series',332,1,1),'series',332,1,(1,1)),'C8, 332 layers, 2 bits':(sc('series',332,2,1),'series',332,2,(1,1)),
 'C8, 332 layers, 1 bit, cut in 4':(sc('cut in 4',332,1,1),'series',83,1,(1,1)),
 'ladder flash, 128 layers, 1 bit':(sc('ladder',128,1,0,'native'),'ladder',128,1,(1,1)),'ladder flash, 332 layers, 1 bit':(sc('ladder',332,1,0,'native'),'ladder',332,1,(1,1)),'ladder flash, 332 layers, 2 bits':(sc('ladder',332,2,0,'native'),'ladder',332,2,(1,1))}
def gap(n,e,f):
    g,w,L,b,x=W[n]; ser=w=='series'; R=S.STO['charge trap']['R'][e]*{1:1,2:.7,3:.5}[b]*((S.VP2,1.)[e]*x[e] if ser else 1)
    return min(KEEP[e] if ser else S.STO['charge trap']['ret'][e],R/(f*(S.shakes(L) if ser else 1)))
def cyc(n,e): return (3000.,1000.)[e] if W[n][3]==3 else W[n][0][e]['E']
# model: weights GB, conversation GB, draft name, draft GB, draft conversation GB, tau, speedup, draft steps for each read; (good, plain)
M={'Qwen2.5 7B, 32K':(7.6,1.88,'Qwen2.5 1.5B',1.6,.94,(13.82,6.44),(6.61,3.26),(28,13)),                          # S tau: arXiv 2509.18344 t.1, greedy mean / T 0.6 CNN-DM. Short prompts. steps E = 2 tau
 'Llama 70B, 8K':(70,2.7,'EAGLE-3 head',1.6,.034,(5.88,4.88),(4.12,3.11),(8,8)),                                 # S arXiv 2503.01840 t.1: greedy mean / T 1 CNN-DM. head 3.15 GB in 16 bit; steps E
 'Llama 70B, 128K':(70,42.9,'Llama 8B',8,17.2,(10.91,6.08),(2.04,1.00),(15,15)),                                 # S arXiv 2511.22972 t.2-3, SpS rows: T 0 mean / T 1 MBPP
 'Llama 405B, 128K':(405,67.6,'Llama 8B',8,17.2,(14.58,9.19),(2.83,2.10),(25,25)),
 'DeepSeek 671B, 128K':(671,9.2,'its own MTP',14,.15,(1.90,1.85),(1.8,1.8),(1,1))}                              # S arXiv 2412.19437 p. 35: second word accepted 85-90%, 1.8 times faster
EX,REST,OV=20.4,16.6,(.332,.031)                                          # D: 58 layers x 256 experts x 44.0M = 654 GB, 8 read for a word = 20.4; rest of the 37 always read. overlap of the next word's experts: S 0.332 on a model with 8 of 256 (arXiv 2610.38981, table seen in a summary) / chance
def share(m,B,spec,e):                                                    # part of the weights read in one pass
    if not m.startswith('DeepSeek'): return 1.
    n=B*((2-OV[e]) if spec else 1); return (REST+EX*32*(1-(1-1/32)**n)+(.55*min(B,20) if spec else 0))/671
SK=(.65,1.05); NX=256            # D: spread of a lognormal giving the top 30% of experts 55 / 70% of the reads. S: DeepSeek-R1, one layer: 52-57% at 30 requests at once, about 70% at 360 (arXiv 2611.40668, fig. 4). The shape is E
def inv(p):
    a,b=-6.,6.
    for _ in range(50):
        m=(a+b)/2; a,b=(m,b) if .5*math.erfc(-m/2**.5)<p else (a,m)
    return a
ZQ=[inv((i+.5)/NX) for i in range(NX)]
def classes(m,e,P,B=1,spec=True,sk=None):
    """[(GB, full reads a second)]. DeepSeek: 16.6 GB is read in every pass, each expert only now and then. Other models read everything."""
    w=M[m][0]
    if not m.startswith('DeepSeek'): return [(w,P)]
    G=EX*32; q=[math.exp((SK[e] if sk is None else sk)*x) for x in ZQ]; t=sum(q); n=B*((2-OV[e]) if spec else 1); ex=32*(1-(1-1/32)**n)/32
    return [(REST+(.55 if spec else 0),P)]+[(G/NX,P*min(1.,ex*NX*x/t)) for x in q]
def lives(n,m,e,P,B=1,spec=True,more=1,sk=None):
    """years: swapped (each rewrite, due anyway, moves data to the least worn free block), fixed (data stays: the most-read block decides)"""
    c=[(g,1/gap(n,e,f/more)) for g,f in classes(m,e,P,B,spec,sk)]; E=cyc(n,e); return E/(sum(g*x for g,x in c)/sum(g for g,_ in c))/Y,E/max(x for _,x in c)/Y
def dram(r): return min((S.DDR[0]*max(1,r/FD),'DDR5'),(HBM*max(1,r/FH),'HBM'))
def hold(r,e,turn):                                                       # $/GB for data read r times a second and replaced every turn: DRAM or 1-bit flash
    q=W['C8, 332 layers, 1 bit'][0][e]; g=gap('C8, 332 layers, 1 bit',e,r); return min(dram(r),(q['cost']*max(1,r/q['f'],5*Y/min(turn,g)/q['E']),'1-bit flash'))
def ours(m,n,e,rate,B=1,spec=True):
    w,k,dn,dw,dk,tau,sp,K=M[m]; t,s=(tau[e],sp[e]) if spec else (1,1); a=share(m,B,spec,e); g=W[n][0][e]; P=rate/t; C=rate/s
    ww=w+(dw if spec and dn=='its own MTP' else 0); more=max(1,C*a/g['f']); life,fixed=lives(n,m,e,P,B,spec,more)
    cw=g['cost']*more*ww; ck,kin=hold(C,e,A.TURN[e]); cd=0; din=''
    if spec and dn!='its own MTP':
        r=P*K[e]/max(.1,1-s/t); x,din=dram(r); y,yin=hold(r,e,A.TURN[e]); cd=x*dw+y*dk*B; din+=' + '+yin
    elif spec: cd=ck*dk*B
    tot=cw+.01*w*S.DDR[0]+ck*k*B+cd; use=w+k*B
    return dict(all=tot/use,w=cw/use,k=ck*k*B/use,d=cd/use,more=more,life=life,fixed=fixed,kin=kin,din=din,reads=P*a*w/(rate*B),tot=tot)
def hbm(m,e,rate,B=1,spec=True):
    w,k,dn,dw,dk,tau,sp,K=M[m]; s=sp[e] if spec else 1; a=share(m,B,spec,e); held=w+k*B+((dw+dk*B) if spec else 0); need=rate/s*(a*w+k*B)
    return HBM*max(held,need/FH)/(w+k*B)
def best(f,*a): return min((f(*a,sp),sp) if f is hbm else (f(*a,sp)['all'],sp) for sp in (False,True))
def versus(m,n,e,rate,B=1):
    """each side guesses ahead only if that makes it cheaper; ours takes the cheapest choice that lasts 5 years, or the cheapest if none does"""
    c=[(ours(m,n,e,rate,B,sp),sp) for sp in (False,True)]; ok=[z for z in c if z[0]['life']>=5] or c; o,sp=min(ok,key=lambda z:z[0]['all']); h,hs=best(hbm,m,e,rate,B); return h/o['all'],o,sp,hs
def measured(rate=20):
    """Qwen with our own count: 7.58 (code, longest) / 2.68 (Shakespeare, long) words for each read, results/guess.csv. E: the speedup shrinks in the same proportion as the words"""
    m='Qwen2.5 7B, 32K'; x=list(M[m]); t=(7.58,2.68); x[6]=tuple(s*a/b for s,a,b in zip(x[6],t,x[5])); x[5]=t; x[7]=(15.6,15.9); M['Qwen, our count']=tuple(x)
    try: return [ours('Qwen, our count','C8, 332 layers, 1 bit',e,rate) for e in (0,1)]
    finally: del M['Qwen, our count']
def z(x): return '%.2g'%x if x<1 else '%.1f'%x if x<9.95 else f'{x:,.0f}'
def z2(x): return 'over 100' if x>100 else '%.0f'%x if x>=9.95 else '%.1f'%x if x>=1 else '%.2g'%x
def pr(v,f): return ' / '.join(f(x) for x in v)
def row(*c): return '<tr>'+''.join(f'<td>{x}</td>' for x in c)+'</tr>'
def head(*c): return '<div class="wide"><table>\n<tr>'+''.join(f'<th>{x}</th>' for x in c)+'</tr>\n'
END='\n</table></div>'
SHOWN={'C8 flash, 332 layers':'C8, 332 layers, 1 bit','C8, pass voltage 3.8 V (not tested)':'C8, 1 bit, pass voltage 3.8 V','Ladder flash, 128 layers':'ladder flash, 128 layers, 1 bit'}
def lowpass():
    import passv
    for k in ('C8, 1 bit, 0.3 V less','C8, 1 bit, pass voltage 3.8 V','C8, 1 bit, 0.4 V less (measured step)'): W[k]=passv.F.W[k]
def tables():
    """the tables of the page, made here so that page and calculation cannot differ"""
    lowpass(); n='C8, 332 layers, 1 bit'; T={}
    o={(m,sp):[ours(m,n,e,20,1,sp) for e in (0,1)] for m in M for sp in (False,True)}
    T['guess']=head('Model','Helper','Words for each read','GB of weights read for a word','Life in years, before','after','Times our line, before','after')+'\n'.join(row(m,M[m][2],pr(M[m][5],lambda x:'%.2f'%x if x<2 else '%.1f'%x),z(o[m,False][0]['reads'])+' before; '+pr([x['reads'] for x in o[m,True]],z)+' after',*[pr([x['life'] for x in o[m,sp]],z2) for sp in (False,True)],*[pr([x['all']/TEN for x in o[m,sp]],lambda x:'%.1f'%x) for sp in (False,True)]) for m in M)+END
    r=[]
    for m in ('Llama 70B, 8K','DeepSeek 671B, 128K'):
        for B in (1,8,32):
            v=[versus(m,n,e,20,B) for e in (0,1)]; h=best(hbm,m,0,20,B)[0]*(M[m][0]/B+M[m][1])
            r.append(row(m,B,pr([x[1]['reads'] for x in v],z),pr([x[1]['tot']/B for x in v],lambda x:'$'+z(x)),'$'+z(h),pr([x[1]['life'] for x in v],z2)))
    T['share']=head('Model','Users at once','GB of weights read for a word','Memory for each user, ours','with HBM','Life in years')+'\n'.join(r)+END
    T['rate']=head('Cells for the weights','Model','20 words a second','50','100')+'\n'.join(row(c,m,*[(lambda v:pr([x[0] for x in v],lambda x:'%.1f'%x)+' times; '+pr([x[1]['life'] for x in v],z2)+' years')([versus(m,k,e,r) for e in (0,1)]) for r in (20,50,100)]) for c,k in SHOWN.items() for m in M)+END
    T['fill']=head('Model','Weights and helper','One drive','Four drives')+'\n'.join(row(m,'%.0f GB'%(v[0]+v[3]),*[pr([(v[0]+v[3])/q for q in s],lambda x:'%.1f'%x if x<9.95 else '%.0f'%x)+' s' for s in ((14.8,7.45),(59.2,29.8))]) for m,v in M.items())+END
    C={'Dense flash, 3 bits':'dense flash, 332 layers, 3 bits','C8, 1 bit':n,'C8, 2 bits':'C8, 332 layers, 2 bits','C8, 1 bit, strings cut in 4':n+', cut in 4','C8, 1 bit, pass voltage 0.3 V lower':'C8, 1 bit, 0.3 V less','C8, 1 bit, pass voltage 3.8 V (not tested)':'C8, 1 bit, pass voltage 3.8 V','Ladder flash, 128 layers, 1 bit':'ladder flash, 128 layers, 1 bit','Ladder flash, 332 layers, 1 bit':'ladder flash, 332 layers, 1 bit','Ladder flash, 332 layers, 2 bits (32 layers have been made)':'ladder flash, 332 layers, 2 bits'}
    fl=lambda v:pr(v,lambda x:'%.1f'%x if x<9.95 else '%.0f'%x); nor=A.CELL['3D NOR, 32 layers, 1 bit, wide read'][0]
    T['cells']=head('Cells','Times our line','Full reads a second (20 needed)','Life at 20 full reads a second','Life with helper, Llama 70B, 8K')+'\n'.join(row(c,pr([W[k][0][e]['cost']/TEN for e in (0,1)],lambda x:'%.1f'%x),fl([W[k][0][e]['f'] for e in (0,1)]),pr([cyc(k,e)*gap(k,e,20)/Y for e in (0,1)],z2),pr([ours('Llama 70B, 8K',k,e,20)['life'] for e in (0,1)],z2)) for c,k in C.items())+'\n'+row('3D NOR, 32 layers, 1 bit (made)',pr([x['cost']/TEN for x in nor],lambda x:'%.1f'%x),fl([x['f'] for x in nor]),pr([A.life('3D NOR, 32 layers, 1 bit, wide read',e,20) for e in (0,1)],z2),'&ndash;')+END
    D='DeepSeek 671B, 128K'; r=[]
    for c,k in (('C8, today\'s pass voltage',n),('C8, pass voltage 0.3 V lower','C8, 1 bit, 0.3 V less'),('C8, pass voltage 3.8 V (not tested)','C8, 1 bit, pass voltage 3.8 V'),('C8, 2 bits','C8, 332 layers, 2 bits'),('Reserve: ladder flash, 332 layers, 2 bits (32 layers have been made)','ladder flash, 332 layers, 2 bits')):
        for B in (1,8,32): r.append(row(c,B,*[(lambda v:pr([x[1]['all']/TEN for x in v],lambda x:'%.1f'%x)+' times; '+pr([x[1]['life'] for x in v],z2)+' years')([versus(D,k,e,q,B) for e in (0,1)]) for q in (20,50,100)],'; '.join(pr([versus(D,k,e,q,1)[1]['fixed'] for e in (0,1)],z2) for q in (20,50)) if B==1 and c[0]=='C' else '&ndash;'))
    T['deep']=head('Cells for the weights','Users','20 words a second','50','100','Life if data stays in place, 20; 50 words')+'\n'.join(r)+END
    return T
if __name__=='__main__':
    p=lambda x,y,f='%.2f':f%x+'/'+f%y
    print('1. guessing ahead, one user, 20 words a second, weights in C8 332 layers 1 bit. good/plain. GB of weights read for each word; flash times; life; $/GB weights, conversation, draft, all; times a tenth of DDR5; times under HBM')
    for n in ('C8, 332 layers, 1 bit',):
        for m in M:
            for sp in (False,True):
                o=[ours(m,n,e,20,1,sp) for e in (0,1)]; h=[hbm(m,e,20,1,sp) for e in (0,1)]
                print(f'  {m} | {"with "+M[m][2] if sp else "plain"}: read {p(o[0]["reads"],o[1]["reads"],"%.1f")} GB; flash x{p(o[0]["more"],o[1]["more"])}; life {p(o[0]["life"],o[1]["life"],"%.2g")} y; {p(o[0]["w"],o[1]["w"],"%.3f")} + {p(o[0]["k"],o[1]["k"],"%.3f")} ({o[0]["kin"]}/{o[1]["kin"]}) + {p(o[0]["d"],o[1]["d"],"%.3f")} ({o[0]["din"]}/{o[1]["din"]}) = {p(o[0]["all"],o[1]["all"],"%.3f")} = {p(o[0]["all"]/TEN,o[1]["all"]/TEN,"%.1f")}; HBM {p(h[0],h[1])} -> {p(h[0]/o[0]["all"],h[1]/o[1]["all"],"%.1f")}x')
    print('\n2. draft reads: all, and those for words thrown away, GB for each word that is kept')
    for m,v in M.items(): print(f'  {m}: '+' | '.join(f'{v[7][e]*v[3]/v[5][e]:.2f} GB, wasted {max(0,(v[7][e]-v[5][e]+1)/v[7][e]):.0%}' for e in (0,1)) if v[2]!='its own MTP' else f'  {m}: wasted words 10% / 15%; experts read for a pair of words {8*(2-OV[0]):.1f}/{8*(2-OV[1]):.1f} of 256')
    print('\n3. users sharing one read, with the better of guessing or not on each side: life, $/GB over the line, times under HBM')
    for m in M:
        for B in (1,8,32):
            v=[versus(m,'C8, 332 layers, 1 bit',e,20,B) for e in (0,1)]; print(f'  {m}, {B:>2} users: share read {p(share(m,B,v[0][2],0),share(m,B,v[1][2],1),"%.2f")}; read per word {p(v[0][1]["reads"],v[1][1]["reads"])} GB; life {p(v[0][1]["life"],v[1][1]["life"],"%.2g")}; {p(v[0][1]["all"]/TEN,v[1][1]["all"]/TEN,"%.1f")}x the line; {p(v[0][0],v[1][0],"%.1f")}x under HBM; dollars for each user {p(v[0][1]["tot"]/B,v[1][1]["tot"]/B)} against HBM {p(*[best(hbm,m,e,20,B)[0]*(M[m][0]/B+M[m][1]) for e in (0,1)])}; conversation in {v[0][1]["kin"]}/{v[1][1]["kin"]}; guess {v[0][2]}/{v[1][2]}, HBM {v[0][3]}/{v[1][3]}')
    lowpass()
    print('\n4. words a second: times under HBM | life, years')
    for n in W:
        for m in M:
            print(f'  {n} | {m}: '+' ; '.join((lambda v:f'{r}: {p(v[0][0],v[1][0],"%.1f")}x, {p(v[0][1]["life"],v[1][1]["life"],"%.2g")} y, line x{p(v[0][1]["all"]/TEN,v[1][1]["all"]/TEN,"%.1f")}')([versus(m,n,e,r) for e in (0,1)]) for r in (20,50,100)))
    print('\n5. filling after power on, seconds: one SSD of 14.8 / 7.45 GB/s; four of them')
    for m,v in M.items():
        w=v[0]+v[3]; print(f'  {m}: {w:.0f} GB: {w/14.8:.1f}/{w/7.45:.1f}; {w/59.2:.1f}/{w/29.8:.1f}')

    print('\n6. the tables of the page')
    import re
    for k,v in tables().items(): print('--',k); print(re.sub('<[^>]+>','|',v).replace('||','|'))
