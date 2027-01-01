#!/usr/bin/env python3
"""One ruler: cost of making the memory that holds a trillion weights, for one person, at 20, 50 or 100 words a second. CALCULATED, NEVER BUILT. (good end, plain end)
Memory side only, with packages, test, controller and board on every side. No processor. 128K words of conversation in DRAM."""
import math
import fifty as Q, shell as H, steps as T
F,S,M,P,MA=Q.F,Q.S,Q.M,Q.P,Q.H; CI=Q.CI; e2=(0,1)
ALW,EXB=[x*8/y for x,y in zip(Q.perpass(3)[:2],(16.6,20.4))]          # bits of a weight, always-read part and experts, in the 281 GiB file of DeepSeek
# S: shapes of Kimi K3 from its config: 92 layers x 896 experts, 16 chosen, 3 x 3584 x 3072 weights each (three matrices is our reading). 104.2 billion for a word; files 1,560.9 GB
E1=3*3584*3072/1e9; K3E=92*896*E1; K3X=92*16*E1; K3A=104.2-K3X; K3R=1560.9-K3E*4.25/8
# n: words checked in one pass; tau: words kept; s: measured speed-up; draft: GB in DRAM and reads of it for a pass
DS=dict(name='DeepSeek 671B',size=.671,gb=Q.FILE[3],a=Q.perpass(3)[0]+.55,x=Q.perpass(3)[1],xs=Q.perpass(3)[2],kv=9.2,N=32,n=(2,2),tau=(1.9,1.85),s=(1.9,1.85),draft=((0,0),(0,0)))
# V3.2: same size; an indexer picks 2,048 earlier words. S: shapes from its config: 1,536 -> 64 x 128 and 7,168 -> 128 in each of 61 layers and the MTP layer (D: 0.84 billion more weights, read in every pass). 16 bits each, as in the two tested files of 4 bits
IW=(1536*64*128+7168*128)*62/1e9
def v32(w=3):
    """kv: GB kept for 128K words, with the indexer's keys; kvr: GB read in a pass, at worst one page of 16 KB for each word kept"""
    a,x,xs=Q.perpass(w); b=a*8/16.6; return dict(DS,name='DeepSeek V3.2',gb=Q.FILE[w]+IW*2,a=a+.55*b/ALW+IW*2,x=x,xs=xs,kv=9.2*(1+128/1152),kvr=(128*131072+2048*16384)*61/1e9)
K3=dict(name='Kimi K3, 2.8 trillion',size=2.78,gb=K3E*EXB/8+57.2*ALW/8,a=K3A*ALW/8,x=K3X*EXB/8,xs=K3E*EXB/8,kv=3.84,N=56,n=(9,4),tau=(4.11,2.66),s=(4.11*435/110/6.42,2.15),draft=((10,1),(6,3)),state=2)          # state: one 2 GB DRAM chip, for the part of the conversation rewritten with every word
# tau, s good: vLLM, DSpark: 4.11 on average of nine kinds of text; 110 -> 435 words/s with 6.42 kept. Plain: EAGLE-3.1 card: 2.66 on a mixed workload, 2.15 times faster for one user
D32=v32()
K3F=dict(K3,name='Kimi K3, files as released',gb=1560.9,a=K3A*K3R/57.2,x=K3X*4.25/8,xs=K3E*4.25/8)
LAYERS=160             # layers of our flash, 1 bit in a cell. 332 until Dec 31, 2026: see bits.py
import contextlib
@contextlib.contextmanager
def at(L):
    """count our flash with L layers instead"""
    global LAYERS
    o=LAYERS; LAYERS=L
    try: yield
    finally: LAYERS=o
def wafer(e,L): return (.8,1.)[e]+S.STO['charge trap']['k'][e]*L
def layer(e,L=None):
    """cost of a cell against one of 332 layers: the wafer, its layers, and bad chips that grow with layers"""
    L=L or LAYERS; return wafer(e,L)/wafer(e,332)*332/L*math.exp((.0003,.001)[e]*(L-332))
def slow(e,L=None):
    """time of a read against 332 layers: fewer cells in a string let more current through"""
    w=S.READ['wide']; t=lambda n:w['wl']+w['C']*.3/(3.3e-5/n*(1,.4)[e]); return t(L or LAYERS)/t(332)
def gap(cell,e,f): return F.gap(cell,e,f*S.shakes(LAYERS)/S.shakes(332))      # seconds until a place read f times a second must be rewritten
def charge(m=1): return .5*LAYERS/332*(1/m+2*(m-1)/(m*LAYERS))+.5               # electricity of a read against 332 layers, one at a time: half fills the plates
PINS,DIE=48.,80.       # E: GB/s of a flash chip with 80 data pins; largest flash chip, mm2
def traffic(m,e,r,spec=True):
    """GB/s from flash, GB/s from DRAM, passes a second that wear, GB of DRAM needed"""
    n,t,s=(m['n'][e],m['tau'][e],m['s'][e]) if spec else (1,1.,1.); k=1+(n-1)*(1-F.OV[e]); ex=m['N']*(1-(1-1/m['N'])**k)
    d,c=m['draft'][e] if spec else (0,0); return (m['a']+m['x']*ex)*r/s,(m.get('kvr',m['kv'])+d*c)*r/s,r/t,m['kv']+d+1,ex/m['N']
def dram(need,bw):
    """16 Gb chips with 16 pins at 6.4 Gb/s, as in the machine at the top"""
    return max(16,math.ceil(need/4)*4,math.ceil(bw/12.8/2)*4)
def life(m,e,pas,ex,cell,harm=1.,skip=0.,a=True):
    """years with places changed at each rewrite. skip: share of the most-read experts kept in DRAM; a: always-read part in flash"""
    q=[math.exp(F.SK[e]*x) for x in F.ZQ]; t=sum(q); q=sorted(q)[:round(F.NX*(1-skip))]; c=([(m['a'],pas)] if a else [])+[(m['xs']/F.NX,pas*min(1.,ex*F.NX*x/t)) for x in q]
    E=F.cyc(cell,e); return E*sum(g for g,_ in c)/sum(g/gap(cell,e,f/harm) for g,f in c)/F.Y
SRAM=(8.5,35.)         # mm2 for 4 MB in the circuit wafer: cells of 0.127 um2 (28 nm class) or 0.525 (65 nm class), times two for the rest. E; model/nodram.py
def ours(m,e,r,*a,**k):
    """the cheapest speed of reading above the average, from the timetable (timing.py); DeepSeek V3: at the average"""
    if m.get('name')!='DeepSeek V3.2' and 'Kimi' not in m['name']: return _ours(m,e,r,*a,**k)
    import timing as T
    o=_ours(m,e,r,*a,**k); own=k.get('zero') is None; return T.choose(lambda up:_ours(m,e,r,*a,**dict(k,up=up)),e,r,m,o['fl'],CI.TR[e]*slow(e),o['dr'] if own else None)
def _ours(m,e,r,cell=P.BASE,spec=None,layers=1,warm=False,hot=0.,share=None,zero=None,up=1.):
    if spec is None: spec=traffic(m,e,r)[0]<traffic(m,e,r,False)[0]
    ov=F.OV
    if share: F.OV=(share,)*2
    fl,dr,pas,need,ex=traffic(m,e,r,spec); F.OV=ov; per=r/(m['s'][e] if spec else 1); h=Q.wear(layers,e) if layers>1 else 1.; gb=m['gb']
    q=[math.exp(F.SK[e]*x) for x in F.ZQ]; q.sort(); top=sum(q[round(F.NX*(1-hot)):])/sum(q) if hot else 0.
    if warm: fl-=m['a']*per; dr+=m['a']*per; need+=m['a']
    if hot: y=m['x']*ex*m['N']*top*per; fl-=y; dr+=y; need+=m['xs']*hot
    D=dram(need,dr*up); mm=0.
    if zero is not None: gb+=m['kv']*zero[e]+(m['draft'][e][0] if spec else 0); fl+=dr; dr=0.; D=m.get('state',0); mm=SRAM[e]      # conversation in 1-bit flash; zero: times its size set aside
    c=P.cost(1,e)*gb*Q.RES/P.WIDE[e]*layer(e); n=max(8,math.ceil(fl*up*Q.CODE/PINS/4)*4,math.ceil(CI.array(gb*Q.RES,LAYERS)/DIE/4)*4); k=n+D/2; packs=max(1,round(k/20))
    o={'cells':c,'reading circuits':CI.cost(e,gb*Q.RES,fl*up,c,1,slow(e),h,LAYERS)+mm*CI.CW[e]/(S.A*CI.YC),'DRAM':D*S.DDR[e],'packages':packs*H.BIG[e]+k*Q.WIRE[e],'test':k*M.TEST[e]*H.QUICK,'controller':H.CMOS[e],'board, power':H.POWER[e]}
    o['thrown away']=((1/(1-H.BAD[e]))**(k/packs)-1)*sum(o[x] for x in ('cells','reading circuits','DRAM','packages','test'))
    w=fl*8e-3*(MA.CELL[e]*charge(layers)+MA.WAY[e])+dr*8e-3*MA.DR[e]+D*MA.DI
    return dict(cost=sum(o.values()),o=o,life=life(m,e,pas,ex,cell,h,hot,not warm),watts=w,n=n,D=D,fl=fl,dr=dr,spec=spec)
SHELL=lambda e:MA.CTRL[e]+M.BOARD[e]
def ddr(m,e,r,full=False):
    """cheapest mix of equal modules of 16 to 64 GB"""
    sp=min((True,False),key=lambda s:sum(traffic(m,e,r,s)[:2])); fl,dr,_,need,_=traffic(m,e,r,sp)
    def f(up): c,n,g=MA.modules(e,m['gb']+need,(fl+dr)*up); return dict(cost=c+SHELL(e),n=n,g=g,W=(fl+dr)*8e-3*MA.DR[e]+n*g*MA.DI)
    if m.get('name')!='DeepSeek V3.2' and 'Kimi' not in m['name']: o=f(1.)
    else:
        import timing as T
        o=T.choose(f,e,r,m,fl+dr,T.DRAMT,S=sp); o['S']=sp
    return o if full else (o['cost'],o['n'],o['g'],o['W'])
def hbm(m,e,r):
    fl,dr,_,need,_=traffic(m,e,r); n=max(math.ceil((m['gb']+need)/36),math.ceil((fl+dr)/1200)); return n*(36*F.HBM+MA.STK[e]+H.LAY[e])+SHELL(e),n,(fl+dr)*8e-3*MA.HRD+n*36*MA.HI/141
def ssd(m,e,r):
    fl,dr,_,need,_=min((traffic(m,e,r,s) for s in (True,False)),key=lambda t:t[0]); n=max(math.ceil(fl/14.8),math.ceil(m['gb']/1000)); return n*(1000*S.PAID+MA.BD+MA.CTRL[e]+M.PACK[e])+dram(need,dr)*S.DDR[e]+SHELL(e),n,fl*8e-3*MA.SSDW
HBF=.64                # S2: $ for a GB, 8 chips high, Bernstein as told by Wccftech, Nov 3 2026. A cost by their words; what it covers is not said
def hbf(m,e,r):
    fl,dr,_,need,_=min((traffic(m,e,r,s) for s in (True,False)),key=lambda t:t[0]); return m['gb']*Q.RES*HBF+dram(need,dr)*S.DDR[e]+SHELL(e),math.ceil(max(m['gb']/512,fl/3000)),fl*8e-3*(MA.CELL[e]+MA.WAY[e])
def floor(m,e,r=0,zero=False):
    """3 bits in a cell, any number of layers, perfect; conversation in DRAM. With speed: the circuits that must read at once need area, at the best numbers shown (0.30 mm2 a KB, 3 us, $700 a wafer), and 1 GB of DRAM gives at most 33 GB/s"""
    fl,dr,*_=min((traffic(m,e,r,s) for s in (True,False)),key=lambda t:t[0]) if r else (0,0); s=S.STO['charge trap']
    if zero: fl+=dr              # no DRAM: the conversation is read from flash
    return 8*S.WAFER[e]*s['k'][e]/(S.A*s['d']*3)*(m['gb']+m['kv']*zero),0. if zero else Q.floor_dram(e,max(m['kv'],dr/F.FH/36)),fl*1e9*CI.TR[0]/1024*CI.MM[0]*CI.CW[0]/S.A
if __name__=='__main__':
    f=lambda g,k='.0f':' / '.join(format(g(e),k) for e in e2)
    print('check: machine at the top with the thin shell $'+f(lambda e:H.tot(H.last(16)[e]))+', here $'+f(lambda e:ours(DS,e,20)['cost'])+'; reads '+f(lambda e:Q.reads(e,3))+', here '+f(lambda e:ours(DS,e,20)['fl'])+'; life '+f(lambda e:Q.life(P.BASE,e,3),'.3g')+', here '+f(lambda e:ours(DS,e,20)['life'],'.3g'))
    print(f'K3: expert {E1*1e3:.2f} M, experts {K3E:.0f} B, {K3X:.1f} B of them for a word, always {K3A:.1f} B; files: rest {K3R:.0f} GB = {K3R*8/57.2:.1f} bits; at the recipe of 3.6 bits {K3["gb"]:.0f} GB = {K3["gb"]*8/2780:.2f} bits')
    for m in (DS,K3,K3F):
        print('\n==',m['name'],f'{m["gb"]:.0f} GB')
        for r in (20,50,100):
            v=[ours(m,e,r) for e in e2]; g=lambda k,q='.0f':' / '.join(format(x[k],q) for x in v); l=[ours(m,e,r,P.LOW)['life'] for e in e2]; fl=[sum(floor(m,e,r)) for e in e2]
            print(f'{r} words: ${g("cost")} life {g("life",".3g")} (3.8 V {l[0]:.3g} / {l[1]:.3g}) W {g("watts")} chips {g("n")} DRAM {g("D")} GB, flash {g("fl")} dram {g("dr")} GB/s guess {g("spec","")} | floor {fl[0]:.1f} / {fl[1]:.1f} = '+f(lambda e:' + '.join(f'{x:.1f}' for x in floor(m,e,r)),'')+f' | times {v[0]["cost"]/fl[0]:.1f} / {v[1]["cost"]/fl[1]:.1f}')
            print('    '+', '.join(f'{k} {v[0]["o"][k]:.0f}/{v[1]["o"][k]:.0f}' for k in v[0]['o']))
            print('    HBM $'+f(lambda e:hbm(m,e,r)[0]),f(lambda e:hbm(m,e,r)[2]),'W; DDR5 $'+f(lambda e:ddr(m,e,r)[0]),f(lambda e:ddr(m,e,r)[1]),'x',f(lambda e:ddr(m,e,r)[2]),'GB',f(lambda e:ddr(m,e,r)[3]),'W; SSD $'+f(lambda e:ssd(m,e,r)[0]),f(lambda e:ssd(m,e,r)[1]),f(lambda e:ssd(m,e,r)[2]),'W; HBF $'+f(lambda e:hbf(m,e,r)[0]))
        print('floor without speed',f(lambda e:sum(floor(m,e)),'.1f'),'flash alone',f(lambda e:floor(m,e)[0],'.1f'))
    print('\n== less cost of speed, 50 words')
    for m in (DS,K3):
        for n,k in (('as it is',{}),('8 layers on one charge',dict(layers=8)),('always-read part in DRAM',dict(warm=True)),('5% most read experts in DRAM',dict(hot=.05)),('guesses that share experts',dict(share=.332)),('pass voltage 3.8 V',dict(cell=P.LOW)),('8 layers + 3.8 V',dict(layers=8,cell=P.LOW)),('8 layers + 3.8 V + shared',dict(layers=8,cell=P.LOW,share=.332))):
            v=[ours(m,e,50,**k) for e in e2]; print(m['name'],n,*[' / '.join(format(x[j],q) for x in v) for j,q in (('cost','.0f'),('life','.3g'),('watts','.0f'),('fl','.0f'),('D','.0f'))],sep=' | ')
