"""Reconstruct compatible sets by partition and use chord coordinates for minimax."""
from fractions import Fraction as Q
from math import fsum, sqrt


def partition(rows, values):
    cuts = {Q(0),Q(1)}
    for row in rows:
        for (a,b,e),y in zip(row,values,strict=True):
            if e < 0:
                raise ValueError('negative reading tolerance')
            if b:
                cuts.update(u for u in (Q(y-a+e,b), Q(y-a-e,b)) if 0 <= u <= 1)

    def ok(t):
        return any(all(abs(a+b*t-y) <= e for (a,b,e),y in zip(row,values,strict=True))
                   for row in rows)

    pieces = []
    prev = None
    for t in sorted(cuts):
        if ok(t):
            if prev is not None and ok((prev+t)/2):
                assert pieces[-1][1] == prev
                pieces[-1] = (pieces[-1][0],t)
            else:
                pieces.append((t,t))
        prev = t
    return tuple(pieces)


def direct(intervals, curve):
    a,b = intervals[0][0],intervals[-1][1]
    first,last = curve(a),curve(b)
    delta = [u-v for u,v in zip(last,first,strict=True)]
    n = len(delta)
    chord = fsum(x*x for x in delta)
    if not chord:
        assert a == b
        return 0.,0.,0.,a

    def sign(t):
        out = curve(t)
        return fsum((x-y)*d for x,y,d in zip(out,first,delta,strict=True)) - chord/2

    def optimum(lo,hi):
        if sign(lo) >= 0:
            t = lo
        elif sign(hi) <= 0:
            t = hi
        else:
            for _ in range(48):
                t = (lo+hi)/2
                if sign(t) < 0:
                    lo = t
                else:
                    hi = t
            t = (lo+hi)/2
        out = curve(t)
        score = max(fsum((x-y)**2 for x,y in zip(out,goal,strict=True))
                    for goal in (first,last))
        return sqrt(score/n),t

    path, root = optimum(a,b)
    feasible = min(optimum(lo,hi)[0] for lo,hi in intervals)
    return sqrt(chord/n)/2, path, feasible, root
