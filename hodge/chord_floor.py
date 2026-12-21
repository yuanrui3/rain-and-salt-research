"""Geometric oracle for a prescribed signed difference between two unit normals."""
from math import hypot, isfinite, sqrt
import numpy as np


def norm(v):
    return hypot(*v)


def axis(q):
    # Deterministic unit vector perpendicular to q.
    a = np.cross(q, np.eye(3)[np.argmin(abs(q))])
    return a/norm(a)


def optimum(a, b, d, c=None):
    """Return mean squared error and a minimizing pair. None for infeasibility.
    This floating-point implementation is for well-separated constructed inputs.
    Use c=None for the full sphere. A zero chord is never thresholded.
    """
    a,b,d = [np.asarray(x, dtype=float) for x in (a,b,d)]
    if any(v.shape!=(3,) or not np.isfinite(v).all() for v in (a,b,d)):
        raise ValueError('finite three-vectors required')
    if max(abs(norm(v)-1) for v in (a,b))>1e-12:
        raise ValueError('unit sources required')
    if c is not None and not (isfinite(c) and 0<=c<=1):
        raise ValueError('invalid height')
    length = norm(d)
    if length>2:
        return None
    r = sqrt((1-length/2)*(1+length/2))
    m = (a+b)/2
    k = np.array([0.,0.,1.])
    q = d/length if length else None
    def project(v):
        return v if q is None else np.cross(q,np.cross(v,q))
    p,w = project(m),project(k)
    if c is not None and c+abs(d[2])/2>r*norm(w):
        return None
    if norm(p):
        unit = p/norm(p)
    elif norm(w):
        unit = w/norm(w)
    else:
        unit = axis(q)
    u = r*unit
    if c is not None and u[2]<c+abs(d[2])/2 and norm(w):
        e = w/norm(w)
        t = (c+abs(d[2])/2)/norm(w)
        if q is None:
            v = np.array([p[0],p[1],0.])
            side = v/norm(v) if norm(v) else axis(e)
        else:
            v = np.cross(q,e)
            side = v/norm(v)
            if np.dot(side,p)<0:
                side = -side
        u = t*e+sqrt(max(0.,(r-t)*(r+t)))*side
    return norm(b-a-d)**2/4+norm(m-u)**2, u-d/2, u+d/2


def nearest(d,c):
    """Nearest feasible difference, imposing a minimum vertical component c."""
    d = np.asarray(d,dtype=float)
    if d.shape!=(3,) or not np.isfinite(d).all() or not 0<=c<=1:
        raise ValueError('invalid vector or minimum height')
    h,v = norm(d[:2]),abs(d[2])
    length = hypot(h,v)
    if c==1 or length==0:
        return np.zeros(3)
    if not isfinite(length):
        raise ValueError('magnitude overflow')
    s = sqrt((1-c)*(1+c))
    radius = hypot(h-s,v+c)
    # Avoid rounding the radius to one for small, steep inputs.
    gap = length-2*(s*(h/length)-c*(v/length))
    if gap<=0:
        return d.copy()
    delta = (length/(radius+1))*gap
    a = h/radius+s*(delta/radius)
    b = (v-c*delta)/radius
    if b<0:
        a,b = min(h,2*s),0.
    xy = d[:2]/h if h else np.array([1.,0.])
    return np.array([a*xy[0],a*xy[1],np.copysign(b,d[2])])
