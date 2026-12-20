"""Cross-check the two simplex solvers before processing any lit records."""
from fractions import Fraction as Q
from random import Random
from faces import extrema
from determinant import audit, det


def run():
    assert det([[0,1,1],[1,0,1],[1,1,0]])==2
    cases = [
        [[3,-5],[-5,3]], [[3,5],[5,3]], [[1,-1],[-1,1]],
        [[1,1],[1,1]], [[0]], [[3,-5,3],[-5,3,-5],[3,-5,3]],
        [[3,-5,6],[-5,3,6],[6,6,10]], [[1,0],[0,2]],
    ]
    # Replicating lamp 1 leaves the smallest support witness unchanged.
    assert audit(cases[5])[0]==(-1,(Q(1,2),Q(1,2),0))
    assert audit(cases[7])[0]==(Q(2,3),(Q(2,3),Q(1,3)))
    rng = Random(749)
    for n in range(1,7):
        for _ in range(9):
            values = [[Q(rng.randint(-8,8),rng.randint(1,13))
                       for i in range(n)] for j in range(n)]
            cases.append([[values[i][j]+values[j][i] for i in range(n)] for j in range(n)])
    for g in cases:
        assert audit(g)==extrema(g)
        a,b,s,k = audit(g)
        assert audit([[-v for v in row] for row in g])==((-b[0],b[1]),(-a[0],a[1]),s,k)
    print('PASS',len(cases),'invented matrices and sign exchanges')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
