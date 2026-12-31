"""Independent scalar bound for common-width monotonicity on the angular patch."""
from pathlib import Path
from fractions import Fraction as Q
from math import isqrt
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from roll_sector import c,box


def coarse(pair):
    x,y=map(lambda t:Q(t,c.S),pair)
    return Q((1000*x)//1,1000),Q(-((-1000*y)//1),1000)


def roots(q):
    assert q>0
    scale=10**18
    k=isqrt((q*scale**2)//1)
    l,u=Q(k,scale),Q(k+1,scale)
    assert l*l<=q<u*u
    return l,u


def k(v):
    return 1/v**2-1


def linear(h,u):
    return 1-h*(1-u)


def denominator(v,h,u,high):
    return linear(h,u)**2*(v+roots(v*v+u*(1-v*v))[high])


def bernstein(x,y):
    a,b=x
    m,n=y
    return a*m,(a*n+b*m)/2,b*n


def certify(va,vb,ha,hb,left,right):
    assert 0<vb[1]<va[0]<1 and 0<hb[1]<ha[0]<1
    gap_h=ha[0]-hb[1]
    gap_k=k(vb[0])-k(va[1])
    def column(u):
        a=1+u*k(va[1])
        b=1+u*k(vb[1])
        return roots(a*b)[0],roots(a)[0]+roots(b)[0],linear(ha[0],u),linear(hb[0],u)
    ab,total,la,lb=zip(column(left),column(right))
    lhs=bernstein(ab,total)
    rhs=bernstein(la,lb)
    return tuple(4*gap_h*m-gap_k*n for m,n in zip(lhs,rhs))


def bounds(va,vb,ha,hb,l,r):
    lower=denominator(vb[0],hb[1],r,False)/denominator(va[1],ha[0],r,True)
    upper=denominator(vb[1],hb[0],l,True)/denominator(va[0],ha[1],l,False)
    return lower,upper


def check():
    assert __debug__
    av,ah,_=c.projection(c.A,box(None))
    bv,bh,_=c.projection(c.B,box(Q(2)))
    exact=[tuple(Q(x,c.S) for x in t) for t in (av,bv,ah,bh)]
    wide=[coarse(t) for t in (av,bv,ah,bh)]
    print('coarse/1000',[(int(x*1000),int(y*1000)) for x,y in wide])
    for l,r in [(Q(1,2048),Q(1,1024)),(Q(0),Q(1))]:
        pts=certify(*wide,l,r)
        print(l,r,'lower coefficients/1e6',[x*10**6//1 for x in pts])
        if min(pts)>0:
            low,high=bounds(*exact,l,r)
            print('decreasing, bounds/1e9',low*10**9//1,-((-high*10**9)//1))
        else:
            print('inconclusive')


if __name__=='__main__':
    check()
