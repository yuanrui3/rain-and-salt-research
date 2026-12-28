"""Clock label plus a separate equal-width label for the offset."""
from fractions import Fraction as F
from math import gcd
from pulse_unknown import risk
from pulse_offset import summary


def labels(k,b):
    return 2*k//gcd(b-k,2*k)


def mean_loss(k,b,h):
    # Twice K times H times the signed distance from a switch to
    # its nearest offset boundary. Odd multiples generate all cells.
    period = 2*k
    a = (b-k)*h%period
    penalty = sum(((i*a+k)%period-k)**2 for i in range(1,period,2))
    return F(351,4*k)+F(351*k,12*b*b)+F(351*penalty,4*k*k*h*h*b*b)


def direct(k,b,h):
    # Grid coordinates in units 1/(kbh) for q, t and phi/b.
    scale = k*b*h
    mass = mistakes = 0
    for j in range(k):
        a,z = j*b*h,(j+1)*b*h
        for label in range(-1,b):
            for p in range(h):
                left = (label*h+p)*k
                right = left+k*h+k
                # At fixed t the length of the permissible phi/b interval
                # is a trapezoid clipped by the two time endpoints.
                def values(t):
                    w = max(0,min(t-left,right-t,k))
                    return w,min(z-a,max(0,z-t))
                knots = sorted({0,scale}|{t for t in (a,z,left,left+k,right-k,right)
                                         if 0<t<scale})
                warm = area = 0
                for l,r in zip(knots,knots[1:]):
                    u,x = values(l)
                    v,y = values(r)
                    warm += (r-l)*(u*(2*x+y)+v*(x+2*y))
                    area += 3*(r-l)*(u+v)*(z-a)
                assert 0<=warm<=area
                mass += area
                mistakes += min(warm,area-warm)
    assert mass*b==6*scale**3
    return F(351*mistakes,mass)


def verify(k,b,h,known):
    result = mean_loss(k,b,h)
    assert known<=result
    assert (result==known)==(h%labels(k,b)==0)
    assert mean_loss(k,b,2*h)<=result
    return result


def main():
    for k in range(1,6):
        for b in range(2*k,17):
            for h in range(1,8):
                assert direct(k,b,h)==verify(k,b,h,summary(k,b)[2])
    k = 88
    grid = range(2*k,1905)
    prior = {b:summary(k,b)[2] for b in grid}
    print('H bits first last_failure permanent known_only_passes')
    for h in (1,2,4,8,16,32,64,128,176,256):
        values = {b:verify(k,b,h,prior[b]) for b in grid}
        if h==1:
            assert all(values[b]==risk(k,b) for b in grid)
        if h==176:
            assert values==prior
        first = min(b for b,v in values.items() if v<=1)
        last = max(b for b,v in values.items() if v>1)
        assert last<1904
        print(h,(h-1).bit_length(),first,last,last+1,
              sum(prior[b]<=1<values[b] for b in grid))
    print('B minimum_H bits')
    for b in (176,952,953,968,1496,1584,1760,1761):
        exact = labels(k,b)
        assert all((mean_loss(k,b,h)==prior[b])==(h%exact==0) for h in range(1,353))
        print(b,exact,(exact-1).bit_length())


if __name__=='__main__':
    main()
