#!/usr/bin/env python3
"""Pass voltage against electricity and life. DeepSeek 671B, one user, 1 bit, 332 layers. CALCULATED, NEVER BUILT. (good end, plain end)
Filling the lines that are not read costs about C x V x V. Kioxia calls it the dominant part of a read (topics-83) and gives no share."""
import math
import fewer as F, passv as PV, spots as P, machine as MC
SHARE=(.9,.5)                                  # E: part of a read that goes as the square of the voltage. "dominant" -> more than half
KX=(102/8.,73/8.)                              # S: 332 layers, 3 bits, read by us from fig. 5(b) of Kioxia's page: 102 mJ for a GB, 73 with a smaller swing -> pJ for a bit. What is inside is not stated
BITS8=8e-3                                      # GB/s x pJ for a bit -> W
def cellpj(V,V0,pj,sh): return pj*(1-sh+sh*(V/V0)**2)
def watts(e,r,V,V0=None,pj=None,sh=None):      # everything: flash, way out, DRAM
    o=MC.ours(e,r); w=MC.need(e,r)[0]; return w*BITS8*(cellpj(V,V0 or PV.VREF[e],pj or MC.CELL[e],SHARE[e] if sh is None else sh)+MC.WAY[e])+o[2]
def stack(e,r,V,**k): return (watts(e,r,V,**k)-MC.ours(e,r)[2])/MC.ours(e,r)[3]
def life(e,r,V):
    n='at %.2f'%V; F.W[n]=PV.cell(1,(V,V)); return F.versus(P.D,n,e,r,1)[1]['life']
def z(x): return f'{x:,.0f}'
def table():
    r=[]
    for nm,e,V0,pj,sh in (('Plain: 30 pJ, half of it follows the voltage, from 5 V',1,5.,30.,.5),('Plain, from 6 V',1,6.,30.,.5),('Plain, from 6 V, 90% of it follows the voltage',1,6.,30.,.9),('With Kioxia\'s figure of 12.7 pJ, half, from 5 V',1,5.,KX[0],.5),('Good: 8 pJ, 90%, from 6 V',0,6.,8.,.9)):
        k=dict(V0=V0,pj=pj,sh=sh); r.append(F.row(nm,*[f'{z(watts(e,q,V0,**k))} &rarr; {z(watts(e,q,3.8,**k))} W' for q in (20,50)],*[f'{z(stack(e,q,V0,**k))} &rarr; {z(stack(e,q,3.8,**k))} W' for q in (20,50)]))
    return F.head('Assumption','All, 20 words','All, 50 words','Each stack, 20','Each stack, 50')+'\n'.join(r)+F.END
def svg():
    """two panels over one voltage axis: watts above, life below"""
    B,O='#257de0','#f47230'; X=lambda V:70+(6-V)/3.2*470; o=[]; a=o.append
    a('<div class="wide"><svg viewBox="0 0 700 590" style="width:100%;min-width:520px;max-width:760px" role="img" aria-label="Electricity and life against pass voltage at 20 words a second" font-family="inherit" font-size="13" fill="#111">')
    Y1=lambda w:240-w/200*200; Y2=lambda y:520-(math.log10(min(max(y,1),1e4)))/4*210
    a('<text x="70" y="22" fill="#555">Watts for the whole memory, 20 words a second</text><text x="70" y="292" fill="#555">Life in years, 20 words a second</text>')
    for w in (0,50,100,150,200): a(f'<line x1="70" x2="540" y1="{Y1(w):.0f}" y2="{Y1(w):.0f}" stroke="#e6e6ea"/><text x="62" y="{Y1(w)+4:.0f}" text-anchor="end" fill="#555">{w}</text>')
    for k in range(5): a(f'<line x1="70" x2="540" y1="{Y2(10**k):.0f}" y2="{Y2(10**k):.0f}" stroke="#e6e6ea"/><text x="62" y="{Y2(10**k)+4:.0f}" text-anchor="end" fill="#555">{10**k:,}</text>')
    for y in (258,538):
        for V in (6,5.5,5,4.5,4,3.5,3): a(f'<text x="{X(V):.0f}" y="{y}" text-anchor="middle" fill="#555">{V:g}</text>')
    a('<text x="305" y="560" text-anchor="middle" fill="#555">Pass voltage, volts</text>')
    a(f'<line x1="{X(3.8):.1f}" x2="{X(3.8):.1f}" y1="40" y2="520" stroke="#555" stroke-width="1.5" stroke-dasharray="6 4"/><text x="{X(3.8)+6:.0f}" y="38">3.8 V</text><line x1="70" x2="540" y1="{Y2(5):.0f}" y2="{Y2(5):.0f}" stroke="#555" stroke-width="1.5" stroke-dasharray="6 4"/><text x="548" y="{Y2(5)+4:.0f}">needed: 5 years</text>')
    line=lambda p,c,t:a(f'<polyline fill="none" stroke="{c}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round" points="{" ".join(f"{x:.1f},{y:.1f}" for x,y in p)}"><title>{t}</title></polyline>')
    for e,nm,lo in ((0,'good',2.8),(1,'plain',2.8)):
        V0=PV.VREF[e]; n=round((V0-lo)/.1); v=[V0-.1*i for i in range(n+1)]
        line([(X(x),Y1(watts(e,20,x))) for x in v],O,nm+', watts'); a(f'<text x="548" y="{Y1(watts(e,20,v[-1]))+4:.0f}">{nm}</text>')
        line([(X(x),Y2(life(e,20,x))) for x in v if x>=V0-.401],B if e==0 else O,nm+', life'); line([(X(x),Y2(life(e,20,x))) for x in v if x<=V0-.399],O,nm+', life, extended'); a(f'<text x="548" y="{Y2(life(e,20,v[-1]))+4:.0f}">{nm}</text>')
    pj=KX[0]; v=[6-.1*i for i in range(33)]; line([(X(x),Y1(watts(1,20,x,V0=6.,pj=pj,sh=.5))) for x in v],O,'plain, with Kioxia\'s figure'); a(f'<text x="548" y="{Y1(watts(1,20,2.8,V0=6.,pj=pj,sh=.5))-4:.0f}">plain, Kioxia\'s figure</text>')
    a(f'<rect x="70" y="574" width="14" height="4" fill="{B}"/><text x="90" y="581">rests on one measured step</text><rect x="290" y="574" width="14" height="4" fill="{O}"/><text x="310" y="581">calculated or extended by us, not measured</text></svg></div>'); return ''.join(o)
if __name__=='__main__':
    import re
    print(re.sub('<[^>]+>','|',table()).replace('||','|').replace('&rarr;','->'))
    for e in (0,1):
        V=PV.VREF[e]
        while V>=2.8-1e-9: print(f'{("good","plain")[e]} {V:.1f} V: {watts(e,20,V):.0f} W at 20, {watts(e,50,V):.0f} W at 50; life {life(e,20,V):.3g} / {life(e,50,V):.3g} y'); V=round(V-.4,2)
    print('HBM at 20 / 50 words: '+' / '.join('%.0f'%sum(MC.hbm(1,r)[1:3]) for r in (20,50)),'W. DDR5:',' / '.join('%.0f'%sum(MC.ddr(1,r)[1:3]) for r in (20,50)))
    # how much less disturbance is needed for 5 years, plain end
    def L(g,r,m):
        n='g%.2f'%g; c,a,b,d,x=F.W['C8, 332 layers, 1 bit']; F.W[n]=(c,a,b,d,(x[0],g)); return F.versus(m,n,1,r,1)[1]['life']
    for m in F.M:
        o=[]
        for r in (20,50):
            g=1.
            while L(g,r,m)<5: g+=.1
            o.append(g)
        g0=F.ours(m,'C8, 332 layers, 1 bit',1,20,1,False)['life']; print(f'less disturbance needed for 5 years, plain: {m}: {o[0]:.1f} at 20 words, {o[1]:.1f} at 50; without guessing ahead at 20: {5/g0:.1f}')
    R=F.S.STO['charge trap']['R'][1]; print(f'reads a cell stands before it is rewritten, plain: {R:.1e}; 16 times that, at 25 / 52 us: {16*R*25e-6/60:.0f} / {16*R*52e-6/60:.0f} min')
