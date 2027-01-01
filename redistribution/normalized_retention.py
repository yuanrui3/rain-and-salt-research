"""Adjacent alternating sums. Scalar bounds on the exponential-retention case."""
from fractions import Fraction as F


def show(a,b):
    assert a<=b
    return a*10**6//1,-((-b*10**6)//1)


if __name__=='__main__':
    t=F(1,48)
    l=1-t+t**2/2-t**3/6
    h=l+t**4/24
    def baseline(x,r):
        return x*r**3+10*r**2
    x=43
    low,high=baseline(x,l),baseline(x,h)
    print('stock bounds per million',show(low,high))
    assert high+F(2,1000)<50 and low+l**3>50
    for k in (3,1):
        thresholds=((50-high)/h**k,(50-low)/l**k)
        print('minimum outer pulse, exponent',k,'per million',show(*thresholds))
        assert F('0.002')<thresholds[0]<=thresholds[1]<F(1)
    shifted=F('43.2')
    assert shifted+16<F('59.4') and baseline(shifted,l)>50
    print('shifted lower per million',baseline(shifted,l)*10**6//1)
