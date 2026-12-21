"""Shared monotone codes for pairs of two-replay histories."""
from bisect import bisect_right
from itertools import chain
from math import isfinite


def validate(nights):
    if not nights:
        raise ValueError('empty log')
    for pair in nights:
        if len(pair)!=2:
            raise ValueError('two orders required')
        for history in pair:
            if len(history)!=2 or any(not isfinite(x) or not 0<=x<=1 for x in history):
                raise ValueError('invalid readings')


def greedy(windows):
    cuts,witness = [],[]
    for left,right in sorted(windows,key=lambda pair:pair[1]):
        if left>=right:
            raise ValueError('empty interval')
        if not cuts or cuts[-1]<=left:
            cuts.append(right)
            witness.append((left,right))
    assert all(b<=c for (_,b),(c,_) in zip(witness,witness[1:]))
    return cuts


def count(nights,encode):
    changed = affected = 0
    same = [0,0]
    for a,b in nights:
        x,y = [list(map(encode,h)) for h in (a,b)]
        k = (x[0]!=x[1])+(y[0]!=y[1])
        changed += k
        affected += int(k>0)
        for i in (0,1):
            same[i] += int(x[i]==y[i])
    return changed,affected,*same


def solve(nights):
    validate(nights)
    spans = [tuple(sorted(h)) for h in chain.from_iterable(nights)]
    starts,sizes = [],[]
    end = -1
    for a,b in sorted(spans):
        if a>end:
            starts.append(a)
            sizes.append(0)
        sizes[-1] += 1
        end = max(end,b)
    rank = lambda x: bisect_right(starts,x)-1
    direct,forced,windows = set(),set(),[]
    for j,(a,b) in enumerate(nights):
        if max(min(a),min(b))<=min(max(a),max(b)):
            direct.add(j)
        i,k = sorted((rank(a[0]),rank(b[0])))
        if i==k:
            forced.add(j)
        else:
            windows.append((i,k))
    assert direct<=forced
    cuts = [starts[i] for i in greedy(windows)]
    code = lambda x: bisect_right(cuts,x)
    for j,(a,b) in enumerate(nights):
        assert code(a[0])==code(a[1]) and code(b[0])==code(b[1])
        assert (code(a[0])==code(b[0]))==(j in forced)
    return sizes,direct,forced,cuts
