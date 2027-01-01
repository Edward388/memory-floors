#!/usr/bin/env python3
"""The two paths as they stand on the page: best point of flash, and memories that are not flash. All numbers from bits.py, speed.py, scale.py, spread.py.   usage: paths_web.py best | paths | write"""
import sys
import bits as B, speed as P, scale as C, spread as W, bare as X
F=B.F; e2=(0,1); d=lambda v:' / '.join(f'${x:,.0f}' if x>=100 else f'${x:.1f}' if x<10 else f'${x:.0f}' for x in v); y=lambda v:' / '.join(F.z2(x) for x in v)
def best():
    o=[]
    for b in B.BITS: m=[B.machine(e,b,b,b) for e in e2]; o.append(F.row(f'{b:g}, 332 layers',d([x['cost'] for x in m]),d([x['o']['cells'] for x in m]),d([x['o']['reading circuits'] for x in m]),y([x['life'] for x in m]),' / '.join(f'{x["W"]:.0f}' for x in m)))
    for n,p,L in (('<b>1, 160 layers: our machine above</b>',(1,1,1),160),('1.5, 112 layers',(1.5,1.5,1.5),112),('<b>1, 1.5 and 2 by how often it is read, 96 layers</b>',(1,1.5,2,.3),96),('1, 2.5 and 3 by how often it is read, 430 layers',(1,2.5,3,.7),430)):
        m=[B.machine(e,*p,L=L) for e in e2]; o.append(F.row(n,d([x['cost'] for x in m]),d([x['o']['cells'] for x in m]),d([x['o']['reading circuits'] for x in m]),y([x['life'] for x in m]),' / '.join(f'{x["W"]:.0f}' for x in m)))
    return '''<h3 id="best">The best point of flash: how many bits in a cell, and how many layers?</h3>
<p><b>With plain assumptions it is $64.2, against $75 for our machine above and $84 for the one with 332 layers.</b> It has 96 layers, and 1, 1.5 or 2 bits by how often a place is read. The line for ten times under DDR5 is $62.6, so it misses by $1.6. Same machine as above: memory alone, DeepSeek V3.2, 20 words, no DRAM. Mending bits are counted. Calculated, not built; good / plain assumptions.</p>
<div class="wide"><table style="min-width:46em">
'''+F.head('Bits in a cell','Memory alone','Cells','Circuits that read','Life, years (5 needed)','Watts').replace('<div class="wide"><table>\n','')+'\n'.join(o)+F.END+'''
<ul>
<li><b>Why fewer layers:</b> the circuits that read are free as long as they fit under the cells. With 332 layers the chip is so small that they no longer fit. With 160 layers the cells cost $7 more and the circuits $15 less, with plain assumptions. With good ones fewer layers cost more: $54 and not $39.</li>
<li><b>More bits lose with plain assumptions:</b> 2 bits need 1.5 times longer to read, so more circuits, and they last 0.6 years. 3 bits last three weeks.</li>
<li><b>1.5 bits</b> means three levels, two cells for 3 bits. We found no measurement of its speed or wear, so both are our estimate between 1 and 2 bits. If its writes, its harm or its speed is as much as twice as bad, the best machine costs $65. That is why it is not our machine above.</li>
<li><b>What is already inside both, and not measured:</b> the conversation in flash, a pass voltage 0.3 V lower, and flat packages with 80 data pins after a short test. The best point also rests on 1.5 bits. Shared experts are in neither.</li>
<li><b>A correction on December 31, 2026:</b> we had counted the flash set aside for the conversation as if it always had 332 layers. Counted at the layers of the machine itself, the best point moved from 112 layers to 96. 112 layers would cost $64.1, but last 4.9 years. Later the same day the <a href="#busy">timetable</a> added $2: from $73 to $75, and from $62.0 to $64.2.</li>
<li>This table rounds the size of the file a little differently from the one at the top, so 11 years there is 12 here.</li>
<li><b>Blocks:</b> cutting a string in 2 or 4 parts makes it last longer and takes more area. It never won.</li>
<li><b>DDR5 gets nothing from this:</b> it stores 1 bit in a cell. It got the same size of weights.</li>
<li><b>Who can make 160 layers or fewer?</b> Six makers have sold 3D flash of 96 to 162 layers: Samsung, SK hynix, Micron, Kioxia with SanDisk, YMTC and Macronix. For 2026 we found good evidence for three. Macronix makes <a href="https://www.trendforce.com/news/2026/04/28/news-macronix-nand-revenue-jumps-382-yoy-on-samsungs-mlc-exit-shifts-to-monthly-pricing-amid-deepening-crunch/">96 layers in full production</a>. Kioxia with SanDisk makes <a href="https://www.kioxia.com/en-jp/about/news/2025/20250725-1.html">112 layers and more</a>, and 162 is the nearest to ours. SK hynix made 128, but is reported to have <a href="https://www.trendforce.com/news/2026/12/24/news-sk-hynix-reportedly-winds-down-128-layer-nand-production-after-seven-years-amid-enterprise-ssd-push/">stopped new wafers</a> in December 2026. Most plants move to more than 200 layers.</li>
</ul>
'''
def paths():
    o=C.options(); R=[]
    meta=[('A factory of today','wear, and circuits'),('A factory of today; 1.5 bits must be tested','wear'),('New film in a flash plant','20 words: yes. Other weights mean new chips; not known if 1.7 billion reads wear it'),('New process in a display plant','lines 15 times too wide'),('New process, and a new kind of plant','each line must end in a transistor; lines of 0.1 um in 8 layers without shorts')]
    for a,(k,wall) in zip(o,meta): R.append(F.row(a['n'],k,*(d([C.unit(a,e,q) for e in e2]) for q in (1e6,1e8)),'<b>'+d(a['end'])+'</b>',a['why'],wall))
    w=W.table()
    return '''<h2 id="paths">If not flash, then what? How far down each kind can go</h2>
<p>Three conditions: no mask for each layer, common materials, and 20 words a second. The question is not what it costs today, but where its cost stops when many are made.</p>
<h3 id="speedlaw">The cheapest memory that gives a wanted speed</h3>
<p><b>A slow, cheap cell does not make a cheap memory by itself: the slower the cell, the more circuits must read at once.</b> For every memory within this definition, with N bits kept and R bits a second wanted:</p>
<ul>
<li><b>cost &ge; N &times; cell + M &times; circuit</b>, where M is at least R &times; the time of one read, and at least N &divide; the cells on a line.</li>
<li><b>Long lines are slow, short lines are many.</b> If resistance and capacitance decide, the time grows with the square of the length, and then <b>M<sup>3</sup> &ge; a R N<sup>2</sup></b>. If the current of a cell decides, M<sup>2</sup> &ge; b R N.</li>
<li><b>Layers</b> share the cost of what lies under them. They do not reduce the circuits if each layer has lines of its own. If all layers hang on one line, as in flash, they can.</li>
</ul>
<p>These steps are proved by computer (Lean). Materials and prices are assumptions and not theorems. Pricing room and accesses apart is not ours: it is the <a href="https://dsf.berkeley.edu/cs286/papers/fiveminute-tr1986.pdf">five-minute rule</a> of Gray and Putzolu, with a <a href="https://arxiv.org/html/2511.03944v2">new version in 2025</a>. We added the length of the line; we did not find that there.</p>
<p><b>Tried on real memories:</b> DDR5 has about 7,000 times more sensing circuits than its speed asks, because a line can hold about 1,000 cells before the signal is lost. So the length of a line decides its cost, and a theory with speed alone would be wrong. In flash, speed and line length ask for about the same number. Tape and disks have as many heads as their speed asks, but that follows from how their speed is stated, so it is a weak test.</p>
<p><b>And tried on real costs:</b></p>
<div class="wide"><table>
<tr><th>Memory</th><th>What we would say</th><th>What is public</th><th>Does it fit?</th></tr>
<tr><td>Flash, 3 bits</td><td>$0.035 / $0.047 a gigabyte with 112 layers; $0.028 / $0.038 with 162; $0.019 / $0.026 with 218</td><td>$0.032: wafers one maker paid for in its year 2025, all kinds together</td><td>Yes, in range. But we had chosen our wafer cost partly to agree with this number, so it is half a test</td></tr>
<tr><td>Hard disk</td><td>no answer: it needs the cost of a head and of a disk apart</td><td><a href="https://www.sec.gov/Archives/edgar/data/0001137789/000113778926000159/stx-20260703.htm">$8.4 a terabyte</a>: Seagate, year 2026, $6.64 billion for 789 billion gigabytes</td><td>Not tested: we found no public split</td></tr>
<tr><td>Tape</td><td>no answer: it needs the cost of a tape and of a drive</td><td>prices alone: $5.1 to $7.2 a terabyte, and $10,190 to $13,329 for a drive (December 2026)</td><td>Not tested: a price is not a cost</td></tr>
</table></div>
<p>So the formula has not been shown to give the real cost of anything but flash. Printed film had no public numbers to try.</p>
<p><b>What the machine asks for:</b> 2.8 trillion bits kept, 2.9 to 3.2 trillion read each second. A cell is read once a second on average, and 10.5 to 10.8 times if every word needs it: 1.7 billion times in 5 years. One step must answer in half a millisecond. At 4 millionths of a second for a read, 11 to 13 million bits must be read at once.</p>
<p><b>For $1,</b> with half of it for cells and half for circuits: a cell may cost $0.00000000000018, about 60 times less than our flash. Flash circuits would have to read in 90 to 370 billionths of a second. At 4 millionths a circuit may cost 4 millionths of a cent. Package, test, controller and board are not in this dollar; in our flash machine they alone cost $6 / $22.</p>
<h3 id="curves">Cost against the number made</h3>
<p>Cost = material + process + factories &divide; number made. All factories are new here; flash that exists today has paid for much of its own. Solid: good assumptions. Broken: plain.</p>
<div class="wide">'''+C.svg()+'''</div>
<div class="wide"><table style="min-width:60em">
'''+F.head('Memory, 302 GB with its shell','What it needs','After 1 million','After 100 million','Where it stops','What stops it','The wall').replace('<div class="wide"><table>\n','')+'\n'.join(R)+F.END+'''
<ul>
<li><b>The last two rows are ranges from a theory, not designs.</b> Floors, which nobody can reach, are kept in <a href="#distance">another table</a>.</li>
<li><b>Number alone never goes below material and process</b> (proved), and factories wear out, so their share does not vanish either. To go lower, the process itself must change: fewer steps for a layer, or more bits in a step.</li>
<li><b>Passing flash:</b> the pressed film passes our flash machine after about 13 million machines with good assumptions, and never with plain ones. Memory written once passes it after 550 / 590 million machines. Against flash at its best point that one never wins with good assumptions, and with plain ones it wins by $0.4.</li>
<li><b>Factories:</b> a flash plant $11.3 billion (<a href="https://noah-news.com/kioxia-and-sandisks-31bn-plan-has-no-capacity-target/">press, 1.8 trillion yen</a>) for 65,000 to 115,000 wafers a month; a display plant <a href="https://www.caixinglobal.com/2017-12-21/boe-makes-big-bet-on-big-screens-101188014.html">$6.95 billion</a> for 14 million m<sup>2</sup> a year. For rolls that press 0.1 um lines we found no public price: $50 to $300 million is our guess. Flash needs the finest drawing machines and vacuum; a display plant needs drawing and vacuum; rolls need a master drawn once, and the metal may still need vacuum.</li>
</ul>
<h3 id="film">Pressed film: $1.9 or $103?</h3>
<p><b>$1.9 with good assumptions, $103 with plain ones. This is a range from a theory, not a design.</b> It holds the cells, the line ends, the circuits that read, 10 / 30% dead cells and 12% mending bits. It does <b>not</b> hold package, test, controller and board; with those it is $7.6 / $126. <b>And we had left out one more part, found on December 31, 2026:</b> the wires and chips that take the bits off the film. Film transistors are slow, so it takes 0.3 / 8 million wires, and that costs $3.5 / $491. With everything the film is $12 / $617. It gives 20 words a second by construction. One assumption at a time made good, the rest plain:</p>
'''+w+'''
'''+pairs()+'''
<ul>
<li><b>The best three, two at a time and all together,</b> are in the table below. With plain wires the film loses to flash ($75 and $64) in every row. With good wires, any one of the three is enough to beat our machine, and the switch alone or any two beat the best point.</li>
<li><b>So the slow film transistors now come before the leak:</b> at 0.4 million steps a second the film fails whatever else is good. At 10 million, which has been shown with silicon on steel, it costs $3.5.</li>
<li><b>$10 is not reached,</b> not even with every plain number made good: that is $11 with a package, and $8.9 <a href="#bare">without one</a>.</li>
<li><b>Electricity:</b> 1 to 4 W if just the chosen lines move, and 140 to 200 W if all lines of a field are lifted for each read, which is the usual way to stop leaks. This wall is as hard as the cost.</li>
<li><b>Life is not known.</b> If the film is written once, each cell must stand 1.7 billion reads. We found no such test.</li>
<li><b>Has the top assumption been measured? In part.</b> A diode on plastic gave a <a href="https://www.researchgate.net/publication/324840076_Low-Temperature-Processed_SiO_x_One_Diode-One_Resistor_Crossbar_Array_and_Its_Flexible_Memory_Application">ratio of 1,000,000</a>, in a field of 8 by 8 cells (read in an extract). It was not on a line with thousands of cells.</li>
<li><b>The cheapest test:</b> one line crossed by 3,000 others, with a diode and a memory film at each crossing and no transistors. Switch one cell on, leave the rest off, and measure whether its current stands out three times above the sum of the leaks. A university clean room can do it with wide lines. Below that, the film stays near $103. <a href="#leak">How to do it</a>.</li>
<li><b>Made before, and why it did not last:</b> <a href="https://en.wikipedia.org/wiki/Ensurge_Micropower_ASA">Thin Film Electronics</a> showed printed memory from rolls in 2009, and Xerox sold it from 2016. The company moved to labels and then to batteries. The pages we read do not give a reason.</li>
</ul>
<h3 id="once">Memory written once</h3>
<ul>
<li><b>It was sold.</b> Matrix Semiconductor stacked <a href="https://www.cdrinfo.com/d7/content/3-d-ic-engineering">four levels</a> and shipped over a million chips a month in 2005; SanDisk bought it. It could be written one time, which kept it in game cartridges and the like. We found no official reason for its end.</li>
<li><b>AI weights do not change,</b> so that limit hurts less here. It needs no rewriting. But new weights mean buying the whole memory again: $34 / $61.</li>
<li><b>It does not beat flash by much,</b> because a cell takes the same stack of layers and holds 1 bit.</li>
<li><b>Weights fixed in metal:</b> Taalas puts 8 billion weights on 815 mm<sup>2</sup>. At that size our model takes 84 different chips, more than a whole 6 nm wafer, and new weights take new masks for each. It fails the condition on masks.</li>
<li><b>Too slow, however cheap:</b> tape for 302 GB sells for <a href="https://tapebackup.org/lto-tape-price-trend">about $1.50</a> (price, December 2026), and 20 words would take about 800 drives.</li>
</ul>
<h3 id="brain">Like a brain: which of its habits saves money?</h3>
<div class="wide"><table>
<tr><th>Habit</th><th>Without</th><th>With</th><th>Saves?</th></tr>
<tr><td>Read just what is needed (8 experts of 256)</td><td>circuits $39 / $230 (332 layers)</td><td>circuits $0.5 / $18</td><td><b>Most of all.</b> Already in our machine</td></tr>
<tr><td>Be as careless as the answer allows (3.6 bits, not 8)</td><td>memory $114 / $155</td><td>$54 / $75</td><td><b>Half.</b> Already in; quality at 3.6 bits is not confirmed</td></tr>
<tr><td>Let some cells be dead</td><td>process 1</td><td>0.82 / 0.94</td><td>A little, if dead cells do not block others</td></tr>
<tr><td>Compute where it is stored</td><td>machine $60 / $96</td><td>$53 / $103</td><td>Pins, not money, with plain assumptions</td></tr>
</table></div>
'''
def pairs():
    sh=W.SH[1]; out=[X.leave(e,P.J[1]['Rb'])[0] for e in (1,0)]; v=lambda s:W.val(set(s))['cost']; say={'switch':'switch','end':'line end','tft':'film transistors'}; o=[]
    for s in (('switch',),('end',),('tft',),('switch','end'),('switch','tft'),('end','tft'),('switch','end','tft'),tuple(W.A)):
        c=v(s); n='all nine in the table above' if len(s)>3 else ' + '.join(say[k] for k in s); o.append(F.row(n[0].upper()+n[1:],*[f'${x:.0f}' for x in (c,c+sh,c+sh+out[0],c+sh+out[1])]))
    return F.head('Good, the rest plain','Film alone','With its package','and wires off the film, plain','and wires off the film, good')+'\n'.join(o)+F.END
if __name__=='__main__':
    if sys.argv[1:]==['write']:
        p='web/memory_next.html'; s=open(p).read()
        for a,z,t,bef in (('<h3 id="best">','<h3 id="before">',best(),None),('<h2 id="paths">','<h2 id="no4">',paths(),None)):
            i=s.find(a); j=s.index(z); s=s[:i if i>=0 else j]+t+s[j:]
        open(p,'w').write(s)
    else: print(dict(best=best,paths=paths)[sys.argv[1]]())
