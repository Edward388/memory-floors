#!/usr/bin/env python3
"""The place for conversations when many people talk: what is large in it, and what helps. Ours (processor of 5 nm glued on) and HBM get the same help. CALCULATED, NEVER BUILT. (good end, plain end)
Floor term: bits that must be held for each person. 'People' = people being answered at the same moment; the others are at rest and were not counted before, on either side."""
import math,sys,json
import dc as X
e2=(0,1); Y=X.Y; Q=X.Q; T=X.T; MA=X.MA
# S: share of the time of an open conversation in which the model writes. 14.5%: TraceLab (43 developers), pauses cut at an hour; 13.7% median in Copilot (3.2 million users). 3.3%: TraceLab, all pauses
ACTIVE=(.145,.033)
# S: kept though nothing is written, because a tool runs. Good: Copilot, medians 2% tools to 13.7% writing. Plain: TraceLab 59.8 to 41.0, with the 4% of calls that take 85% of the time put to rest
HOLD=(1+2/13.7,1+.598/.41*.15)
TURN=(102.,10.)          # s of writing for one question. Good S: TraceLab mean; plain E: a chat of 500 words
SHARE=.14                # S: part of the words read that is the system prompt, Copilot, mean. E that it is the same for everybody, and that chats have as much
ROW8=640                 # bytes: 512 numbers of 8 bits and 64 of 16, as SnapMLA did on DeepSeek V3.1
ROW4=1152/3.59           # QuantMLA's measured saving. Quality shown on four other models, not on V3.2
# ordinary flash: GB, $, erase cycles, GB/s read from one chip. 1 bit as in talk.py; 3 bits: E
KINDS={'3 bits':((128.,128*.032,3000,1.6),(128.,128*.04,1000,.8)),'1 bit':((42.,128*.032,1e5,3.6),(42.,128*.04,3e4,1.6))}
size=lambda c:c*61*(128+(X.CFG['row'] or 1152))/1e9*(1-X.CFG['share'])     # GB of one conversation
def idle(e,r,u,c,ask,fast=False):
    """open conversations in ordinary flash. fast: their words are already in fast flash beside the cells, which must hold all that are open"""
    import talk as K
    one=size(c); gb=u/ACTIVE[e]*one; new=u*r*(1+ask)*5*Y*one/c; rd=u/TURN[e]*one; best=None
    if fast:
        h=K.CHIP['fast flash, 128 Gb']; n=math.ceil(gb/h['gb']); return dict(cost=n*(h['c'][e]+Q.WIRE[e]+X.M.TEST[e]*X.H.QUICK),W=0.,n=n,bits='fast',wait=one*.17/900,rd=rd,gb=gb,worn=0)
    for k,v in KINDS.items():
        g,d,cyc,bw=v[e]; a=gb/g; b=new/(g*cyc); q=2*rd/bw; n=math.ceil(max(a,b,q)); o=dict(cost=n*(d+Q.WIRE[e]+X.M.TEST[e]*X.H.QUICK),W=rd*8e-3*(MA.CELL[e]+MA.WAY[e])+.005*n,n=n,bits=k,wait=one/min(n*bw/2,X.INTO[e]),rd=rd,gb=gb,worn=b/max(a,b,q))
        if best is None or o['cost']<best['cost']: best=o
    return best
base=dict(hold=HOLD)
STEPS=(('As before: just the people being answered',dict()),
 ('All open conversations in the fast memory',dict(hold=tuple(1/a for a in ACTIVE))),
 ('Those at rest in ordinary flash',dict(hold=HOLD,turn=TURN,idle=idle)),
 ('and one copy of the part that is the same',dict(hold=HOLD,turn=TURN,idle=idle,share=SHARE)),
 ('and 8 bits a number, not 16',dict(hold=HOLD,turn=TURN,idle=idle,share=SHARE,row=ROW8)),
 ('and just keys and lately used words in the fast memory',dict(hold=HOLD,turn=TURN,idle=idle,share=SHARE,row=ROW8,hot=True)),
 ('Not shown on this model: 4 bits',dict(hold=HOLD,turn=TURN,idle=idle,share=SHARE,row=ROW4)))
def hbm_hot(e,r,u,c,ask):
    """HBM with the same trick: keys and lately used words in HBM, the rest in fast flash that holds all open conversations"""
    import talk as K
    row=X.CFG['row'] or 1152; k=dict(X.CFG); keep=(128+hot_row(e,c,row))/(128+row); h=K.CHIP['fast flash, 128 Gb']; p=r/X.D['s'][e]; io=2*min(c,2048)*61*p*u*(1-K.HIT[e]); worn=io*5*Y/X.DIST[e]*X.BLOCK+u*r*(1+ask)*5*Y*size(c)*1e9/c
    gb=u/ACTIVE[e]*size(c); n=math.ceil(max(gb/h['gb'],io*h['t'][e]/h['pl'][e]/.6,worn/(h['gb']*1e9*h['cyc'][e]))); X.setup(**dict(k,hold=(k['hold'][0]*keep,k['hold'][1]*keep),idle=None)); o=min((X.at_('hbm',nd,e,r,u,c,ask) for nd in ('28','5')),key=lambda o:X.full(o,e)); X.setup(**k)
    return dict(o,cost=o['cost']+n*(h['c'][e]+Q.WIRE[e]+X.M.TEST[e]*X.H.QUICK),W=o['W']+io*4096*8*(MA.CELL[e]+MA.WAY[e])*1e-12)
hot_row=lambda e,c,row:row*min(1.,X.hotrows(e,c)/c)
def both(e,u,c,ask=0.,r=50):
    o=X.at('a','5',e,r,u,c,ask); hs=[X.at('hbm',n,e,r,u,c,ask) for n in ('28','5')]
    if X.CFG['hot']: hs.append(hbm_hot(e,r,u,c,ask))
    return o,hs
def first(e,c,ask,m,r=50):
    """from how many people ours is behind; both sides may take processors of 28 or 5 nm, whichever is better (until Dec 31, 2026 ours was held to 5 nm here)"""
    def behind(u):
        o,hs=both(e,u,c,ask); q=[o,X.at('a','28',e,r,u,c,ask)]; return max(X.METER[m](z,u*r,e) for z in q if z)<max(X.METER[m](h,u*r,e) for h in hs)
    return next((u for u in X.UU if behind(u)),None)
LAYERS=(8,12,16,24,32,64)
def layers():
    """plain end, 8 bits, conversations at rest in flash: what more layers of ferroelectric cells would do. Returns (layers, $ for a GB, cost of ours long, loses by ...)"""
    o=[]; old=T.LF
    for l in LAYERS:
        T.LF=(old[0],l); X.setup(**STEPS[4][1]); z=both(1,384,131072)[0]; g=X.model(384,1,131072,0)['kv']; o.append((l,z['conv']/g,z['cost'],[first(1,c,a,'money') for c,a,_ in X.SIT]))
    T.LF=old; X.setup(); return o
def run():
    R=[]
    for n,k in STEPS:
        X.setup(**k); v={}
        for c,ask,_ in X.SIT:
            for e in e2:
                o,hs=both(e,384,c,ask); h=min(hs,key=lambda h:h['cost']); v[f'{c} {ask:.0f} {e}']=dict(ours=o['cost'],conv=o['conv'],where=o['where'],W=o['W'],hbm=h['cost'],hW=min(x['W'] for x in hs),idle=o.get('idle'),life=o['life'],lose=[first(e,c,ask,m) for m in ('money','watt')])
        R.append((n,v))
    return R
def page():
    R=run(); d=lambda f:' / '.join(f(e) for e in e2); L=lambda v,c,a,i:d(lambda e:X.ppl(v[f'{c} {a:.0f} {e}']['lose'][i])); o=[]
    for (n,v),b in zip(R,(0,0,0,0,1,0,0)):
        n=f'<b>{n}</b>' if b else n; x=lambda c,k:d(lambda e:f"${v[f'{c} 0 {e}'][k]:,.0f}"); o.append([n,x(8192,'ours'),x(8192,'hbm'),x(131072,'ours'),x(131072,'hbm'),L(v,8192,0,0),L(v,131072,0,0)])
    s=X.T_(o,('384 people being answered, 50 words a second','Short talks, ours','Short talks, HBM','Long talks, ours','Long talks, HBM','Ours loses on cost, short','Ours loses on cost, long'),64)
    v,w=R[4][1],R[0][1]; t=X.T_([[n,L(w,c,a,0),L(v,c,a,0),L(w,c,a,1),L(v,c,a,1)] for c,a,n in X.SIT],('Use','Loses on cost, before','Now','Loses on electricity, before','Now'))
    X.setup(); p=[]
    for c in (8192,131072):
        for e in e2:
            g=X.model(384,e,c,0); q=X.parts(g,e,50,384,c)[2]; kv=g['kv']; wr=50*5*Y/c/X.EVEN; k=max(1.,wr/X.END['res'][e]); f=lambda kind,gb,r=1e-3:X.cells_(e,kind,gb,r)['cost']; z=(q[1]+q[2])*50/X.D['s'][e]; a,b=f('fer',kv),f('fer',kv,z); r1,r2=f('res',kv),f('res',kv*k); p.append([('Short' if c==8192 else 'Long')+' talks, '+('good','plain')[e],f'{kv:,.0f} GB',f'${a:,.0f}',f'${max(0,b-a):,.0f}',f'${r1:,.0f}',f'${r2-r1:,.0f}',f"${kv/36*(36*X.F.HBM+MA.STK[e]+X.H.LAY[e]):,.0f}"])
    u=X.T_(p,('384 people, the conversations alone','Held','Ferroelectric: holding','Ferroelectric: reading circuits','Resistance: holding','Resistance: more cells, so that writing lasts 5 years','The same in HBM'))
    y=layers(); z=X.T_([[l,f'${g:.2f}',f'${c:,.0f}',X.ppl(x[0]),X.ppl(x[1])] for l,g,c,x in y],('Layers, plain case','$ for 1 GB','Our machine, long talks, 384 people','Loses on cost, short','Loses on cost, long'))
    return dict(why=u,steps=s,when=t,layers=z)
if __name__=='__main__':
    if sys.argv[1:]==['page']: print(json.dumps(page())); sys.exit()
    R=run(); json.dump(R,open(sys.argv[1],'w')) if len(sys.argv)>1 else None
    for l,g,d,x in layers(): print(f'plain end, {l} layers of ferroelectric cells: ${g:.2f} a GB, long talks at 384 ${d:,.0f}, loses by',x)
    for n,v in R:
        print(n)
        for k,x in v.items():
            i=x['idle']; print('  ',k,f"ours ${x['ours']:,.0f} (conv {x['conv']:,.0f} {x['where']} life {x['life']:.1f}) W {x['W']:,.0f} | HBM ${x['hbm']:,.0f} W {x['hW']:,.0f} | loses $,W {x['lose']}",'' if not i else f"| idle ${i['cost']:,.0f} {i['bits']} n {i['n']} {i['gb']/1e3:.0f} TB wait {i['wait']*1e3:.0f} ms read {i['rd']:.0f} GB/s W {i['W']:.0f} worn {i['worn']:.2f}")
