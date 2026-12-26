"""Rational cut enclosures for constant cooling from liquid heat in [0,1]."""
from fractions import Fraction as Q
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
sys.path.extend([str(root/'normal-geometry'),str(root/'heat-replay')])
from trace_enclosure import decay,invert,smooth
from trace_capacity_score import partition
from bounds import bracket_map


def isolate(a,b,deposit):
    if not all(isinstance(x,Q) for x in (a,b,deposit)):
        raise TypeError('Exact constants required')
    if not (a>0 and 0<b<=Q(1,2) and 0<=deposit<=1):
        raise ValueError('Invalid cooling rate, damping or deposition')
    eps = Q(1,10**25)
    def order(z,target):
        # Compare 1-exp(-z) with target.
        for n in (20,36,48):
            lo,hi = decay(z,n)
            if 1-hi>target:
                return 1
            if 1-lo<target:
                return -1
            if 1-lo==target==1-hi:
                return 0
        raise ArithmeticError('Unresolved exponential')
    # Initial H=1 has exp(-b T/3600)=a/(a+b).
    limit = invert(lambda t:order(b*t/3600,b/(a+b)),7200,eps)
    if limit is None:
        raise ArithmeticError('Countdown beyond horizon')
    def compare(t):
        x = a*t/3600
        if c==0:
            value = smooth(4*x/5)
            return (value>threshold)-(value<threshold)
        factor = Q(17,20)*deposit*smooth(5*x/8)
        if factor<=threshold:
            return -1
        return order(Q(23,100)*t/3600,threshold/factor)
    roots = [[],[]]
    for c in (0,1):
        for j in range(255):
            threshold = Q(2*j+1,510)
            bracket = invert(compare,7200,eps)
            if bracket is None:
                break
            roots[c].append(bracket)
    return limit,roots


def heat_intervals(a,b,times,roots,groups):
    map_delay = bracket_map(a,b,48,32)
    previous = Q(0)
    for l,h,events in groups:
        low,high = Q(0),Q(1)
        for k,c,j in events:
            t = times[k]
            delay = roots[c][j]
            if (t-delay[1],t-delay[0])!=(l,h):
                raise ValueError('Wrong delay or index')
            x,y = map_delay(t,delay)
            low,high = max(x,low),min(y,high)
        if not previous<low<=high<1:
            raise ArithmeticError('Heat enclosure unresolved')
        previous = high
        yield low,high
