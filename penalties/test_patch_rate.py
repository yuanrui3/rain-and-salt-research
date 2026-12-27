"""Independent quadrature, high-precision log series and direct threshold tests."""
from decimal import Decimal as Q,localcontext
from functools import lru_cache
from math import log,fsum
from pathlib import Path
import numpy as np
from patch_rate import coefficients,count
from test_patch_taper import amplitude


@lru_cache(None)
def series(x):
    # Integrate -log(1-y) = sum y^k/k directly on each linear factor.
    # For -log(3-2t), expand about 3 and include the constant separately.
    a = 1-x
    b = Q(2)/3
    first = a
    second = Q(1)
    power = x
    total = -a*Q(3).ln()
    for k in range(1,10000):
        first *= a
        second *= b
        power *= x
        term = (2*first+second*(1-power))/(k*(k+1))
        total += term
        if term<Q('1e-37'):
            return total
    raise AssertionError('log series did not converge')


def scalar_bounds(width):
    w = Q(str(width))
    maxima = [(0,None,None)]*2
    with localcontext() as ctx:
        ctx.prec = 45
        for j in range(64):
            v = Q(3137+2*j)/3200
            temp = (85*v+Q('11.6'))/Q('12.36')
            limit = Q('433.5').ln()-Q('.46')-Q('.12')*temp
            for i in range(j+1,65):
                t = Q(2*(i-j)-1)/3200/w
                if t>=1:
                    break
                rate = series(t)*w*(1/v+Q('.5'))
                upper = -2*(t*t*(3-2*t)).ln()
                for k,x in enumerate(((limit-upper)/rate,limit/rate)):
                    maxima[k] = max(maxima[k],(x,i,j))
    return [(int(x)+1,i,j) for x,i,j in maxima]


def explicit(w,n,i,j):
    v = (3137+2*j)/3200
    m = (2*(i-j)-1)/3200
    def terms(speed):
        for k in range(n):
            t = (m+k*speed/n)/w
            if t>=1:
                break
            yield -log(3*t*t-2*t**3)
    return fsum(terms(v))+fsum(terms(2))


def check():
    rows = iter(Path(__file__).with_name('patch-rate.txt').read_text().splitlines())
    original = iter(Path(__file__).with_name('patch-limit.txt').read_text().splitlines())
    nodes,weights = np.polynomial.legendre.leggauss(128)
    for w in (.001,.005,.02):
        line = next(rows).split()
        assert float(line[0])==w
        a,b = scalar_bounds(w)
        assert list(map(int,line[1:7]))==[*a,*b]
        data = coefficients(w)
        i,j,s,e,c = data
        t = (2*(i-j)-1)/(3200*w)
        u = t[:,None]+(1-t[:,None])*(1+nodes)/2
        integral = (-np.log(3*u*u-2*u**3)@weights)*(1-t)/2
        np.testing.assert_allclose(w*integral*(3200/(3137+2*j)+.5),s,rtol=0,atol=1e-13)
        assert a[1:]==b[1:]
        for n in (a[0]-1,b[0]):
            value = explicit(w,n,*a[1:])
            cutoff = log(2*amplitude((3137+2*a[2])/3200))
            assert (value>cutoff)==(n==b[0]) and abs(value-cutoff)>1e-9
        n = 60
        while True:
            obs,unresolved = count(w,n,data)
            if n<=983040:
                record = next(original).split()
                assert [float(record[0]),int(record[1]),int(record[6])]==[w,n,obs]
                measured = np.array([explicit(w,n,int(x),int(y)) for x,y in zip(i,j)])
                assert (measured>=s*n-1e-8).all() and (measured<=s*n+e+1e-8).all()
                assert (measured<=c).sum()==obs
            else:
                assert unresolved==0
            if obs==0:
                assert list(map(int,line[7:]))==[*prior,n,obs,unresolved]
                break
            prior = (n,obs,unresolved)
            n *= 2
    assert not list(rows) and not list(original)


if __name__=='__main__':
    check()
