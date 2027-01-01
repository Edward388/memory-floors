#!/usr/bin/env python3
"""A film that breaks at 3 V when written and stands 5 years of reading. CALCULATED from published breakdown times of silicon oxide; not measured on our cell.
Floor term: circuits at line ends (a low writing voltage lets their switches be small)."""
import math
# S2 (a thesis, search extract, telling Wu et al. 1999): 1.8 nm of oxide, 3.3 V: 1 hour; 3.0 V: 2.6 days
V1,T1,V2,T2,D0=3.3,3600.,3.,2.6*86400,1.8
NV=math.log(T2/T1)/math.log(V1/V2)          # D: time goes as voltage to the power -NV. Others fitted 40 to 45, and 30 above 5.3 V (search extracts)
POW=(44.,30.)                               # good, plain
BETA=(1.5,1.)                               # E: how even the breaking times are (Weibull)
HEAT=(1.,100.)                              # E: times sooner at 85 degrees than at writing
F=1e-3                                      # share of cells that may be wrong on either side
PULSE=(1e-5,1e-6)                           # s, E: one writing pulse
YEARS=5*365.25*86400; CHOSEN=210.           # s: reading voltage on all the time; only while the cell is read, 21 billion times 10 ns
def volts(t,nm=D0,n=None):
    """V that break a film of nm in t seconds (63%). Thickness: V goes with nm (E)"""
    return V2*(T2/t)**(1/(n or NV))*nm/D0
def thick(v,t): return D0*v/volts(t)
def spare(vw,vr,e,stress,n=None,pulse=None):
    """times longer than `stress` until F of the unwritten cells break, if F stay unbroken after the pulse"""
    return (pulse or PULSE[e])*(vw/vr)**(n or POW[e])*(F/math.log(1/F))**(1/BETA[e])/(stress*HEAT[e])
def least(vr,e,stress,n=None): return vr*(stress*HEAT[e]/PULSE[e]/(F/math.log(1/F))**(1/BETA[e]))**(1/(n or POW[e]))
def leak(nm,area=4e-12): return area*10**(2.3-5.*(nm-1.2))      # E: A through an unbroken film at 1 V: about 200 A/cm2 at 1.2 nm, ten times less for each 0.2 nm more
if __name__=='__main__':
    print(f'power {NV:.1f}; check: 2.0 nm, 100 ns: {volts(1e-7,2.):.1f} V, measured 5.9 V (patent)'); print('1.2 nm, 100 ns:',round(volts(1e-7,1.2),2),'V; measured: around 3 V in the newest transistors, thickness not told in the extract')
    for v in (2.5,3.,3.5,4.,6.): print(f'breaks at {v} V in 1 / 10 us: {thick(v,1e-6):.2f} / {thick(v,1e-5):.2f} nm, leaks {leak(thick(v,1e-5))*1e9:.2g} nA')
    for s,nm in ((CHOSEN,'while read'),(YEARS,'always on')):
        for vr in (.5,1.,1.5,2.): print(nm,f'read {vr} V: spare at 3 V',[f'{spare(3.,vr,e,s):.1e}' for e in (0,1)],'least writing V',[round(least(vr,e,s),2) for e in (0,1)],'if power is 44 but the rest plain',round(least(vr,1,s,44.),2))
