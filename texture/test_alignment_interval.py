"""Use a separate boundary and open-segment oracle on invented losses only."""
from itertools import product,combinations_with_replacement
from fractions import Fraction as Q
from alignment_interval import interval,EPS


def oracle(rows,name):
    points = {Q(0),Q(1)}
    for r,c in rows:
        if r!=c:
            for y in (-EPS,EPS):
                p = (y-c)/(r-c)
                if 0<p<1:
                    points.add(p)
    points = sorted(points)
    def good(p):
        values = [p*r+(1-p)*c for r,c in rows]
        return max(values)<-EPS if name=='lower' else min(values)>EPS
    spans = [(x,y) for x,y in zip(points,points[1:]) if good((x+y)/2)]
    if not spans:
        assert not any(map(good,points))
        return None
    a,b = spans[0][0],spans[-1][1]
    assert all(good(p) for p in points if a<p<b)
    return a,b,good(a),good(b)


def audit(rows):
    for name in ('lower','higher'):
        expected = oracle(rows,name)
        assert interval(rows,name)==interval(reversed(rows),name)==expected


pairs = list(product((i*EPS for i in (-3,-1,0,1,3)),repeat=2))
for count,rows in enumerate(combinations_with_replacement(pairs,3),1):
    audit(rows)
assert count==2925
for n in range(16):
    audit([(Q(i-n,57),Q(n-i+1,91)) for i in range(16)])
assert interval([(-EPS,-2*EPS)],'lower')==(0,1,True,False)
assert interval([(2*EPS,EPS)],'higher')==(0,1,False,True)
assert interval([(-2*EPS,0),(0,-2*EPS)],'lower') is None
for invalid in ([],[(1.,0)],[(0,0),(Q(1),False)]):
    try:
        interval(invalid,'lower')
    except ValueError:
        continue
    raise AssertionError('Invalid inputs accepted')
print('PASS 2925 triples, 16 grids, two preferences, strict endpoints and invalid inputs')
