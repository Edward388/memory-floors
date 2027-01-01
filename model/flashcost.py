#!/usr/bin/env python3
"""What did it cost to make a gigabyte of flash? From Sandisk's annual report for fiscal 2025 (10-K; page = page of the PDF).
https://www.sec.gov/Archives/edgar/data/2023554/000162828025044483/sndk014126-arsa.pdf"""
# --- Sandisk FY2025 annual report, read by us. $ million
COGS={2025:5143,2024:5591,2023:5656}                      # p.50 cost of revenue
IDLE={2025:75,2024:252,2023:296}                          # p.49, 51 (2025, 2024), p.20 (2023): factory not fully used. p.88 gives 249 for 2024 at Flash Ventures
WDOWN={2025:24,2024:95,2023:108}                          # p.20 (2025, 2023), p.57 (2024; p.51 names 54 of it): inventory written down
PAID={2025:3400,2024:3400,2023:4200}                      # p.87 net payments to Flash Ventures for wafers AND net loans; rounded to 100
LENT={2025:333,2024:243,2023:627}; BACK={2025:515,2024:482,2023:641}      # p.65 loans out and paid back
INV={2025:(1517,262,300),2024:(1398,237,320)}             # p.80 raw materials, in process, finished
# price of the wafers: Kioxia sells to Flash Ventures "at cost"; Sandisk pays Flash Ventures "cost plus a small markup" (p.10), "cost plus a markup" (p.86)
# exabytes: the report gives growth only: +6% in 2025 (p.51). No total.
# --- exabytes from two Western Digital 10-Ks, seen as search excerpts of the filings, NOT opened by us: all exabytes (FY2024 10-K) minus hard disks alone (FY2025 10-K)
ALL={2024:550,2023:501}; HDD={2024:443,2023:412}
EB={y:ALL[y]-HDD[y] for y in ALL}; EB[2025]=EB[2024]*1.06
def wafers(y): return PAID[y]-(LENT[y]-BACK[y])
if __name__=='__main__':
    print(f'exabytes of flash sold: 2023 {EB[2023]}, 2024 {EB[2024]}, 2025 {EB[2025]:.0f} (2024 + 6%). check: flash {EB[2024]/EB[2023]-1:+.0%} (filed +21%), hard disks {HDD[2024]/HDD[2023]-1:+.1%} (filed +8%)')
    print('$ per GB sold      all costs   without idle factory and write-downs   wafers alone (cost plus a small markup)')
    for y in (2023,2024,2025):
        e=EB[y]*1e3; print(f'  {y}   {COGS[y]/e:>12.4f}   {(COGS[y]-IDLE[y]-WDOWN[y])/e:>20.4f}   {wafers(y)/e:>30.4f}   (wafers ${wafers(y)/1e3:.2f} billion)')
    lo,hi=((3350+182)/(EB[2025]*1e3+1.06*1000),(3450+182)/(EB[2025]*1e3-1.06*1000)); print(f'  2025 wafers with rounding of the inputs: {lo:.4f} to {hi:.4f}')
    d=[sum(INV[y]) for y in (2025,2024)]; r=INV[2025][0]-INV[2024][0]; print(f'  inventory {d[1]} -> {d[0]} (+{d[0]-d[1]}); raw materials, where wafers sit, +{r}. If all of it were unsold wafers, wafers used: {(wafers(2025)-r)/(EB[2025]*1e3):.4f}')
    print(f'  exabytes that our old range ($0.014-0.092) would need: {wafers(2025)/.092/1e3:.0f} to {wafers(2025)/.0142/1e3:.0f}')
