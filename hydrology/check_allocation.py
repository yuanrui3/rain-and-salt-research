"""Analytic endpoint enclosure only. Does not import the fitted model."""
from fractions import Fraction as F
from math import factorial
from pathlib import Path


def beta(n):
    return F(2*factorial(n+2), factorial(n+5))


def integral(d):
    # Alternating expansion of integral z^2 (1-z)^2 exp(-d(1-z)) dz.
    assert 0 < d <= F(1,2)
    acc = F(0)
    for n in range(16):
        term = (-d)**n*beta(n)/factorial(n)
        if n:
            assert abs(term)<abs(last)
        upper,acc = acc,acc+term
        last=term
    assert 0 < upper-acc < F(1,10**18)
    return acc,upper


def bounds():
    a,b = F(1,2),F(1,35) # dimensionless over one day
    L,U = integral(a)
    l,u = integral(b)
    x = (24*a*L,24*a*U)
    # Magnitudes of the two negative responses from their own transfer kernels.
    g = (24*a*(a*L-b*u)/(a-b),24*a*(a*U-b*l)/(a-b))
    q = (24*a*b*(l-U)/(a-b),24*a*b*(u-L)/(a-b))
    assert g[0]+q[0] <= x[0] <= x[1] <= g[1]+q[1]
    assert 0 < q[0] < q[1] < g[0] < g[1] < x[0]
    return x,g,q


def digits():
    values=[]
    for lo,hi in bounds():
        scale=1
        while lo*scale < 10**8:
            scale*=10
        n=round(lo*scale)
        assert n<10**9 and abs(lo*scale-n)<F(1,2) and abs(hi*scale-n)<F(1,2)
        values.append('0.'+str(n).zfill(len(str(scale))-1))
    return tuple(values)


if __name__=='__main__':
    assert __debug__
    report = Path(__file__).with_name('Allocation.md').read_text()
    fields = [line.split('|')[2].strip() for line in report.splitlines()
              if line.startswith(('| Soil excess ','| Groundwater ','| Cumulative release '))]
    assert fields==[sign+value for sign,value in zip('+−−',digits())]
    print('PASS component half-separations (mm)',*digits())
