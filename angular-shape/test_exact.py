"""Synthetic and adversarial checks for the seven-node test."""
from decimal import localcontext
from fractions import Fraction as F
from itertools import product
from math import cos, pi

from shape import Root, ZERO, ONE, ORDERS, NODES, CUTS, SUBSETS, evaluate, recursive


def exercise():
    assert len(SUBSETS) == 120
    for i,x in enumerate(NODES):
        assert abs(float(x.decimal()) - (1 - cos(i*pi/6))) < 1e-14
    with localcontext() as ctx:
        ctx.prec = 80
        for a,b in product(range(-10,11), repeat=2):
            t = Root(F(a,3), F(b,5))
            assert t.sign() == (t.decimal()>0) - (t.decimal()<0)
            assert Root.parse(str(t)) == t
            if t != ZERO:
                assert ONE / t * t == ONE
        # Near-cancellation under successive Pell multiplications.
        a,b = 1,1
        for _ in range(36):
            v = Root(F(a),F(-b))
            assert v.sign() == ((a*a-3*b*b)>0)*2-1
            assert (-v).sign() == -v.sign()
            a,b = a+3*b,a+b
    for ids,w in SUBSETS.items():
        nodes = [NODES[i] for i in ids]
        # Test each basis signal, including all alternating signs.
        for i,wi in enumerate(w):
            e = [ONE if i==j else ZERO for j in range(len(ids))]
            assert recursive(nodes,e,e) == (wi,wi)
        assert sum(w,ZERO) == ZERO
    assert all(pair==(ZERO,[]) for pair in evaluate([F(1)]*7).values())
    for pct,cut in zip((1,2,5),CUTS):
        y = [F(100+pct)]*3+[F(100-pct)]*4
        expected = [(i,j) for i in range(3) for j in range(3,7)]
        scores = evaluate(y)
        assert scores[1] == (cut,expected)
        assert evaluate([v*F(7,10**20) for v in y]) == scores
        for direction in [-1,1]:
            altered = y.copy()
            altered[:3] = [v + F(direction,10**35) for v in y[:3]]
            assert (evaluate(altered)[1][0]-cut).sign() == direction
    # A symmetric bowl has increasing slope but a negative first difference.
    bowl = [F(1)+((x-ONE)*(x-ONE)).a for x in NODES]
    assert all(((x-ONE)*(x-ONE)).b == 0 for x in NODES)
    values = evaluate(bowl)
    assert values[1] == (Root(F(1,3)),[(0,3)])
    assert all(values[k]==(ZERO,[]) for k in ORDERS if k>1)
    for bad in ([F(1)]*6, [F(1)]*6+[F(0)], [F(-1)]*7, [1.0]*7):
        try:
            evaluate(bad)
        except ValueError:
            continue
        raise AssertionError('invalid sweep accepted')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    exercise()
    print('PASS exact arithmetic, bases, ties, threshold equality, scaling and support')
