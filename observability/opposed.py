"""Exact feasibility for paired points with bounded translation."""
from fractions import Fraction as F
from itertools import product

FOCAL = 1920
DEPTH = F(209903, 1000000)
LIMIT = F(1, 4)
SITES = (-100, 0, 50, 100)
PAIR = (1, -1)


def image(D, s, c, j, x, q, h):
    z = D - j*s*(x+q) + c*h
    assert z > 0
    u = FOCAL*(c*(x+q)+j*s*h)/z
    assert abs(u) < FOCAL
    return u


def inequalities(D, s, c, e, views, d):
    # Rows encode A*q + B*h <= C. The |h| bound is applied later.
    yield F(1), F(0), F(1)
    yield F(-1), F(0), F(1)
    for j,x in product(views, SITES):
        # Positive depth and field of view are linear constraints at the corners.
        for q,h in product((-1,1),(-LIMIT,LIMIT)):
            image(D,s,c,j,x,q,h)
        u = image(D,s,c,j,x,0,d if x==0 else 0)
        for k in (-1,1):
            v = u + k*2*e
            yield (k*(FOCAL*c + v*j*s), k*(FOCAL*j*s - v*c),
                   k*(v*(D-j*s*x) - FOCAL*c*x))


def solve(D,s,c,e,views,d=DEPTH,H=LIMIT):
    # Eliminate q by requiring every lower affine bound to be <= every upper.
    assert 0<=H<=LIMIT
    lo,hi = -H,H
    lower,upper = [],[]
    rows = list(inequalities(D,s,c,e,views,d))
    for a,b,r in rows:
        assert a
        (lower if a<0 else upper).append((-b/a,r/a))
    for (m,b),(n,a) in product(lower,upper):
        if m>n:
            hi = min(hi,(a-b)/(m-n))
        elif m<n:
            lo = max(lo,(a-b)/(m-n))
        elif b>a:
            return None
    if lo>hi:
        return None
    h = min(max(F(0),lo),hi)
    q = max(m*h+b for m,b in lower)
    assert all(a*q+b*h<=r for a,b,r in rows)
    for j,x in product(views,SITES):
        u = image(D,s,c,j,x,0,d if x==0 else 0)
        v = image(D,s,c,j,x,q,h)
        y = (u+v)/2
        assert abs(y-u)<=e and abs(y-v)<=e
    return abs(h)


def threshold(D,s,c,e,d=DEPTH):
    # Adding the target lower bound for + and upper bound for - cancels q.
    v = FOCAL*s*d/(D+c*d)-2*e
    if v<=0:
        return F(0)
    h = v*D/(FOCAL*s-v*c)
    assert 0<h<=d<=LIMIT
    # The +/-100 mm anchors occur in mirror pairs. Their required tolerances
    # at q=0 cannot be reduced jointly by q. Check the inner anchor as well.
    def error(y):
        return FOCAL*(s*D-y)*h/((D-s*y)*(D-s*y+c*h))
    assert error(50)<=max(error(-100),error(100))
    assert error(-50)<=max(error(-100),error(100))
    return h if max(error(-100),error(100))<=2*e else None


def fits(bound,H):
    return bound is not None and bound<=H


def cases():
    for D,(s,c),e in product((500,1500,5000),((F(3,5),F(4,5)),(F(4,5),F(3,5))),
                             (F(0),F(1,64),F(1,16),F(1,4))):
        assert s*s+c*c==1
        pos,neg,repeat,both = [solve(D,s,c,e,views) for views in ((1,),(-1,),(1,1),PAIR)]
        assert pos==repeat
        assert both==threshold(D,s,c,e)
        if both is not None and both>0:
            assert solve(D,s,c,e,PAIR,H=both)==both
            assert solve(D,s,c,e,PAIR,H=both-F(1,10**12)) is None
        assert solve(D,s,c,e,PAIR,F(0))==threshold(D,s,c,e,F(0))==0
        if not e:
            assert pos is neg is both is None
        for H in (F(0),F(1,40),F(1,20),LIMIT):
            flags = (fits(pos,H), fits(repeat,H), fits(pos,H) and fits(neg,H), fits(both,H))
            assert flags[0]>=flags[2]>=flags[3]
            yield (D,s,e,H,*map(int,flags),both)


def main():
    print('D_mm sine e_px H_mm single repeat independent shared min_shared_mm')
    for *row,minimum in cases():
        print(*row,'none' if minimum is None else minimum)


if __name__=='__main__':
    main()
