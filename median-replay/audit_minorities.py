"""Cross-check the per-switch integrals against both interval sweeps."""
from pathlib import Path
from bisect import bisect_right
from minority import records,integrals
import sys

sys.path.append(str(Path(__file__).resolve().parents[1]/'return-risk'))
from one_heat import local_substitutions,global_substitutions
from probability import weight


def audit(edges,cuts,steps,initial):
    unequal,ambient,choices = integrals(edges,cuts,steps,len(initial))
    table = records(edges)
    assert unequal==local_substitutions(cuts,steps,table)
    assert unequal==global_substitutions(cuts,steps,table,initial)
    # Independent direction test using nearest probability rounding.
    bits = {}
    for (lo,hi),step in zip(cuts,steps,strict=True):
        idx = bisect_right(edges,lo)-1
        p,code = weight(edges[idx],edges[idx+1],lo,hi,1)
        for k,a,b in step:
            bits[idx,k] = code
    assert bits==choices
    return unequal,ambient


def validate_midpoints(edges,cuts,steps,initial,observe):
    table = records(edges)
    state = list(initial)
    j = 0
    for index,(_,mid) in enumerate(table):
        while j<len(cuts) and cuts[j][1]<mid:
            for k,a,b in steps[j]:
                assert state[k]==a
                state[k] = b
            j += 1
        if j<len(cuts) and cuts[j][0]<=mid:
            raise ArithmeticError('Unresolved midpoint')
        for k,(a,b) in enumerate(zip(observe(mid),state,strict=True)):
            if a!=b:
                raise ArithmeticError((index,k,a,b))
    return len(table)*len(initial)
