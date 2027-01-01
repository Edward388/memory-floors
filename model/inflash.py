#!/usr/bin/env python3
"""Compute in the circuit wafer under the flash cells and send out only results. DeepSeek 671B, one person, no DRAM. CALCULATED, NEVER BUILT. (good end, plain end)
Term of the floor it changes: none for bits; it removes the wide package, which no floor holds.
The structure is not ours: KVNAND (2512.03608), Cambricon-LLM (2409.15654), NVLLM (2604.25699)."""
import math
import ruler as R, nodram as N
e2=(0,1); D=R.DS; Q=R.Q; CI=R.CI; H=R.H; M=R.M; MA=R.MA; z=N.person()
# S: config of DeepSeek V3 / V3.2
HID,LAY,DENSE,X,SH,FF,DF,QR,KR,KP,VH,HD,VOC=7168,61,3,8,1,2048,18432,1536,512,64,128,128,129280
CTX=131072
IDX=(64,128,2048)                 # V3.2: heads of the indexer, width, words kept
AB,SB=(1,2),(2,4)                 # E: bytes of a number sent in; of a partial sum
PIN8=(3.6,2.4)                    # GB/s of an ordinary chip with 8 data pins. S: 3.6 sold (ONFI 5.2, as KVNAND says); plain E: two thirds of it, for turning the bus around and commands
# multipliers. S: TPU, 28 nm: 65,536 of 8 bits at 700 MHz, a quarter of a die of at most 331 mm2 (half of 662), 40 W busy for the whole chip
TM=65536*.7e9; MMT=TM/(331/4); PJ=40/TM*1e12
SC,SE=(1.,(65/28)**2),(1.,3.)     # good: 28 nm, as in NVLLM; plain: 65 nm, as in Cambricon-LLM. Energy of 65 nm against 28: E
def wide(a,b,s):
    """area of one multiplier of a x b bits with a sum of s bits, against 8 x 8 into 32. S: 28 nm, 48% multiplier, 46% sum (arXiv 2007.13242). Tables at 45 nm agree: a multiplier of 16 bits is 4.05 times one of 8 bits, and with sums of 40 and 32 bits 2.6 times (arXiv 2106.12810, table IV; the sum of 40 bits between their 32 and a straight line)"""
    return (96*a*b/64+91*s/32+12)/199
FK=(wide(16,8,32),wide(16,16,40)); FW=(1.,wide(16,8,40))            # attention, and weights x 16-bit inputs in the plain case. Until Dec 31, 2026 we priced them as several products of 8 bits: (2, 4) and (1, 2)
FS=(1.,wide(16,8,32)); AW=None                  # FS: the same for the keys, if other than FW; AW: bytes of a number sent in for the weights, if other than AB
UT=(.7,.4)                        # E: share of the time the multipliers find work
# mending wrong bits. good: NVLLM, 28 nm: 0.406 mm2 and 0.267 W for 100 GB/s. plain: KVNAND, 20 nm: 0.1478 mm2 and 5.24 mW for 14.6 Gb/s, brought to 65 nm by area
EA=(.4059/100,.1478*8/14.6*(65/20)**2); EP=(.26735/800*1e3,5.24/14.6*3)        # mm2 for a GB/s; pJ for a bit
def n_pass(r,e,spec): return (r/D['s'][e],D['n'][e]) if spec else (r,1)        # passes a second, words in one
def macs(ctx=CTX,sparse=False,e=None):
    """multiplications for one word: weights, attention over the conversation. With e: in units of 8 x 8 bits"""
    w=37e9*(1 if e is None else FW[e]); f=1 if e is None else FK[e]
    return w,LAY*(HD*(2*KR+KP)*(min(ctx,IDX[2]) if sparse else ctx)*f+(IDX[0]*IDX[1]*ctx*(1 if e is None else (FS or FW)[e]) if sparse else 0))
def kv(ctx=CTX,sparse=False):
    """GB of conversation read for one pass"""
    return ((KR+KP)*2*ctx if not sparse else IDX[1]*ctx+min(ctx,IDX[2])*16384)*LAY/1e9     # sparse: the indexer's own keys, and at worst one page of 16 KB for every word kept
TWO=HD*VH*KR*2*LAY/1e9              # billion weights: the two matrices between the stored short form of a word and its keys and values
def out(e,chips,copies=False,sums=False,sparse=False):
    """bytes for one word through the pins of ONE chip (in, out). Matrices are cut by output rows over all chips, so weights need no partial sums between chips. Attention does: words of the conversation lie in different chips.
    copies: every chip holds TWO itself; then just queries go in and short partial sums come out. sums: experts cut by inputs instead, the bad way"""
    a,s=AB[e],SB[e]; m=LAY-DENSE; b=(AW or AB)[e]
    fi=(m*(HID+(X+SH)*FF)+DENSE*(HID+DF))*b; fo=(m*((X+SH)*FF+HID)+DENSE*(DF+HID))*b/chips
    if sums: fo=(m*((X+SH)*2*FF+HID)+DENSE*(2*DF+HID))*s
    ai=LAY*(HID+QR+HD*(VH+KP)+HD*VH); ao=LAY*(QR+KR+KP+HD*(VH+KP)+HID)/chips; ps=LAY*(HD*VH+2*HD)
    if not copies: ai+=LAY*2*HD*KR; ao+=LAY*(HD*KR+HD*VH)/chips; ps=LAY*(HD*KR+2*HD)
    if sparse: ai+=LAY*(IDX[0]*IDX[1]+IDX[2]*2); ps+=LAY*IDX[2]*2
    return fi+ai*a,fo+ao*a+ps*s,fi,fo
def small(r=20):
    """the estimate by hand: whole experts stay in one chip, 8 experts, 7,168 numbers in and out, 61 layers"""
    return [LAY*X*2*HID*b*r/1e9 for b in (1,2)]
FAB=3000.                          # E: $ for a bought wafer of 28 nm circuits; the processor outside may use it at both ends
PHY=(.05,.1); PKG=(3.,8.)          # E: mm2 of a data pin on the processor side; package with about 1,000 data pins
def machine(e,r,ctx=CTX,sparse=False,inside=True,spec=True,chips=8,copies=False,pins=8,away=0.,cool=False,wide=80):
    """V3.2: the cheapest speed of reading above the average, from the timetable of timing.py; V3: as counted before, at the average"""
    a=(e,r,ctx,sparse,inside,spec,chips,copies,pins,away,cool,wide)
    if not sparse: return _machine(*a)
    import timing as T
    o=_machine(*a)
    if o is None or not T.ON: return o
    v=[]
    for up in T.GRID:
        u=_machine(*a,up=up)
        if not u: continue
        mm=T.need(e,r,o['fl']*up,CI.TR[e]*R.slow(e),u['u'],ctx=ctx)
        if mm is not None: v.append(dict(_machine(*a,up=up,mm=mm),up=up,mm=mm))
    return min(v,key=lambda m:m['cost']) if v else None
def _machine(e,r,ctx=CTX,sparse=False,inside=True,spec=True,chips=8,copies=False,pins=8,away=0.,cool=False,wide=80,up=1.,mm=None):
    p,n=n_pass(r,e,spec); iw=R.IW*2 if sparse else 0.; fl=R.traffic(D,e,r,spec)[0]+(kv(ctx,sparse)+iw)*p; x=(chips-1)*TWO*R.ALW/8 if inside and copies else 0.; fl+=x*p
    gb=D['gb']+iw+x+D['kv']*z[e]*(1+(IDX[1]/(2*(KR+KP)) if sparse else 0)); q=sum(macs(ctx,sparse,e))*p*n; arr=CI.array(gb*Q.RES,R.LAYERS); W=CI.CW[e]/(R.S.A*CI.YC)
    nd=SC[e] if inside else 1.; en=SE[e] if inside else 1.; lm=(q/UT[e]/MMT if mm is None else mm)*nd; em=fl*Q.CODE*EA[e]/(1 if inside else SC[e]); sram=R.SRAM[e]*(3 if inside else 1)       # E: 12 MB of buffers inside
    if inside: b=out(e,chips,copies,sparse=sparse); bus=sum(b[:2])*n*p/1e9+away*fl*Q.CODE/chips; u=bus/PIN8[e]/(pins/8)
    else: u=bus=0.; chips=max(8,math.ceil(fl*up*Q.CODE/(R.PINS*wide/80)/4)*4)
    if u>=.95: return None
    sense=CI.kb(e,fl*up/(1-u),R.slow(e))*CI.MM[e]; over=max(0.,sense+sram+((lm+em)*(1-away) if inside else 0.)-arr); base=max(0.,sense-arr)       # reading waits while the pins talk, so it must be faster
    w=dict(read=fl*8e-3*MA.CELL[e]*R.charge(),mult=q*PJ*en*1e-12,mend=fl*Q.CODE*8e-3*EP[e]/(1 if inside else (1,3)[e]),pins=(bus*chips if inside else fl)*8e-3*MA.WAY[e])
    hot=sum(w.values())-(0 if inside else w['mult']+w['mend']+w['pins']/2); packs=max(1,math.ceil(chips/16),1 if cool else math.ceil(hot/30)); k=math.ceil(chips/packs)*packs; c=R.P.cost(1,e)*gb*Q.RES/R.P.WIDE[e]*R.layer(e)
    o={'cells':c,'reading circuits':base*W+CI.STAIR[e]*c,'multipliers, mending, buffers':(over-base)*W,'packages':packs*H.BIG[e]+k*Q.WIRE[e],'test':k*M.TEST[e]*H.QUICK}
    o['thrown away']=((1/(1-H.BAD[e]))**(k/packs)-1)*sum(o.values()); o['controller']=H.CMOS[e]+(M.PACK[e] if inside else 0); o['board, power']=H.POWER[e]; o['processor']=(away*(lm+em)/nd*FAB/(R.S.A*CI.YC)) if inside else (lm+em+chips*wide*PHY[e])*FAB/(R.S.A*CI.YC)+PKG[e]+M.TEST[e]
    return dict(cost=sum(o.values()),o=o,W=sum(w.values()),w=w,mac=sum(macs(ctx,sparse))*p*n/1e12,wm=37e-3*p*n,lm=lm,em=em,arr=arr,sense=sense,bus=bus,u=u,chips=k,packs=packs,fl=fl,eff=q,copies=copies,pins=pins)
def best(e,r,ctx=CTX,sparse=False,pins=8):
    v=[m for k in (8,12,16) for c in (0,1) for m in [machine(e,r,ctx,sparse,chips=k,copies=c,pins=pins)] if m]; return min(v,key=lambda m:m['cost']) if v else None
def prompt(e,m,L,sparse=False,pins=8):
    """seconds to read a text of L words at once: the slowest of multipliers, pins, flash"""
    w=macs(L/2,sparse,e); b=out(e,m['chips'],m['copies'],sparse=sparse); mm=L*sum(w)/m['eff']; pn=L*sum(b[:2])/1e9/PIN8[e]/(pins/8); f=math.ceil(L/2048)*D['gb']/m['fl']; return mm,pn,f
def life(e,m,f,sp=0):
    """years, if charge is lost f times faster. The cells read for every word and the experts, places changed at each rewrite"""
    o=R.F.KEEP; R.F.KEEP=tuple(x/f for x in o); d=R.D32 if sp else D; t=R.traffic(d,e,20); v=R.life(d,e,t[2],t[4],R.P.BASE); R.F.KEEP=o; return v
def hotter(extra,packs,rth=(1.,3.),ea=1.05,base=328.):
    """times faster charge is lost when the circuits below add `extra` W to each package. ea S: 1.01-1.08 eV fitted on 3D flash. rth, K for a W: E"""
    return [math.exp(ea/8.617e-5*(1/base-1/(base+x*t))) for x,t in zip([a/b for a,b in zip(extra,packs)],rth)]
def node(nm,r=20,sparse=True):
    """plain end, if the circuits under the cells are drawn at `nm`"""
    global SC,SE,EA; o=SC,SE,EA; SC=(1.,(nm/28)**2); SE=(1.,1+2*(nm-28)/37); EA=(EA[0],.1478*8/14.6*(nm/20)**2); m=best(1,r,CTX,sparse)
    SC,SE,EA=o; return m
def why(r=20,sparse=True):
    """plain end: what each cause adds to the inside machine, each one taken away alone"""
    global SC,SE,EA,PIN8; o=(SC,SE,EA,PIN8); a=best(1,r,CTX,sparse); f=lambda **k:machine(1,r,CTX,sparse,chips=a['chips'],copies=a['copies'],**k)['cost']; v={}
    SC=(1.,1.); v['multipliers drawn at 65 nm, not 28']=a['cost']-f(); SC=o[0]
    EA=(o[2][0],o[2][1]*(28/65)**2); v['mending drawn at 65 nm, not 28']=a['cost']-f(); EA=o[2]
    PIN8=(1e9,1e9); v['reading waits while the pins talk']=a['cost']-f(); PIN8=o[3]
    v['heat: more packages']=a['cost']-f(cool=True)
    b=H.BAD; H.BAD=(0.,0.); v['bad chips that spoil a package']=a['cost']-f(); w0=machine(1,r,CTX,sparse,False)['cost']; H.BAD=b; w=machine(1,r,CTX,sparse,False); return a,w,v,w['cost']-w0
def shared(k,r=20,sparse=True,rate=(4.8,3.6)):
    """one multiplier chip for k flash chips: the flash chips without multipliers must send their weights out. pins each of them needs; share of its reading that 8 pins can carry"""
    v=[best(e,r,CTX,sparse) for e in e2]; per=[x['fl']*Q.CODE/x['chips'] for x in v]; return [math.ceil(p*8/rate[e]) for e,p in enumerate(per)],[(PIN8[e]-v[e]['bus'])/per[e] for e in e2]
F=Q.F; two=lambda v,k,f='.0f',s='',a='':' / '.join(a+format(x[k],f)+s for x in v)
def table():
    """inside against outside, same model, same bits"""
    r=[]
    for nm,sp in (('V3: looks at every earlier word',0),('V3.2: picks 2,048 earlier words',1)):
        for w in (20,50,100):
            i=[best(e,w,CTX,sp) for e in e2]; o=[machine(e,w,CTX,sp,False) for e in e2]
            r.append(F.row(nm,w,two(i,'mac','.1f'),two(i,'bus','.1f'),' / '.join(f'{100*x["u"]:.0f}%' for x in i),'<b>'+two(i,'cost',a='$')+'</b>',two(i,'W'),two(o,'cost',a='$'),two(o,'W')))
    return F.head('DeepSeek','Words a second','Multiplications, trillion a second','Through the 8 pins of a chip, GB/s','Pins busy','Inside: whole machine','W','Outside: wide pins and a processor','W')+'\n'.join(r)+F.END
def flow():
    r=[]
    for nm,k in (('Experts alone',None),('With attention',{}),('With attention, two small matrices copied into each chip',dict(copies=1))):
        v=[]
        for e in e2: p,n=n_pass(20,e,1); b=out(e,8,**(k or {})); v.append((b[2]+b[3] if k is None else b[0]+b[1])*p*n/1e9)
        r.append(F.row(nm,' / '.join(f'{x:.2f}' for x in v),' / '.join(f'{8*x:.1f}' for x in v)))
    return F.head('What goes through the pins at 20 words a second','One chip, GB/s','8 chips, GB/s')+'\n'.join(r)+F.END
if __name__=='__main__':
    print('estimate by hand, GB/s at 20 words, 8 / 16 bits:',[round(x,2) for x in small()])
    for sp in (0,1): print('V3.2, sparse' if sp else 'V3, all words',': multiplications for a word, billion: weights %.0f, attention %.0f; conversation read %.1f GB'%(macs(sparse=sp)[0]/1e9,macs(sparse=sp)[1]/1e9,kv(sparse=sp)))
    for e in e2:
        for nm,k in (('as it is',{}),('copies',dict(copies=1)),('experts cut by inputs',dict(sums=1))): b=out(e,8,**k); print('good' if not e else 'plain',nm,': MB a word, one chip: in %.1f out %.1f; experts alone %.1f + %.1f; all 8 chips at 20 words %.1f GB/s'%(b[0]/1e6,b[1]/1e6,b[2]/1e6,b[3]/1e6,sum(b[:2])*8*20/1e9))
    print('TPU: %.2f T a second for a mm2, %.2f pJ'%(MMT/1e12,PJ)); g=lambda v,k,f='.0f':' / '.join(format(x[k],f) if x else 'no' for x in v)
    for ctx,sp in ((8192,0),(CTX,0),(CTX,1)):
        for r in (20,50,100):
            for nm,v in (('INSIDE',[best(e,r,ctx,sp) for e in e2]),('inside, 16 pins',[best(e,r,ctx,sp,16) for e in e2]),('OUTSIDE',[machine(e,r,ctx,sp,False) for e in e2])):
                print(f'{ctx} {"V3.2" if sp else "V3"} {r} {nm}: ${g(v,"cost")} W {g(v,"W")} T/s {g(v,"mac",".1f")} (weights {g(v,"wm",".1f")}) mm2: mult {g(v,"lm")} mend {g(v,"em")} under cells {g(v,"arr")} sense {g(v,"sense")} | pins GB/s a chip {g(v,"bus",".2f")} busy {g(v,"u",".2f")} chips {g(v,"chips")} packs {g(v,"packs")} copies {g(v,"copies","")} flash {g(v,"fl")}')
                if r==20 and nm!='inside, 16 pins': print('     ',{k:[round(x['o'][k],1) for x in v] for k in v[0]['o']},{k:[round(x['w'][k],1) for x in v] for k in v[0]['w']})
    for sp in (0,1):
        v=[best(e,20,CTX,sp) for e in e2]; ex=[x['w']['mult']+x['w']['mend'] for x in v]; h=hotter(ex,[x['packs'] for x in v]); print('heat from below, W',[round(x,1) for x in ex],'K',[round(a/x['packs']*b,1) for a,x,b in zip(ex,v,(1,3))],'charge lost faster x',[round(x,1) for x in h],'life y',[round(life(e,v[e],1,sp),1) for e in e2],'->',[round(life(e,v[e],h[e],sp),1) for e in e2])
        for L in (100,2048,15777,CTX): print('  reading',L,'words, s: multipliers, pins, flash',[[round(x,1) for x in prompt(e,v[e],L,sp)] for e in e2])
    for nm in (65,55,40,28): m=node(nm); print(f'plain end, circuits of {nm} nm, V3.2, 20 words: ${m["cost"]:.0f}, {m["W"]:.0f} W, mult {m["lm"]:.0f} mend {m["em"]:.0f} mm2')
    print('the wide machine without its processor, V3.2:',[round(x['cost']-x['o']['processor'],1) for x in (machine(e,20,CTX,1,False) for e in e2)])
    import re
    for t in (flow(),table()): print(re.sub('<[^>]+>','|',t).replace('||','|'),'\n')
    a,w,v,wb=why(); print(f'plain end, V3.2, 20 words: inside ${a["cost"]:.1f}, outside ${w["cost"]:.1f}, difference {a["cost"]-w["cost"]:.1f}')
    print('  piece by piece, inside less outside:',{k:round(a['o'][k]-w['o'][k],1) for k in a['o']})
    for k,x in v.items(): print(f'  {k}: ${x:.1f}')
    print(f'  bad chips cost the outside machine ${wb:.1f}; processor outside $'+' / '.join(f'{machine(e,20,CTX,1,False)["o"]["processor"]:.1f}' for e in e2))
    q,c=shared(2); print('one multiplier chip for 2 or more flash chips: a flash chip without multipliers needs',q,'data pins; 8 pins can carry',[f'{x:.0%}' for x in c],'of what it reads')
    for y in (0,.01,.02,.03,.04,.05): m=[machine(e,20,CTX,1,chips=8,copies=best(e,20,CTX,1)['copies'],away=y) for e in e2]; print(f'  {y:.0%} of the multiplying moved outside: $',[round(x['cost'],1) if x else None for x in m],'pins busy',[round(x['u'],2) if x else None for x in m])
    for sp in (0,1): print('outside with chips of 8 pins, as sold:',[(round(x['cost'],1),x['chips']) for x in (machine(e,20,CTX,sp,False,wide=8) for e in e2)],'V3.2' if sp else 'V3')
    o=EA; EA=(EA[0],EA[0]*SC[1]); m=best(1,20,CTX,1); print(f'plain end with the mending circuit of NVLLM, drawn at 65 nm: ${m["cost"]:.1f}, mending {m["em"]:.0f} mm2; the two papers differ {o[1]/EA[1]:.0f} times in area for the same speed'); EA=o
