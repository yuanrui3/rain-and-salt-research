"""Resolve requested symbols from just a cooling law and observation times."""
from fractions import Fraction as Q
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.extend(str(ROOT/name) for name in ('forecast-branch','normal-geometry','heat-replay'))
from audit_branch import pack
from effective_trace import symbol
from trace_enclosure import smooth


def constants(temp):
    if temp not in (-2,-3,-4):
        raise ValueError('Unknown forecast')
    return Q(1943-1100*temp,8500),Q(41652,104650),Q(4,5)*smooth(Q(-temp,3))


def observer(rates,times):
    rates,times = tuple(rates),tuple(times)
    if len(rates)!=3 or not all(isinstance(q,Q) and q>0 for q in rates):
        raise ValueError('Expected positive exact rates')
    if not times or any(type(t)!=int or t<0 for t in times):
        raise ValueError('Invalid observation time')
    def observe(heat,keys):
        if not isinstance(heat,Q) or not 0<=heat<=1:
            raise ValueError('Expected exact heat')
        if keys is None:
            requested = times
        else:
            if not keys or any(type(k)!=int or not 0<=k<len(times) for k in keys):
                raise ValueError('Invalid observation index')
            requested = tuple(times[k] for k in keys)
        pairs,_ = pack(rates,requested,[heat])
        return tuple(symbol(int(j),int(f)) for j,f in pairs[0])
    return observe
