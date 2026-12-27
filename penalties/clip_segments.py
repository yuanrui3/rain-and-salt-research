"""Integer quadratic segments of a difference in summed clipped errors."""
from fractions import Fraction as F


def encode(groups):
    # Each record is a signed multiplicity and four endpoint values.
    data = [(w,tuple(F(x) for x in row)) for w,row in groups]
    unit = max([64]+[x.denominator for _,row in data for x in row])
    assert all(len(row)==4 and all(x>=0 and unit%x.denominator==0 for x in row) for _,row in data)
    return unit,[(w,tuple(int(x*unit) for x in row)) for w,row in data]


def value(coef,t):
    a,b,c = coef
    return (a*t+b)*t+c


def segments(rows,lo,hi):
    assert 0<lo<hi
    updates = {}
    a = b = c = 0
    for weight,row in rows:
        # At the left boundary all four values follow the ceiling unless
        # a breakpoint has already been reached.
        m = k = 0
        jumps = {}
        for x,sign in zip(row,(1,-1,-1,1),strict=True):
            if x<=lo:
                k += sign*x
            else:
                m += sign
                if x<hi:
                    jumps[x] = jumps.get(x,0)+sign
        a += weight*m*m
        b += 2*weight*m*k
        c += weight*k*k
        for x,u in sorted(jumps.items()):
            n,h = m-u,k+u*x
            change = updates.setdefault(x,[0,0,0])
            change[0] += weight*(n*n-m*m)
            change[1] += 2*weight*(n*h-m*k)
            change[2] += weight*(h*h-k*k)
            m,k = n,h
    for x,(da,db,dc) in sorted(updates.items()):
        assert value((da,db,dc),x)==0
        yield lo,x,(a,b,c)
        lo,a,b,c = x,a+da,b+db,c+dc
    yield lo,hi,(a,b,c)
