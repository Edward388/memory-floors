#!/usr/bin/env python3
"""Words that Qwen2.5 7B (8 bits) gets for each of its reads when Qwen2.5 1.5B guesses up to 16 words ahead; greedy, 256 words written. MEASURED. Reads results/guess.csv; `collect` makes that file from the logs."""
import csv,pathlib,re,sys
R=pathlib.Path(__file__).resolve().parent.parent; F=R/'results/guess.csv'
SAY=dict(memorized='Shakespeare (the model may know it by heart)',wiki='Wikipedia (WikiText-103)',code='Code (SQLite)',chat='Chats (OpenAssistant)',new='A paper of October 2026, newer than the model')
def collect(d):
    o=[]
    for i in range(17):
        p=pathlib.Path(d)/f'w9_spec_{i}.log'; t=p.read_text() if p.exists() else ''
        if 'n_accept' not in t: continue
        g=lambda k:int(re.search(k,t)[1]); k,n=re.search(r'TEXT (\w+), characters (\d+)',t).groups(); o.append((k,n,g(r'encoded\s+(\d+)'),g(r'n_predict\s*=\s*(\d+)'),g(r'n_drafted\s*=\s*(\d+)'),g(r'n_accept\s*=\s*(\d+)')))
    with open(F,'w',newline='') as f: w=csv.writer(f,lineterminator='\n'); w.writerow('text characters words_in written guessed kept'.split()); w.writerows(o)
def rows():
    """text -> characters -> (words in, words for each read, share of the guesses kept)"""
    d={}
    for r in csv.DictReader(open(F)): w,k=int(r['written']),int(r['kept']); d.setdefault(r['text'],{})[int(r['characters'])]=(int(r['words_in']),w/(w-k),k/int(r['guessed']))
    return d
def table():
    d=rows(); cell=lambda x:'not measured' if x is None else f'{x[1]:.1f}'; n=(2000,12000,45000,100000); a=lambda c:sorted(d[k][c][0] for k in d if c in d[k])
    return '<div class="wide"><table>\n<tr><th>Text</th>'+''.join(f'<th>{min(a(c)):,} to {max(a(c)):,} words in</th>' for c in n)+'</tr>\n'+'\n'.join(f'<tr><td>{s}</td>'+''.join(f'<td>{cell(d[k].get(c))}</td>' for c in n)+'</tr>' for k,s in SAY.items())+'\n</table></div>'
if __name__=='__main__':
    if sys.argv[1:2]==['collect']: collect(sys.argv[2])
    for k,v in rows().items():
        for c,x in v.items(): print(f'{k:10} {x[0]:6} words in: {x[1]:.2f} words for each read, {x[2]:.0%} of the guesses kept')
