"""Small exact controls for the continuous bounds and assignment decisions."""
from fractions import Fraction as Q
from itertools import product
import numpy as np
import balanced as b


def test_edges():
    values = list(product((-127, -4, -1, 0, 1, 3), repeat=2))
    x, y = np.array(values,dtype=float).T
    for a, c in ((x,y),(y,x),(x*0,y),(x,x)):
        reference = [sum(abs((64-k)*int(u)+k*int(v)) for u,v in zip(a,c))
                     for k in range(-1,34)]
        b.t.check(b.edge(a,c),np.array(reference)/(64*len(values)))
    # A narrow reversal whose entire negative interval lies between grid samples.
    # Its minimum is attained at the first midpoint. Test single-edge curves
    # in isolation, without interpreting these as a lighting assignment.
    x = b.edge(np.array([-1/128]),np.array([127/128]))
    y = b.edge(np.array([1/256]),np.array([1/256]))
    def curve(edge):
        return b.curves(edge[:,None,None],np.array([[0]]))
    f, fx = curve(x)
    g, gy = curve(y)
    gap = f-g
    low = np.minimum(gap[:-1],gap[1:])-fx
    high = np.maximum(gap[:-1],gap[1:])+gy
    assert gap.min() == Q(1,256) and low.min() == -Q(1,256)
    for k in range(32):
        left, right = Q(k,64), Q(k+1,64)
        for w in (left,right,(left+right)/2):
            exact = abs(w-Q(1,128))-Q(1,256)
            assert low[k,0] <= float(exact) <= high[k,0]
    bad = x.copy()
    bad[10] += 1
    try:
        curve(bad)
    except AssertionError:
        pass
    else:
        raise ValueError('Nonconvex loss accepted')


def test_choices():
    paths = b.choices(4)
    alternating = b.matrices(np.array([[1.,-1.,1.,-1.]]))
    constant = b.matrices(np.full((1,4),.25))
    zero = np.zeros_like(constant)
    assert b.summarize(zero,constant,paths)[1] == 'robust'
    assert b.summarize(constant,zero,paths)[1] == 'robust'
    assert b.summarize(constant,constant,paths)[1] == 'raw_tie'
    assert b.summarize(alternating,zero,paths)[1] == 'unresolved'
    for sign in (1,-1):
        pair = (alternating,constant)[::sign]
        values, outcome, witness = b.summarize(*pair,paths)
        assert outcome == 'reversed'
        k,path,delta = witness
        assert k==25 and tuple(path)==(1,0,3,2)
        assert delta == -sign/32 and values[0] == sign*.75
    # A different deterministic cost matrix checks the larger recursion.
    p = b.choices(8)
    cost = np.arange(64).reshape(8,8)**2 % 23
    v = cost[np.arange(8),p].mean(axis=1)
    b.t.check(b.extrema(cost),[v.min(),v.max()])


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test_edges()
    test_choices()
    print('PASS exact grid, narrow reversal, nonconvex fault and both assignment sizes')
