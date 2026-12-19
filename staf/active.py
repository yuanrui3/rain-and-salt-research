"""Synthetic counterexample with exact integer rank checks."""
from itertools import combinations


def dot(a,b):
    return sum(x*y for x,y in zip(a,b))


def rank(rows):
    # Fraction-free elimination. Only nonzero pivots are used.
    basis = {}
    for row in rows:
        v = list(row)
        for i,x in enumerate(v):
            if not x:
                continue
            if i not in basis:
                basis[i] = v
                break
            u = basis[i]
            v[:] = [u[i]*a-x*b for a,b in zip(v,u)]
    return len(basis)


def test():
    points = [(15,0,20),(20,0,15),(25,0,0),(20,15,0),(20,-15,0),(15,12,16)]
    assert all(dot(p,p)==625 for p in points)
    dim = (-2,10,1)
    bright = (1,0,1)
    assert all(dot(p,dim)!=0 and dot(p,bright)>0 for p in points)
    assert [i for i,p in enumerate(points,1) if dot(p,dim)>0] == [4,6]
    for rows in combinations(points,5):
        assert rank([(*p,1) for p in rows]) == 4
        assert rank([(x,y,z+25) for x,y,z in rows]) == 3
        active = [p for p in rows if dot(p,dim)>0]
        assert rank(active) == len(active) in (1,2)
        assert rank(rows) == 3
    print('PASS six affine and half-vector spans, clipped rank 1 or 2, lit rank 3')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
