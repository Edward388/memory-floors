#!/usr/bin/env python3
"""Cost against speed for one person, memory alone, V3.2: flash and pressed film, up to the speed one person gets from HBM; what $10 buys; and the cost when so many are made. CALCULATED, NEVER BUILT. (good end, plain end)
Floor term changed: circuits for speed."""
import math
import bits as B, speed as P, scale as C, bare as X, v32 as V
R,Q,F,S,H,CI,M=B.R,B.Q,B.F,B.S,B.H,B.CI,B.M; e2=(0,1); D=R.D32; RS=(20,50,100,200,250)
HOT,DESK=30.,300.                 # W: a package, as before; E: a desk machine, memory alone, about one graphics card
ONE=250.                          # S: NVIDIA, March 2025: over 250 words a second for one person, DeepSeek-R1 671B, 8 B200 (HBM3E), 4 bits. Not V3.2. The same page gives no speed for HBM4, and we found none measured
H4=(3300.,2800.)                  # S (press): GB/s of one HBM4 stack of 36 GB, Samsung / Micron
def steps(e,r,tau): return r/D['s'][e]*183*tau               # share of the time spent waiting for reads that depend on one another: 61 layers x 3
def flash(e,r,plan=(1,1,1),L=160,t=()):
    """with packages enough for the heat"""
    m=B.machine(e,*plan,L=L,t=t,r=r)
    if m is None: return None      # waiting alone fills the time
    o=dict(m['o']); p=max(1,round(m['n']/20),math.ceil(m['W']/HOT)); n=math.ceil(m['n']/p)*p; bad=.001 if 'good' in t else H.BAD[e]
    o['packages']=p*H.BIG[e]+n*Q.WIRE[e]; o['test']=n*M.TEST[e]*H.QUICK; o['thrown away']=((1/(1-bad))**(n/p)-1)*sum(o[k] for k in ('cells','reading circuits','packages','test')); return dict(cost=sum(o.values()),W=m['W'],life=m['life'],n=n,p=p,o=o,mm=m['mm'],fl=m['fl'],wait=steps(e,r,CI.TR[e]*B.slow(e,L,1)))
def film(e,r):
    """pressed film with its own package, and the chips that take the bits off it"""
    o=P.J; P.J=[P.job(0,r),P.job(1,r)]
    try:
        x=P.bestfilm(e,X.K)
        if not x: return None
        b=X.film(e,r,x)[1]; l=x['n']*2e-7*P.CAP; w=[P.J[e]['Rb']*l*2.25*(1+x['n']/x['k']*f) for f in (0,.5)]; out=.25*P.J[e]["Rb"]*20e-12*(1.,9.)[e]         # E: a wire off the film, 20 pF, swinging 1 or 3 V, half of the bits change it
        return dict(cost=sum(b.values()),W=[y+out for y in w],o=b,x=x)
    finally: P.J=o
def hbm4(e):
    """(stacks, words a second if the memory alone were the limit)"""
    f,d,_,need,_=R.traffic(D,e,1.); n=math.ceil((D['gb']+need)/36); return n,n*H4[e]/(f+d)
def compute(e,r): m=flash(e,r); return m and m['mm']                          # mm2 of multipliers, 28 nm
def edge(f,lo,hi,good):
    """largest speed at which good(f(r))"""
    ok=lambda v:v is not None and (not isinstance(v,tuple) or v[0] is not None) and good(v)
    if not ok(f(lo)): return 0.
    for _ in range(40):
        m=math.sqrt(lo*hi); lo,hi=(m,hi) if ok(f(m)) else (lo,m)
    return lo
def under(target=10.): return [(0.,edge(lambda r:film(e,r),.05,1000,lambda y:y and y['cost']<=target)) for e in e2]
def least_flash():
    """the cheapest flash machine at one word a second, any life, any bits and layers"""
    return [min((flash(e,1.,p,L)['cost'],p,L) for p,L in [((b,b,b),L) for b in B.BITS for L in (332,430,500)]) for e in e2]
# --- sold at cost
DESIGN=(5e7,3e8)                  # E: drawing, masks and trials of a new flash chip with known cells
def sold(e,q,kind):
    """$ for each machine when q are made. rent: in a flash plant that exists; own: a new factory for it"""
    if kind=='film': o=C.options()[4]; y=film(e,20); return dict(o,end=[y['cost']]*2)['end'][e]+max(0,o['F'][e]*max(1.,q/o['life'][e])/q-o['F'][e]/o['life'][e])+o['dev'][e]/q
    c=flash(e,20)['cost']
    if kind=='rent': return c+DESIGN[e]/q
    w=C.area(e,160,1.); l=C.WPM[e]*12*C.AGE[e]/w; return c-C.FLASHFAB/l+C.FLASHFAB*max(1.,q/l)/q+DESIGN[e]/q
d=lambda v:' / '.join('none' if x is None else f'${x:,.0f}' if x>=10 else f'${x:.1f}' for x in v); g=lambda v,f='.0f':' / '.join(format(x,f) for x in v)
def table():
    o=[]
    for r in RS:
        a=[flash(e,r) for e in e2]; y=[film(e,r) for e in e2]; x=[R.ddr(D,e,r)[0] for e in e2]; h=[R.hbm(D,e,r)[0] for e in e2]
        o.append(F.row(str(r),'<b>'+d([m['cost'] for m in a])+'</b>',' / '.join(F.z2(m['life']) for m in a),g([m['W'] for m in a]),d([m and m['cost'] for m in y]),' / '.join('&ndash;' if not m else f'{m["W"][0]:.0f} to {m["W"][1]:,.0f}' for m in y),d(x),d(h),g([compute(e,r) for e in e2])))
    return F.head('Words a second, one person','Flash, 160 layers','Life, years','Reading, W','Pressed film (from a theory)','Film, W: chosen lines to all lines','DDR5','HBM3E','Multipliers needed, mm2').replace('<table>','<table style="min-width:60em">')+'\n'.join(o)+F.END
def made():
    o=[]
    for q,n in ((1e4,'10,000'),(1e6,'1 million'),(1e8,'100 million')): o.append(F.row(n,*[d([sold(e,q,k) for e in e2]) for k in ('rent','own','film')]))
    return F.head('Machines made','Flash, in a plant that exists','Flash, with a new plant of its own','Pressed film, new plant')+'\n'.join(o)+F.END
COL=(('Flash, 160 layers','#2a78d6'),('DDR5','#1baf7a'),('HBM3E','#eda100'),('Pressed film','#4a3aa7'))
def svg():
    W,H=760,400; x0,x1,y0,y1=64,560,24,340; X=lambda r:x0+math.log(r/20)/math.log(250/20)*(x1-x0); Y=lambda c:y1-(math.log10(c)-.7)/3.3*(y1-y0); s=[]
    for c in (10,100,1000,10000): s.append(f'<line x1="{x0}" y1="{Y(c):.0f}" x2="{x1}" y2="{Y(c):.0f}" stroke="#ddd"/><text x="{x0-6}" y="{Y(c)+4:.0f}" text-anchor="end">${c:,}</text>')
    for r in RS: s.append(f'<line x1="{X(r):.0f}" y1="{y0}" x2="{X(r):.0f}" y2="{y1}" stroke="#eee"/><text x="{X(r)-(6 if r==200 else -6 if r==250 else 0):.0f}" y="{y1+18}" text-anchor="middle">{r}</text>')
    fs=(lambda e,r:flash(e,r)['cost'],lambda e,r:R.ddr(D,e,r)[0],lambda e,r:R.hbm(D,e,r)[0],lambda e,r:film(e,r)['cost']); rr=[20*(250/20)**(k/16) for k in range(17)]; lab=[]
    for (n,c),f in zip(COL,fs):
        for e in e2:
            q=[(r,f(e,r)) for r in rr]; s.append(f'<polyline points="{" ".join(f"{X(r):.1f},{Y(v):.1f}" for r,v in q)}" fill="none" stroke="{c}" stroke-width="2"'+(' stroke-dasharray="5 4"' if e else '')+f'><title>{n}, {("good","plain")[e]}: ${q[0][1]:,.0f} at 20 words, ${q[-1][1]:,.0f} at 250</title></polyline>'); lab.append([Y(q[-1][1]),f'{n}, {("good","plain")[e]}',c])
    last=-99
    for y,n,c in sorted(lab): z=max(y,last+15); last=z; s.append(f'<line x1="{x1+2}" y1="{y:.0f}" x2="{x1+12}" y2="{z:.0f}" stroke="{c}" stroke-width="2"/><text x="{x1+16}" y="{z+4:.0f}">{n}</text>')
    s.append(f'<text x="{(x0+x1)/2:.0f}" y="{y1+40}" text-anchor="middle">words a second, for one person</text>')
    return f'<svg viewBox="0 0 {W} {H}" style="width:100%;min-width:640px;max-width:860px" role="img" aria-label="Cost of the memory against the speed for one person, for flash, film, DDR5 and HBM" font-family="inherit" font-size="12" fill="#111">'+''.join(s)+'</svg>'
def page():
    return '''<h3 id="fast">How fast for one person, and for how much?</h3>
<p><b>The aim in three lines:</b> memory under $10, DeepSeek V3.2 as a whole, and a speed that one person cannot tell from HBM. <b>We do not reach it. On paper flash reaches the speed but not $10. Film reaches $10 in the good case of a theory, and then at 26 words a second.</b></p>
<p>Memory alone. Solid: good assumptions. Broken: plain. The film is its own package here, and it is a range from a theory and not a design. Calculated, not built.</p>
<div class="wide">'''+svg()+'''</div>
'''+table()+'''
<ul>
<li><b>One person, equal at 250 words a second.</b> That is the fastest we found measured for one person with a model of this size on HBM: <a href="https://developer.nvidia.com/blog/nvidia-blackwell-delivers-world-record-deepseek-r1-inference-performance/">over 250 words a second</a>, DeepSeek-R1 on eight processors with HBM3E. On paper our flash gives the same speed for $128 / $501, against $1,123 / $1,581. Many people at once are another matter: HBM serves them and ours does not.</li>
<li><b>For HBM4 we found no measured speed for one person.</b> Nine stacks could send enough for 1,850 / 1,400 words a second if memory were the limit. It is not: the measured 250 words are 6 to 7% of what the memory of those eight processors could send. Computing and the links between processors stop it before that.</li>
<li><b>Where the processor stops us:</b> multipliers for V3.2 fill a chip of 800 mm<sup>2</sup> at about 540 / 230 words, at 28 nm. So in the plain case 250 words need more than one such chip. Before our <a href="#busy">timetable</a> we had said 2,150 / 600.</li>
<li><b>Under $10:</b> flash never. The cheapest flash machine of any kind, at 1 word a second, costs $16 / $31. Film: 26 words with good assumptions, and no speed at all with plain ones.</li>
<li><b>Five years:</b> with good assumptions at every speed here. With plain ones flash holds five years up to 47 words a second; at 250 it lasts 0.9 years. How long film lasts is not known.</li>
<li><b>Electricity:</b> if the memory may use 300 W, flash can go to 295 / 75 words. At 250 it uses 254 / 1,000 W. The plain case is too hot for a desk.</li>
<li><b>With the three open tricks</b> (3.8 V, 8 layers on one charge, bad chips found early) 250 words would cost $110 / $370 and last over 15 years, at 200 / 780 W. If confirmed.</li>
<li>This table uses more packages than the table at the top, so that none gets hotter than 30 W. Fewer chips in a package also means less thrown away, so the plain case is a little lower: $125 and not $133 at 50 words.</li>
</ul>
<p><b>Sold at cost, what would one machine cost?</b> The memory alone, 20 words a second, good / plain. The earliest ones are very dear, because the design and the factory are shared by few.</p>
'''+made()+'''
<p>Design, masks and trials of a new flash chip: $50 / $300 million, our guess. A new flash plant is $11.3 billion. <b>With 10,000 machines each would cost $5,000 to $30,000 even in a plant that exists,</b> more than the HBM it replaces. With flash from a plant that exists, it is cheaper than DDR5 after about 140,000 / 550,000 machines.</p>
'''
if __name__=='__main__':
    import re
    for t in (table(),made()): print(re.sub('<[^>]+>','|',t).replace('||','|'),'\n')
    print('HBM4: stacks, words a second if memory were the only limit:',[hbm4(e) for e in e2],'; measured for one person, HBM3E, 8 chips:',ONE,'= share of what 8 x 8 TB/s would allow:',[round(ONE/(64000/sum(R.traffic(D,e,1.)[:2])),3) for e in e2])
    print('waiting for reads in a row, share of time at 20, 250:',[[round(flash(e,r)['wait'],3) for e in e2] for r in (20,250)],'; multipliers fill a chip of 800 mm2 at',[round(edge(lambda r:compute(e,r),1,1e5,lambda a:a<=800)) for e in e2],'words')
    print('under $10: flash never; cheapest flash machine of all at 1 word:',least_flash()); print('   film:',under(),'good end pieces at 20:',{k:round(v,2) for k,v in film(0,20)['o'].items()})
    for n,f in (('flash 160',lambda e,r:flash(e,r)),('best point',lambda e,r:flash(e,r,(1,1.5,2,.3),96))):
        print(n,'fastest with 5 years:',[round(edge(lambda r:f(e,r),1,1e4,lambda m:m['life']>=5)) for e in e2],'; under 300 W:',[round(edge(lambda r:f(e,r),1,1e4,lambda m:m['W']<=DESK)) for e in e2],'; under DDR5/10 at the same speed:',[round(edge(lambda r:(f(e,r),R.ddr(D,e,r)[0]),1,1e3,lambda m:m[0]['cost']<=m[1]/10)) for e in e2])
    a=[flash(e,250,t=('volt','layers','good')) for e in e2]; print('250 words with the three open tricks:',[(round(m['cost']),round(m['life'],1),round(m['W'])) for m in a])
