"""Compare with direct enumeration on small distributions only."""
from itertools import product
from kernel import strict_bound, EPS
import numpy as np


def fixture(rows):
    mu, sd, moments, expected, lower = strict_bound(rows)
    values = np.array([np.mean(t) for t in product(*rows)])*np.sign(mu)
    x = (values-abs(mu))/sd
    h = (-EPS-abs(mu))/sd
    y = (h-x)*(x-1)**2
    np.testing.assert_allclose(moments,[(x**i).mean() for i in range(7)],atol=1e-8,rtol=1e-10)
    np.testing.assert_allclose(expected,[y.mean(),(y*y).mean()],atol=1e-8,rtol=1e-10)
    assert lower <= (values < -EPS).mean() + 1e-10
    return lower


def main():
    assert strict_bound([[1,-1]]) is None
    assert strict_bound([[.1]*3,[.6]*3])[-1] == 0
    assert fixture([[-EPS,2*EPS,3*EPS]]) == 0
    cases = [[[-3.,-1.,5.]], [[-7.,1.,10.],[1.,1.,-3.]],
             [[-4.,-2.,1.,6.]]*4, [[-1.,2.]]*4]
    for a in cases:
        assert fixture(a) == fixture(-np.array(a))
    p = fixture(cases[0])
    assert p > 0
    from measure import union_lower
    # Duplicate comparisons share the very same event in each light group.
    assert union_lower({'plane':[.25]*6,'outside':[.5]*6}) == (.25,.5,.625)
    from verify_moments import cumulants, polynomial, enumerate_all
    for a in cases:
        x = np.asarray(a,float)
        mu, sd, mom, expect, low = strict_bound(x)
        h = (-EPS-abs(mu))/sd
        oriented = x*np.sign(mu)
        z = (oriented-oriented.mean(axis=1,keepdims=True))/(len(x)*sd)
        other = cumulants(z)
        np.testing.assert_allclose(mom[1:],other,atol=1e-8,rtol=1e-10)
        np.testing.assert_allclose(expect,polynomial(other,h),atol=1e-8,rtol=1e-10)
        rev = enumerate_all(oriented,abs(mu),sd,h,other,expect)
        assert low <= len(rev)/x.shape[1]**len(x)+1e-10
    print('PASS ties, constants, skew, sign, overlap, cumulants and enumeration')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    main()
