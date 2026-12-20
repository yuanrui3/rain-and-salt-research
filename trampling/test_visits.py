"""Check the timing identity by event replay and independent minimization."""
from fractions import Fraction as F
from itertools import combinations_with_replacement,product
from math import sqrt
from pathlib import Path
from visits import moments,replay,error_bounds


def test():
    half = F(1,2)
    assert moments(tuple(range(5)),(half,)*4,half)==(F(31,32),F(11,16),F(151,256))
    page = Path(__file__).with_name('Timing.md').read_text()
    for label,v in (('All at the start',(0,)*5),('One per visit',tuple(range(5))),
                    ('All at the end',(4,)*5)):
        unit,a,b = moments(v,(half,)*4,half)
        assert f'| {label} | {unit*a} | {unit*b} | {a} | {b} |' in page
    a,b = F(11,16),F(151,256)
    x,y = a+F('0.048357495'),a+F('0.048357496')
    assert x*x+x<a+b<y*y+y and b-a*a==F(15,128)
    assert '0.048357495 and 0.048357496' in page
    count = 0
    for n in range(1,5):
        for v in combinations_with_replacement(range(4),n):
            for clock in product((half,F(2,3),F(1)),repeat=3):
                for p in (F(1,3),F(4,5)):
                    unit,a,b = moments(v,clock,p)
                    for power,target in enumerate((unit*a,unit*b),1):
                        direct = replay(v,clock,p,power)
                        assert direct==target
                        assert replay((0,)*n,clock,p,power)<=direct<=replay((3,)*n,clock,p,power)
                        # Split every elapsed interval, keeping events fixed.
                        sub = tuple(r for z in clock for r in ((1+z)/2,2*z/(1+z)))
                        assert replay(tuple(2*t for t in v),sub,p,power)==direct
                    low,high = error_bounds(a,b)
                    expected = (sqrt(1+4*float(a+b))-1)/2-float(a)
                    assert abs(expected-float(low))<1e-14
                    assert abs(expected-float(high))<1e-14
                    assert (low==high==0)==(a*a==b)
                    count+=1
    assert count==3726
    for bad in (lambda:moments((),(),half),lambda:moments((1,0),(half,),half),
                lambda:moments((1,),(),half),lambda:moments((0,),(),F(1)),
                lambda:moments((0,),(F(0),),half),lambda:error_bounds(half,F(1,8))):
        try:
            bad()
        except ValueError:
            continue
        raise AssertionError('accepted invalid input')
    print('PASS',count,'exact histories, both time scales and split clocks')


if __name__=='__main__':
    test()
