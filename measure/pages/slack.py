#!/usr/bin/env python3
"""How much could a lossless code still save in the published low-bit files of DeepSeek V3.2? Reads the head of each file and small pieces of its tensors over the web, and counts how often each code occurs (order-0 entropy for each tensor).
usage: slack.py DIR [PIECES_PER_FILE]     DIR: an empty folder for the heads. Nothing of the model is kept in this repository."""
import sys,struct,json,math,random,pathlib,subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
D=pathlib.Path(sys.argv[1]); K=int(sys.argv[2]) if len(sys.argv)>2 else 5; U='https://huggingface.co/unsloth/DeepSeek-V3.2-GGUF/resolve/main/'
FILES=[(q,f'{q}/DeepSeek-V3.2-{q}-{i:05d}-of-{n:05d}.gguf') for q,n,ii in (('UD-Q3_K_XL',7,(2,4,6)),('UD-Q4_K_XL',9,(3,6))) for i in ii]
BLK={10:('Q2_K',84,2),11:('Q3_K',110,3),12:('Q4_K',144,4),13:('Q5_K',176,5),14:('Q6_K',210,6),8:('Q8_0',34,8)}     # bytes for 256 weights (Q8_0: 32), bits of a code
def get(u,a,n):
    for t in range(4):
        r=subprocess.run(['curl','-sfL','--max-time','60','-r',f'{a}-{a+n-1}',U+u],capture_output=True)
        if r.returncode==0 and len(r.stdout)<=n: return r.stdout
    raise OSError(f'curl {r.returncode} {u}')
def head(u):
    n=1<<21
    while True:
        b=get(u,0,n)
        try: return parse(b)
        except (struct.error,IndexError): n*=3
        if n>1e8: raise SystemExit('head too long')
def parse(b):
    p=[0]
    def r(f): v=struct.unpack_from('<'+f,b,p[0])[0]; p[0]+=struct.calcsize('<'+f); return v
    def s():
        n=r('Q'); v=b[p[0]:p[0]+n]
        if len(v)<n: raise IndexError
        p[0]+=n; return v.decode('utf8','replace')
    F='BbHhIif?'; 
    def val(t):
        if t==8: return s()
        if t==9:
            e,n=r('I'),r('Q'); return [val(e) for _ in range(n)]
        return r({0:'B',1:'b',2:'H',3:'h',4:'I',5:'i',6:'f',7:'?',10:'Q',11:'q',12:'d'}[t])
    assert b[:4]==b'GGUF'; p[0]=4; r('I'); nt,nk=r('Q'),r('Q'); al=32
    for _ in range(nk):
        k=s(); v=val(r('I'))
        if k=='general.alignment': al=v
    T=[]
    for _ in range(nt): nm=s(); d=[r('Q') for _ in range(r('I'))]; T.append((nm,d,r('I'),r('Q')))
    return T,(p[0]+al-1)//al*al
def codes(t,b):
    n,sz,_=BLK[t]; x=np.frombuffer(b[:len(b)//sz*sz],np.uint8).reshape(-1,sz)
    two=lambda q:np.concatenate([(q>>s)&3 for s in (0,2,4,6)],1); four=lambda q:np.concatenate([q[:,i:i+32]>>s&15 for i in range(0,128,32) for s in (0,4)],1)
    if t==10: return two(x[:,16:80])
    if t==11:
        h=np.unpackbits(x[:,:32],axis=1,bitorder='little'); q=x[:,32:96]; lo=np.concatenate([q[:,i:i+32]>>s&3 for i in (0,32) for s in (0,2,4,6)],1); return lo+4*h
    if t==12: return four(x[:,16:144])
    if t==13: h=x[:,16:48]; return four(x[:,48:176])+16*np.concatenate([h>>s&1 for s in range(8)],1)
    if t==14: l=x[:,:128]; h=x[:,128:192]; return four(l)+16*np.concatenate([h[:,i:i+32]>>s&3 for i in (0,32) for s in (0,2,4,6)],1)
    return x[:,2:]
def H(c): n=np.bincount(c.ravel()); n=n[n>0]/c.size; return float(-(n*np.log2(n)).sum())
def piece(j):
    q,u,base,(nm,d,t,off)=j; n,sz,b=BLK[t]; w=32 if t==8 else 256; tot=math.prod(d)//w; m=min(tot,(1<<20)//sz); a=random.Random(nm).randrange(0,tot-m+1)
    c=codes(t,get(u,base+off+a*sz,m*sz)); g=c.reshape(-1,32 if t in(12,13) else 16); return dict(file=q,name=nm,type=n,weights=math.prod(d),stored=sz*8/w,code=b,entropy=round(H(c),4))
def main():
    D.mkdir(exist_ok=True); o=[]; J=[]; mix={}
    with ThreadPoolExecutor(5) as p:
        for (q,u),(T,base) in zip(FILES,p.map(lambda f:head(f[1]),FILES)):
            big=[x for x in T if x[2] in BLK and math.prod(x[1])>1e6]; by={}
            for x in T: mix.setdefault(q,{}).setdefault(BLK[x[2]][0] if x[2] in BLK else str(x[2]),[0])[0]+=math.prod(x[1])
            for x in big: by.setdefault(x[2],[]).append(x)
            for t,v in by.items(): J+=[(q,u,base,x) for x in random.Random(5).sample(v,min(K,len(v)))]
        o=list(p.map(piece,J))
    for q,m in mix.items(): s=sum(x[0] for x in m.values()); print(q,'share of weights by type',{k:round(x[0]/s,3) for k,x in m.items()})
    for q in mix:
        for t in sorted({x['type'] for x in o if x['file']==q}): z=[x for x in o if x['file']==q and x['type']==t]; e=[x['entropy'] for x in z]; print(json.dumps(dict(file=q,type=t,pieces=len(z),stored=z[0]['stored'],code=z[0]['code'],entropy=round(sum(e)/len(e),3),lo=min(e),hi=max(e),saved=round(z[0]['code']-sum(e)/len(e),3))))
main()
