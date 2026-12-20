"""Synthetic direct mixing, drift and fixed-reference error checks."""
from fractions import Fraction as Q
import numpy as np

from joint import exact, contrasts, gram, inspect, delta, evaluate


def run():
    # Two directions have opposite high-weight drifts while the two
    # low-weight drifts agree. Every other direction is dark.
    shape = (164,4,16,12)
    lower,higher = np.zeros(shape),np.zeros(shape)
    lower[:,2,:,:2] = .25
    higher[:,2,:,0] = .5
    higher[:,3,:,1] = .5
    target = np.zeros((164,2,16,12))
    target[:,0,:,:2] = .125
    inputs = list(map(exact,(lower,higher)))
    ref = exact(target)
    tables = [[gram(x) for x in contrasts(v,ref)] for v in inputs]
    for t in (Q(0),Q(1,2),Q(3,7),Q(1)):
        w = (t,1-t)+(Q(0),)*10
        lo,hi = inspect(w,ref,inputs,tables)
        assert lo==(Q(1,16),Q(1,64))
        late = t-Q(1,2)
        assert hi==(late**2,(Q(1,64)+(late-Q(1,8))**2)/2)
        assert evaluate(delta(tables[1][0],tables[0][0]),w)==hi[0]-lo[0]
    print('PASS invented endpoints, uniform, pure and rational mixtures')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
