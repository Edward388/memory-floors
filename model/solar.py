#!/usr/bin/env python3
"""A solar panel plant as the anchor for a wide sheet of memory: what a m2 costs there and in a chip plant, what pressed fine lines add, and the cell that $10 allows. CALCULATED, NEVER BUILT. (good end, plain end)
Floor terms: cost of area, and circuits."""
import math
import dollar as DO,endgame as E,speed as P,bare as X
F=E.F; e2=(0,1)
CELLW,WAFER=.0407,.134                     # S: $/W of a TOPCon cell, $ of a bare solar wafer, both M10, China, Dec 8 2026 (OPIS in pv magazine). PRICES
M10=8.2/245                                # D/K: m2 of an M10 cell, 182 x 184 mm; 8.2 W
EFF=245.                                   # K: W/m2 of such a cell
CELL=CELLW*EFF; BARE=WAFER/M10; PANEL=.112*230          # S: $0.112/W outside China, Dec 2026 (InfoLink in the press), 230 W/m2 K
CHIP=E.PROC['28 nm'][0]/E.WAF*1e6; PROFIT=CHIP*E.PROC['28 nm'][1]; DRAWN=40; BLANKW=100/E.WAF*1e6       # E: about 40 drawn layers; $100 for a polished wafer
BASE=(CELL,DO.SOLAR); IMP=(3.,45.)          # $/m2 of sheet with its films, from a cell to a whole panel; of two sets of pressed lines, metal and the memory film: our own guess, as for the rolls
REP=(15.,40.)                              # S2: a market report on pressed films. weak
BITS=E.N*E.CODE
def cell(aim,e,r=20,ideal=False):
    """(m2, side of a cell nm) that $aim allows, one layer. ideal: everything but the sheet is free, at $25/m2"""
    if ideal: a=aim/25.
    else:
        j=P.job(e,r); rest=DO.rest(e)+P.leave(e,j['Rb'])[0]; f=P.FAB[X.K]; n=min(16384,P.SEL[e]/3); ends=2*j['N']/n*(f['end'][e]*1e-6)**2; left=aim-rest-ends*f['tft'][e]; a=left/(BASE[e]+IMP[e])
        if a<=0: return None,left,rest,ends
        return a,math.sqrt(a/j['N'])*1e9,rest,ends
    return a,math.sqrt(a/BITS)*1e9
def page():
    row,head,END=F.row,F.head,F.END; a,c=cell(10,0,ideal=True); g=cell(10,0); p=cell(10,1); g2=cell(10,0,250)
    return f'''<h3 id="solar">A wide sheet from a solar plant?</h3>
<p><b>A square metre of solar cell sells for about ${CELL:.0f}, and a whole panel for ${PANEL:.0f}. A square metre of 28 nm chips sells for ${CHIP:,.0f}: {CHIP/PANEL:,.0f} times the panel and {CHIP/CELL:,.0f} times the cell.</b> Prices of December 2026 for solar. So we ask what a solar plant could do for a memory.</p>
'''+head('$ for a m<sup>2</sup>','Solar','Chips, 28 nm')+'\n'.join(row(*r) for r in (('Bare wafer',f'<a href="https://www.pv-magazine.com/2026/12/11/pressure-mounts-on-china-topcon-cell-prices-as-year-end-demand-fades-and-costs-ease/">{BARE:.0f}</a>',f'{BLANKW:,.0f}, our guess'),('Films, heat, lines',f'{CELL-BARE:.0f}; no fine line is drawn, metal is printed',f'{CHIP-PROFIT-BLANKW:,.0f}; about {DRAWN} drawn layers, {(CHIP-PROFIT-BLANKW)/DRAWN:,.0f} each'),('Profit of the maker','near nothing or below in 2026; not public',f'{PROFIT:,.0f}'),('Glass, frame, wiring, box',f'{PANEL-CELL:.0f}','&ndash;'),('<b>Sum</b>',f'<b>{CELL:.0f} the cell, {PANEL:.0f} the panel</b>',f'<b>{CHIP:,.0f}</b>')))+END+f'''
<ul>
<li><b>Most of the difference is drawing.</b> A chip goes through about {DRAWN} rounds of drawing, etching and cleaning. A solar cell has none at this scale. Each round alone costs about as much as {(CHIP-PROFIT-BLANKW)/DRAWN/PANEL:.0f} whole panels of the same area.</li>
<li><b>Panels of thin film</b> cost {DO.SOLAR:.0f} dollars a m<sup>2</sup> to make at one large maker in 2025, with glass, frame and freight. Glass is <a href="https://www.energy.gov/sites/default/files/2025-01/DOE%20SETO%20CdTe%20Photovoltaics%20Perspective%20Paper.pdf">15 to 20%</a>. We could not open the public studies with each step, so we give no more steps.</li>
</ul>
<p><b>Add one thing: lines pressed with a stamp.</b> Stamps have made lines of <a href="https://www.technologyreview.com/2009/09/02/210150/nano-printing-goes-large/">50 nm on a band of 15 cm</a> at a metre a minute. We found no measured cost for a m<sup>2</sup>. Our guess is $3 / $45 for one layer of memory with its lines, so a sheet with one layer costs ${BASE[0]+IMP[0]:.0f} / {BASE[1]+IMP[1]:.0f} a m<sup>2</sup>.</p>
<p><b>What cell does $10 allow?</b> If all but the sheet were free, at $25 a m<sup>2</sup>: {a:.1f} m<sup>2</sup>, one layer, cells of {c:.0f} nm, so lines of {c/2:.0f} nm. With the rest paid, at 20 words and with good assumptions: {g[0]:.2f} m<sup>2</sup> and cells of {g[1]:.0f} nm, lines of {g[1]/2:.0f} nm. The circuits at the line ends need {g[3]:.3f} m<sup>2</sup>, so there is room. With plain assumptions the rest alone costs ${p[2]:,.0f}, and no cell is small enough.</p>
<p><b>At 250 words the sheet fails.</b> Chips that take the bits off it would cost ${P.leave(0,P.job(0,250)['Rb'])[0]:.0f} / {P.leave(1,P.job(1,250)['Rb'])[0]:,.0f} by themselves. A sheet stays a candidate for 20 words, and after that one must compute on the sheet.</p>
'''
if __name__=='__main__':
    print('$/m2: bare',BARE,'cell',CELL,'panel',PANEL,'First Solar cost',DO.SOLAR,'chip',CHIP,'profit',PROFIT,'a drawn layer',(CHIP-PROFIT-BLANKW)/DRAWN,'ratios',CHIP/CELL,CHIP/PANEL,CHIP/DO.SOLAR)
    print('cell for $10, all else free',cell(10,0,ideal=True)); 
    for r in (20,250): print(r,'words: m2, nm (or $ left), rest $, m2 of line ends',[cell(10,e,r) for e in e2],'wires off $',[P.leave(e,P.job(e,r)['Rb'])[0] for e in e2])
