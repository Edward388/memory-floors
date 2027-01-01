#!/usr/bin/env python3
"""DeepSeek V3.2 with fewer bits for each weight: cost of the main goal (new memory, 250 words a second), and of our flash, HBM and DDR5 with the same bits. CALCULATED, NEVER BUILT. (good end, plain end)
Floor term: bits that must be kept and read. Quality is measured by others, on V3, V3-0324 and V3.1, not on V3.2."""
import sys,json
from concurrent.futures import ProcessPoolExecutor
import busy as B
T,E=B.T,B.E; R=E.R; Q=R.Q; e2=(0,1)
ALWAYS=16.05                 # D: billions of weights read in every pass; the other 655 are in experts. Files with few bits keep the first at about 5 bits, and so do we
BITS=(2.,2.5,3.,3.6,4.,8.)
def form(b):
    """V3.2 at b bits on average. 3.6 is the recipe we use until now, 8 the file as released"""
    if b in (3.6,8.): return R.v32({3.6:3,8.:8}[b])
    m=dict(R.v32(3)); a0=ALWAYS*R.ALW/8; x=(b*671/8-a0)*8/(671-ALWAYS)          # bits of an expert's weight
    gb=b*671/8; return dict(m,gb=gb+R.IW*2,x=20.4*x/8,xs=652.8*x/8,exb=x)
def main(z):
    """the main goal. returns cost, GB read for a word"""
    b,e,code=z; m=form(b); o=E.N,E.PERWORD,E.CODE; n0=R.D32['gb']
    E.N=o[0]*m['gb']/n0; E.PERWORD=[sum(R.traffic(m,i,1.)[:2])*1e9 for i in e2]; E.CODE=code or o[2]
    try:
        hot=T.HOT; p=B.plan(e); T.HOT=1e9; q=B.plan(e); T.HOT=hot
        return [p and p['cost'],p and p['n'],E.PERWORD[e]/1e9,q['cost'],p and p['x']['W'],p and p['sense']]
    finally: E.N,E.PERWORD,E.CODE=o
def side(z):
    import v32 as V
    b,r=z; m=form(b); o=R.hbm(m,0,r),R.hbm(m,1,r),R.ddr(m,0,r),R.ddr(m,1,r); w=[None,None]
    if r==20: w=[(lambda a:(a['cost'],a['life']))(R.ours(m,e,r,zero=V.z)) for e in e2]
    return dict(hbm=[x[0] for x in o[:2]],ddr=[x[0] for x in o[2:]],flash=w)
# S: points out of 100 lost against 8 bits (minus: lost), by others. What was tested, bits on average, then each test
QUALITY=(
('V3','3.6','more bits where it hurts',(('AIME 2024','+0.8'),('GPQA','+0.2'),('MMLU','-0.2'),('code (LiveCodeBench)','+0.6')),'A'),
('V3-0324','3.6','more bits where it hurts',(('AIME 2024','-0.8'),('GPQA','-0.3'),('MMLU','-0.2'),('code (LiveCodeBench)','-1.8')),'A'),
('V3.1','3.6','more bits where it hurts',(('code (Aider), thinking','-0.5'),('not thinking','-3.2')),'B'),
('R1','3.6','more bits where it hurts',(('AIME 2024','-2.1'),('GPQA','-0.6'),('MMLU','0.0'),('code (LiveCodeBench)','-1.0')),'A'),
('V3.1','3.0','more bits where it hurts',(('code (Aider), thinking','-9.4'),('not thinking','-5.8')),'B'),
('V3-0324','2.9','nearly the same everywhere',(('AIME 2024','-26.7'),('GPQA','-13.7'),('MMLU','-3.5'),('code (LiveCodeBench)','-12.8')),'A'),
('R1','2.7','more bits where it hurts',(('AIME 2024','-1.7'),('GPQA','-0.7'),('MMLU','-1.3'),('code (LiveCodeBench)','-2.8')),'A'),
('V3-0324','2.5','a code over groups of weights',(('GSM8K','-0.6'),('C-Eval','-3.2'),('MMLU','-1.4')),'C'),
('V3.1','2.5','more bits where it hurts',(('code (Aider), thinking','-18.3'),('not thinking','-15.9')),'B'),
('V3-0324','2.1','a code over groups of weights',(('GSM8K','-1.3'),('C-Eval','-3.2'),('MMLU','-2.2')),'C'))
SRC=dict(A='<a href="https://arxiv.org/html/2505.02390v2">report of May 2025</a>',B='<a href="https://unsloth.ai/docs/basics/dynamic-3.0-ggufs/unsloth-dynamic-ggufs-on-aider-polyglot">makers of the files</a>',C='<a href="https://arxiv.org/pdf/2507.07145">CCQ, table 2</a>')
def run():
    with ProcessPoolExecutor(6) as X:
        J=[(b,e,None) for b in BITS for e in e2]; r=dict(zip(J,X.map(main,J))); S={(b,w):X.submit(side,(b,w)) for b in BITS for w in (20,250)}; c=list(X.map(main,[(2.,e,1.12) for e in e2])); return r,{k:v.result() for k,v in S.items()},c
def page(z=None):
    r,S,c=z or run(); [r[3.6,e,None].__setitem__(0,T.cost(e,'once')) for e in e2]        # the settled timetable, as in every other table; a fresh one differs by 30 cents
    assert r[2.,1,None][0]>50
    d=lambda v,n=0:' / '.join('&ndash;' if x is None else f'${x:,.{n}f}' for x in v); o=[]; row=R.F.row; M=lambda b:[r[b,e,None] for e in e2]
    for b in BITS:
        f=(lambda t:f'<b>{t}</b>') if b==3.6 else (lambda t:t); s=S[b,20]; l=S[b,250]
        o.append(row(f(f'{b:g}'),f"{form(b)['gb']:.0f} GB",f(d([x[0] for x in M(b)])),d(l['hbm']),d(l['ddr']),d([x[0] for x in s['flash']]),d(s['ddr'])))
    t=R.F.head('Bits for a weight, on average','Size','Our main goal: new memory, 250 words','HBM3E, 250 words','DDR5, 250 words','Our flash, 20 words','DDR5, 20 words')+'\n'.join(o)+R.F.END
    q=R.F.head('Model','Bits','How','Points lost or won against 8 bits','Who tested')+'\n'.join(row(a,b,h,'; '.join(f'{n} {v.replace("-","&minus;")}' for n,v in x),SRC[k]) for a,b,h,x,k in QUALITY)+R.F.END
    a,b=M(2.),M(3.6); k=S[2.,250]; k3=S[3.6,250]; x=[y[0] for y in a]; ten=lambda u,v:' / '.join(f'{p/q:.0f}' for p,q in zip(u,v))
    return dict(cost=t,quality=q,text=f'''<p><b>With 2 bits the main goal would cost {d(x)}, not {d([y[0] for y in b])}. That is still over $10 / $50, and nobody we found has shown that V3.2 stays good at 2 bits.</b> So our numbers stay at 3.6 bits. Good / plain assumptions, memory alone with its multipliers, calculated, not built.</p>''',why=f'''<ul>
<li><b>Why the plain case falls so little.</b> The bits fall by {100*(1-form(2.)['gb']/form(3.6)['gb']):.0f}%, the cost by {100*(1-x[1]/b[1][0]):.0f}%. A part of 16 billion weights is read for each word, and the files that stay good keep it near 5 bits. So the reading falls by just {100*(1-a[1][2]/b[1][2]):.0f}%. Multipliers, wires between chips and the place for the conversation hardly fall with the bits.</li>
<li><b>Spare bits against errors are in it:</b> {100*(E.CODE-1):.0f}% more. With 12% it would be {d([y[0] for y in c])} at 2 bits.</li>
<li><b>HBM and DDR5 get the same bits.</b> At 250 words HBM then costs {ten(k['hbm'],x)} times ours, against {ten(k3['hbm'],[y[0] for y in b])} times at 3.6 bits. Fewer bits help them about as much as us.</li>
<li><b>From 3.6 to 8 bits</b> the cost nearly doubles.</li>
</ul>''')
if __name__=='__main__' and len(sys.argv)>1: print(json.dumps(page())); sys.exit()
if __name__=='__main__':
    print('3.6 bits',{k:(round(v,2) if isinstance(v,float) else v) for k,v in form(3.6).items() if k in('gb','a','x','xs')})
    r,S,c=run()
    for b in BITS:
        m=form(b); p=[r[b,e,None] for e in e2]; s=S[b,20]; l=S[b,250]; g=lambda v:' / '.join('-' if x is None else f'{x:,.1f}' for x in v)
        print(f"{b} bits, {m['gb']:.0f} GB, expert {m.get('exb',0):.2f} | main goal ${g([x[0] for x in p])}, chips {[x[1] for x in p]}, reads {g([x[2] for x in p])} GB a word, no heat limit ${g([x[3] for x in p])}, W {g([x[4] for x in p])} sense {g([x[5] for x in p])} | 250 words HBM ${g(l['hbm'])} DDR5 ${g(l['ddr'])} | 20 words flash ${g([x[0] for x in s['flash']])} life {g([x[1] for x in s['flash']])} HBM ${g(s['hbm'])} DDR5 ${g(s['ddr'])}")
    print('2 bits, code 12% and not 6%',[round(x[0],1) for x in c])
