"""Equality constraints can reject a line even with coordinatewise overlap."""
from fractions import Fraction as F
from temperature import lookup
from test_order import exact


def run():
    rows = exact([0,2,1])
    assert lookup(rows,[5,7,6])==(0,0,0,0,0,1,1)
    assert lookup(exact([0,1,1]),[0,1,1])==(1,2,0,0,0,1,1)
    overlap = [[(F(k),F(k+3))]*3 for k in (1,2,3)]
    assert lookup(overlap,[2,2,2])==(1,3,0,0,0,1,1)
    overlap[2][0] = (F(5),F(6))
    assert lookup(overlap,[2,2,2])==(1,3,1,0,0,0,0)
    middle = [[(0,2),(1,4),(0,6)],[(2,4),(3,4),(0,6)]]
    data = exact([0])+[[(F(a),F(b)) for a,b in r] for r in middle]+exact([6])
    assert lookup(data,[0,1,2,3])[-1]==1
    assert lookup(data,[0,1,1,3])==(1,2,0,0,0,1,0)
    print('PASS six lookup cases including a joint-only conflict')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
