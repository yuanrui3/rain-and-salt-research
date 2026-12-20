"""Verify attribution on invented records, including a cancelling pair."""
from fractions import Fraction as Q
from math import sqrt
from steps import exact
from tables import summarize, shifts
from verify import closed, verify
from inputs import gate


def test():
    for i in range(2049):
        depth = Q(i,1024)
        assert closed(depth)==(gate(depth)==0)
    # The two histories have the same state shift but different gates.
    activated = exact(*map(Q,(2,0,-1,1,1,Q(1,4),1,2)))
    empty = exact(*map(Q,(6,0,-1,1,1,Q(1,4),1,2)))
    plain = exact(*map(Q,(2,0,-1,1,0,Q(1,4),1,2)))
    rows = [(*activated,Q(1)),(*activated,Q(0)),(*empty,Q(1)),(*plain,Q(1))]
    states,why,(branches,pairs),factors = summarize(rows)
    verify(rows,(states,why,(branches,pairs),factors))
    assert states['all']==dict(total=4,depth=3,rime=2,either=3,both=2)
    assert states['outside']['total']==1 and states['first']['total']==0
    assert why=={('closed','different'):1,('open','different'):1,'same':1}
    assert branches==(3,sqrt(3/16)) and pairs==(1,sqrt(1/8))
    for byte in (False,True):
        assert [n for n,r in factors[byte,True]]==[2,0]
        assert [n for n,r in factors[byte,False]]==[1,1]
    for bad in ([],[Q(1)]):
        try:
            shifts(bad)
        except ValueError:
            continue
        raise AssertionError('invalid branch count accepted')
    altered = factors.copy()
    altered[False,False] = factors[False,True]
    try:
        verify(rows,(states,why,(branches,pairs),altered))
    except AssertionError:
        pass
    else:
        raise AssertionError('accepted open gate in place of observed coverage')


if __name__=='__main__':
    test()
    print('PASS branch attribution, evidence counts and cancellation')
