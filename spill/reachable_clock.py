"""Worst log error at sites that were actually reached by the source."""
from fractions import Fraction as F
from numbers import Rational
from typing import NamedTuple


class Peak(NamedTuple):
    error: F
    start: int
    stop: int
    site: int
    gradient: F


class Entry(NamedTuple):
    rank: int
    least: tuple
    greatest: tuple


def fixed(r,b,ranks,a):
    """Ranks are prefix lengths in a fixed ordering of sites, including tick 0."""
    if len(r)!=len(b) or len(ranks)!=len(r)+1:
        raise ValueError('one rank per timestamp, one increment per tick')
    if any(type(h) is not int or h<0 for h in ranks):
        raise ValueError('invalid wet prefix length')
    if any(not isinstance(x,Rational) or x<0 for seq in (r,b,[a]) for x in seq):
        raise ValueError('use nonnegative rational rates and scale')
    stack = []
    value = clock = F(0)
    best = Peak(F(0),0,0,0,F(0))
    for t,h in enumerate(ranks):
        if t:
            clock += b[t-1]
            value += r[t-1]-a*b[t-1]
        if h:
            while stack and stack[-1].rank<=h:
                stack.pop()
            point = (value,t,h,clock)
            lo,hi = (min(point,stack[-1].least),max(point,stack[-1].greatest)) if stack else (point,point)
            stack.append(Entry(h,lo,hi))
        if stack:
            for v,j,s,x in (stack[-1].least,stack[-1].greatest):
                diff = value-v
                if abs(diff)>best.error:
                    best = Peak(abs(diff),j,t,s,(x-clock) if diff>0 else (clock-x))
    return best


def bracket(r,b,ranks,steps):
    """Return a scale and lower/upper objective bounds using active affine losses."""
    if type(steps) is not int or steps<0:
        raise ValueError('invalid iteration count')
    best = fixed(r,b,ranks,0).error
    lower = a = left = F(0)
    positive = [x for x in b if x>0]
    if not positive or best==0:
        return a,best,best
    right = F(sum(r),min(positive))
    lower = max(lower,best-sum(b)*right)
    for _ in range(steps):
        mid = (left+right)/2
        p = fixed(r,b,ranks,mid)
        if p.error<best:
            best,a = p.error,mid
        if p.gradient==0:
            return mid,p.error,p.error
        if p.gradient<0:
            left = mid
            far = right
        else:
            right = mid
            far = left
        lower = max(lower,p.error+p.gradient*(far-mid))
    return a,lower,best
