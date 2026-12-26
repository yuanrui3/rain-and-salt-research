"""Branch maxima for registered endpoint display, independent of table choice."""
from functools import lru_cache
from fractions import Fraction
from pair_radii import checked_sites,TOL


def peak(steps,fields,channel):
    @lru_cache(None)
    def evaluate(a,b):
        return checked_sites(fields,a,b,channel)
    first = None
    measured = 0.
    for i,step in enumerate(steps):
        for k,a,b in sorted(step):
            values = evaluate(a,b)
            for site,(radius,left,right) in enumerate(values):
                if first is None or radius>first[0]:
                    first = radius,i,k,site,a,b
                measured = max(measured,left,right)
    if first is None:
        raise ValueError('No changed observations')
    assert abs(first[0]-measured)<=TOL
    return first,measured


def verify_transition(witness,cuts,raw,read):
    # Check the gap preceding and following this cut among ALL raw events.
    radius,i,k,site,a,b = witness
    j = raw.index(cuts[i])
    lower,upper = raw[j]
    before = raw[j-1][1] if j else Fraction(0)
    after = raw[j+1][0] if j+1<len(raw) else Fraction(1)
    assert before<lower<=upper<after
    assert read((before+lower)/2,k)==a
    assert read((upper+after)/2,k)==b


def conclusion(attained,reachable,table):
    if attained>table+TOL or reachable>table+TOL:
        raise ArithmeticError('Contradiction with the common-heat table')
    if reachable-attained>TOL:
        return 'Below reachable bound'
    if table-attained>TOL:
        return 'Below tested table only'
    return 'No strict gain shown'
