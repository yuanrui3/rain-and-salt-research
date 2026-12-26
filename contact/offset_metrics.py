"""Difference of stamp effects under a common thickness offset."""
from math import fsum, sqrt
import numpy as np

TOL = 1e-12


def residual(fields):
    values = np.asarray(fields,dtype=float)
    if (values.ndim!=4 or values.shape[:2]!=(2,2) or values.shape[3]!=4
            or not np.isfinite(values).all()):
        raise ValueError('Expected two depth settings, two branches and four channels')
    effects = values[:,1]-values[:,0]
    return effects[1]-effects[0]


def metrics(delta,inside,emerged):
    inside = np.asarray(inside,dtype=bool)
    emerged = np.asarray(emerged,dtype=bool)
    assert inside.shape==emerged.shape==(len(delta),) and not any(emerged & ~inside)
    def stats(errors):
        changed = errors>TOL
        assert not any(changed & ~inside)
        return (float(np.sqrt(np.mean(errors**2))),float(max(errors)),
                int(changed.sum()),int(sum(changed & emerged)))
    n = np.linalg.norm(delta[:,:3],axis=1)
    r = np.abs(delta[:,3])
    return stats(r),stats(n),int(sum((r>TOL)&(n>TOL)))


def check(fields,inside,emerged):
    rows = []
    for i in range(len(inside)):
        # Difference of offsets evaluated separately on the two branches.
        changes = [(fields[1,1,i,j]-fields[0,1,i,j])-
                   (fields[1,0,i,j]-fields[0,0,i,j]) for j in range(4)]
        rows.append((abs(changes[3]),sqrt(fsum(x*x for x in changes[:3]))))
    def stats(col):
        return (sqrt(fsum(x*x for x in col)/len(col)),max(col),
                sum(bool(x>TOL) for x in col),
                sum(bool(x>TOL and mask) for x,mask in zip(col,emerged,strict=True)))
    return (*map(stats,zip(*rows)),sum(bool(a>TOL and b>TOL) for a,b in rows))


def verify(fields,other,inside,emerged):
    for data in (fields,other):
        assert np.isfinite(data).all()
        assert np.all((data[...,3]>=0)&(data[...,3]<=1))
        np.testing.assert_allclose(np.linalg.norm(data[...,:3],axis=-1),1,atol=TOL,rtol=0)
    np.testing.assert_allclose(fields,other,atol=TOL,rtol=0)
    delta = residual(fields)
    np.testing.assert_array_equal(residual(fields[::-1]),-delta)
    np.testing.assert_array_equal(residual(fields[[0,0]]),np.zeros_like(delta))
    flags = np.column_stack((np.abs(delta[:,3])>TOL,np.linalg.norm(delta[:,:3],axis=1)>TOL))
    alternative = (other[1,1]-other[0,1])-(other[1,0]-other[0,0])
    independent = [(abs(row[3])>TOL,sqrt(fsum(x*x for x in row[:3]))>TOL)
                   for row in alternative]
    np.testing.assert_array_equal(flags,independent)
    result = metrics(delta,inside,emerged)
    audit = check(other,inside,emerged)
    for a,b in zip(result[:2],audit[:2]):
        np.testing.assert_allclose(a[:2],b[:2],atol=TOL,rtol=0)
        assert a[2:]==b[2:]
    assert result[2]==audit[2]
    return result
