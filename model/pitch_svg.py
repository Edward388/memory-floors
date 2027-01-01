#!/usr/bin/env python3
"""Picture: how thin can a layer be, if it only has to remember for days? CALCULATED, NEVER BUILT."""
import math
import pitch as Z
Q,F,S,P=Z.Q,Z.F,Z.S,Z.P
PS=(40,30,25,20,15); W=3; B,O,G,R='#257de0','#e0820f','#8a5cc2','#b3261e'          # sold, built once, dream
MACH=[sum(Q.flat(e,W,1,16)[0].values()) for e in (0,1)]; C=[P.cost(1,e)*Q.FILE[W]*Q.RES/P.WIDE[e] for e in (0,1)]; G0=Q.FILE[W]*Q.RES
def read(p,e): return Q.CI.cost(e,G0,Q.reads(e,W),0.,layers=Z.layers(p))               # thinner layers: less room for circuits below
def cost(p,e,harsh): return MACH[e]-C[e]*(1+Q.CI.STAIR[e])*(1-Z.rel(p,e,harsh))+read(p,e)-read(40,e)
LINES=(('good',0,0),('plain',1,1),('plain, if a wafer costs the same',1,0))
def floor(p,e):
    L=Z.layers(p); k=Z.ST['k'][e]; w=Z.BASE0[e]+k*(332 if e==0 else L); return 8*S.WAFER[e]*w/(S.A*Z.ST['d']*L)*Q.FILE[W]+Q.floor_dram(e,Q.H.KV)
def days(p,e): return F.KEEP[e]*Z.keep(p)/86400
SIDE=.04                     # D: written plate against its two neighbours, share of all plate charge at 40 nm (flat plates 20 nm apart, 332 cells around a hole of 80 nm)
def watt(p,e): s=(.9,.5)[e]; a,d=Q.watts(e,W); c=Q.H.CELL[e]; f=1-s+s*(1+SIDE*(40/p-1)); return a*(c*f+Q.H.WAY[e])/(c+Q.H.WAY[e])+d
def turn(e,harsh): return min((cost(x/10,e,harsh),x/10) for x in range(80,401))[1]
def deeper(p,T=358.): return 8.617e-5*T*2*math.log(40/p)                  # eV: how much deeper a trap must be to keep as long as at 40 nm
def film(p): return p/2*18/15                                             # nm: films may be this thick in all, as oxide, to keep the proportion of the 30 nm device (15 nm plate, 18 nm of films: E)
def dot(p): return B if p==40 else O if p==30 else G
def svg():
    X=lambda p:80+(40-p)/25*470; o=[]; a=o.append; T=lambda x,y,t,an='start',c='#555',z='':a(f'<text x="{x:.0f}" y="{y:.0f}" text-anchor="{an}" fill="{c}"{z}>{t}</text>')
    a('<div class="wide"><svg viewBox="0 0 760 900" style="width:100%;min-width:560px;max-width:800px" role="img" aria-label="Cost of the machine, number of layers, time of remembering and electricity against the distance between layers" font-family="inherit" font-size="13" fill="#111">')
    for x0,x1,c,n in ((40,35,B,'sold today'),(35,27.5,O,'built once'),(27.5,15,G,'dream: we found nobody who built it')):
        l=X(x0)-(20 if x0==40 else 0); r=X(x1)+(20 if x1==15 else 0); a(f'<rect x="{l:.0f}" y="30" width="{r-l:.0f}" height="820" fill="{c}" opacity=".07"/>'); T((l+r)/2,46,n,'middle','#111')
    Y=lambda v:420-v/140*350; T(80,20,'Cost to make the memory of one machine, $')
    for v in range(0,141,20): a(f'<line x1="60" x2="570" y1="{Y(v):.0f}" y2="{Y(v):.0f}" stroke="#dcdce2"/>'); T(54,Y(v)+4,v,'end')
    a(f'<line x1="60" x2="570" y1="{Y(50):.1f}" y2="{Y(50):.1f}" stroke="{R}" stroke-width="1.5" stroke-dasharray="7 4"/>'); T(576,Y(50)-4,'aim: $50',c='#111')
    fine=[40-.5*i for i in range(51)]
    for e in (0,1): a(f'<polyline fill="none" stroke="#777" stroke-width="1.5" stroke-dasharray="2 3" points="{" ".join(f"{X(p):.1f},{Y(floor(p,e)):.1f}" for p in fine)}"/>')
    T(576,Y(floor(15,0))+8,'floor, good',c='#111'); T(576,Y(floor(15,1))-2,'floor, plain',c='#111')
    for n,e,h in LINES:
        d=' stroke-dasharray="5 4" opacity=".55"' if e and not h else ''; a(f'<polyline fill="none" stroke="#333" stroke-width="2"{d} points="{" ".join(f"{X(p):.1f},{Y(cost(p,e,h)):.1f}" for p in fine)}"/>')
        for p in PS: a(f'<circle cx="{X(p):.1f}" cy="{Y(cost(p,e,h)):.1f}" r="5" fill="{dot(p)}" stroke="#fff" stroke-width="1.5"><title>{n}, {p} nm: ${cost(p,e,h):.0f}</title></circle>')
        if not (e and not h):
            for p in PS: T(X(p),Y(cost(p,e,h))-10,f'{cost(p,e,h):.0f}','middle','#111')
        T(576,Y(cost(15,e,h))+(4 if e else 9),{'good':'good','plain':'plain'}.get(n,'plain, if a wafer'),c='#111')
        if e and not h: T(576,Y(cost(15,e,h))+19,'costs the same',c='#111')
    t=turn(1,1); a(f'<line x1="{X(t):.1f}" x2="{X(t):.1f}" y1="{Y(cost(t,1,1))-8:.1f}" y2="{Y(90):.1f}" stroke="{R}" stroke-width="1.5"/>'); T(X(t)+6,Y(90)+2,f'plain: thinner than {t:.0f} nm gains nothing',c='#111')
    def small(y0,title,f,top,fmt,log=False):
        y=lambda v:y0+100-(v/top*90); T(80,y0-4,title); a(f'<line x1="60" x2="570" y1="{y0+100}" y2="{y0+100}" stroke="#999"/>')
        for v in (0,top/2,top): T(54,y(v)+4,f'{v:g}','end')
        for e,nm in ((0,'good'),(1,'plain')):
            if f(40,0)==f(40,1) and e: continue
            a(f'<polyline fill="none" stroke="#333" stroke-width="2" points="{" ".join(f"{X(p):.1f},{y(f(p,e)):.1f}" for p in fine)}"/>')
            for p in PS: a(f'<circle cx="{X(p):.1f}" cy="{y(f(p,e)):.1f}" r="4.5" fill="{dot(p)}" stroke="#fff" stroke-width="1.5"/>'); T(X(p),y(f(p,e))+(-9 if e==0 or top>10 else 18),fmt(f(p,e)),'middle','#111')
            T(584,y(f(15,e))+(4 if top>10 else -6 if e==0 else 12),'' if f(40,0)==f(40,1) else nm,c='#111')
    small(470,'Layers in a hole of the same depth',lambda p,e:Z.layers(p),1000,lambda v:f'{v:.0f}')
    small(600,'Days until it must be written again, if the charge film is not parted',days,4,lambda v:f'{v:.2g}')
    small(740,'Watts for reading, 20 words a second',watt,120,lambda v:f'{v:.0f}')
    for p in PS: T(X(p),868,f'{p}','middle')
    T(315,890,'Distance from one layer to the next, billionths of a metre (nm)','middle'); a('</svg></div>'); return ''.join(o)
def cut():
    """two cells stacks at one scale"""
    k=1.5; H=200; o=[]; a=o.append; a('<div class="wide"><svg viewBox="0 0 720 390" style="width:100%;min-width:520px;max-width:760px" role="img" aria-label="Cut through the layers at 40 and at 20 nm, drawn at one scale" font-family="inherit" font-size="13" fill="#111">')
    for x0,p,c,n in ((20,40,B,'40 nm: 5 layers in this height (sold)'),(380,20,G,'20 nm: 10 layers in the same height (dream)')):
        W_=300; mid=x0+W_/2; rad=40*k; a(f'<text x="{x0}" y="20">{n}</text><rect x="{x0}" y="32" width="{W_}" height="{H*k:.0f}" fill="#eceff3"/>')
        for i in range(int(H/p)): y=32+(i*p+p/4)*k; a(f'<rect x="{x0}" y="{y:.1f}" width="{W_}" height="{p/2*k:.1f}" fill="#257de0" opacity=".75"/>')
        x=mid-rad
        for t,col in ((7,'#cfd6de'),(6,'#f2c14e'),(5,'#cfd6de'),(7,'#5b6770')):
            for xx in (x,2*mid-x-t*k): a(f'<rect x="{xx:.1f}" y="32" width="{t*k:.1f}" height="{H*k:.0f}" fill="{col}"/>')
            x+=t*k
        a(f'<rect x="{x:.1f}" y="32" width="{2*(mid-x):.1f}" height="{H*k:.0f}" fill="#fff"/>')
    for i,(c,t) in enumerate((('#257de0','plate (metal)'),('#eceff3','oxide between plates'),('#f2c14e','film that holds the charge'),('#cfd6de','oxide films'),('#5b6770','channel'))): x=20+[0,110,265,455,565][i]; a(f'<rect x="{x}" y="348" width="14" height="14" fill="{c}" stroke="#999"/><text x="{x+20}" y="360">{t}</text>')
    a('<text x="20" y="383" fill="#555">Both at one scale: the hole is 80 nm wide. Film thicknesses are our estimate.</text></svg></div>'); return ''.join(o)
def table():
    say={40:'Sold.',30:'Built by imec with 5 layers: the charge film was parted between plates, with air between them. 1,000 writes shown; we need 30,000.',
     25:f'The pass voltage must be {.3+Z.extra(25,1):.1f} V below today\'s, not 0.3. The films may be {film(25):.0f} nm thick in all.',
     20:f'The oxide between plates must bear {Z.field(20,8):.0f} MV/cm, which is our limit. The plate metal must conduct {4:.0f} times better, or reads wait. Films {film(20):.0f} nm in all. Pass voltage {.3+Z.extra(20,1):.1f} V lower.',
     15:f'The oxide must bear {Z.field(15,8):.0f} MV/cm, above the point where it breaks; or a write may use 6 V between neighbours, not 8. Metal {(40/15)**2:.0f} times better. Films {film(15):.0f} nm in all: needs a film with a higher dielectric constant that blocks as well.'}
    r=[F.row(f'{p} nm',f'{Z.layers(p)}',' / '.join(f'${cost(p,e,e):.0f}' for e in (0,1)),f'{Z.field(p,8):.1f} / {Z.field(p,12):.1f}',' / '.join(F.z2(Z.years(p,e)) for e in (0,1)),f'{deeper(p):.2f} eV' if p<40 else '&ndash;',say[p]) for p in PS]
    return F.head('Distance','Layers','Machine','Field between plates when writing, 1 bit / 3 bits, MV/cm','Life, years','Traps deeper by','What must be solved')+'\n'.join(r)+F.END
if __name__=='__main__':
    for p in PS: print(p,Z.layers(p),[round(cost(p,e,h),1) for _,e,h in LINES],'floor',[round(floor(p,e),1) for e in (0,1)],'days',[round(days(p,e),2) for e in (0,1)],'W',[round(watt(p,e),1) for e in (0,1)],'life',[round(Z.years(p,e),2) for e in (0,1)],'extra V',Z.extra(p,1),'deeper %.3f'%deeper(p))
    print('turning points: plain, each layer costs as today',turn(1,1),'; plain, wafer costs the same',turn(1,0),'; good',turn(0,0))
