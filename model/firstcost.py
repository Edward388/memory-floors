#!/usr/bin/env python3
"""The starting cost (design, masks, trials) shared by the number made; $10 a machine at 20 words a second without flash; from how many machines we beat HBM and DDR5; the cheapest chip that works. CALCULATED, NEVER BUILT. (good end, plain end)
Floor term: none. The floor has no starting cost; this is what stands on top of it."""
import endgame as E,fast as X,scale as C
R,D,F=E.R,E.D,E.F; e2=(0,1); AIM=10.; M6=1e6
AUD=.65                                         # E: US$ for an Australian dollar
WEEBIT=47.575e6*AUD                             # S2: research of a year, a company that brings one layer of resistance cells into other firms' plants (Weebit Nano, year to June 2026, summary of its report)
LOT=25
KEPLER=468e6                                   # S: all it says it raised (company page, Sept 2026). A ceiling for what has been spent, not the cost of changing a line, which is not public
# {piece: ((new memory), (flash, in a plant that exists), (new memory after every saving), how, source)}
PIECES=(
 ('Design',(3e6,48e6),(3e6,48e6),(1e6,10e6),'publish it; draw one small tile and copy it','<a href="https://anysilicon.com/news/how-much-does-asic-design-cost-in-2026-real-price-ranges-by-process-node/">$3 to 20 million</a> at 28 nm, an editor\'s estimate; about $48 million by <a href="https://siliconanalysts.com/market-data/nre-design-cost">another</a>'),
 ('Masks',(2*.8e6,4*1.5e6),(2*.8e6,4*1.5e6),(.8e6,2*1.5e6),'get it right in one or two sets, after trials on shared wafers','<a href="https://siliconanalysts.com/guide/foundry-engagement">$0.8 to 1.5 million</a> a set at 28 nm; 2 / 4 sets, our guess'),
 ('Trial wafers',(10*LOT*4440.,40*LOT*6000.),(10*LOT*2000.,40*LOT*2000.),(.1e6,1.5e6),'shared wafers for all but the last trials','10 / 40 lots of 25, our guess'),
 ('Getting the process right',(2*WEEBIT,6*WEEBIT),(10e6,150e6),(5e6,2*WEEBIT),'begin with a process that already sells resistance cells','one company spent <a href="https://www.investsmart.com.au/investment-tools/shares/asx-price-sensitive-announcements/asx-wbt/2567486">A$47.6 million</a> in a year on one layer; 2 / 6 such years, our guess'),
 ('Gear for package and test',(2e6,20e6),(5e6,50e6),(.5e6,5e6),'no package; the memory tests itself','our guess; nothing public found'))
def total(i): return [sum(p[i][e] for p in PIECES) for e in e2]
NEW,FLASH,LOW=1,2,3
def run20(e,**k): return E.new(e,20,**k)['cost']       # memory alone, each one after the starting cost is paid
def film(e): return X.film(e,20)['cost'],C.ROLL[e]+C.DEV[e]
def each(c,f,q): return c+f/q
def left(f,q): return AIM-f/q
NEED=(('our design today',{}),('lines of 100,000 to 1',dict(nl=1e5)),('and cells half as large',dict(nl=1e5,cell=(.006,.01))),('and a quarter as large, or 2 bits in those',dict(nl=1e5,cell=(.003,.005))),('and 256 layers, with a quarter of the circuit at a line end',dict(nl=1e5,cell=(.003,.005),lmax=256,drv=.25)))
def need(e,k):
    k=dict(k); k['cell']=k.get('cell',E.CELL)[e]; v=k.pop('drv',1.); o=E.DRV; E.DRV=tuple(x*v for x in o)
    try: return run20(e,**k)
    finally: E.DRV=o
def cross():
    """machines after which the sum spent is below the rival's. None: never"""
    h=[R.hbm(D,e,20)[0] for e in e2]; d=[R.ddr(D,e,20)[0] for e in e2]; fl=[X.flash(e,20)['cost'] for e in e2]; n=[run20(e) for e in e2]; w=lambda c,f,r:[f[e]/(r[e]-c[e]) if r[e]>c[e] else None for e in e2]; fm=[film(e) for e in e2]; fi=([x[0] for x in fm],[x[1] for x in fm])
    return [('Flash, starting cost as we guessed in one sum',X.DESIGN,w(fl,X.DESIGN,h),w(fl,X.DESIGN,d)),('Flash, starting cost by pieces',total(FLASH),w(fl,total(FLASH),h),w(fl,total(FLASH),d)),('New memory',total(NEW),w(n,total(NEW),h),w(n,total(NEW),d)),('New memory, every saving made',total(LOW),w(n,total(LOW),h),w(n,total(LOW),d)),('Pressed film, with its plant (from a theory)',fi[1],w(fi[0],fi[1],h),w(fi[0],fi[1],d))]
# S: Europractice 2026, 1 mm2 on shared wafers, standard price, EUR
IHP=6205+510; IHPF=2000; TS28=10609
m=lambda v:' / '.join(f'${x/1e6:,.0f}' if x>=9.5e6 else f'${x/1e6:.1f}' for x in v); n0=lambda v:' / '.join('never' if x is None else f'{round(x,-3):,.0f}' if x<1e6 else f'{x/1e6:.1f} million' for x in v); d=E.d
Q=((1e5,'100,000'),(1e6,'1 million'),(1e7,'10 million')); FS=(1e6,3e6,8e6,3e7,7e7,3e8)
def page():
    row,head,END=F.row,F.head,F.END; c=cross(); u=[run20(e) for e in e2]; fm=[film(e) for e in e2]
    return f'''<h3 id="firstcost">$10 a machine, with the starting cost shared</h3>
<p><b>Not reached.</b> The goal: not flash, 20 words a second, the memory alone, and $10 or less for each machine after design, masks and trials are shared among all machines. <b>Before any of that, our new memory costs {d(u)}</b> for each one. The pressed film costs $8.9 / $671, a range from a theory and not a design, but its plant and development add ${fm[0][1]/1e9:.2f} / {fm[1][1]/1e9:.1f} billion. Calculated, not built.</p>
<p><b>The starting cost in pieces,</b> in million $:</p>
'''+head('Piece','New memory','Flash, in a plant that exists','New memory, every saving made','How to save','Source').replace('<table>','<table style="min-width:60em">')+'\n'.join(row(p[0],m(p[1]),m(p[2]),m(p[3]),p[4],p[5]) for p in PIECES)+row('<b>Sum</b>',*['<b>'+m(total(i))+'</b>' for i in (1,2,3)],'','')+END+f'''
<ul>
<li><b>For flash we had guessed $50 / $300 million in one sum.</b> The pieces give {m(total(FLASH)).replace(' / ',' / $').replace('$$','$')} million. We keep the higher guess in the other tables. Both are guesses.</li>
<li><b>The largest piece is getting the process right.</b> Layers on top of each other are new; four have been shown. No public cost was found for that. So the savings count just if a maker's own cells can be stacked.</li>
<li><b>Older masks are cheaper but do not help.</b> A set at 65 nm costs $0.3 to 0.5 million and at 130 nm about $0.15 million. But on a 65 nm base each memory costs {d([E.new(e,20,node=(65/28)**2,base=E.PROC['65 to 180 nm'][0])['cost'] for e in e2])}.</li>
</ul>
<p><b>What may each memory still cost,</b> if all is to stay within $10? A dash means that the starting cost alone is over $10.</p>
'''+head('Starting cost',*[n+' made' for _,n in Q])+'\n'.join(row(f'${f/1e6:,.0f} million',*[f'${left(f,q):.1f}' if left(f,q)>0 else '&ndash;' for q,_ in Q]) for f in FS)+END+f'''
<ul>
<li><b>At 100,000 machines $10 asks for a starting cost under $1 million.</b> That pays for one set of masks at most.</li>
<li><b>At 10 million,</b> with every saving made, {m(total(LOW)).replace(' / ',' / $').replace('$$','$')} million leaves ${left(total(LOW)[0],1e7):.1f} / {left(total(LOW)[1],1e7):.1f} for each memory. Ours is {u[0]/left(total(LOW)[0],1e7):.1f} / {u[1]/left(total(LOW)[1],1e7):.0f} times over that. Number does not solve it; the cell must get better.</li>
</ul>
<p><b>How each memory could get there.</b> Each row adds to the one above. None of this is in our design, and none was measured for it.</p>
'''+head('With','Each memory, no starting cost')+'\n'.join(row(n[0].upper()+n[1:],d([need(e,k) for e in e2])) for n,k in NEED)+END+f'''
<p><b>From how many machines do we beat HBM and DDR5?</b> The memory alone at 20 words, all by making cost. Below that number ours is dearer.</p>
'''+head('Our memory','Starting cost, million $','Beats HBM from','Beats DDR5 from')+'\n'.join(row(a,m(f),n0(h),n0(x)) for a,f,h,x in c)+END+f'''
<p><b>A new plant, or one that exists and is changed?</b> Our starting cost above has no plant in it: we buy wafers. A memory with a plant of its own would add $11.3 billion, the cost of a new flash plant. Kepler, which makes another memory, says a 28 nm line was <a href="https://www.trendforce.com/news/2026/09/14/news-kepler-claims-hbm-alternative-without-euv-using-globalfoundries-28nm-fabs-2027-production/">changed in about eight months</a>. What that cost is not published. All the money it says it raised is $468 million, for everything it does, so we take that as a ceiling and not as the cost.</p>
'''+head('Added to each machine by',*[n+' made' for n in ('1 million','10 million','100 million')])+'\n'.join(row(a,*[f'${f/q:,.0f}' if f/q>=10 else f'${f/q:.1f}' for q in (1e6,1e7,1e8)]) for a,f in (('A new plant, $11.3 billion',C.FLASHFAB),('A changed line, $0.47 billion at most',KEPLER)))+END+f'''
<p>That is {C.FLASHFAB/KEPLER:.0f} times less at least. It assumes that one line can make them all.</p>
<p><b>The cheapest way to one chip that works.</b> Not mass production:</p>
'''+head('Step','Cost','What it shows','What it does not show')+'\n'.join(row(*r) for r in (
 ('Read a chip that is sold, flash or resistance','a chip and a board; no public price for a board with raw commands','whether reading wears it','our cells'),
 ('<b>A small chip of our own with resistance cells, 130 nm, 1 mm<sup>2</sup></b>',f'<b>&euro;{IHP+IHPF:,}</b> by the <a href="https://europractice-ic.com/schedules-prices-2026/">2026 price list</a> (IHP, shared wafers, cells on request); with board and package about $13,000 / $30,000, our guess, without wages','our reading circuit, the mending and the small tile, on real resistance cells','one layer, large cells; not the stack'),
 ('The base of our design, 28 nm, 1 mm<sup>2</sup>',f'&euro;{TS28:,} by the same list, no cells','circuits at the ends of lines, sensing, multipliers','any memory on top'),
 ('Layers of cells on that base','no price found; $2 / $20 million is our guess, in a research line','the stack itself','cost in numbers')))+END+'''
<p>So a real chip may cost about as much as a car. A real chip <i>of this design</i> is a hundred times dearer or more, because nobody we found sells the layers.</p>
'''
if __name__=='__main__':
    for i,n in ((1,'new'),(2,'flash'),(3,'new, saved')): print(n,[round(x/1e6,1) for x in total(i)])
    print('each, no starting cost: new',[round(run20(e),1) for e in e2],'film',[(round(film(e)[0],1),film(e)[1]/1e9) for e in e2])
    for f in FS: print(f'first {f/1e6:.0f} M: left',[round(left(f,q),2) for q,_ in Q])
    for q,n in Q: print(n,'each: new',[round(each(run20(e),total(1)[e],q)) for e in e2],'saved',[round(each(run20(e),total(3)[e],q)) for e in e2],'film',[round(each(*film(e),q)) for e in e2])
    for n,k in NEED: print(n,[round(need(e,k),1) for e in e2])
    for a,f,h,x in cross(): print(a,m(f),'| HBM',n0(h),'| DDR5',n0(x))
