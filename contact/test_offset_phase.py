"""Exact boundaries, grouped ties and common-phase dependence."""
from fractions import Fraction as Q
import numpy as np
from offset_phase import sweep, intersection

v = np.full((2,2,3,4),Q(0),dtype=object)
v[:,:,0,0] = Q(1,2)
v[1,1,1,0] = Q(3,4)
v[0,1,1,1] = Q(1,4)
v[0,0,2,3] = 255
v[1,0,2,3] = Q(1,2)+Q(1,2**70)
spans = list(sweep(v))
assert len(spans)==5 and sum(r-l for l,r,_ in spans)==1
for l,r,d in spans:
    assert l<r and not d[0].any()
    for t in (l,(l+r)/2):
        codes = np.vectorize(int)(v+t)
        np.testing.assert_array_equal(d,codes[0,0]+codes[1,1]-codes[0,1]-codes[1,0])
a = [(Q(0),Q(1,2),37),(Q(1,2),Q(1),36)]
b = [(Q(0),Q(1,2),36),(Q(1,2),Q(1),37)]
assert intersection(a,b)==(0,(0,Q(1,2)))
assert intersection(a,a)==(Q(1,2),(Q(1,2),1))
assert intersection([(0,1,73)],[(0,1,37)])==(1,None)
print('Exact breakpoints, sub-ulp spacing, tied events and paired fractions passed.')
