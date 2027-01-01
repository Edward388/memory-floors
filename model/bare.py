#!/usr/bin/env python3
"""The shell taken apart, and then left out: bare flash chips on a wiring film, and a pressed film that is its own board and package. CALCULATED, NEVER BUILT. (good end, plain end)
Floor term changed: none (no floor holds a shell). V3.2, 20 words, memory alone."""
import math
import bits as B, speed as P, spread as W, v32 as V
R,Q,F,S,H,CI,M=B.R,B.Q,B.F,B.S,B.H,B.CI,B.M; e2=(0,1); K=W.K
PLANS={'160':((1,1,1),160),'best':((1,1.5,2,.3),96)}
# --- what replaces the package. All E unless said
FILM=(150.,400.); ROOM=3.          # $/m2 of a polyimide film with two copper layers, fine lines; film area over chip area, for the lines between chips and processor
BOND=P.BOND                        # one chip turned over and pressed on the film, with its bumps
COVER=(.3,1.)                      # glue, cover, and a plate that spreads the heat
LEFT=(.1,.2)                       # part of a full factory test that stays: shorts, contact, current at rest. The rest the machine does itself when it is switched on
SLIP=(.003,.03)                    # chips that are bad after so short a test: three times those of the quick test
# --- signal on the film
def loss(cm=10.,f=2.4,w=30e-6,t=8e-6,er=3.4,tan=.008):
    """dB on a copper line on polyimide at f GHz (half of 4.8 Gb/s): metal with skin depth, and film"""
    d=2.06e-6/math.sqrt(f); r=1.72e-8*1.3/(1.5*(w+t)*d); return cm/100*(8.686*r/100+91*f*math.sqrt(er*.7+.3)*tan)
def pads(data=80,pitch=45e-6,rows=2): return (data*1.5+60)*pitch/rows*1e3          # mm of chip edge: data, strobes and ground between, 60 for supply and commands
def bad(n,q,spare): return 1-(1-q)**n if not spare else 1-(1-q)**(n+1)-(n+1)*q*(1-q)**n
def flash(e,plan,L,t=(),r=20,cut=1):
    """(with package, without) pieces"""
    m=B.machine(e,*plan,L=L,k=cut,t=t,r=r); a=dict(m['o']); n=m['n']; die=CI.array((R.D32['gb']+R.D32['kv'])*Q.RES/m['avg'],L)*B.CUT[cut][e]/n; best=None
    for sp in (False,True):
        k=n+sp; b={x:a[x]*(1+(1/n if sp else 0)) for x in ('cells','reading circuits')}; b['film in place of a package']=k*die*1e-6*ROOM*FILM[e]; b['putting chips on']=k*BOND[e]; b['cover, heat plate']=COVER[e]; b['test']=k*M.TEST[e]*LEFT[e]; q=bad(n,SLIP[e] if 'good' not in t else .001,sp)
        b['thrown away']=(1/(1-q)-1)*sum(b.values()); b['controller']=a['controller']; b['board, power']=a['board, power']
        if best is None or sum(b.values())<best[1]: best=(b,sum(b.values()),sp,q)
    return a,best[0],dict(n=n,die=die,spare=best[2],lost=best[3],W=m['W'],life=m['life'])
# --- pressed film. New: every bit must leave the film through a wire that film transistors drive
leave,wires=P.leave,P.wires
BARRIER=(5.,80.)                   # S (search extracts, market reports): $/m2 of a film that keeps water out; $5-9 to $40-80 in the same class. Both sides
SHEETTEST=(.2,1.); SHEETBAD=(.01,.1)        # E
def film(e,r=20,x=None,base=None):
    """(shell of our flash, with the wires off the film; own package)"""
    j=P.job(e,r); x=x or P.bestfilm(e,K); old={'film and lines':x['c'][0],'ends of lines':x['c'][1],'sensing':x['c'][2]}; a=dict(old,**{k:v for k,v in B.machine(e,1,1,1)['o'].items() if k not in ('cells','reading circuits')})
    lv=leave(e,j['Rb']); a={**old,'chips that take the bits off the film':lv[0],**{k:v for k,v in a.items() if k not in old}}; b=dict(old,**{'chips that take the bits off the film':lv[0],'cover against water':2*x['area']*BARRIER[e],'processor put on the film':BOND[e],'test':SHEETTEST[e]}); b['thrown away']=(1/(1-SHEETBAD[e])-1)*sum(b.values()); b['controller']=a['controller']; b['board, power']=a['board, power']; return a,b,dict(wires=lv[2],mm=lv[1],area=x['area'])
say={'cells':'Cells','reading circuits':'Circuits that read','packages':'Package, its board, and placing the chips','controller':'Controller (in the circuit wafer)','board, power':'Power chip, on the board of the processor','test':'Test','thrown away':'Thrown away'}
d=lambda v:' / '.join('&ndash;' if x is None else f'${x:,.1f}' if x<100 else f'${x:,.0f}' for x in v)
def table(what):
    """pieces before and after"""
    v=[film(e) for e in e2] if what=='film' else [flash(e,*PLANS[what]) for e in e2]; ks=list(dict.fromkeys(list(v[1][0])+list(v[1][1]))); o=[]
    for k in ks: o.append(F.row(say.get(k,k[0].upper()+k[1:]),*[d([v[e][i].get(k) for e in e2]) for i in (0,1)]))
    o.append(F.row('<b>All</b>',*['<b>'+d([sum(v[e][i].values()) for e in e2])+'</b>' for i in (0,1)])); return F.head('Piece','With a package','Without')+'\n'.join(o)+F.END
def sums(): return {n:[[sum(v[i].values()) for v in ([film(e) for e in e2] if n=='film' else [flash(e,*PLANS[n]) for e in e2])] for i in (0,1)] for n in ('160','best','film')}
def page():
    return '''<h3 id="bare">Can we leave out the package?</h3>
<p><b>On paper yes, but it saves little for flash: $1 or $2.</b> For the pressed film it is the natural way, since the film can be its own board. Calculated, not built; good / plain. Memory alone, DeepSeek V3.2, 20 words.</p>
<p><b>Flash, our machine with 160 layers.</b> Bare chips pressed on a plastic film with copper lines, 8 / 13 of them.</p>
'''+table('160')+'''
<p><b>Flash at its best point, 96 layers.</b></p>
'''+table('best')+'''
<p><b>Pressed film (a range from a theory, not a design).</b></p>
'''+table('film')+'''
<ul>
<li><b>Film got dearer, not cheaper, because we had left out a part:</b> the wires and chips that take the bits off it. With them it is $12 / $617 in a package and $8.9 / $670 without. The $7.6 / $126 we showed before was too low. In the plain case a large sheet with 10% losses costs more to throw away than a package saves.</li>
<li><b>The plain case of flash wins just with one spare chip.</b> A bad chip on the film cannot be replaced, so we put 13 chips where 12 are needed, and the machine leaves the bad one out. We let 0.3% / 3% bad chips through a short test. At 10% it would cost $110.</li>
<li><b>Can such a film carry 4.8 Gb/s?</b> By our calculation 10 cm of line lose 2.8 dB at 4.8 Gb/s, and 2.4 at 3.6. A bit lasts 208 ps and a pad needs about 55 to rise. Chips that drive displays sit on such film and take <a href="https://www.paradetech.com/products/tc2101/">2.1 Gb/s a lane</a>. Cables of the same plastic have been measured <a href="https://www.magazines007.com/pdf/LCP%20Flex%20Feature%201_25_07.pdf">at 5 and 10 Gb/s</a>, and got worse when damp. So each half exists. We found nobody who showed 80 such lines beside a bare flash chip.</li>
<li><b>Room for the pads:</b> 80 data lines with ground and supply need 4.1 mm of chip edge in two rows at 45 um. Display chips are made <a href="https://global.sharp/corporate/info/rd/tj3/pdf/12.pdf">at 35 to 45 um</a>. Flash chips sold today have 8 data pads, so the chip must change.</li>
<li><b>Test in the factory shrinks to 10% / 20%,</b> if the machine tests itself each time it starts and keeps a map of dead places. <b>One condition:</b> no wrong answer may leave silently. So each read is checked with a code, also in use, and a read that fails is done again or taken from the SSD. Proved in Lean: as long as the number of wrong bits stays below what the code can tell, whatever it gives back is right. With more wrong bits than that, a wrong answer can slip through with a small chance; a checksum makes the chance smaller, not zero.</li>
<li><b>Not ours:</b> chips on film are how displays are built, bare flash on a board is in cheap memory cards, and packaging on large panels is sold. A <a href="https://patents.google.com/patent/US20180196763A1/en">patent</a> describes a memory module on bendable film and simulates 2.7 Gb/s. We found no bare flash on film at this width.</li>
<li><b>Weakest numbers:</b> the price of the film ($150 / $400 a m<sup>2</sup>), of pressing a chip ($0.05 / $0.20), and how many bad chips slip through. All three are our estimates.</li>
</ul>
'''
if __name__=='__main__':
    import re
    for n in ('160','best','film'): print('==',n); print(re.sub('<[^>]+>','|',table(n)).replace('||','|')); print([ (film(e)[2] if n=='film' else flash(e,*PLANS[n])[2]) for e in e2])
    print('sums',sums())
    print('signal: loss dB at 5, 10, 20 cm, 4.8 Gb/s:',[round(loss(c),1) for c in (5,10,20)],'at 3.6:',[round(loss(c,1.8),1) for c in (5,10,20)],f'; length of a bit at 4.8 Gb/s {1e12/4.8e9:.0f} ps; pad of 1 pF with two ends of 50 ohm: {25*1e-12*2.2*1e12:.0f} ps to rise; chip edge for 80 data pins {pads():.1f} mm in two rows, {pads(rows=1):.1f} in one')
    for e in e2:
        for sl in ((.001,.01),(.003,.03),(.01,.1)):
            o=SLIP; SLIP=sl; v=flash(e,*PLANS['160']); print(('good','plain')[e],'slip',sl[e],f'${sum(v[1].values()):.1f} spare {v[2]["spare"]}, with a package ${sum(v[0].values()):.1f}'); SLIP=o
