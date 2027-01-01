#!/usr/bin/env python3
"""Path 1: flash at $50 with plain and $30 with good assumptions, memory alone, V3.2, 20 words, five years. Tricks put on one at a time, then layers, bits and block size searched again without a package. CALCULATED, NEVER BUILT. (good end, plain end)
Floor terms: circuits for speed (layers on one charge), bits in a cell; the package is in no floor. No assumption is changed."""
import bits as B, bare as X
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
e2=(0,1); LAY=(64,80,96,112,128,160,200,260,332,430,500); CUTS=(1,2,4); AIM=(30.,50.)
PL=B.SAME+[(1,h,x,t) for h in B.BITS for x in B.BITS for t in (.05,.1,.2,.3,.5,.7) if h<x]+[(1,x,x,0.) for x in B.BITS[1:]]
STEPS=[('The best point, in packages',(),False),('no package',(),True),('bad chips found before they are put on',('good',),True),('8 layers on one charge',('good','layers'),True),('pass voltage 3.8 V',('good','layers','volt'),True)]
def one(a):
    """(cost, life, W) at both ends"""
    p,L,k,t,bare=a; o=[]
    for e in e2:
        u,v,i=X.flash(e,p,L,t,cut=k); o.append((sum((v if bare else u).values()),i['life'],i['W']))
    return a,o
def search(t,bare):
    with ProcessPoolExecutor(8,mp_context=get_context('fork')) as ex: return list(ex.map(one,[(p,L,k,t,bare) for p in PL for L in LAY for k in CUTS],chunksize=64))
def pick(g,e): return min((x for x in g if x[1][e][1]>=5),key=lambda x:x[1][e][0])
def both(g):
    """the one design that comes nearest to both aims, five years at both ends"""
    return min((x for x in g if min(y[1] for y in x[1])>=5),key=lambda x:max(x[1][e][0]/AIM[e] for e in e2))
f=lambda x:f'bits {x[0][0][0]}/{x[0][0][1]}/{x[0][0][2]} hot {x[0][0][3]:.0%}, {x[0][1]} layers, cut {x[0][2]}: '+' | '.join(f'${c:.1f} {l:.3g} y {w:.0f} W' for c,l,w in x[1])
BELIEVE={'no package':'our prices for the film and for pressing chips on it; 80 fast lines beside a bare chip','bad chips found before they are put on':'1 bad chip in 1,000 slips through, not 3 in 100 (good: 3 in 1,000)','8 layers on one charge':'the eighth read is as clean as a read alone, and harm goes with the number of charges','pass voltage 3.8 V':'cells of one bit read well at 3.8 V, and harm falls as on the line drawn through tests of other chips'}
d=lambda v:' / '.join(f'${x:.1f}' for x in v); y=lambda x:'over 100' if x>100 else f'{x:.1f}'
bits=lambda p:'1 bit' if p[0]==p[1]==p[2]==1 else f'{p[0]} / {p[1]} / {p[2]} bits'
def page():
    F=B.F; rows=[]; last=None; same=[one(((1,1.5,2,.3),96,1,t,b))[1] for n,t,b in STEPS]; again=[search(t,b) for n,t,b in STEPS]; z=[both(g) for g in again]
    for (n,t,b),s,w in zip(STEPS,same,z): rows.append(F.row('<b>'+n[0].upper()+n[1:]+'</b>',d([x[0] for x in s]),'' if last is None else f'${last-s[1][0]:.1f}',d([x[0] for x in w[1]])+f', {w[0][1]} layers',y(w[1][1][1]),BELIEVE.get(n,'1.5 bits in a cell, conversation in flash'))); last=s[1][0]
    g=again[-1]; p,o,w=pick(g,1),pick(g,0),z[-1]; one1=pick([x for x in g if bits(x[0][0])=='1 bit'],1); miss={k:pick(search(tuple(q for q in ('good','layers','volt') if q!=k),True),1)[1][1][0] for k in ('good','layers','volt')}
    return f'''<h3 id="goal50">Path 1, flash: $50 with plain assumptions, $30 with good ones</h3>
<p><b>Not reached. Our machine is at {d([x[0] for x in one(((1,1,1),160,1,(),False))[1]])} and the best point at {d([x[0] for x in same[0]])}. If everything below is confirmed, one design would cost {d([x[0] for x in w[1]])}.</b> Good / plain assumptions. Memory alone, DeepSeek V3.2, 20 words, at least 5 years of use. Calculated, not built. No assumption was changed to get there. Each row keeps the steps above it.</p>
'''+F.head('Step','96 layers, 1 / 1.5 / 2 bits','Saved, plain','Layers, bits and block size chosen again','Years, plain','What you must believe')+'\n'.join(rows)+F.END+f'''
<ul>
<li><b>The best point moves.</b> With reads that hurt less, more layers and more bits fit into five years. One design for both aims: {w[0][1]} layers, {bits(w[0][0])}, the {w[0][0][3]:.0%} of the experts read most at the second number. Smaller blocks never pay. They cost area in every cell, and wear is no longer what stops us.</li>
<li><b>It has no margin:</b> {w[1][1][1]:.1f} years with plain assumptions. The cheapest for the plain case alone is {d([p[1][1][0]])} ({p[0][1]} layers), and for the good case alone {d([o[1][0][0]])} ({o[0][1]} layers, {bits(o[0][0])}), but that one lasts {o[1][1][1]:.1f} years if the plain case is true.</li>
<li><b>If one step fails and the others hold,</b> the cheapest plain case is ${miss['good']:.1f} without better chip sorting, ${miss['layers']:.1f} without 8 layers on one charge, and ${miss['volt']:.1f} without 3.8 V. So sorting and the shared charge are both needed for $50. The voltage is not.</li>
<li><b>If a cell must stay at 1 bit,</b> the plain case stops at ${one1[1][1][0]:.1f}. Then $50 is out of reach. The speed and wear of 1.5 bits are still our estimates.</li>
<li><b>Leaving out the package saves just ${same[0][1][0]-same[1][1][0]:.1f}.</b> Most of the cost is cells. Good sorting matters more, because a bad chip on a film spoils its neighbours too.</li>
</ul>
'''
if __name__=='__main__':
    print('1. the same machine, one step after another')
    for n,t,b in STEPS: print(f'   {n}:',f(one(((1,1.5,2,.3),96,1,t,b))))
    print('2. searched again at each step: for the plain end, for the good end, and one design for both aims')
    for n,t,b in STEPS: g=search(t,b); print(f'   {n}\n      plain: {f(pick(g,1))}\n      good: {f(pick(g,0))}\n      both: {f(both(g))}')
    g1=[x for x in g if x[0][0][0]==x[0][0][1]==x[0][0][2]==1]; print('3. all tricks, 1 bit alone (no estimate for 1.5 or 2 bits needed), plain:',f(pick(g1,1)),'; good:',f(pick(g1,0)))
    g2=[x for x in g if 1.5 not in x[0][0][:3] and 2.5 not in x[0][0][:3]]; print('   all tricks, no half steps, plain:',f(pick(g2,1)))
    b=pick(g,1); u,v,i=X.flash(1,b[0][0],b[0][1],b[0][3],cut=b[0][2]); print('4. pieces of the best plain machine:',{k:round(z,1) for k,z in v.items()},i)
    for t in (('layers','volt'),('good','volt'),('good','layers')): print('   all but',set(('good','layers','volt'))-set(t),f(pick(search(t,True),1)))
