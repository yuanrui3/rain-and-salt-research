"""Invented fields. No simulator, weights or history replay."""
from itertools import product
from math import fsum,sqrt
import numpy as np
from window_scores import scores,direction,counts,INDICES


def test():
    assert INDICES==(2,3,4,5,6,7,9,10,11,12,13,14)
    for index,pattern in enumerate(((1,1,1,1),(1,-1,1,-1),(-1,-1,1,1),(-1,1,1,-1))):
        e = np.tile(pattern,(64,1)).T
        primary,pool,*parts = scores(e)
        assert parts==[int(i==index) for i in range(4)]
        assert pool==1 and primary==(4 if index==3 else 0)
    rng = np.random.default_rng(709)
    for _ in range(128):
        e = rng.uniform(-1,1,(4,64))
        first = sqrt(fsum(((c-d)-(a-b))**2 for a,b,c,d in e.T)/64)
        second = sqrt(fsum(float(v)**2 for v in e.flat)/256)
        np.testing.assert_allclose(scores(e)[:2],[first,second],rtol=0,atol=1e-14)
        for order in ((1,0,3,2),(2,3,0,1)):
            np.testing.assert_allclose(scores(e[list(order)]),scores(e),rtol=0,atol=1e-14)
    assert [direction(x*1e-10) for x in (-2,-1,0,1,2)]==['lower','tie','tie','tie','higher']
    yes,no = ('lower','higher'),('higher','lower')
    pairs = dict(zip(INDICES,list(product((yes,no),repeat=2))*3,strict=True))
    tables,joint = counts(pairs)
    assert tables==((0,0,6,0,0,0,6,0,0),)*2 and joint==(3,3,3,3)
    cases = [(yes,yes)]+[(yes,no)]*2+[(no,yes)]*4+[(('tie','tie'),no)]*5
    tables,joint = counts(dict(zip(INDICES,cases,strict=True)))
    assert tables==((0,0,3,0,5,0,4,0,0),(0,0,5,0,0,0,7,0,0))
    assert joint==(1,2,4,5)
    for case in (lambda:counts({}),lambda:counts({**pairs,2:(yes,('tie','?'))}),
                 lambda:scores(e[:3]),lambda:scores(e*np.nan),lambda:direction(np.nan)):
        try:
            case()
        except ValueError:
            continue
        raise AssertionError('invalid evidence accepted')


if __name__=='__main__':
    test()
    print('PASS interaction, pooled error, component energies and grid counts')
