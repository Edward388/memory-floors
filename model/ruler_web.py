#!/usr/bin/env python3
"""Tables of the page for one person: no DRAM, one ruler, speed, what makes speed dear, reading long text, sizes. CALCULATED, NEVER BUILT. (good end, plain end)"""
import ruler as R, nodram as N
F,P,Q,H=R.F,R.P,R.Q,R.H; E2=(0,1); z=Q.H.z
d=lambda v:' / '.join('$'+z(x) for x in v); g=lambda v:' / '.join(z(x) for x in v); yr=lambda v:' / '.join(F.z2(x) for x in v)
SP=N.person(); BEST=dict(layers=8,cell=P.LOW); BSP=[N.spare(R.DS,e,N.DAY[e]*R.DS['kv']/N.WORDS,N.OUT[e]/20,P.LOW,8)[0] for e in E2]
def our(m,r,**k): return [R.ours(m,e,r,**k) for e in E2]
def tag(b): return '<span style="background:%s;color:#111;padding:0 .4em;border-radius:3px;white-space:nowrap">%s</span>'%(('#bfe3c6','built and sold') if b==1 else ('#cfe0f5','announced') if b==2 else ('#f6dfb0','on paper') if b==0 else ('#dddddd','a floor'))
def ruler(r=20):
    o=[]; rows=(('HBM3E',1,lambda m:[R.hbm(m,e,r)[0] for e in E2]),('DDR5',1,lambda m:[R.ddr(m,e,r)[0] for e in E2]),('Ordinary SSDs, many at once',1,lambda m:[R.ssd(m,e,r)[0] for e in E2]),('HBF, at $0.64 a gigabyte (one analyst)',2,lambda m:[R.hbf(m,e,r)[0] for e in E2]),
     ('Ours, 16 GB of DRAM or more',0,lambda m:[x['cost'] for x in our(m,r)]),('<b>Ours, no DRAM</b>',0,lambda m:[x['cost'] for x in our(m,r,zero=SP)]),('Floor of flash at this speed, no DRAM',3,lambda m:[sum(R.floor(m,e,r,True)) for e in E2]))
    for n,b,f in rows: o.append(F.row(n,tag(b),*['<b>'+d([x/m['size'] for x in f(m)])+'</b>' for m in (R.D32,R.K3,R.DS)],*[d(f(m)) for m in (R.D32,R.K3,R.DS)]))
    return F.head('Memory','','DeepSeek V3.2: $ for a trillion weights','Kimi K3, 2.8 trillion: $ for a trillion weights','Before, DeepSeek V3: $ for a trillion weights','DeepSeek V3.2, whole memory','Kimi K3, whole memory','DeepSeek V3, whole memory').replace('<table>','<table style="min-width:62em">')+'\n'.join(o)+F.END
def speed():
    o=[]
    for m in (R.D32,R.K3,R.DS):
        for r in (20,50,100):
            v=our(m,r,zero=SP); l=our(m,r,zero=SP,cell=P.LOW); fl=[sum(R.floor(m,e,r,True)) for e in E2]; x=[R.ddr(m,e,r) for e in E2]
            o.append(F.row(m['name'],str(r),'<b>'+d([a['cost'] for a in v])+'</b>',yr([a['life'] for a in v]),yr([a['life'] for a in l]),g([a['watts'] for a in v]),d(fl),g([a['cost']/b for a,b in zip(v,fl)]),d([a[0] for a in x])+f'; {x[0][1]} / {x[1][1]} modules; '+g([a[3] for a in x])+' W'))
    return F.head('Model','Words a second','Ours, no DRAM','Life in years, 0.3 V lower','Life at 3.8 V (not measured)','Reading, W','Floor at this speed','Times above it','DDR5 at the same speed')+'\n'.join(o)+F.END
def dearer():
    """where the money of speed goes, plain end"""
    o=[]
    for k,say in (('cells','Cells'),('reading circuits','Circuits that read them'),('packages','Packages'),('test','Test'),('thrown away','Thrown away for a bad chip')): o.append(F.row(say,*[f'${R.ours(m,1,r,zero=SP)["o"][k]:.0f}' for m in (R.DS,R.K3) for r in (20,50,100)]))
    o.append(F.row('Flash chips',*[str(R.ours(m,1,r,zero=SP)['n']) for m in (R.DS,R.K3) for r in (20,50,100)]))
    return F.head('Plain assumptions','DeepSeek, 20 words','50','100','Kimi K3, 20 words','50','100')+'\n'.join(o)+F.END
def five(r=50):
    def bad(f):
        o=H.BAD; H.BAD=(.001,.001); v=f(); H.BAD=o; return v
    L=(('As it is, no DRAM','&ndash;',dict(zero=SP),0),('1. Fill the lines once, read 8 layers','circuits for speed, and electricity',dict(zero=SP,layers=8),0),('2. Guess words whose experts are being read anyway: almost no effect on DeepSeek (31.4 to 31.2 experts, EcoSpec), so not counted','reads for a word',None,0),
     ('3. Pass voltage 3.8 V','none for cost: life',dict(zero=SP,cell=P.LOW),0),('4. Find bad chips before they are packed: 1 in 1,000 slips through','none: the shell, which no floor holds',dict(zero=SP),1),('5. Conversation in flash instead of DRAM (already in all rows above; here it is undone)','DRAM',{},0),
     ('<b>1, 3, 4 and 5 together</b>','',dict(zero=BSP,layers=8,cell=P.LOW),1),('Lost: the part read for every word in DRAM','reads from flash',dict(warm=True),0),('Lost: the 5% most read experts in DRAM','reads from flash',dict(hot=.05),0))
    o=[]
    for n,t,k,b in L:
        c=[]
        if k is None: o.append(F.row(n,t,*['&ndash;']*6)); continue
        for m in (R.DS,R.K3): v=bad(lambda:our(m,r,**k)) if b else our(m,r,**k); c+=[d([x['cost'] for x in v]),yr([x['life'] for x in v]),g([x['watts'] for x in v])]
        o.append(F.row(n,t,*c))
    return F.head(f'{r} words a second','Term of the floor it changes','DeepSeek','life','W','Kimi K3','life','W')+'\n'.join(o)+F.END
# reading long text. Measured: Mac Studio M3 Ultra, DeepSeek V3, 4 bits: 15,777 words in 227 s. M5 Ultra: 24.6 s against 95.9 s on a model of 128 billion, Apple
MAC=(15777,227.); GAIN=95.9/24.6
def long(m,e,n,batch=2048):
    """seconds for the memory: every batch reads all weights once; and for the processor, as fast as the Mac would be (D, scaled by active weights)"""
    fl=R.ours(m,e,20,zero=SP)['fl']; act={'DeepSeek 671B':37.}.get(m['name'],104.2)
    return -(-n//batch)*m['gb']/fl,n/(MAC[0]/MAC[1]*GAIN)*act/37
def reading():
    o=[]
    for m in (R.DS,R.K3):
        for n in (100,2048,15777,131072): v=[long(m,e,n) for e in E2]; o.append(F.row(m['name'],f'{n:,}',g([x[0] for x in v]),z(v[0][1]),'memory' if v[1][0]>v[1][1] else 'processor'))
    return F.head('Model','Words read','Our memory, seconds','Processor as fast as the Mac, seconds (calculated)','What one waits for')+'\n'.join(o)+F.END
def sizes():
    o=[]
    for m in (R.D32,R.K3,R.K3F,R.DS):
        a=[sum(R.floor(m,e)) for e in E2]; b=[sum(R.floor(m,e,20,True)) for e in E2]; c=[x['cost'] for x in our(m,20)]; w=[x['cost'] for x in our(m,20,zero=SP)]
        o.append(F.row(m['name'],f'{m["gb"]:,.0f} GB',d([R.floor(m,e)[0] for e in E2]),d(a),d(b),d(c),'<b>'+d(w)+'</b>',g([x/y for x,y in zip(w,b)])))
    return F.head('Model','Weights','Floor, flash alone','with DRAM for the conversation','Floor at 20 words, no DRAM','Our design, with DRAM','Our design, no DRAM','Times above the floor at 20 words')+'\n'.join(o)+F.END
def money():
    m=N.moneys(); return F.head('Where the conversation is','Cost to make','Market price, Dec 22, 2026')+'\n'.join((F.row('16 GB of DDR5 chips',f'${m["dram_make"]:.0f}',f'${m["dram_price"]:.0f}'),F.row(f'Flash used with 1 bit, {m["flash_gb"][0]:.0f} / {m["flash_gb"][1]:.0f} GB',' / '.join(f'${x:.1f}' for x in m['flash_make']),' / '.join(f'${x:.0f}' for x in m['flash_price']))))+F.END
if __name__=='__main__':
    import re
    for n,t in (('no DRAM',N.table()),('money',money()),('one ruler',ruler()),('speed',speed()),('where speed costs',dearer()),('five designs',five()),('long text',reading()),('sizes',sizes())): print('==',n); print(re.sub('<[^>]+>','|',t).replace('||','|').replace('||','|').replace('&ndash;','-'))
    print('== 1, 3, 4 and 5 together at 20 words'); print(five(20).split('1, 3, 4 and 5 together')[1][:300])
    print('thousand trillion weights, 3.6 bits: flash floor '+d([R.floor(dict(R.K3,gb=1e15*3.6/8/1e9),e)[0] for e in E2]))
