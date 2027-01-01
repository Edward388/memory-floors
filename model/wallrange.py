#!/usr/bin/env python3
"""Height, thickness and smallest volume of one wall as ranges. CALCULATED. Square wall, WKB, 1e13 tries a second, 0.5% may be lost (model/onewall.py)."""
import math
import onewall as O
EPS=.005
T={'0.06 seconds':.06,'1 day':86400.,'3 days':259200.,'10 years':10*O.Y}
C={'77 K':77.,'27 &deg;C':300.15,'85 &deg;C':358.15}
# barrier for an electron coming from silicon, eV: low, our middle (materials/screen.py), high; mass in the film: low, high
MAT={'SiO<sub>2</sub>':(3.0,3.3,3.5,.42,.5),      # 3.0-3.5 TU Wien table; .5 arXiv 2107.01625; .42 usual value, no source read
 'Al<sub>2</sub>O<sub>3</sub>':(2.33,2.7,3.56,.32,.38),  # 2.33,.32 arXiv 2107.01625 (other junctions); 3.56 light on 10 nm film on Si (graphene); .38 arXiv 1511.08636, calculated
 'HfO<sub>2</sub>':(1.5,1.9,1.9,.13,.17),         # 1.5, .15+-.02 Nemanich group; 1.9,.13 arXiv 2107.01625
 'Si<sub>3</sub>N<sub>4</sub>':(2.0,2.3,2.4,.5,.5)}      # 2.0-2.4 TU Wien; .5 from a patent
MID=lambda n:(MAT[n][1],math.sqrt(MAT[n][3]*MAT[n][4]))
E0,E1,M0,M1=1.3,9.,.1,1.
d=lambda t,E,m:O.thick(t,EPS,E,m)
h=lambda t,c:O.height(t,c,EPS)
span=lambda n,t:(d(t,MAT[n][2],MAT[n][4]),d(t,*MID(n)),d(t,MAT[n][0],MAT[n][3]))
REF=d(T['3 days'],3.,.4)**3
v=lambda x:f'{x:.0f}' if x>=9.95 else f'{x:.1f}'
H='<div class="wide"><table>\n<tr>'; END='\n</table></div>'
row=lambda *c:'<tr>'+''.join(f'<td>{x}</td>' for x in c)+'</tr>'
def heights(): return H+'<th>Must stay</th>'+''.join(f'<th>{c}</th>' for c in C)+'</tr>\n'+'\n'.join(row(n,*(f'{h(t,c):.2f} eV' for c in C.values())) for n,t in T.items())+END
def films():
    r=[]
    for n,(a,b,c,p,q) in MAT.items():
        r.append(row(n,f'{a:.1f} to {c:.1f}',f'{p:g} to {q:g}' if p!=q else f'{p:g}',*(f'{lo:.1f} to {hi:.1f} nm' for lo,_,hi in (span(n,t) for t in (T['0.06 seconds'],T['3 days'],T['10 years']))),'{} to {} nm<sup>3</sup>'.format(*(v(x**3) for x in (span(n,T['3 days'])[0],span(n,T['3 days'])[2])))))
    return H+'<th>Film</th><th>Wall against silicon, eV</th><th>Mass of the electron in it</th><th>Thickness, 0.06 s</th><th>3 days</th><th>10 years</th><th>Smallest volume, 3 days</th></tr>\n'+'\n'.join(r)+END
def svgtext(n): return n.replace('<sub>','<tspan font-size="9" dy="3">').replace('</sub>','</tspan><tspan dy="-3">&#8203;</tspan>')
def thick_svg():
    t=T['3 days']; X=lambda e:60+(e-1)/(E1-1)*560; Y=lambda z:30+300*(math.log(14)-math.log(z))/(math.log(14)-math.log(1)); o=[]; A=o.append
    A('<div class="wide"><svg viewBox="0 0 760 385" style="width:100%;min-width:560px;max-width:800px" role="img" aria-label="Least thickness of a wall against its height, for four masses, with four real films" font-family="inherit" font-size="13" fill="#111">')
    z=h(t,C['85 &deg;C']); A(f'<rect x="60" y="30" width="{X(z)-60:.1f}" height="300" fill="#5b6770" opacity=".13"/><text transform="translate({(60+X(z))/2+4:.1f},322) rotate(-90)" fill="#444">too low at 85 &deg;C</text>')
    for k in (1,2,3,5,7,10,14): A(f'<line x1="60" x2="620" y1="{Y(k):.1f}" y2="{Y(k):.1f}" stroke="#e3e6ea"/><text x="52" y="{Y(k)+4:.1f}" text-anchor="end" fill="#555">{k}</text>')
    for k in range(1,10): A(f'<text x="{X(k):.1f}" y="348" text-anchor="middle" fill="#555">{k}</text>')
    A('<text x="60" y="18" fill="#555">Thickness at least, nm, to keep an electron for 3 days</text><text x="340" y="370" text-anchor="middle" fill="#555">Height of the wall, eV</text>')
    for m,c in ((.1,'#9cc4f5'),(.2,'#5f9eec'),(.4,'#257de0'),(1.,'#0d3f7d')):
        p=[(E0+(E1-E0)*i/80) for i in range(81)]; A('<path d="M'+'L'.join(f'{X(e):.1f} {Y(d(t,e,m)):.1f}' for e in p if d(t,e,m)<=14)+f'" fill="none" stroke="{c}" stroke-width="2"/><text x="626" y="{Y(d(t,E1,m))+4:.1f}">mass {m:g}</text>')
    lab={0:(9,-8),1:(-4,24),2:(12,-4),3:(-16,34)}
    for i,(n,(a,b,c,p,q)) in enumerate(MAT.items()):
        es=[a+(c-a)*j/12 for j in range(13)]; poly=[(e,p) for e in es]+[(e,q) for e in es[::-1]]; E,m=MID(n)
        A('<polygon points="'+' '.join(f'{X(e):.1f},{Y(d(t,e,w)):.1f}' for e,w in poly)+f'" fill="#e0820f" opacity=".4" stroke="#e0820f" stroke-width="2"/><circle cx="{X(E):.1f}" cy="{Y(d(t,E,m)):.1f}" r="5" fill="#b85f00" stroke="#fff" stroke-width="2"><title>{E} eV, mass {m:.2f}: {d(t,E,m):.1f} nm</title></circle><text x="{X(E)+lab[i][0]:.1f}" y="{Y(d(t,E,m))+lab[i][1]:.1f}" font-weight="bold">{svgtext(n)}</text>')
    A('</svg></div>'); return ''.join(o)
def vol_svg():
    X=lambda z:150+(math.log10(z)+2)/6*560; o=[]; A=o.append
    A('<div class="wide"><svg viewBox="0 0 760 300" style="width:100%;min-width:560px;max-width:800px" role="img" aria-label="Smallest volume of one bit for four times of remembering" font-family="inherit" font-size="13" fill="#111"><text x="150" y="16" fill="#555">Smallest volume of one bit, nm&sup3;</text>')
    for k,s in zip(range(-2,5),('0.01','0.1','1','10','100','1,000','10,000')): A(f'<line x1="{X(10**k):.1f}" x2="{X(10**k):.1f}" y1="44" y2="236" stroke="#e3e6ea"/><text x="{X(10**k):.1f}" y="254" text-anchor="middle" fill="#555">{s}</text>')
    for z,s in ((.25**3,'one atom'),(REF,f'our {REF:.0f} nm&sup3;')): A(f'<line x1="{X(z):.1f}" x2="{X(z):.1f}" y1="40" y2="236" stroke="#111" stroke-dasharray="4 3"/><text x="{X(z):.1f}" y="35" text-anchor="middle">{s}</text>')
    for i,(n,t) in enumerate(T.items()):
        y=68+i*46; a,b=d(t,E1,M1)**3,d(t,max(E0,h(t,C['27 &deg;C'])),M0)**3
        r=[span(k,t) for k in MAT]; p,q=min(x[0] for x in r)**3,max(x[2] for x in r)**3
        A(f'<text x="140" y="{y+5}" text-anchor="end">{n}</text><rect x="{X(a):.1f}" y="{y-9}" width="{X(b)-X(a):.1f}" height="18" rx="4" fill="#9cc4f5"/><rect x="{X(p):.1f}" y="{y-9}" width="{X(q)-X(p):.1f}" height="18" rx="4" fill="#e0820f" stroke="#fff" stroke-width="2"/><text x="{X(a)-6:.1f}" y="{y+5}" text-anchor="end">{v(a)}</text><text x="{X(b)+6:.1f}" y="{y+5}">{b:,.0f}</text>')
    A('<rect x="150" y="272" width="14" height="14" fill="#9cc4f5"/><text x="170" y="284">any wall up to 9 eV, mass 0.1 to 1</text><rect x="420" y="272" width="14" height="14" fill="#e0820f"/><text x="440" y="284">the four real films</text></svg></div>'); return ''.join(o)
def best():
    t3,t0=T['3 days'],T['0.06 seconds']; f=lambda t:min((span(n,t)[0]**3,n) for n in MAT); m=lambda t:min((span(n,t)[1]**3,n) for n in MAT)
    return dict(ref=REF,film3=f(t3),mid3=m(t3),film0=f(t0),mid0=m(t0),any3=d(t3,E1,M1)**3,any0=d(t0,E1,M1)**3,d0=d(t0,E1,M1))
if __name__=='__main__':
    import re
    for x in (heights(),films()): print(re.sub('<[^>]+>','|',x.replace('&deg;','')).replace('||','|'))
    for k,x in best().items(): z=x[0] if isinstance(x,tuple) else x; print(k,x,f'{REF/z:.1f} times below {REF:.0f} nm3' if k!='d0' else 'nm')
    print('middle values, nm, 3 days:',{re.sub('<[^>]+>','',n):round(span(n,T['3 days'])[1],2) for n in MAT})
