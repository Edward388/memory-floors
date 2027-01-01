#!/usr/bin/env python3
"""One wall, two ways to forget: numbers for lean/OneWall.lean. CALCULATED. A square wall and WKB are assumptions."""
import math
import undrawn as U
KB=8.617e-5; F=1e13; K0=26.2468                                  # eV/K; tries a second, E; 2 m_e/hbar^2 in 1/(eV nm2)
Y=3.156e7; T={'10 years':10*Y,'3 days':259200.}; C={'27 C':300.15,'85 C':358.15}
def need(t,eps): return math.log(F*t/-math.log1p(-eps))
def height(t,c,eps): return KB*c*need(t,eps)
def thick(t,eps,E,m): return need(t,eps)/(2*math.sqrt(K0*m*E))
E1=1-math.exp(-1)
ATOM=29157.                                                        # oxygen atom, 16 u in electron masses
SIO2=(2.2,PSI:=U.PSI)                                              # g/cm3; $/kg as for silicon metal
def per_bit(d,e): return d**3*1e-21*2.2e-3*PSI[e]
def table():
    r=[]
    for who,E,m in (('electron',3.,.4),('atom (oxygen)',None,ATOM)):
        for t in T:
            for c in C:
                for eps in (E1,.005):
                    h=height(T[t],C[c],eps); d=thick(T[t],eps,E or h,m); r.append((who,t,c,eps,h,E or h,d,d**3,1/d**3))
    return r
if __name__=='__main__':
    print('who | time | temperature | may be lost | wall at least, eV | wall used, eV | thickness at least, nm | volume nm3 | bits per nm3')
    for w,t,c,e,h,E,d,v,n in table(): print(f'{w} | {t} | {c} | {e:.3g} | {h:.2f} | {E:.2f} | {d:.4f} | {v:.3g} | {n:.3g}')
    d=thick(T['3 days'],.005,3.,.4); print(f'302 GB, electron, 3 days, 0.5% lost: {d:.2f} nm, {d**3:.0f} nm3 a bit, {U.CELL/d**3:,.0f} times below a cell of today; glass for all bits {d**3*1e-21*2.2*U.BITS*1e6:.2f} ug, $'+' / '.join(f'{per_bit(d,e)*U.BITS:.1e}' for e in (0,1)))
    d=thick(T['10 years'],.005,3.,.4); print(f'the same, 10 years: {d:.2f} nm, {d**3:.0f} nm3, {U.CELL/d**3:,.0f} times')
    print('atom with the volume of one oxide atom, about 0.25 nm across: 0.016 nm3, so the atom itself is the limit, not the tunnel')
