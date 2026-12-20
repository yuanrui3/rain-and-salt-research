"""Controls on invented pairs only."""
from fractions import Fraction as F
from itertools import product

from hinge import sweep, replay, bounds
from hinge_check import audit
from ranking import LO, HI, realize
from ranking_check import exact_rows
from triangle import q
from test_triangle import projected


def check(left,right):
    oracle = audit(left,right)
    intervals,answers = bounds(left,right,oracle.copy())
    levels = {F(0),F(1)}|{v for arm in (left,right) for f,m in arm for v in f}
    assert intervals==len(levels)-1
    for l,h,p in sweep(left,right):
        for t,k in product((l,(l+h)/2,h),(LO,F(-1,3),F(0),F(3,5),HI)):
            expected = (replay(right,k,t)-replay(left,k,t))/realize(k)[0]**2
            assert expected==q(p,k,k*t)
    for K in (LO,HI):
        pts = [x for (l,h),p in oracle.items() for x in projected(p,K,l,h)]
        assert answers[K]==(min(pts),min(pts,key=lambda z:(-z[0],z[1:])))
    return answers


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    vals = (0,F(1,3),1)
    signals = list(product(vals,repeat=4))
    left = exact_rows((f,(1,F(1,2),1,F(1,2))) for f in signals)
    assert check(left,left)[None]==((0,LO,0),)*2
    zero = exact_rows((f,(0,)*4) for f in signals)
    assert check(zero,zero[::-1])[None]==((0,LO,0),)*2
    for i in range(0,72,9):
        a,b = left[i:i+9],left[i+9:i+18]
        fwd = check(a,b)
        rev = check(b,a)
        for key,ends in fwd.items():
            for (gap,k,t),other in zip(ends,reversed(rev[key]),strict=True):
                assert other==(-gap,k,t)
    # A single nonzero interaction only in the excluded row.
    base = [left[0]]*164
    changed = base.copy()
    changed[30] = left[2]
    assert check(base,changed)[None][0][0]>0
    drop = lambda x:x[:30]+x[31:]
    assert check(drop(base),drop(changed))[None]==((0,LO,0),)*2
    print('Hinge controls passed including ties, masks, swaps and omitted row')
