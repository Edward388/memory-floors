#!/usr/bin/env python3
"""Where the conversation lives: resistance cells of its own, flash chips that are sold with a small SRAM, or fast flash chips. And the way from today's plain case to $40. V3.2, 250 words. CALCULATED, NEVER BUILT. (good end, plain end)
Floor term: circuits for speed, here places a second and not bytes a second."""
import math
import ten as T
E=T.E; Q=T.Q; e2=(0,1); W=250.; LAY=61; KEEP=2048
HIT=(.914,.849)          # S: V3.2, rows used in the last 10 steps are kept: average and worst layer (arXiv 2612.14543, LongBench)
SRAM=(.254,.254)         # um2 a bit: cell 0.127 (S, 28 nm), twice for the rest E
CHIP={ # planes that read by themselves, s a read, GB as 1 bit, $ to make, erase cycles as 1 bit. K/E; ordinary: 1 Tb with 3 bits at $0.032 a GB (ours, from a maker's purchases)
 'ordinary flash, used as 1 bit':dict(pl=(6,4),t=(25e-6,40e-6),gb=42.,c=(128*.032,128*.04),cyc=(1e5,3e4)),
 'fast flash, 128 Gb':dict(pl=(16,16),t=(4e-6,5e-6),gb=16.,c=(16*.106*1.5,16*.158*1.5),cyc=(1e5,3e4))}
SHARE_WAIT=.2            # E: part of a layer's time that may be lost to waiting
SLOT=1/W/LAY             # s for one layer, without guessing ahead
def row(e): return 576*T.BYTE[e]
def hot(e):
    """rows kept in each layer, MB, mm2, $"""
    n=KEEP*(1+9*(1-HIT[e])); mb=n*row(e)*LAY/1e6; mm=mb*8e6*SRAM[e]*1e-6; return n,mb,mm,mm*E.BASE/E.WAF/.8
def chips(e,c,miss,window):
    """chips so that the last of `miss` scattered reads is back in `window` s, and the rate holds"""
    d=CHIP[c]
    for n in range(1,4000):
        m=miss/(n*d['pl'][e]); last=math.ceil(m+3*math.sqrt(m))*d['t'][e]
        if last<=window: return n,last
    return None,math.inf
def life(e,c,n,ctx):
    """years of writing each word once, without a pause, chips full of the conversation"""
    return n*CHIP[c]['gb']*1e9*CHIP[c]['cyc'][e]/(row(e)*LAY*W)/3.156e7
def flash(e,c,ctx=None,sram=True,window=None):
    ctx=ctx or T.CTX; a=T.chat(e,W,ctx); keys=T.part(e,a[0],a[2])['cost']; miss=min(KEEP,ctx)*((1-HIT[e]) if sram else 1.); w=window or SLOT*SHARE_WAIT; n,last=chips(e,c,miss,w)
    if n is None: return None
    n=max(n,math.ceil(a[1]/CHIP[c]['gb'])); n=max(n,math.ceil(5/life(e,c,1,ctx))); s=hot(e)[3] if sram else 0.; ch=n*(CHIP[c]['c'][e]+Q.WIRE[e]+T.M.TEST[e]*T.H.QUICK); return dict(cost=keys+s+ch,keys=keys,sram=s,chips=ch,n=n,last=last,life=life(e,c,n,ctx))
def cells(e,ctx=None):
    a=T.chat(e,W,ctx or T.CTX); x=T.part(e,a[0]+a[1],a[2]+a[3]); return dict(cost=x['cost'],rewrites=3.156e7*5*W/(ctx or T.CTX),W=x['W'])
# --- from today's plain case down
MOVE=[('Smaller cells: half the area',dict(cell=.5)),('Multipliers for weights of 4 bits, exact',dict(mm=.6)),('No package',dict(bare=True)),('2 bits in a cell',dict(bits=2))]
def whole(k,g): return T.cost(1,'once',good=tuple(g),**k)
def ladder(aim=40.):
    k,g,left,o={},[],[(n,'k',v) for n,v in MOVE]+[(n,'g',v) for n,v in T.GROUP.items() if n not in('Charge of a cell','A transistor in the base for each pillar','Smallest voltage a circuit can tell')],[(None,whole({},()))]
    while left and len(o)<12:
        t=[(whole({**k,**v} if a=='k' else k,g+list(v) if a=='g' else g),n,a,v) for n,a,v in left]; b=min(t,key=lambda z:z[0])
        if b[0]>=o[-1][1]-.05: break
        o.append((b[1],b[0])); left=[z for z in left if z[0]!=b[1]]
        if b[2]=='k': k={**k,**b[3]}
        else: g+=list(b[3])
    return o
def page():
    row_,head,END=T.F.row,T.F.head,T.F.END; d=T.d; c=[cells(e) for e in e2]; h=[hot(e) for e in e2]; a=[T.chat(e) for e in e2]; x=T.mach(1,'once'); f=x['circ']/(x['lines']+x['sense']+x['mult']+x['mend']); O,S_='ordinary flash, used as 1 bit','fast flash, 128 Gb'; W2=2*SLOT
    def line(n,c,s,w):
        v=[flash(e,c,None,s,w) for e in e2]; return row_(n,*(['no number of chips is fast enough']+['&ndash;']*4 if None in v else [d([z['cost'] for z in v]),d([z['sram'] for z in v]) if s else '&ndash;',' / '.join(str(z['n']) for z in v),' / '.join(f"{z['last']*1e6:.0f}" for z in v),' / '.join('over 100' if z['life']>100 else f"{z['life']:.0f}" for z in v)]))
    l=ladder(); k=next(i for i,z in enumerate(l) if z[1]<40); con=c[1]['cost']
    def size(ctx): v=[cells(e,ctx)['cost'] for e in e2]; w=[flash(e,S_,ctx,False,W2)['cost'] for e in e2]; t=[T.mach(e,'once')['cost']+v[e] for e in e2]; return [d(v),d(w),d(t)]
    return f"""<h3 id="talk">Where does the conversation live?</h3>
<p><b>In resistance cells of its own: {d([z['cost'] for z in c])} for 128K words. Flash with a small SRAM loses at 250 words a second.</b> So the whole memory is {d([T.cost(e,'once') for e in e2])}. Good / plain assumptions. Calculated, not built.</p>
<p><b>A correction that helps us.</b> We had charged the conversation by its share of the reads, $2.3 / $38. But most of its cost goes with the bits kept, and it keeps few. Now it has circuits of its own in the sum.</p>
<p><b>What it asks for,</b> DeepSeek V3.2, 250 words a second, 128K words:</p>
"""+head('Part','Kept, GB','Read, GB a second')+row_('Short keys, all looked at to pick 2,048 words',f'{a[0][0]:.1f}',f'{a[0][0]*W:.0f}, or {a[0][2]:.0f} when two words are guessed in one pass')+row_('The words picked, 8 / 16 bits a number',' / '.join(f'{z[1]:.1f}' for z in a),' / '.join(f'{row(e)*KEEP*LAY*W/1e9:.0f}' for e in e2))+row_('Written','&ndash;',' / '.join(f'{row(e)*LAY*W/1e9:.3f}' for e in e2))+END+f"""
<ul>
<li><b>Looking through the keys is most of it.</b> No flash chip sold gives 256 GB a second through its pins. So the keys stay in resistance cells in each design here.</li>
<li><b>For the rest, places count and not bytes.</b> 2,048 words in {LAY} layers, 250 times a second, are {KEEP*LAY*W/1e6:.0f} million scattered reads a second. One layer has {SLOT*1e6:.0f} millionths of a second.</li>
<li><b>Most words picked were picked a moment ago.</b> <a href="https://arxiv.org/abs/2612.14543">Others measured it on V3.2</a>: of the words picked, {HIT[0]*100:.1f}% on average and {HIT[1]*100:.1f}% in the worst layer had been used in the 10 steps before. We take these two as good and plain.</li>
<li><b>But the SRAM for them is not small:</b> {h[0][1]:.0f} / {h[1][1]:.0f} MB, {h[0][2]:.0f} / {h[1][2]:.0f} mm<sup>2</sup> at 28 nm, {d([z[3] for z in h])}. That alone costs more than all of it in resistance cells.</li>
</ul>
"""+head('Conversation in','Cost with the keys','Of it: SRAM','Flash chips','Last read back, millionths of a second','Years, writing without a pause')+row_('<b>Resistance cells</b>',f"<b>{d([z['cost'] for z in c])}</b>",'&ndash;','&ndash;','under 0.1','not known for reads; rewritten 300,000 times in 5 years, one sold chip allows 1 million')+line('Ordinary flash and SRAM, waiting a fifth of the time',O,True,None)+line('The same, reads hidden by asking two layers ahead',O,True,W2)+line('Fast flash and SRAM, waiting a fifth of the time',S_,True,None)+line('The same, hidden',S_,True,W2)+line('Fast flash without SRAM, hidden',S_,False,W2)+END+f"""
<ul>
<li><b>One or two ordinary chips are not enough.</b> A read takes 25 / 40 millionths of a second as 1 bit, and a layer has {SLOT*1e6:.0f} in all. With several hundred reads in a layer, some always wait in line.</li>
<li><b>Hiding the wait costs answers.</b> To ask two layers ahead one must guess what will be picked. <a href="https://arxiv.org/abs/2612.09588">Without new training</a> one model fell from 81.8% to 70.2% in a test of finding facts. With training it recovered. V3.2 was not trained for it.</li>
<li><b>Writing is no problem.</b> The flash lasts five years or more in each row; where wear decides, we added chips. Filling in long new texts all day would add to it and is not counted.</li>
<li>At 20 words a second a layer has {1/20/LAY*1e6:.0f} millionths of a second. There flash looks better; we have not worked it out.</li>
</ul>
<p><b>By length:</b></p>
"""+head('Words','Resistance cells','Fast flash, no SRAM, hidden','Whole memory with resistance cells')+'\n'.join(row_(n,*size(q)) for n,q in (('32K',32768),('128K',131072),('1M',1048576)))+END+f"""
<p>V3.2 is made for 160K words at most, so the last row is a calculation and not a promise of good answers. There flash would win in the plain case, if the wait can be hidden. At 32K words the cells are rewritten 1.2 million times in 5 years, a little over what that sold chip allows, so a fifth more cells are needed; that is not in the cost.</p>
<h3 id="down">From ${l[0][1]:.0f} to $40, with plain assumptions</h3>
<p><a href="#solved">Which of these are solved by drawing, and which must be measured, is told below.</a></p>
<p><b>If the conversation were free, ${x['cost']:.0f} would be left.</b> It is: line ends ${x['lines']*f:.0f}, multipliers and the wires between chips ${x['mult']*f:.0f}, sensing and mending ${(x['sense']+x['mend'])*f:.0f}, layers and base that circuits do not fill ${x['store']:.0f}, package, test and power chip ${x['shell']:.0f}. The conversation adds ${con:.0f}.</p>
"""+head('Step, the largest at the top; each keeps those above','Whole memory')+'\n'.join(row_('Today' if n is None else n,f'<b>${v:.0f}</b>' if i==k else f'${v:.0f}') for i,(n,v) in enumerate(l))+END+f"""
<p><b>{k} steps are needed to get under $40, and {next(i for i,z in enumerate(l) if z[1]<50)} to get under $50, our goal since January 1, 2027.</b> Most rows mean that one of our plain guesses must turn out to be our good one. None was measured for this design, so the plain case stays at ${l[0][1]:.0f}.</p>
"""
if __name__=='__main__':
    for e in e2:
        a=T.chat(e); print(('good','plain')[e],f'keys {a[0]:.2f} GB, rest {a[1]:.2f} GB; reads {a[2]:.0f} + {a[3]:.1f} GB/s (two words looked at, {T.STEP[e]} won); without guessing {a[0]*W:.0f} + {row(e)*KEEP*LAY*W/1e9:.1f}; writes {row(e)*LAY*W/1e6:.1f} MB/s; places {KEEP*LAY*W/1e6:.1f} M/s, after SRAM {KEEP*LAY*W*(1-HIT[e])/1e6:.2f} M/s; layer {SLOT*1e6:.1f} us'); print('  hot rows, MB, mm2, $',hot(e))
        for ctx in (32768,131072,1048576):
            print('  ',ctx,'cells',cells(e,ctx)); 
            for c in CHIP:
                for s in (True,False):
                    for nm,w in (('shown',None),('hidden by 2 layers',2*SLOT)): x=flash(e,c,ctx,s,w); print('     ',c,'SRAM' if s else 'no SRAM',nm,None if x is None else {k:round(v,2) if k!='last' else f'{v*1e6:.0f} us' for k,v in x.items()})
    x=T.mach(1,'once'); u=E.BASE/E.WAF; f=x['circ']/(x['lines']+x['sense']+x['mult']+x['mend']); print('the $110:',{k:round(x[k]*f,1) for k in ('lines','mult','sense','mend')},'base not filled, and layers',x['store'],'shell',x['shell'],'all',x['cost']); print('down:',*ladder(),sep='\n  ')
