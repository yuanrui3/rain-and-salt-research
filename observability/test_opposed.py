"""Intersect ray wedges directly with a rectangle of permitted translations."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from collections import Counter

HERE = Path(__file__).resolve().parent


def clip(poly, distance):
    out = []
    for a,b in zip(poly,poly[1:]+poly[:1]):
        v,w = distance(*a),distance(*b)
        if v>=0:
            out.append(a)
        if v*w<0:
            p = tuple(x+(y-x)*v/(v-w) for x,y in zip(a,b))
            assert distance(*p)==0
            out.append(p)
    return out


def feasible(D,s,c,e,H,views,t=F(0)):
    poly = [(-1,-H),(1,-H),(1,H),(-1,H)]
    for j,x in product(views,(0,50,-100,100)):
        # World coordinates use z up. In camera coordinates the two axes
        # are the horizontal sensor direction and the forward ray.
        def axes(q,h):
            dx,dz = x+q-j*s*D,-h-c*D
            return c*dx-j*s*dz,-j*s*dx-c*dz
        lateral,forward = axes(0,F(209903,1000000) if x==0 else 0)
        for sign in (-1,1):
            slope = lateral/forward+sign*e/960
            def side(q,h):
                a,b = axes(q,h)
                return sign*(slope*(b-j*t*a)-(a+j*t*b))
            poly = clip(poly,side)
            if not poly:
                return False
    return True


def verify(lines):
    settings = {}
    for line in lines:
        D,s,e,H,a,b,i,p,minimum = line.split()
        key = int(D),F(s),F(e),F(H)
        assert key not in settings
        settings[key] = (a+b+i+p,minimum)
    grid = list(product((500,1500,5000),(F(3,5),F(4,5)),
                        (F(0),F(1,64),F(1,16),F(1,4)),(F(0),F(1,40),F(1,20),F(1,4))))
    assert len(settings)==len(grid)
    seen = {}
    for D,s,e,H in grid:
        args = D,s,F(7,5)-s,e
        flags,minimum = settings[D,s,e,H]
        plus = feasible(*args,H,(1,))
        minus = feasible(*args,H,(-1,))
        pair = feasible(*args,H,(-1,1))
        assert flags==''.join(str(int(v)) for v in (plus,plus,plus and minus,pair))
        if args not in seen:
            seen[args] = minimum
            if minimum=='none':
                assert not feasible(*args,F(1,4),(-1,1))
            else:
                h = F(minimum)
                assert 0<=h<=F(1,4) and feasible(*args,h,(-1,1))
                if h:
                    assert not feasible(*args,h-F(1,10**12),(-1,1))
        assert seen[args]==minimum
    assert Counter(f for f,m in settings.values())=={'0000':52,'1110':10,'1111':34}
    example = F(settings[1500,F(3,5),F(1,16),0][1])
    assert round(example*10**6)==47120
    return settings


if __name__=='__main__':
    assert __debug__
    verify((HERE/'opposed.txt').read_text().splitlines()[1:])
    print('PASS 96 configurations and shared translation thresholds')
