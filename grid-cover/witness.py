"""Post-collection verification of a blocked elementary cell via direct traces."""
from fractions import Fraction as Q
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parents[1]/'forecast-branch'))
from enclose import smooth
from audit_branch import precise
from effective_trace import symbol


def distances(k,m):
    """Each adjacent grid pair brackets one cell. Neither endpoint is a cut here."""
    if not 0<k<=m:
        raise ValueError('Expected a positive cell number')
    pair = [Q(k-1,m),Q(k,m)]
    out = []
    for air in (2,3,4):
        rates = Q(1943+1100*air,8500),Q(41652,104650),Q(4,5)*smooth(Q(air,3))
        def trace(h):
            return [symbol(precise(rates,h,t,0),precise(rates,h,t,1))
                    for t in range(0,7201,10)]
        left,right = map(trace,pair)
        out.append(tuple(10*i for i in range(721) if left[i]!=right[i]))
    return out
