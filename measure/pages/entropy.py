#!/usr/bin/env python3
"""The rows of plain rounding in rule.py counted with a perfect entropy code: same steps, same answers, fewer bits. Pieces of OLMoE are read over the web and not kept.
Two counts: one table of how often each step occurs for all groups, and one for each kind of group (by the size of its largest weight against its spread, 8 kinds)."""
import json,struct,subprocess,math,random,torch
U='https://huggingface.co/allenai/OLMoE-1B-7B-0924/resolve/main/'; G=64; S=16/G
def get(f,a,n):
    r=subprocess.run(['curl','-sfL','--max-time','60','-r',f'{a}-{a+n-1}',U+f],capture_output=True); assert r.returncode==0 and len(r.stdout)<=n,f; return r.stdout
ix=json.loads(subprocess.run(['curl','-sfL',U+'model.safetensors.index.json'],capture_output=True,check=True).stdout)['weight_map']; files=sorted(set(ix.values())); X=[]; r=random.Random(3)
for f in files:
    n=struct.unpack('<Q',get(f,0,8))[0]; h=json.loads(get(f,8,n)); k=[x for x in h if x!='__metadata__' and len(h[x]['shape'])==2 and not any(z in x for z in ('embed','lm_head','gate.weight','norm'))]
    for x in r.sample(k,4):
        a,b=h[x]['data_offsets']; assert h[x]['dtype']=='BF16'; X.append(torch.frombuffer(bytearray(get(f,8+n+a,min(b-a,1<<21)//128*128)),dtype=torch.bfloat16).float().reshape(-1,G))
x=torch.cat(X); print(f'{x.numel()/1e6:.1f} million weights from {len(X)} matrices')
def code(x,q):
    """as plain() in rule.py, but the number of the step"""
    a=x.abs().amax(1,keepdim=True)+1e-12; h=(q-1)/2; off=0. if q%2 else .5; best=None
    for t in [.3+.7*i/11 for i in range(12)] if q<16 else [.7+.3*i/11 for i in range(12)]:
        s=a*t/h; c=((x/s-off).round()+off).clamp(-h,h); e=((x-c*s)**2).sum(1,keepdim=True)
        if best is None: best,out=e,c
        else: k=e<best; best=torch.where(k,e,best); out=torch.where(k,c,out)
    return (out+h).round().long()
def H(c,q): n=torch.bincount(c.reshape(-1),minlength=q).double(); n=n[n>0]/c.numel(); return float(-(n*n.log2()).sum())
kind=(x.abs().amax(1)/x.pow(2).mean(1).sqrt()).argsort().argsort()*8//len(x)
for q in (64,32,16,12,8,6,4,3,2): c=code(x,q); h=H(c,q); g=sum(H(c[kind==i],q)*float((kind==i).float().mean()) for i in range(8)); print(f'{q} steps | as in the table {math.log2(q)+S:.2f} | with an entropy code {h+S:.2f} | a table for each kind {g+S:.2f} | saved {math.log2(q)-min(h,g):.2f}')
