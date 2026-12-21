"""Response change on a circle of possible unit normals at fixed error."""
from math import isfinite,sqrt,fsum,hypot


def dot(u,v):
    return fsum(x*y for x,y in zip(u,v,strict=True))


def circle(e,m,r):
    """Return lower and upper changes in squared error, and minimum true z.

    e is decoded minus true on the side being corrected. m is the other
    decoded unit normal, r its Euclidean distance to the unknown unit source.
    """
    if (len(e)!=3 or len(m)!=3 or not all(map(isfinite,(*e,*m,r)))
            or not 0<=r<=2 or abs(hypot(*m)-1)>1e-12):
        raise ValueError('expected two vectors, a unit center and a chord in [0,2]')
    a = r*r/2
    b = r*sqrt((1-r/2)*(1+r/2))
    along = dot(e,m)
    tangent = hypot(*(x-along*y for x,y in zip(e,m,strict=True)))
    mid = 2*a*along-dot(e,e)
    span = 2*b*tangent
    return mid-span,mid+span,(1-a)*m[2]-b*hypot(*m[:2])
