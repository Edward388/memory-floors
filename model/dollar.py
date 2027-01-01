#!/usr/bin/env python3
"""Path 2: $1 for the whole memory with package and test, solved backwards, for memories that are not flash. And the shell of a tag that costs four cents against ours. CALCULATED, NEVER BUILT. (good end, plain end)
V3.2, 303 GB, 20 words. Floor terms: area for a bit, circuits for speed; the shell is in no floor."""
import math
import bits as B, bare as X, speed as P, scale as C, v32 as V
CI,S,M,I,Q=B.CI,B.S,B.M,V.I,B.Q; e2=(0,1); K=X.K; J=P.J; FILMAIM,REST=.6,.4
# --- 1. a tag. cents
TAG05=dict(chip=2.,antenna=1.,placing=.27,**{'glue, work, test':.14,'thrown away':.3,'made into a label':1.})    # S: budget, upper limits, Pristauz, Oct 2005 (circuitsassembly.com); a line of $1 M, 10,000 an hour, 7,400 h a year, 5 years
TAGCHIP=300e6/29.2e9*100                 # D: cents, a PRICE: chip sales of Impinj in 2025 (press) over an analyst's estimate of its volume (ABI Research)
TAGFILM=.01/(4*1*.0254**2)               # D: $/m2 of the antenna: 1 cent for 4 x 1 inch
SOLAR=3099.037e6/17.5e9*550/2.7968       # D: $/m2 of a whole solar panel: cost of sales over watts sold (First Solar 2025 report, pages 72 and 64 of the file), 550 W, 2.7968 m2 (data sheet). Glass, frame, freight inside
# --- 2. one sheet and one processor. E: what is left when a job moves into the processor or onto the sheet
CTRL=(10.,20.); POWER=(.5,1.5)            # mm2 of 28 nm for the controller; $ of coils and switches that stay
mm=lambda a: a*I.FAB/(S.A*CI.YC)
def sheet(e,kind,apart=False):
    """the whole machine: one film, one bare processor (and bare flash chips). pieces"""
    w=V.work(e,20)
    if kind=='film':
        _,b,i=X.film(e); o={k:v for k,v in b.items() if k not in ('thrown away','controller','board, power','chips that take the bits off the film')}; pad=i['mm']; area=w+CTRL[e] if apart else max(w+CTRL[e],pad); o['processor']=mm(area); q=X.SHEETBAD[e]
        if apart: o['chips that take the bits off the film']=P.leave(e,J[e]['Rb'])[0]
    else:
        pl,L,t=kind; _,b,i=X.flash(e,pl,L,t); o={k:v for k,v in b.items() if k not in ('thrown away','controller','board, power')}; pad=i['n']*80*I.PHY[e]; area=w+CTRL[e]+pad; o['processor']=mm(area); o['processor put on the film']=X.BOND[e]; q=i['lost']
    o['test of the processor']=M.TEST[e]*X.LEFT[e]; o['coils and switches for power']=POWER[e]; o['thrown away']=(1/(1-q)-1)*sum(o.values()); return o,dict(area=area,pad=pad,work=w)
# --- 3. $1 backwards
NEED=dict(w=1,base=1,step=1,tft=1,end=1,sen=1)
def rest(e,k=1.):
    """the shell of a sheet, all of it k times cheaper"""
    return (X.BOND[e]+X.SHEETTEST[e]+B.H.CMOS[e]+B.H.POWER[e])/k
def roll(e,k,lab=K,kw=None,ks=None,bits=1,kr=None,kc=None):
    """crossing lines; every number k times better: line width, $ a m2, line end, film transistors, wires off the film. None if it cannot work"""
    f=dict(P.FAB[lab]); lm=f.pop('lmax'); ks=ks or k; f['w']=max(1.5e-8,f['w']/(kw or k)**.5)               # an area k times smaller, lines sqrt(k)
    f['base']=tuple(x/ks for x in f['base']); f['step']=tuple(x/ks for x in f['step']); f['tft']=tuple(x/k for x in f['tft']); f['end']=tuple(x/math.sqrt(k) for x in f['end']); f['sen']=tuple(x/math.sqrt(k) for x in f['sen'])
    j=dict(J[e]); j['N']/=bits; j['Rb']*=(2**bits-1)/bits
    r=[P.film(e,L=L,n=2**(h/2),job=j,**f) for L in range(1,lm+1) for h in range(8,44)]; r=[x for x in r if x]
    if not r: return None
    x=min(r,key=lambda x:x['cost']); lv=P.leave(e,J[e]['Rb'])[0]/(kc or k); cov=2*x['area']*X.BARRIER[e]/ks; rs=rest(e,kr or k)
    return dict(film=x['cost']+lv+cov,rest=rs,all=(x['cost']+lv+cov+rs)/(1-X.SHEETBAD[e]/k),x=x,f=f,lv=lv)
def times(fn,aim=1.):
    """how many times better everything must be, together"""
    lo,hi=1.,1e5
    for _ in range(50):
        m=math.sqrt(lo*hi); v=fn(m); lo,hi=(lo,m) if v is not None and v<=aim else (m,hi)
    return hi
# other kinds
def stack(e,k=1.,L=(128,64),p=(1e-6,3e-6),step=(2.,8.),hole=(20.,80.)):
    """many layers laid on glass and one deep hole through all. Nobody has shown the deep hole on glass. E: pitch of holes, $/m2 a layer, $/m2 for holes and base"""
    j=J[e]; a=j['N']/(1-P.LOST[e])*p[e]**2/k/L[e]; n=3000.; ends=j['N']/n*(P.FAB[K]['end'][e]*1e-6)**2*P.FAB[K]['tft'][e]/k/k; lv=P.leave(e,j['Rb'])[0]/k; return (a*(hole[e]+step[e]*L[e])/k+ends+lv+rest(e,k)+.05*P.FAB[K]['tft'][e]*a/k)/(1-X.SHEETBAD[e]/k)
def light(e,k=1.):
    """pressed dots on film, read by light: density of a pressed disc with one layer; cameras"""
    j=J[e]; a=j['N']/(25e9*8/.0087); film=a*(10.,SOLAR)[e]; cam=j['Rb']*(1.,4.)[e]*(5./(50e6*60*4),5./(50e6*30))[e]; return film/k+cam/k+rest(e,k),film,cam       # S: 25 GB on 87 cm2; E: a camera chip of $5 that gives 12 or 1.5 billion dots a second
def once(e): return C.options()[2]['end'][e]
METAL=84*816.; METALW=(9000.,17000.)     # S: weights in metal, 84 chips of 816 mm2 class (drawn for a model of this size by its maker, press); E: $ of a finished wafer
def metal(e): return METAL*METALW[e]/(S.A*.8)
def disc(e):
    g=303/25; drives=J[e]['fl']*8e9/2.3e9/ (1.,1.)[e]; return math.ceil(g)*2.1, math.ceil(J[e]['fl']/.07)     # S: $2.1 a disc at 10,000 (press, 2007); a 16x drive gives about 70 MB/s
def made(e,cents): return C.DEV[e]/cents
m2=lambda v,f='{:,.1f}':' / '.join('$'+(f.format(x) if x<100 else f'{x:,.0f}') for x in v)
n3=lambda x:f'{x:,.1f}' if x<10 else f'{x:,.0f}'
def page_shell():
    """a tag against ours; pieces by amount and by number; one sheet and one processor"""
    F=B.F; fl=[X.flash(e,*X.PLANS['160']) for e in e2]; fi=[X.film(e) for e in e2]; g=lambda k:[x[1][k] for x in fl]; num=[x[2]['n']+x[2]['spare'] for x in fl]; T=TAG05
    SH=[sum(x[1].values())-x[1]['cells']-x[1]['reading circuits'] for x in fl]
    tag=[('Chip',f'2 cents at most; about {TAGCHIP:.0f} cent today, a price',m2([(fl[e][1]['cells']+fl[e][1]['reading circuits'])/num[e] for e in e2])+' each','Size. Ours is {:.0f} / {:.0f} mm<sup>2</sup>; one chip for tags is <a href="https://nxp.com/docs/en/data-sheet/SL3S1005.pdf">0.53 x 0.51 mm</a>'.format(*[x[2]['die'] for x in fl])),
     ('Film with lines',f'1 cent, ${TAGFILM:.1f} a m<sup>2</sup>','$150 / $400 a m<sup>2</sup>','Number of lines. A tag needs an antenna with 2 ends. We need about 180 fine lines a chip, in two layers'),
     ('Putting the chip on','0.27 cents, 10,000 an hour','5 / 20 cents, '+f'{X.BOND[0]/.0027:.0f} / {X.BOND[1]/.0027:.0f} times','Number of lines: 2 pads can be placed roughly, 180 at 45 um cannot'),
     ('Glue, work, test','0.14 cents',f'{M.TEST[0]*X.LEFT[0]*100:.0f} / {M.TEST[1]*X.LEFT[1]*100:.0f} cents a chip for the test','Chip size: more cells to try. A tag is tried by radio in one moment'),
     ('Thrown away','0.3 cents, 2%',m2(g('thrown away')),'Each bad chip takes dearer neighbours with it'),
     ('Circuits for speed','none',m2(g('reading circuits'))+' for all','Speed: hundreds of GB a second, against some hundred thousand bits'),
     ('Power and heat','none: it lives on radio waves',m2([fl[e][1]['board, power']+fl[e][1]['cover, heat plate'] for e in e2])+' for all',f'Power: {fl[0][2]["W"]:.0f} / {fl[1][2]["W"]:.0f} W'),
     ('<b>All</b>','<b>under 5 cents with a label; about 4 cents today, a price</b>','<b>'+m2([sum(x[1].values()) for x in fl])+'</b>','')]
    kind=[('Cells','amount stored',g('cells'),'No. Less area for a bit is the one way'),('Circuits that read','speed',g('reading circuits'),'No. Fewer bits read for a word is the one way'),('Film','area of chips',g('film in place of a package'),'Little to win'),
     ('Putting chips on',f'number of chips, {num[0]} / {num[1]}',g('putting chips on'),'Half, with chips twice as large and 160 pins each; then a bad chip costs twice as much'),('Test','number of chips',g('test'),'The same'),
     ('Cover, heat plate','one a machine',g('cover, heat plate'),'Shared with the processor'),('Controller','one a machine',g('controller'),f'Into the processor: about {mm(CTRL[0]):.1f} / {mm(CTRL[1]):.1f} dollars of area'),('Board, power','one a machine',g('board, power'),'The film is the board. Coils and switches stay: $0.5 / $1.5')]
    sh=[('Pressed film, one processor',[sheet(e,'film') for e in e2],[None,None]),('Pressed film, small processor and cheap chips that take in the wires',[sheet(e,'film',True) for e in e2],1),('Flash, 160 layers',[sheet(e,((1,1,1),160,())) for e in e2],1),('Flash, best point',[sheet(e,((1,1.5,2,.3),96,())) for e in e2],1),('Flash, path 1 with all steps confirmed',[sheet(e,((1,1.5,2,.2),200,('good','layers','volt'))) for e in e2],1)]
    return f'''<h3 id="tag">Why does a radio tag cost four cents, and our shell dollars?</h3>
<p><b>Because a tag has two wires, no power supply, and almost nothing to store.</b> Most of our cost is the cells. The shell without a package is still ${SH[0]:.0f} / ${SH[1]:.0f}, and that is chips, test and power, not film. A radio tag is a chip on a film, as ours would be. The tag's pieces are a <a href="https://circuitsassembly.com/ca/2005-articles/11360-01-cent-rfid-chip-assembly.html">budget from 2005</a>, all upper limits set by a maker of the machines. We found no newer split. Ours: flash with 160 layers on film, calculated, good / plain.</p>
'''+F.head('Piece','Radio tag','Ours','What makes the difference')+'\n'.join(F.row(*r) for r in tag)+F.END+f'''
<p>The price of a tag's chip is worked out from sales of <a href="https://www.panabee.com/news/impinj-earnings-2025-annual">$300 million</a> and an analyst's estimate of <a href="https://www.abiresearch.com/market-research/insight/7787830-2025-was-a-difficult-year-for-uhf-rfid-chi">29.2 billion chips</a> in 2025. The price of a whole tag is from a <a href="https://www.rfidjournal.com/?p=187343">trade paper</a>. Number made matters as well: <a href="https://therainalliance.org/?p=51375">42.7 billion</a> such chips were shipped in 2025.</p>
<p><b>What grows with the amount, and what with the number of parts.</b> Our flash on film, 160 layers.</p>
'''+F.head('Piece','Grows with','Cost','Can it shrink?')+'\n'.join(F.row(a,b,m2(c),d) for a,b,c,d in kind)+F.END+'''
<p><b>A whole machine made of one film and one bare processor.</b> The controller moves into the processor, and the film is the board. This is the whole machine, not the memory alone. SSD, case and mains supply are left out.</p>
'''+F.head('Machine','Cost','Processor in it','Size of the processor, mm<sup>2</sup>')+'\n'.join(F.row(n,'<b>'+m2([sum(x[0].values()) for x in v])+'</b>',m2([x[0]['processor'] for x in v]),' / '.join(f'{x[1]["area"]:,.0f}' for x in v)) for n,v,_ in sh)+F.END+'''
<ul>
<li><b>For flash, it takes the whole machine from $60 / $96 to ${:.0f} / ${:.0f}.</b> The chips stay bare chips on the film, 8 / 13 of them.</li>
<li><b>For the pressed film, one processor works with good assumptions alone.</b> It needs one pad for each slow wire, 290,000 / 8 million. With plain assumptions that is 16,000 mm<sup>2</sup>, which is no longer one chip. Cheap chips of old silicon take in the wires for less.</li>
<li><b>Sizes of the controller and the cost of coils and switches</b> are our estimates.</li>
</ul>
'''.format(*[sum(x[0].values()) for x in sh[2][1]])
def page():
    F=B.F; fn=lambda lab:[(lambda m,e=e:(roll(e,m,lab=lab) or dict(all=9e9))['all']) for e in e2]; kr=[times(f) for f in fn(K)]; kd=[times(f) for f in fn('display plant, lines of 1.5 um')]; ks=[times(lambda m,e=e:stack(e,m)) for e in e2]; kl=[times(lambda m,e=e:light(e,m)[0]) for e in e2]
    a=[roll(e,1) for e in e2]; z=[roll(e,kr[e]*1.001) for e in e2]; gd=[roll(e,1,lab='display plant, lines of 1.5 um') for e in e2]; o=[once(e) for e in e2]; c2=lambda v,u='':' / '.join(n3(x)+u for x in v)
    need=[('Width of a line',[x['f']['w']*1e9 for x in a],[x['f']['w']*1e9 for x in z],' nm','rolls have pressed lines near 100 nm in laboratories, as far as we know; not a memory'),('Layers',[x['x']['L'] for x in a],[x['x']['L'] for x in z],'','2 to 4 in chips that were sold'),('Side of a line end',[x['f']['end'][e] for e,x in enumerate(a)],[x['f']['end'][e] for e,x in enumerate(z)],' um','about 7 on glass: a <a href="https://sid.org/Portals/sid/Files/SID-Digest/docs/82-1.pdf">display paper</a> puts the limit near 2,000 dots an inch, with 3 cells in a dot'),
     ('$ a m<sup>2</sup> for a layer',[x['f']['step'][e] for e,x in enumerate(a)],[x['f']['step'][e] for e,x in enumerate(z)],'',f'${SOLAR:.0f} for a whole solar panel with glass, frame and freight (<a href="https://s202.q4cdn.com/499595574/files/doc_financials/2025/ar/FSLR-2025-Annual-Report-web.pdf">2025 report</a>, our division)'),
     ('$ a m<sup>2</sup> of film transistors',[x['f']['tft'][e] for e,x in enumerate(a)],[x['f']['tft'][e] for e,x in enumerate(z)],'','no public split found'),('Wires off the film, $',[x['lv'] for x in a],[x['lv'] for x in z],'','film transistors at 10 MHz were shown on steel'),('Shell: bond, test, controller, board, $',[x['rest'] for x in a],[x['rest'] for x in z],'','a whole radio tag: $0.04, but 2 wires and no supply')]
    near=[('Pressed film with crossing lines',m2([x['all'] for x in a]),c2(kr),'Everything at once: area, line ends, wires off the film and the shell, each that many times cheaper','No wall of physics in the good case. In the plain case the lines hit 15 nm, where our formulas end'),
     ('One deep hole through 128 / 64 layers, on glass',m2([stack(e) for e in e2]),c2(ks),'The same, and a hole 1 / 3 um apart through all layers','<b>No known way to make it:</b> we found nobody who cut such a hole on glass. All its numbers are our guesses'),
     ('Written once, on a flash line',m2(o),c2(o),'Every dollar, cells and shell','<b>Under its own floor:</b> with endless layers flash would still cost $5.4 / $7.1. So it takes a smaller cell or a cheaper layer, not more layers'),
     ('Crossing lines from a display plant',m2([x['all'] for x in gd]),c2(kd),'Everything at once','Lines of 1.5 um are too wide'),
     ('Pressed dots read by light',m2([light(e)[0] for e in e2]),c2(kl),'Cameras. The film itself is $1.2 / $4.3','Speed: each bit must cross a camera'),
     ('Discs that are sold','$27 (a price) and 4,600 / 5,100 drives','&ndash;','Drives','Speed'),('Weights in metal on chips',m2([metal(e) for e in e2]),c2([metal(e) for e in e2]),'Area: one layer','A chip for each part of the model')]
    return f'''<h3 id="dollar">Path 2, not flash: $1 with package and test</h3>
<p><b>Not reached, and not near. The closest is the pressed film: {m2([x['all'] for x in a])} today on paper (a range from a theory, not a design).</b> We start from $1 and work back: $0.6 for the film, what reads it and the wires off it, and $0.4 for the rest. Memory alone, DeepSeek V3.2, 20 words. Calculated, good / plain.</p>
'''+F.head('Kind','Now, on paper','Times everything must improve','What must improve','What stops it')+'\n'.join(F.row('<b>'+r[0]+'</b>' if i<3 else r[0],*r[1:]) for i,r in enumerate(near))+F.END+f'''
<p><b>What the pressed film needs for $1,</b> if all its numbers improve by the same factor, {c2(kr)} times.</p>
'''+F.head('Number','Now','For $1','Shown so far')+'\n'.join(F.row(n,c2(x,u),' / '.join((n3(v) if v>=.1 else f'{v:.2g}')+u for v in w),s) for n,x,w,u,s in need)+F.END+f'''
<ul>
<li><b>In one line each.</b> Film: every cost {n3(kr[0])} / {n3(kr[1])} times lower. Deep hole on glass: {n3(ks[0])} / {n3(ks[1])} times, and the hole itself. Written once: {o[0]:.0f} / {o[1]:.0f} times, which passes under the floor of flash.</li>
<li><b>Another split of the dollar changes little.</b> With good assumptions, $0.6 for the film takes {times(lambda m:(roll(0,m) or dict(film=9e9))['film'],.6):.1f} times and $0.4 for the rest {rest(0)/.4:.1f} times.</li>
<li><b>Thinner lines hardly help.</b> At 16 nm and not 100, with the rest as it is, the good case goes from ${roll(0,1)['film']:.1f} to ${roll(0,1,kw=40)['film']:.1f} for the film. Most of the cost is the wires that take the bits away, then the line ends.</li>
<li><b>Two bits in a cell change almost nothing,</b> for the same reason.</li>
<li><b>Number made:</b> the work of developing such a process, $0.5 / $2 billion by our estimate, is $5 / $20 in each of 100 million machines. For 10 cents it takes {made(0,.1)/1e9:.0f} / {made(1,.1)/1e9:.0f} billion machines. So $1 needs a process that other products have already paid for.</li>
</ul>
'''
if __name__=='__main__':
    two=lambda f,u='{:,.3g}': ' / '.join(u.format(f(e)) for e in e2)
    print(f'1. tag: budget of 2005 {sum(TAG05.values()):.2f} cents {TAG05}; chip today {TAGCHIP:.2f} cents (price); antenna ${TAGFILM:.1f} a m2; solar panel ${SOLAR:.1f} a m2')
    for n,(pl,L) in X.PLANS.items():
        v=[X.flash(e,pl,L) for e in e2]; print('   ours',n,{k:[round(x[1][k],2) for x in v] for k in v[0][1]},[x[2] for x in v]); print('      $ a mm2 of chip:',[round((x[1]['cells']+x[1]['reading circuits'])/((x[2]['n'])*x[2]['die']),4) for x in v],'a chip $',[round((x[1]['cells']+x[1]['reading circuits'])/(x[2]['n']+x[2]['spare']),2) for x in v])
    print('   bond of ours against tag',two(lambda e:X.BOND[e]/.0027),'film a m2',two(lambda e:X.FILM[e]/TAGFILM),'test a chip $',two(lambda e:M.TEST[e]*X.LEFT[e]))
    print('2. one sheet, one processor: whole machine')
    for n,k in (('film','film'),('film, wires into cheap chips','apart'),('160',((1,1,1),160,())),('best',((1,1.5,2,.3),96,())),('best, all tricks',((1,1.5,2,.2),200,('good','layers','volt')))):
        v=[sheet(e,'film',True) if k=='apart' else sheet(e,k) for e in e2]; print('  ',n,'$'+two(lambda e:sum(v[e][0].values())),{a:[round(x[0].get(a,0),2) for x in v] for a in v[1][0]},[{a:round(b) for a,b in x[1].items()} for x in v])
    print('3. rolls, everything k times better')
    for e in e2:
        b=roll(e,1); k=times(lambda m:(roll(e,m) or dict(all=9e9))['all']); z=roll(e,k*1.001); print('  ',('good','plain')[e],f'today ${b["all"]:.1f} (film {b["film"]:.2f} rest {b["rest"]:.2f}); k={k:.1f}: film {z["film"]:.2f}, rest {z["rest"]:.2f}, lines {z["f"]["w"]*1e9:.0f} nm, layers {z["x"]["L"]}, cells a line {z["x"]["n"]:.0f}, line end {z["f"]["end"][e]:.1f} um, $/m2 a layer {z["f"]["step"][e]:.2f}, base {z["f"]["base"][e]:.2f}, transistors ${z["f"]["tft"][e]:.1f} a m2, sensing {z["f"]["sen"][e]:.0f} um, area {z["x"]["area"]:.4f} m2, off the film {z["lv"]:.2f}, pieces {[round(c,3) for c in z["x"]["c"]]}')
        for bt in (1,2):
            kk=times(lambda m:(roll(e,m,bits=bt) or dict(all=9e9))['all']); print(f'      {bt} bits: {kk:.1f} times')
        # split the budget
        for fa in (.5,.6,.7,.8): 
            kf=times(lambda m:(lambda v:None if v is None else v['film'])(roll(e,m)),fa); print(f'      film ${fa}: {kf:.1f} times; rest ${1-fa:.1f}: {rest(e)/(1-fa):.1f} times')
        print('      walls: lines cannot go under 15 nm here; film alone with everything but the line width free is',[round(roll(e,1,kw=q)['film'],2) if roll(e,1,kw=q) else None for q in (1,2,4,9,16,40)],'for lines',[round(100/math.sqrt(q)) for q in (1,2,4,9,16,40)],'nm')
    print('   display plant',two(lambda e:times(lambda m:(roll(e,m,lab='display plant, lines of 1.5 um') or dict(all=9e9))['all'])),'times')
    print('   stack on glass: $',two(stack),'needs',two(lambda e:times(lambda m:stack(e,m))),'times')
    print('   read by light: $',two(lambda e:light(e)[0]),'film',two(lambda e:light(e)[1]),'cameras',two(lambda e:light(e)[2]),'needs',two(lambda e:times(lambda m:light(e,m)[0])),'times')
    print('   written once on a flash line: $',two(once),'; pieces',{k:[round(C.flashlike(e,(1,1,1),L,5)['o'][k],1) for e,L in zip(e2,C.best_layers())] for k in C.flashlike(0,(1,1,1),332)['o']},C.best_layers()); print('   metal $',two(metal),'; discs $, drives',[disc(e) for e in e2])
    print('   development of a new process, a machine: at 1e8',two(lambda e:C.DEV[e]/1e8),'; machines for 10 cents',two(lambda e:made(e,.1)),'; one roll line makes',two(lambda e:C.options()[4]['life'][e]),'machines, factory in each $',two(lambda e:C.ROLL[e]/C.options()[4]['life'][e]))
