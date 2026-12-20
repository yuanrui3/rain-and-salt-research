"""Independent constructed polynomial tests, including close and repeated roots."""
from fractions import Fraction as F
from itertools import combinations_with_replacement
from collections import Counter
from isolate import isolate, value, sign


def cases():
    assert isolate([0,0,0]) == ((),(0,))
    assert isolate([-7]) == ((),(-1,))
    assert isolate([1,-2,2]) == ((),(1,))
    grid = (F(-1),F(0),F(1,3),F(1,3)+F(1,2**35),F(1,2),F(1),F(2))
    n = 0
    for degree in range(1,5):
        for choices in combinations_with_replacement(grid,degree):
            counts = Counter(x for x in choices if 0<=x<=1)
            p = [F(-3)]
            for x in choices:
                p = [a-x*b for a,b in zip([0]+p,p+[0])]
            roots, signs = isolate(p)
            assert len(roots)==len(counts)
            for (a,b,m),(x,k) in zip(roots,sorted(counts.items())):
                assert 0<=a<=x<=b<=1 and m==k and b-a<=F(1,2**24)
            edges = sorted(set(counts)|{0,1})
            assert signs == tuple(sign(value(p,(x+y)/2)) for x,y in zip(edges,edges[1:]))
            n += 1
    print(f'PASS {n} factored polynomials, constants, zero and nonreal pair')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    cases()
