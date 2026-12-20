"""Exact examples for grouping, cancellation and loose bounds."""
import numpy as np
from sharing import intervals,decision


def test():
    # A global direction favors the first forecast under either light.
    a = np.array([[[1.,0.]],[[0.,1.]]])
    b = np.array([[[0.,3.]],[[3.,0.]]])
    for x,y,target in ((a,b,1),(a.transpose(1,0,2),b.transpose(1,0,2),2)):
        r = intervals(x,y)
        assert r[0]==(-1.,-1.) and r[target]==(-3.,1.)
        assert r[target-1]==r[0]
        assert decision(-1.,r[target],r[target])=='reversed'
        assert r[3]==(-1.,-1.)
    # A constant error beats either pure light but loses after cancellation.
    b = np.array([[[2.,-2.]]])
    a = np.ones_like(b)
    r = intervals(a,b)
    assert r[0]==(-1.,-1.) and r[3][1]==1.
    assert abs(a.mean())-abs(b.mean())==1.
    assert decision(-1.,r[3],r[0])=='unresolved'
    # With a=b/2, the gap is -|p.b|/2 for every p. The outer bound is loose.
    r = intervals(b/2,b)
    assert r[0]==(-1.,-1.) and r[3][1]==1.
    assert decision(-1.,r[3],r[0])=='unresolved'
    assert decision(0.,r[3],r[0])=='raw_tie'
    assert decision(1.,(1.,2.),(1.,1.))=='stable'
    assert decision(1.,(-1.,2.),(-1.,1.))=='reversed'
    print('PASS sharing scopes, cancellation and loose bound')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
