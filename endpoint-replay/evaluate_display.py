"""Execute only after publication of the separate display protocol."""
from pathlib import Path
import sys
import numpy as np
from display_table import build
from display_peak import peak,verify_transition
from display_report import report

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT/'shading-floor'))
from shade_analysis import run,reconstruct,symbol,evaluator,validate,TIMES,precise
from floor_report import render


def evaluate():
    # Reproduce the previous comparison before using its unrounded numbers.
    common = run()
    assert render(common)+'\n'==(ROOT/'shading-floor/Results.md').read_text()
    branches = {}
    peaks = {}
    for m in (2,3,4):
        (cuts,steps,reached,rows),(rates,_,_,raw) = reconstruct(m)
        branches[m] = cuts,steps,rows
        registered = validate(reached,symbol,evaluator)
        def read(h,k):
            return symbol(precise(rates,h,TIMES[k],0),precise(rates,h,TIMES[k],1))
        for c,width in enumerate((3,1)):
            fields = [{k:np.asarray(v[c]).reshape(16,width) for k,v in path.items()}
                      for path in registered]
            witness,error = peak(steps,fields,c)
            verify_transition(witness,cuts,raw,read)
            peaks[m,c] = witness,error
    assert sum(len(cuts) for cuts,steps,rows in branches.values())==243031
    design = build(branches)
    return report(design,peaks,common)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    print(evaluate())
