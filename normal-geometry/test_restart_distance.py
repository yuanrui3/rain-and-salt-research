from math import sqrt
import numpy as np
from restart_distance import distance,events,timing

v = np.zeros((2,2,3))
w = v.copy()
w[1,1] = [3,4,0]
for x in (w,np.linalg.norm(w,axis=-1,keepdims=True)):
    y = np.zeros_like(x)
    inst,total = distance(x,y)
    assert total==2.5 and abs(inst[1]-5/sqrt(2))<1e-12
    assert distance(x,(x+y)/2)[1]==distance(y,(x+y)/2)[1]==1.25
    assert timing(events(inst))==(10,1)
    assert timing(events(inst)&events(inst[::-1]))==(None,0)
assert timing(events(np.array([1.,0.,2.])))==(0,2)
for bad in (lambda:distance(v,w[:1]),lambda:distance(v,w+np.nan),
            lambda:events(np.array([1e-10])),lambda:distance(v[:0],w[:0])):
    try:
        bad()
    except ValueError:
        continue
    raise AssertionError('Invalid field or threshold accepted')
print('Component norm, midpoint, timing, ambiguity and input checks passed')
