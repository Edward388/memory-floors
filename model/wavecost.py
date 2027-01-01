#!/usr/bin/env python3
"""Cost of the short wave of 2 to 16 lines, in its best case: thresholds spread 0.01 to 0.03 V (results/wave_short.txt), not the 0.06 V and more that were measured. Electricity is left out, as in the pass line of docs/wave_sim.md, section 6. usage: wavecost.py [again]"""
import sys,lots as L
CASE=(('short wave','wave',{}),)
if __name__=='__main__':
    f=L.R_/'wave_cost.txt'
    if 'again' in sys.argv: nm,k,c,d=next(L.run(200,CASE)); ok=f.read_text().strip().endswith(L.H.first(c)); print('ok' if ok else 'OFF'); sys.exit(not ok)
    nm,k,c,d=next(L.run(L.N,CASE)); s=L.RS.sums(c,(11,40,62,1123)); f.write_text('short wave | '+' '.join(f'{a} {b:.4g}' for a,b in s.items())+' | '+L.H.first(c)+'\n'); print(f.read_text())
