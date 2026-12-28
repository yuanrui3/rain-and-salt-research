"""A fixed equal-cell save decoded at different clock resolutions."""
from fractions import Fraction as F
from math import isqrt
from pulse_period import error


def fixed(b,k):
    # Units 1/(2bk). Integrate distance to the nearest clock boundary.
    total = 0
    for j in range(k):
        r = ((2*j+1)*b)%(2*k)
        d = min(r,2*k-r)
        total += b*b+d*d if d<=b else 2*b*d
    return F(351*total,4*b*b*k*k)


def areas(b,k):
    # Units 1/(bk). Integrate twice the area with t > q using
    # inclusion-exclusion on the two ends of each q interval.
    total = 0
    for j in range(k):
        def primitive(t):
            return max(0,t-j*b)**2-max(0,t-(j+1)*b)**2
        previous = 0
        for i in range(1,b+1):
            current = primitive(i*k)
            cold = current-previous
            assert 0<=cold<=2*b*k
            total += min(cold,2*b*k-cold)
            previous = current
    return F(351*total,2*(b*k)**2)


def check(b,k):
    v = fixed(b,k)
    assert error(b,k)<=v==areas(b,k)
    assert fixed(2*b,k)<=v


def main():
    for k in range(1,17):
        for b in range(1,33):
            check(b,k)
    k = 88
    limit = isqrt(351*k*k-1)+1
    values = {b:fixed(b,k) for b in range(1,limit+1)}
    for b,v in values.items():
        assert error(b,k)<=v and fixed(2*b,k)<=v
    first = min(b for b,v in values.items() if v<=1)
    later = [b for b,v in values.items() if b>first and v>1]
    last = max(later)
    assert last<limit
    print('bound',limit,'first',first,'later failures',len(later),'permanent',last+1)
    print('optimized passes alone',sum(error(b,k)<=1<v for b,v in values.items()))
    for b in sorted({first,175,176,256,764,765,last,last+1}):
        check(b,k)
        print(b,values[b],error(b,k))


if __name__=='__main__':
    main()
