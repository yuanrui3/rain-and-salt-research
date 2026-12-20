"""Fit one nonnegative site scale by merging two ordered affine envelopes."""
from fractions import Fraction as F
from numbers import Rational
from typing import NamedTuple


class Piece(NamedTuple):
    start: F
    slope: F
    intercept: F


def upper(lines):
    """Maximum on [0,infinity), with input slopes in nondecreasing order."""
    sides = []
    for m,c in lines:
        if sides and m==sides[-1].slope:
            if c<=sides[-1].intercept:
                continue
            sides.pop()
        while sides:
            t,p,q = sides[-1]
            assert m>p
            x = (q-c)/(m-p)
            if x>t:
                break
            sides.pop()
        sides.append(Piece(x if sides else F(0),m,c))
    return sides


def solve(rates,clock):
    """Return the smallest optimal scale and the maximum absolute interval loss."""
    x = y = F(0)
    points = [(x,y)]
    for r,b in zip(rates,clock,strict=True):
        if not all(isinstance(q,Rational) and q>=0 for q in (r,b)):
            raise ValueError('expected nonnegative rational rates and clock increments')
        x += b
        y += r
        points.append((x,y))
    top = upper((-x,y) for x,y in reversed(points))
    bottom = upper((x,-y) for x,y in points)
    i = j = 0
    a = F(0)
    while True:
        m = top[i].slope+bottom[j].slope
        if m>=0:
            return a,a*m+top[i].intercept+bottom[j].intercept
        a = min(s[k+1].start for s,k in ((top,i),(bottom,j)) if k+1<len(s))
        if i+1<len(top) and a==top[i+1].start:
            i += 1
        if j+1<len(bottom) and a==bottom[j+1].start:
            j += 1
