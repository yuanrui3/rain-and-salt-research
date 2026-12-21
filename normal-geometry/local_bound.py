"""Floating-point proposals followed by exact three-dimensional quadratic checks."""
from fractions import Fraction as F
from math import floor
import numpy as np

from fixed_disk import value


def psd(m):
    a,b,c,d,e,f = m
    return (min(a,c,f)>=0 and a*c>=b*b and a*f>=d*d and c*f>=e*e
            and a*c*f+2*b*d*e>=a*e*e+c*d*d+f*b*b)


def certified(q,lam,bound):
    if not all(type(x) in (int,F) for x in (*q,lam,bound)):
        return False
    a,b,c,d,e,f = q
    return lam>=0 and psd((a+lam-bound,b,c+lam-bound,d,e,f-lam-bound))


def response(q,p):
    assert all(type(v) in (F,int) for v in (*q,*p))
    r = sum(x*x for x in p)
    if r>1:
        raise ValueError('outside the cap')
    return F(value(q,p),1+r)


def propose(q):
    """Bound the minimum and supply one feasible point, without trusting eigenvalues."""
    if not all(type(v) in (F,int) for v in q):
        raise ValueError('rational coefficients required')
    scale = max(map(abs,q))
    if scale==0:
        return F(0),F(0),(F(0),F(0))
    a,b,c,d,e,f = [float(F(v,scale)) for v in q]
    h = np.array([[a,b,d],[b,c,e],[d,e,f]])
    C = np.diag([-1.,-1.,1.])
    def candidate(t):
        vals,vecs = np.linalg.eigh(h-t*C)
        v = vecs[:,0]
        return vals[0],v if v[2]>=0 else -v

    # Locate the change in sign of the lowest eigenvector's cap constraint.
    lam = 0.
    _,v = candidate(0.)
    if 2*v[2]**2<1:
        lo,hi = 0.,8.
        u = v
        _,v = candidate(hi)
        for _ in range(46):
            mid = (lo+hi)/2
            _,w = candidate(mid)
            if 2*w[2]**2<1:
                lo,u = mid,w
            else:
                hi,v = mid,w
        lam = hi
        # At an eigenvalue crossing the limiting vectors can differ.
        # Interpolate in their span to get an admissible boundary witness.
        if np.dot(u,v)<0:
            u = -u
        for _ in range(52):
            w = (u+v)/2
            if w[0]**2+w[1]**2>w[2]**2:
                u = w
            else:
                v = w
    x,y = v[:2]/v[2]
    factor = max(1.,float(np.hypot(x,y)))
    grid = 1<<40
    p = tuple(F(int(t*grid/factor),grid) for t in (x,y))
    if sum(t*t for t in p)>1:
        p = tuple(t*F(grid-1,grid) for t in p)
    assert sum(t*t for t in p)<=1
    # Use a conservative step below a proposed eigenvalue. Fall back to
    # the absolute row-sum bound if no checked proposal survives.
    t = F.from_float(lam)*scale
    estimate,_ = candidate(lam)
    start = floor(estimate*grid)
    for offset in [0,1,4,16,1024]:
        bound = F(start-offset,grid)*scale
        if certified(q,t,bound):
            return t,bound,p
    assert certified(q,0,-3*scale)
    return F(0),-3*scale,p
