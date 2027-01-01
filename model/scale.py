#!/usr/bin/env python3
"""How far down can each kind of memory go as more are made? cost = material + process + factories / number made (lean/Speed.lean). One machine: DeepSeek V3.2, 302 GB, 20 words. CALCULATED, NEVER BUILT. (good end, plain end)
usage: scale.py [svg]"""
import math,sys
import bits as B, speed as P
F,CI,S,Q=B.F,B.CI,B.S,B.Q; e2=(0,1); J=P.J
def shell(m): return sum(v for k,v in m['o'].items() if k not in ('cells','reading circuits'))
# factories: $, and machines one factory makes before it is worn out
FLASHFAB=11.3e9; WPM=(115e3,65e3); AGE=(10,7)                 # S2: 1.8 trillion yen for a new building (press, 2026); wafers a month of such a building: 110-120 thousand of an older or 60-65 thousand of a newer generation (bank note, press). E: years
GLASS=6.95e9; SHEET=.12e6*12*2.94*3.37                          # S press: 45.8 billion yuan, 120,000 sheets a month of 2.94 x 3.37 m
ROLL=(5e7,3e8); WEB=(1.*10*525600*.5,1.*5*525600*.5)            # E: $ of a line that presses 0.1 um lines; m2 of one layer a year: width m x m a minute, half of the time
DEV=(5e8,2e9)                                                  # E: development of a process new to a flash plant
def flashlike(e,plan,L,fast=1.):
    o=CI.MM; CI.MM=tuple(x/fast for x in o)
    try: return B.machine(e,*plan,L=L)
    finally: CI.MM=o
def area(e,L,bits): return CI.array(J[e]['N']/8e9/Q.CODE*Q.RES/bits,L)/(S.A*.85)        # flash wafers
def options():
    o=[]
    def add(n,lim,c,f,life,ok,why,made,dev=(0,0)): o.append(dict(n=n,end=c,F=f,life=life,ok=ok,why=why,made=made,dev=dev))
    def fl(n,pl,L,why,made,fast=(1,1),dev=(0,0),avg=(1,1)):
        m=[flashlike(e,pl[e],L[e],fast[e]) for e in e2]; w=[area(e,L[e],m[e]['avg']) for e in e2]; add(n,0,[x['cost'] for x in m],(FLASHFAB,)*2,[(WPM[0] if L[e]<=128 else WPM[e])*12*AGE[e]/w[e] for e in e2],True,why,made,dev); return m
    one=((1,1,1),)*2
    fl('Flash, 1 bit, our machine today',one,(160,160),'stacking and etching of layers; package and test at the plain end','cells sold, machine on paper')
    fl('Flash at its best point, 1 to 3 bits',((1,2.5,3,.7),(1,1.5,2,.3)),(430,96),'the same, and wear','cells sold, machine on paper')
    best=[min(((flashlike(e,(1,1,1),L,5)['cost'],L) for L in B.LAY)) for e in e2]
    fl('Written once, on a flash line',one,(best[0][1],best[1][1]),'the same stack of layers as flash, 1 bit in a cell','patents for the stack; flat kind was sold',(5,5),DEV)
    for n,k,Fc,ly,why in (('Crossing lines, display plant, 1.5 um','display plant, lines of 1.5 um',(GLASS,)*2,(SHEET*25,SHEET*17.5),'area: lines too wide'),('Crossing lines, pressed by rolls, 0.1 um','rolls that press lines, 0.1 um',ROLL,(WEB[0]*10,WEB[1]*7),'the wires that take the bits off the film')):
        x=[P.bestfilm(e,k) for e in e2]; sh=[shell(B.machine(e,1,1,1)) for e in e2]; add(n,0,[x[e]['cost']+sh[e]+P.leave(e,J[e]['Rb'])[0] for e in e2],Fc,[ly[e]/(x[e]['area']*x[e]['L']) for e in e2],True,why,'printed memories of tens of bits were sold; this was not made',DEV)
    return o
def best_layers(): return [min((flashlike(e,(1,1,1),L,5)['cost'],L) for L in B.LAY)[1] for e in e2]
def unit(o,e,q):
    f=o['F'][e]; l=o['life'][e]; run=max(0.,o['end'][e]-f/l); return run+f*max(1.,q/l)/q+o['dev'][e]/q
def crosses(a,b,e):
    """machines made when a gets cheaper than b has become for good"""
    for i in range(300,1101):
        q=10**(i/100)
        if unit(a,e,q)<b['end'][e]: return q
def brain():
    print('3. like a brain, one thing at a time')
    for e in e2:
        m=B.machine(e,1,1,1); r=303*J[e]['pas']; sl=B.slow(e,332,1); arr=CI.array(J[e]['N']/8e9/Q.CODE*Q.RES); c=lambda fl:max(0.,CI.kb(e,fl,sl)*CI.MM[e]-arr)*CI.CW[e]/(S.A*CI.YC)
        print(f'   {("good","plain")[e]}: read only what is asked: {J[e]["fl"]:.0f} GB/s instead of {r:.0f}; circuits ${c(J[e]["fl"]):.1f} instead of ${c(r):.0f}')
COL=('#257de0','#0f9d6b','#8a5bd6','#c2410c','#b8860b')
def svg():
    W,H=760,430; x0,x1,y0,y1=64,560,24,370; X=lambda q:x0+(math.log10(q)-3)/7*(x1-x0); Y=lambda c:y1-(math.log10(c)-0)/5*(y1-y0); o=options(); s=[]
    for d in range(3,11): s.append(f'<line x1="{X(10**d):.0f}" y1="{y0}" x2="{X(10**d):.0f}" y2="{y1}" stroke="#ddd"/><text x="{X(10**d):.0f}" y="{y1+18}" text-anchor="middle">{({3:"1,000",4:"10,000",5:"100,000",6:"1 million",7:"10 million",8:"100 million",9:"1 billion",10:"10 billion"})[d]}</text>' if d%2 else f'<line x1="{X(10**d):.0f}" y1="{y0}" x2="{X(10**d):.0f}" y2="{y1}" stroke="#eee"/>')
    for d in range(0,6): s.append(f'<line x1="{x0}" y1="{Y(10**d):.0f}" x2="{x1}" y2="{Y(10**d):.0f}" stroke="#ddd"/><text x="{x0-6}" y="{Y(10**d)+4:.0f}" text-anchor="end">${10**d:,}</text>')
    ends=sorted([(Y(max(1,unit(a,0,1e10))),i) for i,a in enumerate(o)]); last=-99; lab={}
    for y,i in ends: last=max(y,last+30); lab[i]=last
    sh=min(0,y1-6-max(lab.values())-14)
    for i,a in enumerate(o):
        for e in e2:
            p=[(X(10**(k/20)),Y(unit(a,e,10**(k/20)))) for k in range(60,201)]; p=[(x,y) for x,y in p if y0<=y<=y1]; s.append(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x,y in p)}" fill="none" stroke="{COL[i]}" stroke-width="2"'+(' stroke-dasharray="5 4"' if e else '')+'/>')
        y=lab[i]+sh; t=a['n'].split(', '); s.append(f'<line x1="{x1+2}" y1="{Y(unit(a,0,1e10)):.0f}" x2="{x1+12}" y2="{y:.0f}" stroke="{COL[i]}"/><text x="{x1+16}" y="{y:.0f}">{t[0]}</text><text x="{x1+16}" y="{y+14:.0f}" fill="#555">{", ".join(t[1:])}</text>')
    s.append(f'<text x="{(x0+x1)/2:.0f}" y="{y1+42}" text-anchor="middle">machines made so far, all with new factories</text>')
    return f'<svg viewBox="0 0 {W} {H}" style="width:100%;min-width:640px;max-width:860px" role="img" aria-label="Cost of one machine against the number made, for five kinds of memory" font-family="inherit" font-size="12" fill="#111">'+''.join(s)+'</svg>'
if __name__=='__main__':
    if 'svg' in sys.argv: print(svg()); sys.exit()
    o=options(); print('1. cost of memory for one machine, good / plain, after so many machines; then where it stops')
    print('   layers of the memory written once:',best_layers()); [print('   crossing lines:',k,[(lambda x:{z:(round(v,7) if not isinstance(v,tuple) else [round(t,2) for t in v]) for z,v in x.items()})(P.bestfilm(e,k)) for e in e2]) for k in P.FAB]
    for a in o:
        print(f'   {a["n"]}: '+'; '.join(f'1e{d}: '+' / '.join(f'{unit(a,e,10**d):,.0f}' for e in e2) for d in (4,5,6,7,8,9))+f' | stops at ${a["end"][0]:.1f} / ${a["end"][1]:.1f}, of it factory ${a["F"][0]/a["life"][0]:.2f} / ${a["F"][1]/a["life"][1]:.2f}; one factory makes {a["life"][0]:.1e} / {a["life"][1]:.1e} machines; stopped by {a["why"]}')
    print('2. machines made when it passes flash'); b=o[0],o[1]
    for a in o[2:]: print(f'   {a["n"]}: '+'; '.join(f'against {x["n"]}: '+' / '.join((lambda q:f'{q:.1e}' if q else 'never')(crosses(a,x,e)) for e in e2) for x in b))
    print(f'   flash made in 2025: about 1,040 EB (market report) = {1040e9/(J[0]["N"]/8e9):.1e} machines')
    brain()
    n=84*1.; a=671e9/8e9*815; print(f'4. weights fixed in metal (Taalas HC1: 8 billion weights on 815 mm2, 6 nm): {a:,.0f} mm2 = {a/S.A:.2f} wafers with no loss, {a/815:.0f} different chips; other weights need new masks for each of them: 2 x {a/815:.0f} = {2*a/815:.0f} masks')
    print(f'5. tape at $5.11 a TB (price, Dec 2026): ${.302*5.11:.2f} for 302 GB, and {J[0]["fl"]/0.4:.0f} drives for the speed; disc at $2.10 each for 25 GB (old price of a run of 10,000): ${13*2.1:.0f}')
