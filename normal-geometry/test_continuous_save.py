from decimal import Decimal as D
import numpy as np
from continuous_save import measure
from continuous_save_audit import pieces

assert measure([D(0),D(1)],[D(0),D(40)],[D(20)],D(0),lambda t:t/40)==(D('.5'),D('.25'),2,D(20))
nodes,w,mid = pieces(np.array([0.,.2,1.]),np.array([0.,.3,.8,1.]))
np.testing.assert_allclose(w,[.2,.1,.5,.2])
np.testing.assert_allclose(mid,[.1,.25,.55,.9])
try:
    pieces(np.array([0.,.2,1.]),np.array([0.,.2+1e-15,1.]))
except AssertionError:
    pass
else:
    raise AssertionError('Ambiguous near-coincident threshold')
print('Invented four-tick cell, interleaved partition and ambiguity guard passed')

# All breakpoints on an invented linear clock fall on this rational lattice.
from math import ceil
from fractions import Fraction as Q
from decimal import localcontext
with localcontext() as ctx:
    ctx.prec = 65
    for n in (1,2,3,5,7):
        for wait in (0,1,5,10,17):
            times = [D(60*i)/n for i in range(n+1)]
            bounds = [D(i)/n for i in range(n+1)]
            pred = [D((i*19+wait)%61) for i in range(n)]
            e,l,k,w = measure(bounds,times,pred,D(wait),lambda x:x/60)
            steps = 60*n
            delta = [ceil((int(pred[i//60])+wait)/10)-ceil((Q(2*i+1,2*n)+wait)/10)
                     for i in range(steps)]
            assert abs(e*steps-sum(x<0 for x in delta))<D('1e-58')
            assert abs(l*steps-sum(x>0 for x in delta))<D('1e-58')
            assert k==max(map(abs,delta))
            exact = max(abs(int(p)-Q(60*j,n)) for i,p in enumerate(pred) for j in (i,i+1))
            assert abs(w*exact.denominator-exact.numerator)<D('1e-58')
print('25 invented lattices matched exact rational tick classification')
