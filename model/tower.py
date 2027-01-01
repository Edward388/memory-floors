#!/usr/bin/env python3
"""Numbers and picture for lean/Tower.lean: every memory within one definition. CALCULATED."""
import math
import onewall as O, undrawn as U
FE,FM=1e13,1e9                       # tries a second. Electrons and atoms: usual value, E. Magnets: usual value, E, no source read
KU=7e6/1.602e-19*1e-27               # eV/nm3. S: 7 MJ/m3, FePt (search extracts of reviews)
VA=.25**3                            # nm3, E: room of one atom
def kTn(f,t,c,eps): return O.KB*O.C[c]*math.log(f*O.T[t]/-math.log1p(-eps))
def wall_cost(e): d=O.thick(O.T['3 days'],.005,3.,.4); return d,U.BITS*d**3*2.33e-24*U.PSI[e]
# level: title, what it says, assumes
LEVELS=(('1. Counting','n bits need at least 2^n states','assumes nothing'),
 ('2. Counting with errors','states &#8805; (1 &#8722; e) &#215; words, if each comes back with chance 1 &#8722; e','assumes nothing more'),
 ('3. Clearing','heat &#8805; n kT ln 2','assumes Landauer: merging states gives off heat'),
 ('4. Threshold','E &#8805; kT ln(f t / &#8722;ln(1 &#8722; e))','assumes heat can carry it over the top'),
 ('5. One square wall','thickness &#8805; ln(...) / 2&#954;','assumes 4, and passing through the wall'))
def svg():
    o=[]; A=o.append; A('<div class="wide"><svg viewBox="0 0 760 400" style="width:100%;min-width:560px;max-width:800px" role="img" aria-label="A tower of five statements; the higher, the fewer assumptions" font-family="inherit" font-size="13" fill="#111">')
    def box(x,y,w,l,c):
        t,s,a=l; A(f'<rect x="{x}" y="{y}" width="{w}" height="62" rx="4" fill="{c}" stroke="#5b6770"/><text x="{x+w/2}" y="{y+19}" text-anchor="middle" font-weight="bold">{t}</text><text x="{x+w/2}" y="{y+37}" text-anchor="middle">{s}</text><text x="{x+w/2}" y="{y+54}" text-anchor="middle" fill="#5b6770">{a}</text>')
    box(210,12,420,LEVELS[0],'#dbe9fb'); box(210,86,420,LEVELS[1],'#dbe9fb'); box(70,176,330,LEVELS[2],'#fbeccb'); box(420,176,330,LEVELS[3],'#fbeccb'); box(420,266,330,LEVELS[4],'#f6d3a8')
    for x1,y1,x2,y2 in ((420,74,420,86),(300,148,235,176),(540,148,585,176),(585,238,585,266)): A(f'<path d="M{x1} {y1}L{x2} {y2}" stroke="#5b6770" stroke-width="2"/>')
    A('<path d="M30 320V30M24 42L30 28L36 42" fill="none" stroke="#111" stroke-width="2"/><text transform="translate(18,176) rotate(-90)" text-anchor="middle">fewer assumptions</text>')
    for i,(c,t) in enumerate((('#dbe9fb','mathematics alone'),('#fbeccb','one assumption about nature'),('#f6d3a8','two assumptions about nature'))): A(f'<rect x="{70+i*220}" y="356" width="14" height="14" fill="{c}" stroke="#5b6770"/><text x="{90+i*220}" y="368">{t}</text>')
    A('</svg></div>'); return ''.join(o)
if __name__=='__main__':
    for n,f in (('electron or atom',FE),('magnet',FM)):
        for t in O.T: print(n,t,'threshold at least, 27 / 85 C: '+' / '.join(f'{kTn(f,t,c,O.E1):.2f}' for c in O.C)+' eV; 0.5% lost '+' / '.join(f'{kTn(f,t,c,.005):.2f}' for c in O.C)+(('; volume at least '+' / '.join(f'{kTn(f,t,c,.005)/KU:.0f}' for c in O.C)+' nm3 with 0.5% lost') if f==FM else ''))
    d,c=wall_cost(0); print(f'at the wall: {d:.3f} nm, {d**3:.1f} nm3, {U.BITS*d**3*2.33e-21*1e6:.2f} ug of silicon, ${c:.2g} / {wall_cost(1)[1]:.2g}')
    for n in (1,4,1000): print(f'2. errors: {n} bits, e = 1%: at least {math.log2(.99)+n:.3f} bits of states')
