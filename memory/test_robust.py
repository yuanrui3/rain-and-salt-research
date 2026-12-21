"""Constructed interval and point cases. No training data needed."""
from fractions import Fraction as F
from itertools import permutations, product
from robust import solve, certificate, EDGES


def check():
    x,y = (0,.25,.5,1),(0,.5,1,1)
    for p in permutations(range(4)):
        loss,groups,e = solve([x[j] for j in p],[y[j] for j in p],2,F(1,8))
        assert loss == F(3,16) and max(groups) == F(1,8)
        assert e == tuple((F(1,4) if i!=3 else 0) for i in p)
    assert solve(x,y,2,0)[0] == 0
    assert solve((0,)*4,(-1,-1,1,1),8,0)[0] == 1
    assert solve(x,y,0,0)[0] == solve(x,y,1,1)[0] == F(3,8)
    # Independent exhaustive allocation of half-units for binary edge demands.
    for w in product(range(2),repeat=6):
        target = min(sum(a) for a in product(range(3),repeat=4)
                     if all(a[i]+a[j]>=2*t for (i,j),t in zip(EDGES,w)))
        assert certificate(w)[0] == target
    for p in permutations((0,.2,.5,1)):
        for r in (0,F(1,512),F(1,4)):
            values = [solve(p,y,k,r)[0] for k in (0,1,8,64)]
            assert values == sorted(values,reverse=True)
    print('PASS triangle, permutation, median, clipping and all 64 binary graphs')


if __name__ == '__main__':
    check()
