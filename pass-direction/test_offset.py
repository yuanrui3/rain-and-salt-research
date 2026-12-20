"""Synthetic schedules and deliberate failures. No field volumes."""
from fractions import Fraction as F
from itertools import product
from offset import solve, constraints
from audit import audit, fitted


def verify(data,convex):
    delta,lo,hi,proof = solve(data,convex)
    estimate = (delta,lo,hi)
    assert estimate==audit(data,convex)
    rows = {ids:(a,b) for a,b,ids in constraints(data,convex)}
    if len(proof)==1:
        assert rows[proof[0]]==(delta,0)
    else:
        a,b = rows[proof[0]]
        c,d = rows[proof[1]]
        assert b>0>d and lo==hi and a+b*lo==delta==c+d*hi
    d,left,right = estimate
    assert d<=fitted(data,convex,F(0))
    for flag in (0,1):
        group = [row for row in data if row[-1]==flag]
        if len(group)>1:
            assert fitted(group,convex,F(0))<=d
    shift = F(13,7)
    moved = [(t,a+shift*p,b+shift*p,p) for t,a,b,p in data]
    assert solve(moved,convex)[:3]==(d,None if left is None else left+shift,
                                     None if right is None else right+shift)
    for flag in (0,1):
        selected = [row for row in data if row[-1]==flag]
        translated = [row for row in moved if row[-1]==flag]
        if len(selected)>1:
            assert fitted(selected,convex,F(0))==fitted(translated,convex,F(0))
    reverse = [(t,a,b,1-p) for t,a,b,p in data]
    assert solve(reverse,convex)[:3]==(d,None if right is None else -right,
                                       None if left is None else -left)
    return estimate


def tests():
    vs = (1,2,1,1)
    data = [(t,v,v,t%2) for t,v in enumerate(vs,1)]
    assert verify(data,False)==(0,-1,-1)
    assert verify(data,True)==(F(1,4),F(-3,4),F(-3,4))
    for t,y,_,p in data:
        z = F(9-t,4)
        assert abs(y-(z-F(3,4)*p))==F(1,4)
    n = 0
    for times,values,radius in product([(1,2,3,4),(1,5,10,15)],
                                        product(range(3),repeat=4),[F(0),F(1,3)]):
        rows = [(t,y-i*radius,y+i*radius,t%2) for i,(t,y) in enumerate(zip(times,values))]
        a = verify(rows,False)
        b = verify(rows,True)
        assert a[0]<=b[0]
        n += 2
    for flags in ((0,0,0,0),(1,1,1,1),(0,0,1,1),(1,1,0,0)):
        rows = [(i,v,v,p) for i,(v,p) in enumerate(zip(vs,flags))]
        for convex in (False,True):
            verify(rows,convex)
    for bad in ([],data[:1],data[::-1],data[:2]+[(3,4,2,1)],data[:2]+[(3,1,1,2)]):
        try:
            solve(bad,True)
        except AssertionError:
            continue
        raise AssertionError('invalid data accepted')
    print('PASS',n,'synthetic comparisons, exact witnesses, unbounded intervals and malformed inputs')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    tests()
