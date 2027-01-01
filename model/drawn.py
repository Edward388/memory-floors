#!/usr/bin/env python3
"""The circuit that tells 0 from 1, drawn with two open sets of design rules. Plan: docs/sense.md section 3. DRAWN WITH RESEARCH RULES, NOT MEASURED; no plant's 28 or 14 nm. usage: drawn.py | drawn.py svg"""
import sys,math,json,pathlib
import sense as S
e2=(0,1); R=pathlib.Path(__file__).resolve().parent.parent
# nm. 45: FreePDK45 rule tables (eda.ncsu.edu/freepdk/freepdk45). 7: ASAP7 design rule manual r1p7. Names of the rules beside the numbers.
K={'45':dict(L=50,cpp=50+2*35+65,                # POLY.1, CONTACT.6, CONTACT.1
             act=90,acts=80,ext=55,tip=75,       # ACTIVE.1, ACTIVE.2, POLY.3, POLY.6
             well=55,con=65+2*5,con2act=90,      # ACTIVE.3, CONTACT.1+5, CONTACT.7 (contact on poly to active is the same distance)
             m1=130,m2=140,m1w=65,gap=1,sd=35+65+5,asp=80,fin=0,node='28'),
   '7':dict(L=20,cpp=54,                         # GATE.W.1, GATE.S.1
            act=27,acts=27,ext=4,tip=17,         # ACTIVE.W.1, ACTIVE.S.1, GCUT.ACTIVE.S.1, GCUT.W.1
            well=27,con=16,con2act=14,           # ACTIVE.WELL.S.4, LIG.W.1, LIG.SDT.S.8
            m1=36,m2=36,m1w=18,gap=2,sd=25,asp=92,fin=27,node='14')} # M1.W.1+M1.S.1, FIN.S.1, ACTIVE.S.2A. sd: active past the last gate
RIM=2*32+7                                       # nm of channel around one fin of ASAP7: height 32 and width 7
THICK=(1.,3.)                                    # um2 of the switch that stands 3 to 4 V: E, does not shrink
def devices(e,k,avt,rim,left=1.):
    """(name, kind, width in nm of channel, matched pair?) ; lengths are the least length"""
    d=K[k]; s=S.E.DV[e]*1e3/2/S.Z[e]; wl=S.PAIRS[e]*(avt*left/s)**2*1e6; small=4*d['L']; w=max(wl/d['L'],small); nm=S.PAIRS[e]
    return [('input pair','n',w,1),('latch pair n','n',w if nm==3 else small,1),('latch pair p','p',w if nm==3 else small,1),('reference pair','n',small,1),
            ('tail','n',2*small,0),('line clamp','n',small,0),('precharge and equal','p',small,0),('precharge and equal','p',small,0),('precharge and equal','p',small,0),('precharge and equal','p',small,0),('precharge and equal','p',small,0)]+\
           [('output latch','n',small,0)]*4+[('output latch','p',small,0)]*4
NETS={'n':7,'p':6}                               # signals that run along a row: both outputs, both inner nodes, clock, input or reference, supply
def build(e,k,avt,rim,H,left=1.):
    """rows of transistors whose active area is H nm high (or H fins); fingers placed in rows no wider than W. Returns the smallest (area, rows, width)"""
    d=K[k]; one=(H*RIM if rim else H*d['fin']) if d['fin'] else H; h=H*d['fin'] if d['fin'] else H; o=[]
    for n,t,w,m in devices(e,k,avt,rim,left):
        f=max(1,math.ceil(w/one-1e-9))
        if m: f=2*(f if f==1 else 2*math.ceil(f/2)); slots=f+2+1    # both of the pair, a dummy gate at each end, one gap to the next
        else: slots=f+d['gap']
        o.append((n,t,f,slots))
    best=None
    row=max(h+2*d['ext']+d['tip']+d['con']+max(0,d['con2act']-d['ext']),max(NETS.values())*d['m2'])
    for W in range(max(x[3] for x in o),sum(x[3] for x in o)+1):
        rows={}
        for t in 'np':
            free=[]
            for x in sorted((x for x in o if x[1]==t),key=lambda x:-x[3]):
                for r in free:
                    if r[0]>=x[3]: r[0]-=x[3]; r[1].append(x); break
                else: free.append([W-x[3],[x]])
            rows[t]=[r[1] for r in free]
        n=len(rows['n'])+len(rows['p']); wd=(W+1)*d['cpp']; ht=n*row+2*d['well']+2*d['well']
        if max(wd/ht,ht/wd)>5: continue
        if best is None or wd*ht<best[0]: best=(wd*ht,rows,W,row,h,ht)
    return best
def circuit(e,k,better=True,rim=True,left=1.):
    """um2 of the smallest drawing. better: with the smaller spread of the newer node"""
    d=K[k]; avt=S.AVT[d['node'] if better else '28'][e]; hs=range(2,13) if d['fin'] else range(90,1600,30)
    b=min((x for x in (build(e,k,avt,rim,H,left) for H in hs) if x),key=lambda x:x[0]); return b[0]/1e6,b
def sram(k):
    """um2 of a 6T cell with one size of pull-down fin, drawn with the same rules: two gate pitches high, four active stripes wide"""
    d=K[k]; a=d['act']; n=a if d['fin'] else 1.5*a; well=(13.5 if d['fin'] else d['well'])
    least=2*(d['acts']/2+n+2*well+a)+d['acts']; gate=2*(d['tip']/2+d['ext']+n+2*well+a+max(d['ext']+d['tip'],0)+0)+0
    return 2*d['cpp']*max(least,gate)/1e6
def rects(k,b):
    """the drawing as rectangles (layer, x0, y0, x1, y1, who) in nm"""
    d=K[k]; _,rows,W,row,h,ht=b; o=[]; y=d['well']; c=d['cpp']
    for t in 'np':
        y0=y-d['well']
        for line in rows[t]:
            x=c; base=y+d['ext']+d['tip']/2
            for n,_,f,slots in line:
                m=slots-f==3; g0=x+(c if m else 0)
                o.append(('active',g0-d['L']/2-d['sd'],base,g0+(f-1)*c+d['L']/2+d['sd'],base+h,n))
                for i in range(slots-1 if m else f): xx=x+i*c; o.append(('gate',xx-d['L']/2,y+d['tip']/2,xx+d['L']/2,base+h+d['ext'],n))
                for i in range(f+1): xx=g0-c/2+i*c; o.append(('metal 1',xx-d['m1w']/2,base,xx+d['m1w']/2,base+h,n))
                x+=slots*c
            for i in range(NETS[t]): yy=y+(i+.5)*row/NETS[t]; o.append(('metal 2',c/2,yy-d['m2']/4,(W+.5)*c,yy+d['m2']/4,'wire'))
            y+=row
        y+=d['well']; o.append(('well '+t,0,y0,(W+1)*c,y,'')); y+=d['well']
    return o
def check(k,b):
    """the rules that set the size hold for every pair of rectangles"""
    d=K[k]; o=rects(k,b); bad=[]
    gap={'active':(d['asp'],d['acts']),'gate':(d['cpp']-d['L'],d['tip']),'metal 1':(d['m1']-d['m1w'],d['m1']-d['m1w']),'metal 2':(0,d['m2']/2)}
    for l,(gx,gy) in gap.items():
        q=[r for r in o if r[0]==l]
        for i,a in enumerate(q):
            for z in q[i+1:]:
                dx=max(a[1],z[1])-min(a[3],z[3]); dy=max(a[2],z[2])-min(a[4],z[4])
                if dx<gx-1e-6 and dy<gy-1e-6: bad.append((l,round(dx,1),round(dy,1),a[5],z[5]))
    return bad
PUB={'45':.346,'28':.127,'14':(.0588,.070),'7':.027}      # um2 of published 6T cells: Intel 45 and 14 nm, TSMC 28, 16 and 7 nm; read in tables of others (search extracts), not in the originals
def cases(e):
    """[(better spread?, rim?, um2 at 45, um2 at 7, p, um2 guessed at 28 nm, (least, most) factor of the transistors, the same with the thick switch)]"""
    a=circuit(e,'45')[0]; o=[]; L=math.log
    for b in (True,False):
        for r in (True,False):
            z=circuit(e,'7',b,r)[0]; p=L(z/a)/L(sram('7')/sram('45')); m=a*(PUB['28']/PUB['45'])**p; f=[(x/PUB['28'])**p for x in PUB['14']]; t=THICK[e]; o.append((b,r,a,z,p,m,f,[(m*x+t)/(m+t) for x in f]))
    return o
def shares(e,fix=False,thick='silicon'):
    """(least, most) of: area at 14 nm / area at 28 nm of the circuit that is counted now. With the correction the pairs are drawn smaller and its latches and trimming devices are added"""
    L=math.log; o=[]; t=THICK[e]; t2={'silicon':t,'film':0.,'shared well':t/2,'not in the published area':t}[thick]
    for b in (True,False):
        for r in (True,False):
            a,z=circuit(e,'45')[0],circuit(e,'7',b,r)[0]; p=L(z/a)/L(sram('7')/sram('45')); m=a*(PUB['28']/PUB['45'])**p; more=0.
            if fix: a,z=circuit(e,'45',left=S.LEFT[e])[0],circuit(e,'7',b,r,S.LEFT[e])[0]; p=L(z/a)/L(sram('7')/sram('45')); more=S.BIT[e]*S.LATCH[e]*.35+S.TUNE[e]
            for x in PUB['14']: n=a*(x/PUB['45'])**p+more; o.append((n/m+t/S.E.SA[e]) if thick=='not in the published area' else (n+t2)/(m+t))
    return min(o),max(o)
def runs():
    """[(design, correction?, where the thick switch is, which end, (share good, share plain))]"""
    o=[]
    for d in ('lots','four'):
        for fix in (False,True):
            for th in ('silicon','film'):
                v=[shares(e,fix,th) for e in e2]; o+=[(d,fix,th,('best','worst')[i],(v[0][i],v[1][i])) for i in (0,1)]
    return o
def factor():
    """(least, most) share of the area that is left at 14 nm, over all cases"""
    v=[x for e in e2 for c in cases(e) for x in c[7]]; return min(v),max(v)
COL={'active':'#7fb77e','gate':'#c0392b','metal 1':'#4a7ebb','metal 2':'#9b6fc4'}
def pic():
    """both drawings of the good case, at the same scale, with the SRAM cell of the same rules"""
    a=circuit(0,'45')[1]; z=circuit(0,'7')[1]; s=.082; x=6; o=[]
    def one(k,b,x,s,y=34):
        for l in ('active','gate','metal 1','metal 2'):
            for q in rects(k,b):
                if q[0]==l: o.append(f'<rect x="{x+q[1]*s:.1f}" y="{y+q[2]*s:.1f}" width="{(q[3]-q[1])*s:.1f}" height="{(q[4]-q[2])*s:.1f}" fill="{COL[l]}" fill-opacity="{.22 if l=="metal 2" else .6}"/>')
        w=(b[2]+1)*K[k]['cpp']*s; o.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{b[5]*s:.1f}" fill="none" stroke="#111"/>'); return w
    w=one('45',a,x,s); H=a[5]*s; o.append(f'<text x="{x}" y="14">45 nm rules</text><text x="{x}" y="28">{a[0]/1e6:.1f} um2</text>')
    x2=x+w+24; w2=one('7',z,x2,s); o.append(f'<text x="{x2}" y="14">7 nm rules, same scale</text><text x="{x2}" y="28">{z[0]/1e6:.2f} um2</text>'); y=34+z[5]*s+40; o.append(f'<text x="{x2}" y="{y-6:.0f}">the same, 3 times larger</text>')
    w3=one('7',z,x2,s*3,y) if y+z[5]*s*3<34+H+60 else one('7',z,x2,s*2,y); W=max(x2+w3+6,x2+170); T=max(34+H,y+z[5]*s*3)+8
    for i,(l,c) in enumerate(COL.items()): o.append(f'<rect x="{6+i*84}" y="{T+4:.0f}" width="10" height="10" fill="{c}" fill-opacity=".6"/><text x="{20+i*84}" y="{T+13:.0f}">{l}</text>')
    return f'<svg viewBox="0 0 {W:.0f} {T+22:.0f}" style="width:100%;max-width:{W*1.3:.0f}px" role="img" aria-label="The sensing circuit drawn with 45 nm and 7 nm research rules" font-family="inherit" font-size="11" fill="#111">'+''.join(o)+'</svg>'
def sweeps():
    """{with correction?: rows of results/sense_sweep.txt, from nothing shrunk to shrunk like logic}"""
    r=[json.loads(l) for l in (R/'results/sense_sweep.txt').read_text().splitlines()]; return {k:sorted((x for x in r if x['fix']==k),key=lambda x:-x['f']) for k in (False,True)}
def cross(rows,val,line,up):
    """largest share left at which the line is passed for this and every smaller share; None if never"""
    ok=lambda v:v>line if up else v<line; v=[(x['f'],val(x)) for x in rows]
    if not ok(v[-1][1]): return None
    for (f1,a),(f2,b) in zip(v[::-1],v[::-1][1:]):
        if not ok(b): return f1+(f2-f1)*(line-a)/(b-a)
    return v[0][0]
def need():
    """{with correction?: (share left for plain under $50, for more than half of the draws, for both)}"""
    o={}
    for k,r in sweeps().items():
        a,b=cross(r,lambda x:x['plain'],50,False),cross(r,lambda x:x['make']['u50']/x['n'],.5,True); g=all(x['good']<10 for x in r); o[k]=(a,b,min(a,b) if a and b and g else None)
    return o
def lines():
    sw=sweeps(); lo,hi=factor(); x=lambda f,x0:x0+(1-f)/.65*230; o=[]; col={False:'#1a4fa0',True:'#b35c00'}
    for x0,t,val,a,b,line,fmt in ((44,'Plain cost of making',lambda r:r['plain'],40,65,50,'${:.0f}'),(394,'Draws under $50',lambda r:100*r['make']['u50']/r['n'],20,70,50,'{:.0f}%')):
        y=lambda v:210-(v-a)/(b-a)*170
        o.append(f'<text x="{x0}" y="16" font-weight="600">{t}</text><rect x="{x(hi,x0):.1f}" y="40" width="{x(lo,x0)-x(hi,x0):.1f}" height="170" fill="#8a3ffc" fill-opacity=".1"/><text x="{(x(hi,x0)+x(lo,x0))/2:.1f}" y="35" font-size="10.5" text-anchor="middle" fill="#555">guess from the drawing</text>')
        for v in range(a,b+1,5 if b-a<30 else 10): o.append(f'<line x1="{x0}" x2="{x0+230}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="{"#111" if v==line else "#e3e3e3"}"/><text x="{x0-5}" y="{y(v)+4:.1f}" text-anchor="end" font-size="10.5">{fmt.format(v)}</text>')
        for f in (1,.8375,.675,.5125,.35): o.append(f'<text x="{x(f,x0):.1f}" y="226" text-anchor="middle" font-size="10.5">{f:.0%}</text>')
        o.append(f'<text x="{x0+115}" y="243" text-anchor="middle" font-size="10.5" fill="#555">area left on a base of 14 nm</text>')
        for k in (False,True):
            P=[(x(r['f'],x0),y(val(r))) for r in sw[k]]; o.append(f'<polyline points="{" ".join("%.1f,%.1f"%q for q in P)}" fill="none" stroke="{col[k]}" stroke-width="2"/>'+''.join(f'<circle cx="{q[0]:.1f}" cy="{q[1]:.1f}" r="4" fill="{col[k]}" stroke="#fff" stroke-width="1.5"><title>{fmt.format(val(r))} at {r["f"]:.0%}</title></circle>' for q,r in zip(P,sw[k])))
    for i,k in enumerate((False,True)): o.append(f'<line x1="{44+i*190}" x2="{62+i*190}" y1="262" y2="262" stroke="{col[k]}" stroke-width="2"/><text x="{67+i*190}" y="266">{("no correction","corrected once at power on")[i]}</text>')
    return '<svg viewBox="0 0 660 274" style="width:100%;min-width:560px;max-width:780px" role="img" aria-label="Plain cost and share of draws under $50 against how much area is left on a base of 14 nm" font-family="inherit" font-size="12" fill="#111">'+''.join(o)+'</svg>'
IDEA=(('Press one plate for two layers','half of the price of drawing a layer'),('Take the power from the computer it is plugged into','the power chip'),('Put the bare chips on the board','the package'),('Switch off bad parts and keep the chip','chips thrown away'),('Press the film switches together with a layer','a step of its own for the switches'))
def ideas():
    """[good, plain] of lots on 14 nm now, with each piece gone as a whole, with the first and fourth gone, and with all gone. Ceilings, not designs"""
    import cross as C,contextlib; T,E=S.T,S.E; P=[((E,dict(DRAW=tuple(x/2 for x in E.DRAW))),),((T.H,dict(POWER=(0.,0.))),),((T.H,dict(BIG=(0.,0.))),),((E,dict(YL=(0.,0.),LOSS=(0.,0.))),),((T,dict(FILMC=(0.,0.))),)]; o=[]
    for q in [()]+P+[P[0]+P[3],tuple(x for y in P for x in y)]:
        with contextlib.ExitStack() as z:
            for m,k in q: z.enter_context(S.put(m,**k))
            with S.put(T,STIFF=(False,True)): o.append(C.point(C.A14)[1])
    return o
def rows(): return [json.loads(l) for l in (R/'results/sense_drawn.txt').read_text().splitlines()]
def page():
    R_,H_,END=S.T.F.row,S.T.F.head,S.T.F.END; n=need()[False]; lo,hi=factor(); pc=lambda v:f'{v:.0%}'; q=rows(); D1=lambda v:f'${v:,.1f}'; c=[cases(e) for e in e2]; rg=lambda v:f'{min(v):.1f} to {max(v):.1f}'
    w={(r['design'],r['fix'],r['thick'],r['end']):r for r in q}; st=[x for x in q if x['thick']=='sweep']; id_=json.loads((R/'results/sense_ideas.txt').read_text()); th=[[t for t in (THICK[e]/(x[5]*f+THICK[e]) for x in c[e] for f in x[6])] for e in e2]
    win=[k for k,r in w.items() if k[3]=='worst' and r['good']<10 and r['plain']<50 and r['make']['u50']>r['n']/2]; assert not win,win
    NAME={'lots':'Lots, 14 nm','four':'Lots and four states, 14 nm'}
    def cell(d,f,t):
        a,b=w[d,f,t,'best'],w[d,f,t,'worst']; z=lambda g:f'{g(a)} to {g(b)}'
        return R_(NAME[d],'yes' if f else 'no',{'silicon':'silicon','film':'film'}[t],z(lambda r:pc(r['left'][1])),z(lambda r:D1(r['good'])) if abs(a['good']-b['good'])>.05 else D1(a['good']),z(lambda r:D1(r['plain'])),z(lambda r:f"${r['make']['mid']:.0f}"),z(lambda r:f"{100*r['make']['u50']/r['n']:.1f}%"),z(lambda r:f"{100*r['all']['u50']/r['n']:.1f}%"))
    return f"""<h3 id="drawn">How much smaller does the circuit get on a newer base?</h3>
<p><b>Not enough. We drew it: about {pc(lo)} to {pc(hi)} of its area is left at 14 nm. The design with four states needs {pc(n[2])} or less to pass.</b> This is the circuit that tells 0 from 1. It is a guess from drawings with research rules, not a measurement, and not the 28 or 14 nm of any plant.</p>
<div class="wide">{pic()}</div>
"""+H_('Area in square micrometers','45 nm rules','7 nm rules','Guess for 28 nm','Published circuits, 28 nm')+''.join(R_('The circuit, '+t,f'{c[e][0][2]:.1f}',rg([x[3] for x in c[e]]),rg([x[5] for x in c[e]]),f'{S.E.SA[e]}') for e,t in ((0,'good'),(1,'plain')))+R_('An SRAM cell, drawn by us',f"{sram('45'):.3f}",f"{sram('7'):.3f}",'','')+R_('An SRAM cell, published',f"{PUB['45']}",f"{PUB['7']}",f"{PUB['28']}",'')+END+f"""
<ul>
<li>Rules: <a href="https://eda.ncsu.edu/freepdk/freepdk45/">FreePDK45</a> and <a href="https://asap.asu.edu/">ASAP7</a>, both open. The paired transistors have the area that Pelgrom's law asks for, not the least one. We placed transistors and wire tracks. We did not join every wire or run the circuit.</li>
<li>14 nm lies between the two drawings. We place it there by how published SRAM cells shrink. Those cells and the spread of transistors come from search extracts; we could not open the originals.</li>
<li>A switch that stands 3 to 4 V is counted as not shrinking. It takes {pc(min(th[0]))} to {pc(max(th[0]))} of the circuit at 14 nm in the good case and {pc(min(th[1]))} to {pc(max(th[1]))} in the plain one.</li>
</ul>
<div class="wide">{lines()}</div>
<p>Lots and four states, 10,000 draws for each point. Correcting means: measure the error of each circuit once at power on and store it. The room for the stored number, the trimming devices and the electricity are in it. They eat what the correction saves, so more than half of the draws never come under $50.</p>
"""+H_('Design','Corrected at power on','Switch for 3 to 4 V in','Area left, plain','Good','Plain','Middle of 10,000','Under $50','Under $50 with electricity')+''.join(cell(d,f,t) for d in ('lots','four') for f in (False,True) for t in ('silicon','film'))+END+f"""
<p>Each range runs from the best to the worst end of the drawing. We judge by the worst end, and no row passes there. The switch cannot be shared, because all circuits read different bits at the same time. Moving it into the film is not confirmed.</p>
<p><b>So we close both ways:</b> a smaller circuit from a newer base, and correcting it at power on. A newer base would have to shrink it more than the drawing does. The correction eats its own saving.</p>
<h4>What would have to go to reach $10</h4>
<p>Lots on 14 nm, {D1(id_[0][0])} / {D1(id_[0][1])}. Each row takes one piece away as a whole. <b>These are ceilings, not designs:</b> what each idea costs is not in them.</p>
"""+H_('Idea','What goes away','Good / plain','Saved')+''.join(R_(a,b,f'{D1(v[0])} / {D1(v[1])}',f'{D1(id_[0][0]-v[0])} / {D1(id_[0][1]-v[1])}') for (a,b),v in zip(IDEA,id_[1:]))+R_('Two layers from a plate, and no chips thrown away','half of the drawing, and thrown-away chips',f'{D1(id_[6][0])} / {D1(id_[6][1])}',f'{D1(id_[0][0]-id_[6][0])} / {D1(id_[0][1]-id_[6][1])}')+END
def table(n):
    import cross as C; us=S.M.draws(n); out=open(R/'results/sense_drawn.txt','w'); jobs=[]
    with S.ProcessPoolExecutor(8) as p:
        for d,fix,th,end,f in [('lots',False,'sweep','%.4f'%f,(f,f)) for f in S.F]+runs():
            a={'lots':C.A14,'four':C.B14}[d]; se=tuple(x*m for x,m in zip(S.E.SENSE,S.MORE)) if fix else S.E.SENSE
            with S.put(S.E,SENSE=se),S.put(S.T,STIFF=f): g,b=C.point(a)[1]; tab=S.DN.table(a)[0]
            jobs.append((d,fix,th,end,f,g,b,[p.submit(S.job,S.E.SA,se,(a,f,tab),us[i::16]) for i in range(16)] if n else []))
        for d,fix,th,end,f,g,b,fu in jobs:
            c=[x for q in fu for x in q.result()]; o=dict(design=d,fix=fix,thick=th,end=end,left=[round(x,3) for x in f],good=g,plain=b,n=n)
            if c: o.update(make=C.sums([x[0] for x in c]),all=C.sums([x[1] for x in c])); out.write(json.dumps(o)+'\n'); out.flush()
            print(json.dumps(o)[:330],flush=True)
if __name__=='__main__':
    if 'ideas' in sys.argv: (R/'results/sense_ideas.txt').write_text(json.dumps(ideas())+'\n'); sys.exit()
    if 'again' in sys.argv:
        import cross as C; r=[x for x in rows() if x['end'] in ('worst','1.0000')]; ok=all(abs(a-b)<1e-6 for p_,q_ in zip(ideas(),json.loads((R/'results/sense_ideas.txt').read_text())) for a,b in zip(p_,q_))
        for x in r:
            f=(1.,1.) if x['thick']=='sweep' else shares(0,x['fix'],x['thick'])[1:]+shares(1,x['fix'],x['thick'])[1:]
            with S.put(S.T,STIFF=f): g=C.point({'lots':C.A14,'four':C.B14}[x['design']])[1]
            ok=ok and abs(g[0]-x['good'])<1e-6 and abs(g[1]-x['plain'])<1e-6
        print('ok' if ok else 'OFF'); sys.exit(not ok)
    if 'table' in sys.argv: table(int(sys.argv[2])); sys.exit()
    if 'svg' in sys.argv: (R/'docs/sense_drawn.svg').write_text(pic().replace('font-family="inherit"','font-family="sans-serif"').replace('<svg ','<svg xmlns="http://www.w3.org/2000/svg" ',1)+'\n'); sys.exit()
    for k in K: print('SRAM cell',k,'nm: drawn %.4f um2, published %.3f'%(sram(k),PUB[k]))
    for e in e2:
        b=[circuit(e,'45')[1]]+[circuit(e,'7',q,r)[1] for q in (True,False) for r in (True,False)]; bad=[check(k,x) for k,x in zip(('45','7','7','7','7'),b)]
        print(('good','plain')[e],'rules broken:',sum(map(len,bad)),[x[0] for x in bad if x][:2])
        for c in cases(e): print('  spread','better' if c[0] else 'the same','| width of a fin','rim' if c[1] else 'foot','| um2 45 nm %.2f, 7 nm %.2f | p %.2f | guessed 28 nm %.2f | left at 14 nm %.2f-%.2f, with the thick switch %.2f-%.2f'%(*c[2:6],*c[6],*c[7]))
    print('left at 14 nm, all cases: %.2f to %.2f'%factor())
