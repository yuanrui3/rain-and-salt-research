"""Analytic inequalities for the stock box. No numerical stepping."""
from fractions import Fraction as F
from math import factorial
from pathlib import Path


def check():
    assert __debug__
    C,X,start=F('59.4'),F('50.4'),F('45.9')
    a=F(1,48)
    hi=sum((-a)**k/factorial(k) for k in range(9))
    lo=hi-a**9/factorial(9)
    assert 0<lo<hi<1
    doc=Path(__file__).with_name('Stock.md').read_text()
    def rounding(x,y,digits):
        tol=F(1,2*10**len(digits.partition('.')[2]))
        assert F(digits)-tol<x<=y<F(digits)+tol and digits in doc
    def prefix(r):
        return 2*(X-start*r*r)/(r+r*r)
    rounding(prefix(hi),prefix(lo),'6.5751544')
    assert 0<prefix(hi)<=prefix(lo)<10 and start+prefix(lo)<C
    e,l=F('0.2'),F('0.03')
    assert hi*(X+e+F(9,2))+F(9,2)<C
    assert lo**7*(X-e)-7*l>0
    assert 18-(9+e)-6*(l+(1-lo)*C)>1
    def stock(r,t):
        return F('75.6')+r**7*X+F(9,2)*(r**(8-t)+r**(7-t))
    for t,digits in ((3,'127.35585'),(4,'127.52837')):
        rounding(stock(lo,t),stock(hi,t),digits)
    # Difference of endpoints versus factored margin at the same argument.
    for r in (lo,hi):
        assert (stock(r,4)-stock(r,3))/2==F(9,4)*r**3*(1-r*r)
    m=F(9,4)*lo**3*(1-hi**2)
    M=F(9,4)*hi**3*(1-lo**2)
    s,S=(sum(r**j for j in range(1,8)) for r in (lo,hi))
    assert 0<m<M and 0<s<S
    rounding(m,M,'0.0862604')
    rounding(m/hi**7,M/lo**7,'0.0998036')
    rounding(m/S,M/s,'0.0133822')
    rounding((m-hi**7/20)/S,(M-lo**7/20)/s,'0.0066779')
    assert hi**7*F('.0998')<m and lo**7*F('.1')>M
    assert S*F('.0133')<m and s*F('.0134')>M
    print('PASS prefix reachability, stock and cap bounds, three disturbance limits')


if __name__=='__main__':
    check()
