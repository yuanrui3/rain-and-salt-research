"""Controls for the concavity protocol. No fitted inputs."""
from fractions import Fraction as F
from itertools import product
from random import Random

from concavity import matrix, classify, edge
from concavity_audit import accumulate, verify, verify_scaling


def original(t, f):
    return F(33,50)*f - F(12,25)*max(0, f-t)


def test_basis():
    knots = [F(i, 4) for i in range(5)]
    for slopes in product((F(9,50), F(1,3), F(33,50)), repeat=4):
        if list(slopes) != sorted(slopes, reverse=True):
            continue
        levels = (F(33,50), *slopes, F(9,50))
        w = [(a-b)*F(25,12) for a,b in zip(levels, levels[1:])]
        assert min(w) >= 0 and sum(w) == 1
        for j, f in enumerate(knots):
            assert sum(v*original(t,f) for t,v in zip(knots,w)) == sum(slopes[:j])/4
    left = [(knots[:4], [F(1),F(1,2)]*2)]
    right = [(knots[1:], [F(1),F(1,2)]*2)]
    grid, k = matrix((left,right))
    assert grid == knots
    assert accumulate((left,right)) == (grid,k)
    # A constant control arm and a single changing cell imply positive edges.
    zero = [([F(0)]*4,[F(1)]*4)]
    signal = [([F(0)]*3+[F(1)],[F(1)]*4)]
    axis, positive = matrix((zero,signal))
    assert verify((zero,signal), axis, positive, classify(positive)) == (0,F(9,50)**2)
    for i,t in enumerate(grid):
        for j,u in enumerate(grid):
            def direct(arm):
                (f,m), = arm
                def y(a):
                    z = [F(9,100)+v*original(a,x) for x,v in zip(f,m)]
                    return (z[2]-z[3])-(z[0]-z[1])
                return y(t)*y(u)
            assert k[i][j] == direct(right)-direct(left)


def test_agreement():
    # Ties across arms and deliberately restricted level counts. Use binary fractions only.
    rng = Random(7801)
    def cell():
        return F(rng.randrange(17),16)
    def pair():
        return [cell() for _ in range(4)], [cell(),cell()]*2
    for n in (1,4,9,31):
        rows = tuple([pair() for _ in range(n)] for _ in range(2))
        first = matrix(rows)
        assert first == accumulate(rows)
        knots, k = first
        assert matrix(rows[::-1]) == (knots,[[-v for v in row] for row in k])
        assert classify(matrix((rows[0],rows[0]))[1])[2] == 'zero-witness'


def test_signs():
    def run(rows):
        k = [list(map(F, row)) for row in rows]
        result = classify(k)
        if result[2] in ('scaled', 'unresolved'):
            verify_scaling(k, result[2], result[3])
        return result
    assert run([[1,2],[2,3]])[2] == 'entries'
    assert run([[3,-1],[-1,3]])[3][0] == 0
    lo, hi, method, cert = run([[1,-2],[-2,9]])
    assert lo[0] < 0 < hi[0] and method == 'scaled' and cert[0] == 2
    assert run([[1,-2],[-2,1]])[1:] == ((F(-1,2),0,1,F(1,2)), 'negative', None)
    assert run([[1,-1],[-1,1]])[2] == 'zero-witness'
    assert run([[0,0],[0,0]])[1] == (0,0,0,0)
    # All edges positive while the barycentre gives -1/3.
    k = [[3 if i==j else -2 for j in range(3)] for i in range(3)]
    _, hi, method, _ = run(k)
    assert hi[0] == F(1,2) and method == 'unresolved' and sum(map(sum,k)) == -3
    # Independent exact check by expansion about the midpoint.
    for a,b,c in product(map(F,range(-3,4)), repeat=3):
        value, x = edge(a,b,c)
        candidates = [F(-1),F(1)]
        if a+c != 2*b:
            candidates.append(min(F(1),max(F(-1),(c-a)/(a+c-2*b))))
        assert (value,x) == min(((a+2*b+c+2*(a-c)*z+(a-2*b+c)*z*z)/4,
                                 (1+z)/2) for z in candidates)


if __name__ == '__main__':
    test_basis()
    test_agreement()
    test_signs()
    print('PASS concave responses, four-cell matrix, 343 quadratics and sign controls')
