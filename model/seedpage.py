#!/usr/bin/env python3
"""The second seed on the page: making weights from a rule. What the wall says, what was measured, models taught with three values by others. usage: seedpage.py"""
import pathlib,re,functools
import slackcost as K,design1 as X1
T,F=X1.T,K.F; R_,H_,END=T.F.row,T.F.head,T.F.END; RES=pathlib.Path(__file__).parent.parent/'results'; e2=(0,1)
ENT={l.split(' steps')[0]:[float(x) for x in re.findall(r'(?:table|code|kind) ([\d.]+)',l)] for l in (RES/'entropy.txt').read_text().splitlines() if 'steps' in l}
MM2=(.052,.0575)        # $ for a mm2 of circuits in the design we aim at: circuits over their area (design1.pieces)
@functools.lru_cache(None)
def dollars():
    c={b:[F.main((b,e,None))[0] for e in e2] for b in (3.3454,3.541,3.5999)}; return {b:[c[3.5999][e]-c[b][e] for e in e2] for b in c}
def decoder():
    """square um that one decoder may take before it eats the saving: one code a cycle at 1 GHz"""
    d=dollars()[3.541]; return [d[e]/MM2[e]*1e6/(T.E.PERWORD[e]*8/3.6*250/1e9) for e in e2]
SEED=(('32 steps','5.25','32','0.01 to 0.02','93 to 96%'),('12 steps','3.83','12','0.18 to 0.25','78 to 88%'),('8 steps','3.25','8','0.54 to 1.07','49 to 75%'),('Half kept, signs of the rest','3.95',None,'0.20 to 0.30','75 to 87%'),('Half kept, rest zero','3.45',None,'0.40 to 0.64','63 to 79%'),('Half kept, rest made from random numbers','3.45',None,'1.9 to 3.2','23 to 47%'),('A quarter kept, signs of the rest','3.04',None,'0.84 to 1.34','49 to 71%'))
def page():
    d=dollars(); a=d[3.3454]; b=d[3.541]; u=lambda x:' / '.join(f'${v:.1f}' for v in x); q=decoder(); s=K.slack()
    return f"""<h3 id="seeds">Keep a rule in place of the numbers? Closed for models that are already trained</h3>
<p><b>At most about a quarter of a bit for each weight can be won, {u(a)} of our $26 / $85.</b> The idea was to make weights from a seed, a number that starts a chain of random numbers, and to keep the number of the seed that fits best.</p>
<ul>
<li><b>The wall:</b> even steps with a perfect code for how often each step occurs come within &frac12; log<sub>2</sub>(2&pi;e/12) = 0.255 bits of the best that any method can do at the same squared error. That was shown by <a href="https://ieeexplore.ieee.org/document/1054193">Gish and Pierce in 1968</a>; we could not open their paper and read it in <a href="https://arxiv.org/pdf/2608.25188">a paper of 2026, theorem 3.2</a>. It holds for many steps. We worked it out for bell-shaped weights with few steps too: 0.24 to 0.255 from 1 to 5 bits.</li>
<li><b>What it does not say:</b> squared error is not the same as worse answers. How many sets of weights give nearly the same answers is a different question, and we ask it next.</li>
<li><b>Is there slack in the file we count with?</b> Hardly. We read pieces of a <a href="https://huggingface.co/unsloth/DeepSeek-V3.2-GGUF">public file of V3.2</a> with 3.8 bits a weight and counted how often each code occurs. A perfect code would save {s:.2f} bits, {u(b)}. Each of its decoders could then take at most {q[0]:,.0f} / {q[1]:,.0f} um<sup>2</sup> before the saving is gone, and weights would no longer lie at fixed places. We found no published size at 28 nm.</li>
</ul>
<p><b>What we measured,</b> on OLMoE, a public model with 7 billion weights, without teaching it again: four kinds of text, 2,048 words each. Loss is how much worse it guesses the next word. We had written down that a loss of up to 0.02 is usable.</p>
"""+H_('What is kept','Bits for a weight','The same with a perfect code','Loss added','Same next word')+''.join(R_(n,b_,f'{min(ENT[k][1:]):.2f}' if k else 'not counted',l,w) for n,b_,k,l,w in SEED)+END+"""
<p>Random numbers in place of the small weights are worse than zeros. <b>Picking the best of 256 seeds for each pair of weights lost too:</b> at 4.25 bits it added a loss of 1.3 to 2.2, and plain steps of the same size added 0.09 to 0.12.</p>
<p><b>Teaching a model with few values from the start</b> is another way, and others have done it. We do not teach models ourselves. Points out of 100:</p>
"""+H_('Model, three values for a weight (1.58 bits)','Knowledge (MMLU)','School mathematics (GSM8K)','Average of their tests','Against')+R_('<a href="https://arxiv.org/html/2504.12285v1">BitNet b1.58</a>, 2 billion weights','53.2','58.4','54.2','Qwen2.5 1.5B with full numbers: 60.3, 56.8, 55.2')+R_('<a href="https://huggingface.co/openbmb/BitCPM-CANN-3B">BitCPM-CANN</a>, 8 billion','70.7','85.8','77.8','the same size with full numbers: 75.8, 91.5, 81.3')+R_('BitCPM-CANN, 3 billion','64.4','79.5','72.3','the same size with full numbers: 67.0, 81.6, 74.4')+END+"""
<p>So at the same size they lose some points, 2 to 5 in knowledge here. Told by the makers themselves. We found none with hundreds of billions of weights.</p>"""
if __name__=='__main__': print(dollars(),decoder(),K.slack(),ENT); print(len(page()))
