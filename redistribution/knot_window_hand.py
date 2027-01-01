"""Exact station-knot feasibility and scalar boundary identities."""
from fractions import Fraction as F


def recover(depth):
    rates=[0]
    for p in depth:
        v=2*p-rates[-1]
        if v<0 or F(v*1000).denominator!=1:
            return None
        rates.append(v)
    return tuple(rates)


def example(b,expected,depth):
    scale=F(16)/(16+2*abs(b))
    knots=tuple(2*x*scale for x in (0,max(-b,0),max(b,0),16))
    assert knots==expected==recover(depth)
    assert sum(depth)==16
    assert tuple((a+c)/2 for a,c in zip(knots,knots[1:]))==depth


if __name__=='__main__':
    assert __debug__
    assert recover((0,16,0)) is None and recover((8,8,0))==(0,16,0,0)
    t=F(1,48)
    low=1-t+t*t/2-t**3/6
    assert 43*low**3+10*low>50
    example(F(-8,7),(0,2,0,28),(1,1,14))
    example(F(-8,15),(0,1,0,30),(F(1,2),F(1,2),15))
    example(F(0),(0,0,0,32),(0,0,16))
    example(F(8,7),(0,0,2,28),(0,1,15))
    print('PASS centered failure, four exact station sequences and late storage bound')
