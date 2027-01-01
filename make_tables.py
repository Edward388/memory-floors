#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Makes the tables in results/ again.  python3 make_tables.py  writes them;  python3 make_tables.py check  compares and changes nothing."""
import pathlib,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
R=pathlib.Path(__file__).resolve().parent
NAMES='floor3 fifty shell circ cells steps distance onewall wallrange tower undrawn wiring careless onetable machine passv pitch volts ruler ruler_web nodram hbfsplit package inflash v32 mending tricks bits speed scale spread bare fast goal50 dollar endgame firstcost ten solar printed talk busy inputs8 breakfilm guess_table rram_pc dc people ferlayers twojobs own plug wafers fewbits ends leak even guesses shake rescore dense design1 third'.split()
def run(n):
    r=subprocess.run([sys.executable,'-B',str(R/'model'/f'{n}.py')],capture_output=True,text=True,cwd=R); return n,r.returncode,r.stdout,r.stderr
def main():
    check=sys.argv[1:]==['check']; bad=0
    with ThreadPoolExecutor(4) as ex:
        for n,code,out,err in ex.map(run,NAMES):
            f=R/'results'/f'{n}.txt'
            if code: bad+=1; print('FAILED',n,err.strip().splitlines()[-1:]); continue
            if not out: continue
            if check: same=f.exists() and f.read_text()==out; bad+=not same; print('same   ' if same else 'DIFFERS',n)
            else: f.write_text(out); print('wrote',f.relative_to(R))
    sys.exit(bool(bad))
if __name__=='__main__': main()
