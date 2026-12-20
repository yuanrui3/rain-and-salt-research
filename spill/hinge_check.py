"""Independent descending accumulation using all ordered pairs of cells."""
from collections import defaultdict
from fractions import Fraction as F

from ranking import LO, HI, moments, features
from triangle import q


def audit(left,right):
    # A cross term enters when both cells are active, at the smaller level.
    changes = defaultdict(lambda:[F(0)]*5)
    base = F(0)
    for sign,arm in ((1,right),(-1,left)):
        base += sign*moments([features(f,m) for f,m in arm])[0]
        for f,m in arm:
            cells = list(zip(f,(-m[0],m[1],m[2],-m[3]),strict=True))
            for x,w in cells:
                for y,u in cells:
                    z = sign*w*u
                    changes[y][0] += z*x*y
                    changes[y][1] -= z*x
                    cross = changes[min(x,y)]
                    cross[2] += z*x*y
                    cross[3] -= z*x
                    cross[4] += z
    levels = sorted(set(changes)|{F(0),F(1)},reverse=True)
    sums = [F(0)]*5
    out = {}
    for h,l in zip(levels,levels[1:]):
        sums = [a+b for a,b in zip(sums,changes[h],strict=True)]
        p = (base,*(s/len(left) for s in sums))
        assert q(p,0,0)==base
        for k in (LO,HI):
            if h==1:
                assert q(p,k,k)==base
            else:
                assert q(p,k,k*h)==q(last,k,k*h)
            if l==0:
                assert q(p,k,0)==base*(1+k)**2
        last = out[l,h] = p
    return out
