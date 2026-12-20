"""Synthetic interpolation checks using nonpositive supporting lines."""
from fractions import Fraction as F
from itertools import combinations, product

from centre import greatest, reconstruct, required


def support(bands, convex):
    """Independent construction without the pair and chord inequalities."""
    upper = {i:F(b) for i,(_,b) in bands.items()}
    if convex:
        slopes = {F(0)}
        for a,b in combinations(sorted(upper),2):
            slopes.add(min(F(0), (upper[b]-upper[a])/(b-a)))
        lines = [(m,min(y-m*x for x,y in upper.items())) for m in slopes]
        path = {t:max(m*t+c for m,c in lines) for t in upper}
    else:
        path = {t:min(h for i,h in upper.items() if i<=t) for t in upper}
    if any(path[t] < lo for t,(lo,_) in bands.items()):
        return None
    return path


def audit(saved, queries, convex):
    limits, radius, path, feasible = reconstruct(saved, queries, convex)
    outside = F(1, 10**6)
    for t,(a,b) in limits.items():
        for x in (a,b):
            assert support({**saved,t:(x,x)},convex) is not None
        for x in (a-outside,b+outside):
            assert support({**saved,t:(x,x)},convex) is None
    def corridor(r):
        return {i:(b-r,a+r) for i,(a,b) in limits.items()}
    assert support({**saved,**corridor(radius)},convex) == path
    assert support({**saved,**corridor(radius-outside)},convex) is None
    midpoints = {i:((a+b)/2,)*2 for i,(a,b) in limits.items()}
    assert feasible == (support({**saved,**midpoints},convex) is not None)


def examples():
    saved = {0:(0,2),4:(1,2),8:(0,2)}
    limits, r, _, ok = reconstruct(saved,[1,3,6],True)
    assert limits == {1:(1,2),3:(1,2),6:(F(1,2),2)} and r == F(3,4) and not ok
    audit(saved,[1,3,6],True)
    fixed = {0:(2,2),4:(0,0)}
    returns = {1:(0,0),3:(F(1,2),)*2}
    for convex in (False, True):
        for q,bounds in returns.items():
            assert required({**fixed,q:bounds},{q},convex)[0] == 0
        extra, witness = required({**fixed,**returns},returns,convex)
        assert (extra,witness) == ((F(3,8),(1,3,4)) if convex else (F(1,4),(1,3)))
        expanded = {t:(a-extra,b+extra) for t,(a,b) in returns.items()}
        assert support({**fixed,**expanded},convex) == greatest({**fixed,**expanded},convex)
    for times in [[],[0],[4],[3,3],[-1],[5]]:
        try:
            reconstruct(fixed,times,True)
        except ValueError:
            continue
        raise AssertionError('invalid query accepted')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    examples()
    count = 0
    for convex in (False,True):
        for bands in product(combinations(range(4),2), repeat=3):
            saved = dict(zip((0,4,9),bands,strict=True))
            if support(saved, convex) is None:
                try:
                    reconstruct(saved,[1,3,6],convex)
                except ValueError:
                    continue
                raise AssertionError('infeasible saves accepted')
            audit(saved,[1,3,6],convex)
            count += 1
    print(count,'feasible synthetic cases checked')
