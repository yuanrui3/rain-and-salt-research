"""Independent code-sum grouping and explicit one-code enumeration."""
from math import fsum
import numpy as np


def weights(n,one):
    # With x fixed, count (y,u) for which v=y+u-x stays in range.
    # The excluded triangles have sides x and n-1-x. For a single
    # step there are n-1 possible y for each allowed neighbor of x.
    def triangle(k):
        return k*(k+1)//2
    if one:
        return [(n-1)*(int(x>0)+int(x<n-1)) for x in range(n)]
    return [n*n-triangle(x)-triangle(n-1-x) for x in range(n)]


def square(x):
    return np.sum(x*x,dtype=np.float64)


def diagonal_rows(a):
    n = len(a)
    for total in range(2*n-1):
        x = a[max(0,total-n+1):min(n,total+1)]
        v = x[::-1]
        m = len(x)
        # Both ordered pairs (x,v) and (y,u) range over this same list.
        # The mean of v-x is zero. So its two independent copies have
        # identical mean squared sum and mean squared difference.
        s = x+v
        common = s.mean(axis=0)
        interaction = 2*m*square(s-common)
        level = interaction+4*m*m*square(common)
        odd = 2*m*square(v-x)
        history = 2*m*square(x-x.mean(axis=0))
        yield m*m,level/16,odd/16,odd/16,interaction/16,history


def adjacent_rows(a):
    # Enumerate all signed shifts directly. Keep the four fields in
    # endpoint order, then project onto the four orthogonal rows.
    signs = np.array([[1,1,1,1],[-1,1,-1,1],[-1,-1,1,1],[1,-1,-1,1]])/4
    for step in (-1,1):
        indices = np.arange(max(0,-step),min(len(a),len(a)-step))
        for i in indices:
            x,y = np.broadcast_arrays(a[i],a[indices])
            u,v = np.broadcast_arrays(a[i+step],a[indices+step])
            columns = np.stack((x,y,u,v)).reshape(4,-1)
            components = [square(sum(w*t for w,t in zip(row,columns))) for row in signs]
            yield len(indices),*components,(square(y-x)+square(v-u))/2


def audit(error,one=False):
    a = np.asarray(error,dtype=float)
    if a.ndim!=3 or len(a)<2 or min(a.shape)==0 or not np.isfinite(a).all():
        raise ValueError('invalid patch array')
    rows = list(adjacent_rows(a) if one else diagonal_rows(a))
    n = sum(row[0] for row in rows)
    w = weights(len(a),one)
    if n!=sum(w):
        raise ArithmeticError('endpoint count')
    scale = n*a.shape[1]
    endpoint = fsum(k*square(q) for k,q in zip(w,a,strict=True))/scale
    quantities = [fsum(column)/scale for column in list(zip(*rows))[1:]]
    return n,(*quantities[:4],endpoint,quantities[4],16*quantities[3])
