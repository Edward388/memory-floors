#!/usr/bin/env python3
# Copyright 2026 the authors of yoonsulee.org/memory
# SPDX-License-Identifier: Apache-2.0
"""Distance to the floor: how many times more a memory costs to make than the floor of one shared ruler.

  floor    = 8 * W * s / (A * d * b)      dollars for a gigabyte
  distance = cost / floor

W  cost of a processed wafer without extra layers, $        A  usable area of a wafer, mm2
s  cost of one more layer, as a share of W                  d  cells in one layer, billions for a mm2
b  bits in a cell
The floor is for as many layers as you like, every cell good, no circuits, no package, no test.
It follows from these assumptions. It is not a law of nature and NOT a cost that can be reached.
The weakest number is s, an estimate: twice the s gives half the distance. Use the cost of making, not a selling price.

  python3 distance.py                        the examples below
  python3 distance.py 0.05                   your cost for a gigabyte, $
  python3 distance.py 0.05 --W 2500 --s 0.003 --d 0.03 --b 4

Second ruler: cost of making the memory that holds a trillion weights, for ONE person, at 20 words (tokens) a second.
  ruler    = cost of the whole memory / trillions of weights
Count chips, packages, test, controller and board; leave out the processor. 3.6 bits a weight, 128K words of conversation.
Say whether it is built or on paper. A memory that is slower than 20 words a second does not count.

  python3 distance.py --machine 73 --weights 0.671      your memory: $ to make all of it, trillions of weights it holds
"""
import argparse
RULER={'good':dict(W=2000.,s=.0025,A=63617.25,d=.0291,b=3.),   # W: fits what Sandisk paid for wafers in fiscal 2025
       'plain':dict(W=2000.,s=.004,A=63617.25,d=.0291,b=3.)}    # s: our estimate; d: from the published size of a 332-layer chip
EXAMPLES=(('HBM3E, chips alone',2.04,2.04),('DDR5',.68,.68),('Flash, 3 bits in a cell',.032,.032),
          ('Our flash, 1 bit, calculated, not built',.1056,.1584))      # $ for a GB, good / plain; all are estimates
RIVALS=(('DeepSeek V3.2',.671,(('HBM3E','built',1123,1581),('DDR5','built',411,621),('Ordinary SSDs','built',949,1192),
          ('HBF at $0.64 a GB, one analyst','announced',221,229),('Ours, no DRAM','on paper, calculated',52.7,73.3))),
        ('DeepSeek V3, our example before',.671,(('HBM3E','built',1123,1581),('DDR5','built',426,626),('Ordinary SSDs','built',903,1140),
          ('HBF at $0.64 a GB, one analyst','announced',220,228),('Ours, no DRAM','on paper, calculated',53.2,75.9))),
        ('Kimi K3, 2.8 trillion',2.78,(('HBM3E','built',4332,6090),('DDR5','built',1495,2252),('Ordinary SSDs','built',3542,3949),
          ('HBF at $0.64 a GB, one analyst','announced',834,853),('Ours, no DRAM','on paper, calculated',201,262))))      # $ for the whole memory, good / plain; our calculation, 20 words a second
def floor(W,s,A,d,b): return 8*W*s/(A*d*b)
def distance(cost,**r): return cost/floor(**r)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('cost',type=float,nargs='?')
    for k in 'WsAdb': p.add_argument('--'+k,type=float)
    p.add_argument('--machine',type=float); p.add_argument('--weights',type=float)
    a=p.parse_args(); ch={k:getattr(a,k) for k in 'WsAdb' if getattr(a,k) is not None}
    if any(v<=0 for v in ch.values()) or (a.cost is not None and a.cost<=0): p.error('numbers must be above 0')
    if (a.machine is None)!=(a.weights is None) or any(x is not None and x<=0 for x in (a.machine,a.weights)): p.error('--machine and --weights go together and must be above 0')
    if a.machine: print(f'yours: ${a.machine/a.weights:,.0f} for a trillion weights')
    if a.machine or len(__import__('sys').argv)==1:
        for m,t,v in RIVALS:
            print(f'{m}, $ for a trillion weights, one person, 20 words a second (good / plain)')
            for n,b,g,q in v: print(f'  {n} [{b}]: {g/t:,.0f} / {q/t:,.0f}')
        if a.machine: raise SystemExit
    r={e:v|ch for e,v in RULER.items()}
    print('floor, $ for a GB: '+' / '.join(f'{floor(**r[e]):.4f}' for e in r)+'  (good / plain assumptions)')
    for n,g,q in (EXAMPLES if a.cost is None else (('yours',a.cost,a.cost),)):
        print(f'{n}: {distance(g,**r["good"]):.1f} / {distance(q,**r["plain"]):.1f} times above the floor')
