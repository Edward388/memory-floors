#!/usr/bin/env python3
"""How little of the weights must be kept? Weights made from a rule (random numbers from a seed), with only the differences kept, against plain rounding at the same number of kept bits.
No training afterwards. usage: rule.py MODEL_DIR NAME wiki=FILE code=FILE ...   Rules were fixed in docs/rule.md before the run."""
import sys,math,time,torch,os
from transformers import AutoModelForCausalLM,AutoTokenizer
d,name=sys.argv[1:3]; TX=dict(x.split('=',1) for x in sys.argv[3:]); N=int(os.environ.get('WORDS','2048')); torch.set_num_threads(int(os.environ.get('SLURM_CPUS_PER_TASK','4'))); DEV=os.environ.get('DEV','cpu'); G=64
tok=AutoTokenizer.from_pretrained(d); m=AutoModelForCausalLM.from_pretrained(d,dtype=torch.bfloat16).eval().to(DEV)
def text(f): s=open(f,errors='ignore').read(); return tok(s[20000:20000+N*12],return_tensors='pt').input_ids[:,:N].to(DEV)
IDS={k:text(f) for k,f in TX.items()}
L=[p for n,p in m.named_parameters() if p.dim()>=2 and not any(z in n for z in ('embed','lm_head','gate.weight','norm'))]; O=[p.data.clone() for p in L]; total=sum(p.numel() for p in L)
H=lambda p:0. if p<=0 or p>=1 else -p*math.log2(p)-(1-p)*math.log2(1-p)
def groups(w): n=w.numel()//G*G; f=w.reshape(-1); return f[:n].reshape(-1,G).float(),f[n:]
def plain(x,q):
    """q even steps, the best of 12 step sizes for each group of 64"""
    a=x.abs().amax(1,keepdim=True)+1e-12; best=None; h=(q-1)/2; off=0. if q%2 else .5
    for r in [.3+.7*i/11 for i in range(12)] if q<16 else [.7+.3*i/11 for i in range(12)]:
        s=a*r/h; y=((x/s-off).round()+off).clamp(-h,h)*s; e=((x-y)**2).sum(1,keepdim=True)
        if best is None: best,out=e,y
        else: k=e<best; best=torch.where(k,e,best); out=torch.where(k,y,out)
    return out
def keep(x,p,rest,gen):
    """the largest share p of each group kept in 15 steps; what stands for the others"""
    k=round(G*p); i=x.abs().argsort(1,descending=True); big=torch.zeros_like(x,dtype=torch.bool).scatter_(1,i[:,:k],True) if k else torch.zeros_like(x,dtype=torch.bool)
    y=plain(x*big,15)*big; lo=~big; n=lo.sum(1,keepdim=True).clamp(min=1); rms=((x*lo)**2).sum(1,keepdim=True).div(n).sqrt(); mean=(x*lo).abs().sum(1,keepdim=True)/n
    z={'zero':0.,'random':torch.randn(x.shape,generator=gen,device='cpu').to(x.device)*rms if rest=='random' else 0.,'sign':torch.sign(x)*mean if rest=='sign' else 0.}[rest]
    return y+lo*z
def seeds(x,C,dd):
    """each block of dd weights is the best of len(C) random blocks made from a seed"""
    r=(x**2).mean(1,keepdim=True).sqrt()+1e-12; b=(x/r).reshape(-1,dd); o=torch.empty_like(b); c2=(C**2).sum(1)/2
    for j in range(0,len(b),65536): t=b[j:j+65536]; o[j:j+65536]=C[(t@C.T-c2).argmax(1)]
    return o.reshape(x.shape)*r
S=16/G       # bits a weight for one scale of 16 bits in each group
def cases():
    yield 'all kept, 16 bits',16.,None
    for q in (64,32,16,12,8,6,4,3,2): yield f'{q} steps',math.log2(q)+S,lambda x,g,q=q:plain(x,q)
    for p in (.5,.25,.125):
        for rest,b in (('zero',0),('random',0),('sign',1)): yield f'{p:.1%} kept, rest {rest}',H(p)+p*math.log2(15)+(1-p)*b+2*S,lambda x,g,p=p,rest=rest:keep(x,p,rest,g)
    for k,dd in ((8,2),(8,4),(8,8),(12,8),(12,4)):
        C=torch.randn(2**k,dd,generator=torch.Generator().manual_seed(7)).to(DEV); yield f'best of {2**k} seeds for {dd} weights',k/dd+S,lambda x,g,C=C,dd=dd:seeds(x,C,dd)
def run():
    o={}
    for k,i in IDS.items():
        with torch.no_grad(): g=m(i,use_cache=False).logits[0,:-1].float().log_softmax(-1)
        o[k]=(-g.gather(1,i[0,1:,None]).mean().item(),g.argmax(-1))
    return o
ref=None; print(f'{name}: {total/1e9:.2f} billion weights, {len(IDS)} texts, {N} words each',flush=True)
for n,b,f in cases():
    t=time.time(); g=torch.Generator().manual_seed(1); num=den=0.
    for p,w in zip(L,O):
        if f is None: continue
        flat=p.data.reshape(-1); x0,tail=groups(w); step=1<<18
        for j in range(0,len(x0),step): x=x0[j:j+step]; y=f(x,g); num+=((x-y)**2).sum().item(); den+=(x**2).sum().item(); flat[j*G:j*G+y.numel()]=y.reshape(-1).to(p.dtype)
    r=run(); ref=ref or r
    print(f'{n} | bits {b:.2f} | error of weights {num/den if den else 0:.3f} |',' | '.join(f'{k} loss {v[0]-ref[k][0]:+.3f} same {(v[1]==ref[k][1]).float().mean():.1%}' for k,v in r.items()),f'| {time.time()-t:.0f} s',flush=True)
