"""Positive rational enclosures for log(1+x) in the selected liquid cells."""
from fractions import Fraction as F


def log_bounds(x):
    assert 0<=x<=1
    y = x/(2+x)
    # log(1+x) = 2 atanh(y). Bound remaining positive terms by a geometric tail.
    total = F(0)
    term = 2*y
    for k in range(40):
        total += term/(2*k+1)
        term *= y*y
        tail = term/((2*k+3)*(1-y*y))
        if tail<=F(1,10**32):
            return total,total+tail
    raise ArithmeticError('unresolved logarithm')


if __name__=='__main__':
    from decimal import Decimal as D,localcontext
    with localcontext() as ctx:
        ctx.prec = 65
        for j in range(101):
            a,b = log_bounds(F(j,100))
            assert a<=F((1+D(j)/100).ln())<=b
