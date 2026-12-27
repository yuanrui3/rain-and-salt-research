"""A uniform endpoint bound for pairs that fit in the local record."""
from math import sqrt,asin,degrees
import numpy as np
from itertools import product

LIMIT = 15/128
CHORD = 1/32


def bound(limit):
    p = sqrt(2)*limit
    v = sqrt(2)*CHORD
    z = 1/sqrt(1+p*p)
    a = sqrt(1+(p/(1+z))**2)
    b = 1/(1+z)+p/(1+z)**2
    center = (1+v/2*(a+p*b))*p/(2*511)
    tangent = v/(2*4095)/(2*sqrt(1-v*v/4))
    return degrees(2*asin((center+tangent)/2))


def test():
    def candidates(limit,n):
        vals = {0.,limit,-limit}
        for k in (0,n//2,n-1):
            x = (k+.5)*limit/n
            for y in (np.nextafter(x,0),x,np.nextafter(x,limit)):
                vals.update((y,-y))
        return sorted(vals)
    p = candidates(LIMIT,511)
    v = candidates(CHORD,4095)
    def lift(p,v):
        x,y = p.T
        z = 1/np.sqrt(1+x*x+y*y)
        m = np.stack((x*z,y*z,z),axis=1)
        u = np.column_stack((v,np.zeros(len(v))))
        h = u-(m*u).sum(axis=1)[:,None]*(m+[0,0,1])/(1+z[:,None])
        return m*np.sqrt(1-(v*v).sum(axis=1)[:,None]/4)+h/2
    worst = 0.
    pairs = np.array(list(product(v,repeat=2)))
    encoded = np.rint(pairs/CHORD*4095)*CHORD/4095
    for xy in product(p,repeat=2):
        slopes = np.broadcast_to(xy,pairs.shape)
        a = lift(slopes,pairs)
        b = lift(np.rint(slopes/LIMIT*511)*LIMIT/511,encoded)
        worst = max(worst,np.linalg.norm(a-b,axis=1).max())
    peak = degrees(2*asin(worst/2))
    print('corner and tie cases',len(p)**2*len(v)**2,'peak',f'{peak:.10f}')
    print('old bound',f'{bound(1/8):.10f}','new bound',f'{bound(LIMIT):.10f}')
    assert peak<=bound(LIMIT)<.01


if __name__=='__main__':
    test()
