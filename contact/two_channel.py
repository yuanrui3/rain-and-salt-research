"""Two signed components and a positive square root, with disk checks."""
from math import asin, atan2, cos, sin, sqrt
import numpy as np
from normal_cells import unit, quantize, angles, chord


def decode(i,j):
    if not all(type(k) is int and abs(k)<=127 for k in (i,j)):
        raise ValueError('Expected signed codes in [-127,127]')
    s = i*i + j*j
    direction = unit(np.array([i,j,sqrt(max(0,127**2-s))]))
    phi = atan2(j,i) if s else 0.
    theta = asin(min(1.,sqrt(s)/127))
    polar = [cos(phi)*sin(theta),sin(phi)*sin(theta),cos(theta)]
    np.testing.assert_allclose(direction,polar,atol=1e-12,rtol=0)
    return direction


def measure(raw):
    raw = np.asarray(raw,dtype=float)
    if (raw.ndim!=2 or raw.shape[1]!=3 or not len(raw)
            or not np.isfinite(raw).all() or (raw[:,2]<0).any()
            or np.max(np.abs(np.linalg.norm(raw,axis=1)-1))>1e-12):
        raise ValueError('Expected unit vectors with nonnegative z')
    codes = [tuple(quantize(x,'B') for x in row[:2]) for row in raw]
    groups = {}
    for i,code in enumerate(codes):
        groups.setdefault(code,[]).append(i)
    lut = {key:decode(*key) for key in groups}
    rays = np.array([lut[key] for key in codes])
    errors = angles(raw,rays)
    np.testing.assert_allclose(errors,chord(raw,rays),rtol=0,atol=1e-11)
    pairs = 0
    hidden = 0.
    labels = np.empty(len(raw),dtype=int)
    for label,group in enumerate(groups.values()):
        labels[group] = label
        pairs += len(group)*(len(group)-1)//2
        subset = raw[group]
        hidden = max(hidden,float(angles(subset[:,None],subset[None,:]).max()))
    q = np.array(codes)
    i,j = np.triu_indices(len(raw),1)
    same = (q[i]==q[j]).all(axis=1)
    assert np.array_equal(same,labels[i]==labels[j]) and pairs==same.sum()
    assert abs(hidden-chord(raw[i[same]],raw[j[same]]).max(initial=0.))<=1e-11
    s = (q*q).sum(axis=1)
    return (len(groups),pairs,float(max(errors)),hidden,float(errors[0]),
            int(sum(s>127**2)),int(sum(s==127**2)))
