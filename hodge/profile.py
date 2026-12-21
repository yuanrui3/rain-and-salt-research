"""Open-profile squared RMS slope in units of squared deviation over pitch."""
from fractions import Fraction as Q
from math import sqrt


def bounds(n):
    if type(n) is not int or n < 4:
        raise ValueError('need at least four samples')
    p = (n//2) * (n - n//2)
    b = Q(2*p*(2*p+1), 3*n)
    return n*n/((n-1)*b), Q(3*n*n, 2*(n-1))


def witnesses(n):
    bounds(n)
    k = n//2
    h = [0]
    for i in range(1,n):
        h.append(h[-1] + min(i*(n-k), (n-i)*k))
    yield h
    yield [0,1,-1] + [0]*(n-3)


if __name__ == '__main__':
    print('samples minimum step alternating maximum alternating_over_step')
    for n in (4,8,16,4950):
        lo, hi = bounds(n)
        numbers = (lo,Q(4,n-1),4,hi,n-1)
        print(n, *(f'{sqrt(x):.8f}' for x in numbers))
