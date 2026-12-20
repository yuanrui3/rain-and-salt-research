"""Synthetic examples only. Do not read the measured diameters here."""
from fractions import Fraction as Q
from itertools import product

from position_bounds import diameter
from position_elimination import project
from position_risk import order, width


def test():
    constant = [[(1, 0, 0)]]
    exact = [[(0, 1, 0)]]
    split = [[(0, 1, 0)], [(Q(1,2), 1, 0)]]
    assert width(constant) == 1
    assert width(exact) == width(split) == 0
    assert diameter(split)[0] == Q(1,2)
    assert order(Q(1,2), 0, Q(1,2), Q(1,2)) == 'unresolved'
    assert order(1, 0, 1, 1) == 'equal'
    assert order(0, 0, 1, 0) == 'smaller'
    # On F(t) = t squared a shorter interval near one can span more.
    a,b,c,d = Q(0),Q(1,2),Q(3,4),Q(1)
    assert d-c < b-a and d*d-c*c > b*b-a*a

    examples = [constant, exact, split]
    for m, r in product((-1, 0, 2), (0, Q(1,4), 1)):
        examples.append([[(0,m,r),(0,1,Q(1,3))],[(1,1,r),(0,0,0)]])
    for reports in examples:
        w = width(reports)
        assert w == max(project(row,row)[1] for row in reports)
        assert 0 <= w <= diameter(reports)[0]
        for k in range(11):
            a = (1-w)*Q(k,10)
            b = a+w
            assert any(all(abs(m*b-m*a) <= 2*r for _,m,r in row) for row in reports)
    # Known intervals under independent shifts and a pair of opposing coordinates.
    full = [[(0, 1, 0)], [(1, 1, 0)]]
    examples = [constant, exact, split, full, [[(1, 1, Q(1,3))]], [[(0, 1, Q(1,4))]]]
    # Squared distance for F(t) = (t^2, 1-t) increases upon extending a pair.
    # For a fixed separation its maximum occurs at the right endpoint.
    risks = []
    for rows in examples:
        d = diameter(rows)[0]
        assert any(all(abs(a+b-(c+f*(1-d))) <= r+s
                       for (a,b,r),(c,f,s) in zip(first, second, strict=True))
                   for first, second in product(rows, repeat=2))
        risks.append((d, width(rows), (1-(1-d)**2)**2+d*d))
    for (d,w,x),(e,v,y) in product(risks, repeat=2):
        outcome = order(d,w,e,v)
        if outcome != 'unresolved':
            assert outcome == ('smaller' if x < y else 'larger' if x > y else 'equal')
    print('PASS affine report widths, endpoint feasibility and nonlinear counterexample')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
