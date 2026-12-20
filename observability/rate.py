"""Integrated derivative envelopes for a fixed synthetic frost trace."""
import math
import numpy as np

UP = np.array([0.,0.,1.])


def primitive(f, dim):
    x = np.asarray(f,dtype=float)
    if not np.isfinite(x).all() or np.any((x < 0) | (x > 1)):
        raise ValueError('frost must lie in [0,1]')
    if dim == 1:
        return .16*(.90*x+.612*x*x)
    if dim == 3:
        return .14*1.20*(1.38*x+.73*3.6*x*x/(3*math.sqrt(3)))
    raise ValueError('expected scalar residual or three-vector')


def turn(n, target, budget):
    if not np.isfinite(budget) or budget < 0:
        raise ValueError('invalid arc budget')
    size = np.linalg.norm(target)
    if not size or not budget:
        return n.copy()
    t = target/size
    cos = n@t
    tangent = t-cos*n
    norm = np.linalg.norm(tangent)
    angle = math.atan2(norm,cos)
    if angle <= budget:
        return t
    if norm < 1e-14:
        axis = np.eye(3)[np.argmin(abs(n))]
        tangent = axis - (axis@n)*n
        norm = np.linalg.norm(tangent)
    out = math.cos(budget)*n + math.sin(budget)*tangent/norm
    return out/np.linalg.norm(out)


def distances(values):
    return 2*np.arcsin(np.clip(np.linalg.norm(np.diff(values,axis=0),axis=-1)/2,0,1))


def check(x, values):
    dim = values.shape[1]
    assert len(x) == len(values) and x[0] == 0 and np.all(np.diff(x) > 0)
    assert np.isfinite(values).all()
    caps = np.diff(primitive(x,dim))
    if dim == 1:
        assert np.all((values >= 0) & (values <= 1))
        residual = values[:,0]-.09-.42*x
        assert abs(residual[0]) <= 1e-12
        gaps = abs(np.diff(residual))
    else:
        assert np.linalg.norm(values[0]-UP) <= 1e-12
        assert np.all(values[:,2] >= 0)
        assert np.max(abs(np.linalg.norm(values,axis=1)-1)) <= 1e-12
        gaps = distances(values)
    assert np.all(gaps <= caps+1e-12)


def bounds(x, coeff):
    """Sorted unique frost values including zero and one coefficient per value."""
    assert coeff.ndim == 2 and coeff.shape[0] == len(x) and np.isfinite(coeff).all()
    assert x[0] == 0 and np.all(np.diff(x) > 0)
    dim = coeff.shape[1]
    caps = np.diff(primitive(x,dim))
    suffix = np.cumsum(coeff[:0:-1],axis=0)[::-1]
    baseline = (.09+.42*x)[:,None] if dim == 1 else np.tile(UP,(len(x),1))
    offset = np.sum(coeff*baseline)
    radius = caps @ np.linalg.norm(suffix,axis=1)
    outer, feasible = [], []
    for d in (-1,1):
        path = baseline.copy()
        if dim == 1:
            path[1:,0] += d*np.cumsum(caps*np.sign(suffix[:,0]))
        else:
            for j,(target,budget) in enumerate(zip(suffix,caps,strict=True)):
                path[j+1] = turn(path[j],d*target,budget)
        check(x,path)
        direct = np.sum(coeff*path)
        by_parts = offset+np.sum(suffix*np.diff(path-baseline,axis=0))
        assert abs(direct-by_parts) <= 1e-12
        assert abs(direct-offset) <= radius+1e-12
        if dim == 1:
            assert abs(direct-(offset+d*radius)) <= 1e-12
        outer.append(offset+d*radius)
        feasible.append(path)
    return np.array(outer),np.array(feasible)
