"""An arbitrarily delayed one-step difference in a saturated frost code."""
from fractions import Fraction as F
from math import floor
import numpy as np
from liquid_product import fs

SCALE = F(867,4)
C = F(217,2)/SCALE
D = F(1,1024)
Q = F(3,4)
STARTS = (C-5*D/4,C-D)
WINDOWS = (*range(1,65),128,256,512)


def goal(k):
    if type(k) is not int or k<1:
        raise ValueError('positive integer required')
    t = Q**(k+1)
    return C+F(9,8)*D*t/(1-t)


def exact(k):
    g = goal(k)
    return [tuple(floor(SCALE*(g+(x-g)*Q**n)+F(1,2)) for x in STARTS)
            for n in range(k+3)]


def binary(k):
    values = np.asarray(STARTS,dtype=np.float64)
    target = float(goal(k))
    records = []
    for _ in range(k+3):
        records.append(values.copy())
        values = values+(target-values)*.25
    flat = np.array(records).ravel()
    packed = fs.surface.packed(np.column_stack((np.full_like(flat,-2.),flat)))
    assert (packed[:,0]==255).all()
    return list(map(tuple,packed[:,2].reshape(-1,2)))


def report():
    failures = []
    collapsed = []
    for k in WINDOWS:
        expected = [(108,108)]*(k+1)+[(108,109),(109,109)]
        assert exact(k)==expected
        if binary(k)!=expected:
            failures.append(k)
        if float(goal(k))==float(C):
            collapsed.append(k)
    print('exact',len(WINDOWS))
    print('binary failures',len(failures),*failures)
    print('goal equals rounded threshold',len(collapsed),*collapsed)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report()
