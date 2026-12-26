"""Quarter-cell sampling on the fixed 17 by 13 grid with trailing channels."""
import numpy as np


def sample(values):
    v = np.asarray(values,dtype=float)
    if v.ndim!=2 or v.shape[0]!=221 or not np.isfinite(v).all():
        raise ValueError('Expected 221 finite rows')
    grid = v.reshape(17,13,-1)
    result = []
    for x in (.25,.75):
        lines = (1-x)*grid[:-1]+x*grid[1:]
        for y in (.25,.75):
            result.append((1-y)*lines[:,:-1]+y*lines[:,1:])
    return np.stack(result).reshape(768,-1)


def check_sample(values):
    data = np.asarray(values,dtype=float)
    out = sample(data)
    i = 0
    for u in (1,3):
        for v in (1,3):
            for x in range(16):
                for y in range(12):
                    k = x*13+y
                    expected = ((4-u)*(4-v)*data[k]+u*(4-v)*data[k+13]
                                +(4-u)*v*data[k+1]+u*v*data[k+14])/16
                    if np.max(abs(expected-out[i]))>1e-12:
                        raise AssertionError('Interpolation mismatch')
                    i += 1
    return out
