"""Subnormal, integer-boundary and near-half offsets for the joint partition."""
from fractions import Fraction as F
from math import nextafter,inf
from binary import GRID,partition


def test():
    values = [0.,nextafter(0.,inf)]
    for x in (0.0000005,0.5,1.,8.9999995,104.,216.75):
        values.extend([nextafter(x,-inf),x,nextafter(x,inf)])
    unit,raw,grid,cuts = partition(values)
    assert [F(x,unit) for x in raw]==[F(x) for x in values]
    snapped = [F(int(F(x)*GRID+F(1,2)),GRID) for x in values]
    assert [F(x,unit) for x in grid]==snapped
    assert cuts[0]==0 and cuts[-1]==unit
    lengths = [0]*len(values)
    for a,b in zip(cuts,cuts[1:]):
        assert a<b
        for i,x in enumerate(values):
            before,after = (raw[i]+a)//unit,(grid[i]+a)//unit
            for u in (F(a,unit),F(a+b,2*unit)):
                assert int(F(x)+u)==before
                assert int(snapped[i]+u)==after
            if before!=after:
                lengths[i] += b-a
    for x,y,span in zip(values,snapped,lengths):
        assert F(span,unit)==abs(F(x)-y)
    print('PASS',len(values),'binary boundaries and exact changed lengths')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
