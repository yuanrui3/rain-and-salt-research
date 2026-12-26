"""Exact byte rounding and signed offset effects on four stored components."""
import numpy as np
from normal_cells import quantize
from shaded_score import quantize as roughness


def byte(x,j):
    x = float(x)
    k = roughness(x,8)[0] if j==3 else quantize(x,'A')
    a,b = x.as_integer_ratio()
    other = (510*a+b)//(2*b) if j==3 else (255*(a+b)+b)//(2*b)
    assert k==other and 0<=k<=255
    return k


def encode(fields):
    if fields.ndim!=4 or fields.shape[:2]!=(2,2) or fields.shape[-1]!=4:
        raise ValueError('Expected two settings, two branches and four components')
    return np.array([[byte(x,j) for j,x in enumerate(row)]
                     for row in fields.reshape(-1,4)],dtype=np.int64).reshape(fields.shape)


def effect(codes):
    c = np.asarray(codes,dtype=np.int64)
    assert np.all((c>=0)&(c<=255))
    def diff(a):
        return (a[1,1]-a[1,0])-(a[0,1]-a[0,0])
    delta = diff(c)
    np.testing.assert_array_equal(diff(c[::-1]),-delta)
    assert not diff(c[[0,0]]).any()
    np.testing.assert_array_equal(delta,(c[1,1]-c[0,1])-(c[1,0]-c[0,0]))
    return delta


def categories(delta,mask):
    selected = delta[mask]
    normal = np.any(selected[:,:3]!=0,axis=1)
    rough = selected[:,3]!=0
    counts = tuple(int(np.sum(a)) for a in (rough & ~normal,normal & ~rough,
                                            normal & rough,~(normal | rough)))
    assert sum(counts)==len(selected)
    return counts


def direct(codes,mask):
    counts = [0]*4
    for i in np.flatnonzero(mask):
        values = []
        for j in range(4):
            a,b,c,d = (int(x) for x in codes[:,:,i,j].flat)
            values.append(a+d!=b+c)
        counts[{(True,False):0,(False,True):1,(True,True):2,
                (False,False):3}[values[3],any(values[:3])]] += 1
    return tuple(counts)
