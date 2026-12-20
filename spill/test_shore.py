"""Artificial histories only. Deliberately place a site at a stage tie."""
from fractions import Fraction as F

from shore import verify, replay, combine, decode


def controls():
    heights = (F(1),F(2),F(4))
    dry = verify((-3,0,-1),heights)
    assert dry.profile == (0,0,0) and not dry.records
    full = verify((5,0,0),heights)
    assert full.profile == (1,1,1) and full.records == ((3,4),)
    assert full.key == (4,1,0,4)
    tied = verify((2,-1,1,-2),heights)
    assert tied.records == ((3,2),) and tied.profile == (F(1,2),F(1,2),0)
    ridge = verify((4,-2,-1),heights)
    assert ridge.profile == (1,F(1,2),F(1,4))
    assert decode(((1,2),),4,heights) != tied.profile
    low = verify((1,0,-1),(F(2),))
    assert not low.records and low.key[-1] == 1
    a,b,c = ((1,4),(2,2)),((3,3),(4,1)),((5,2),)
    assert combine(combine(a,b),c) == combine(a,combine(b,c)) == ((1,4),(3,3),(5,2))
    for invalid in (-1,4):
        try:
            replay((4,-2,-1),invalid)
        except ValueError:
            continue
        raise AssertionError('accepted an invalid split')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    controls()
    print('dry, submerged, repeated crest, tie, partial drying and merge controls passed')
