"""Cross-check interior age samples with the original continuous cell simulator."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import numpy as np

sys.path.append(str(Path(__file__).resolve().parents[1]/'transition'))
import cell


def interior_samples(groups,horizon):
    last = Q(0)
    for lo,hi,_ in groups:
        if not last<lo<=hi<horizon:
            raise ArithmeticError('Unordered raw age samples')
        yield (lo+last)/2
        last = hi
    yield (last+horizon)/2


def certify(samples,forcing,rates,scalar_codes,advance=cell.advance):
    if not samples:
        raise ValueError('No wall time to verify')
    starts = np.array([(float(h),0.) for h,t,pair in samples])
    events = np.array([forcing(float(t)) for h,t,pair in samples],dtype=float)
    a,b,d = rates
    for actual,expected in zip(cell.rates(events),(-a,b,d,Q(23,100)),strict=True):
        np.testing.assert_allclose(actual,float(expected),rtol=0,atol=1e-14)
    states = advance(starts,events,0)
    e1,e2 = events.copy(),events.copy()
    e1[:,2] *= .375
    e2[:,2] -= e1[:,2]
    split = advance(advance(starts,e1,0),e2,0)
    np.testing.assert_allclose(states,split,atol=1e-12,rtol=0)
    for values in (states,split):
        for row,(_,_,pair) in zip(values,samples,strict=True):
            if tuple(scalar_codes(*row)[::2])!=pair:
                raise ArithmeticError('Original cell disagrees at an interior age')
    return len(samples)
