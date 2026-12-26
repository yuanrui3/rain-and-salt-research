"""Exact checks for four matched residuals. No model fits."""
from fractions import Fraction as F
from itertools import product, combinations

S = (-1, 1, 1, -1)


def losses(e, w):
    a,b,c,d = e
    return ((c-d)-(a-b))**2, sum(p*x*x for p,x in zip(w,e))


def test():
    # Every strictly positive four-part partition of ten, plus equal weights.
    grids = [(F(1,4),)*4]
    for a,b,c in combinations(range(1,10),3):
        grids.append(tuple(F(x,10) for x in (a,b-a,c-b,10-c)))
    for w in grids:
        k = sum(1/x for x in w)
        assert sum(w) == 1 and k >= 16
        for e in product((-1,0,1), repeat=4):
            d,l = losses(e,w)
            assert d <= k*l
            assert losses([x+y for x,y in zip(e,(7,-4,7,-4))],w)[0] == d
        # Unit contrast with least loss. Perturb in each null direction.
        optimum = [s/(p*k) for s,p in zip(S,w)]
        assert losses(optimum,w) == (1,1/k)
        for v in [(1,1,0,0),(0,0,1,1),(1,0,1,0)]:
            d,l = losses([a+b for a,b in zip(optimum,v)],w)
            assert d == 1 and l > 1/k
        # Independent vector check via the weighted sum of pairwise distances.
        e = [(i-1, i*i, 2-i) for i in range(4)]
        d,l = map(sum, zip(*(losses(col,w) for col in zip(*e))))
        gaps = sum((S[i]*w[i]*x-S[j]*w[j]*y)**2 / (w[i]*w[j])
                   for i,j in combinations(range(4),2) for x,y in zip(e[i],e[j]))
        assert k*l-d == gaps >= 0
    uniform = grids[0]
    skew = (F(2,5),F(2,5),F(1,10),F(1,10))
    assert losses(S,uniform) == (16,1)
    assert losses((-10,-10,10,10),uniform) == (0,100)
    assert losses((1,0,0,0),(0,F(1,3),F(1,3),F(1,3))) == (1,0)
    # Two sites, with all discrepancy at the less evenly weighted site.
    d,l = losses([s/p for s,p in zip(S,skew)],skew)
    assert d == 25*l and d > F(16+25,2)*l


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
