"""Separating peak magnitude, center choice and witness ordering."""
import numpy as np
from extrema import strongest,actual,decide


def field(x):
    return np.array([[x],[x],[0.]])


# First jump has the largest diameter, but the symbol farther along
# the same heat axis can serve as a midpoint.
a,b,c,d,e = [(k,1) for k in (6,5,4,3,2)]
values = {a:field(0.),b:field(1.),c:field(.5),d:field(.75),e:field(0.)}
steps = [[(0,a,b)],[(1,d,e),(0,b,c)],[(2,d,e)]]
seen = [{a,b,c},{d,e},{d,e}]
half,low = strongest(values,steps,seen)
assert half==(.5,0,0,a,b,c,3)
assert low==(.75,1,1,d,e,e,2)
# Without c the best center for the first jump is one of its endpoints.
assert strongest(values,[steps[0]],[{a,b}])[1]==(1.,0,0,a,b,b,2)
rows = [(0,{}),(1,{2:(a,b),0:(b,a)}),(2,{0:(a,b)})]
assert actual(values,rows)==(1.,1,0,0,b,a)
assert decide(.5,.75,.75-1e-13)=='Agreement'
assert decide(.5,.75,1.)=='Unresolved'
for args in ((.6,.5,.7),(.4,.75,.7),(.1,.2,float('nan'))):
    try:
        decide(*args)
    except (ValueError,ArithmeticError):
        continue
    raise AssertionError('Accepted inconsistent bounds')
print('PASS differing maxima, ties, missing midpoint, gaps and conflicting bounds')
