"""Only fabricated tables and algebraic controls. No score archive access."""
from fractions import Fraction as F
from itertools import product
from random import Random

from reduced import CHANNELS,METHODS,HALF,display,intervals,rank,read,tables
from reduced_check import SCALE,integer_limits,verify


def invented():
    rows = ['modes method channel B H S I drift']
    for c,m in product(CHANNELS,METHODS):
        coeff = {'both':(0,0,0,1),'main':(0,0,0,0),
                 'scaled':(0,0,0,2),'coarse':(1,2,3,1)}.get(m,(3,4,5,6))
        vals = [*coeff,4*coeff[3]]
        rows.append(f'modes {m} {c} '+' '.join(f'{n}.00000000000' for n in vals))
    return '\n'.join(rows)


def test():
    assert SCALE*HALF==1
    assert rank((0,3),(3,4))==rank((1,2),(1,2))=='unresolved'
    assert rank((1,1),(1,1))=='tie'
    assert rank((0,0),(1,2))=='lower' and rank((4,5),(0,3))=='higher'
    assert display(2)=='1.41421356237309' and display(2,True)=='1.41421356237310'
    assert display(0,True)=='0.00000000000000'
    assert display(F(1,10**30),True)=='0.00000000000001'
    assert display(F(1,4),True)==display(F(1,4))=='0.50000000000000'
    assert intervals((0,0,0,0))==((0,0),(0,32*HALF**2))
    rng = Random(731)
    for _ in range(128):
        small = [rng.randrange(0,12)*2 for _ in range(4)]
        value = tuple(F(x,SCALE) for x in small)
        fixed,outer = intervals(value)
        assert tuple(tuple(x*SCALE**2 for x in row) for row in (fixed,outer))==integer_limits(small)
        # Independent interior check at a point in the coefficient box.
        trial = [max(0,x+HALF*F(rng.randint(-5,5),5)) for x in value]
        inner,_ = intervals(trial)
        assert outer[0]<=inner[0]<=inner[1]<=outer[1]
    data = invented()
    result = tables(data)
    for text in ('main | higher | higher | higher','scaled | lower | lower | lower',
                 'coarse | tie | unresolved | unresolved'):
        assert result.count(text)==3
    lines = data.splitlines()
    read(data.replace('4.00000000000','4.00000000003',1))
    for bad in ('\n'.join(lines[:-1]), data+'\n'+lines[-1],data.replace('normal','other',1),
                data.replace('4.00000000000','4.00000000004',1),
                data.replace('0.00000000000','-0.00000000001',1),
                data.replace('0.00000000000','0.00',1),data.replace('0.00000000000','NaN',1),
                '\n'.join(lines[1:]),data+'\n'+lines[0]):
        try:
            read(bad)
        except ValueError:
            continue
        raise AssertionError('invalid modes table accepted')
    ranges = {k:intervals(row[:4]) for k,row in read(data).items()}
    for bad in (result.replace('higher','lower',1),result.replace('4.00000000000000','0.00000000000000',1),
                result.replace('0.00000000000000','0.00000000000001',1)):
        assert bad!=result
        try:
            verify(data,bad,ranges)
        except AssertionError:
            continue
        raise AssertionError('corrupt result accepted')


if __name__=='__main__':
    test()
    print('PASS fabricated report, 128 boxes, ranking, rounding and corruptions')
