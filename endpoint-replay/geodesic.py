"""Two-target minimax for oriented unit normals and scalar roughness."""
from math import dist,hypot,sqrt


def unit(v):
    length = hypot(*v)
    if not length>0 or length==float('inf'):
        raise ValueError('Invalid direction')
    return tuple(x/length for x in v)


def normal(a,b):
    if len(a)!=3 or len(b)!=3:
        raise ValueError('Expected three coordinates')
    u,v = unit(a),unit(b)
    total = tuple(x+y for x,y in zip(u,v,strict=True))
    alignment = hypot(*total)/2
    if alignment==0:
        k = min(range(3),key=lambda i:abs(u[i]))
        j,l = (k+1)%3,(k+2)%3
        w = [0.,0.,0.]
        w[j],w[l] = u[l],-u[j]
        center = unit(w)
    else:
        center = unit(total)
    radius = dist(u,v)/sqrt(2+2*alignment)
    if max(abs(dist(center,z)-radius) for z in (u,v))>1e-12:
        raise ArithmeticError('Unresolved bisector')
    return center,radius


def roughness(x,y):
    if not 0<=x<=1 or not 0<=y<=1:
        raise ValueError('Expected normalized roughness')
    return (x+y)/2,abs(x-y)/2
