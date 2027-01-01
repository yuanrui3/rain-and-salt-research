"""Rational checks of the station and rate-limit calculations. No fitted model."""
from fractions import Fraction as F


def excess(a,b):
    assert 0<=a<10<b
    return (b-10)**2/F(2*(b-a))


def early(x):
    return 10496-6080*x+100*x*x


def late(x):
    return 10496-4800*x+260*x*x


def check():
    assert [excess(*p) for p in [(0,28),(0,30),(0,32),(2,28)]]==[
        F(81,14),F(20,3),F(121,16),F(81,13)]
    assert F(81,14)>5
    assert early(F('1.77'))>0>early(F('1.78'))
    assert late(2)==1936 and late(2)/F(4480)==F(121,280)
    assert F(121,280)>F(32,8*4**2)
    assert early(2)/F(5120)==excess(0,F(128,5))-5<0
    a,b=F(16,5),F(128,5)
    assert excess(a,b)==F(1521,280)
    assert (3*a+b)/8==F(22,5) and (a+3*b)/8==10
    assert (a+3*b)/8-5==5 and F(2,9)*(a+2*b-30)==F(244,45)>5
    assert (F(16,5)+F(128,5))/2==F(72,5)
    t=F(1,48)
    low=1-t+t*t/2-t**3/6
    high=low+t**4/24
    assert 54*low**3>50
    assert low<high<F(50,51)
    assert 43/low<44 and 43*high<43
    assert F(378,5)+43/F(50,51)==F('119.46')
    print('PASS four rate triangles, both signs, dry hour, endpoint and error margins')


if __name__=='__main__':
    assert __debug__
    check()
