"""Independent gradient integrals in a polynomial basis, with no quadrature."""
from itertools import product
import numpy as np
from numpy.polynomial import Polynomial

from test_terms import segment,coordinates,parts,close


def average(p,q):
    if p[0]>q[0]:
        p,q = q,p
    a,r = p
    b,t = q
    if a>=1.:
        return 0.,.85
    time = 1. if b<=1. else (1.-a)/(b-a)
    w = Polynomial([a,b-a])
    z = Polynomial([r,t-r])
    dw = (6*z*w*(1-w)).integ()(time)
    dr = (w*w*(3-2*w)).integ()(time)+(1-time)
    return .85*dw,.85*dr


def axis(p,q):
    a,r = p
    b,t = q
    paths = [(p,(b,r)),((b,r),q),(p,(a,t)),((a,t),q)]
    x1,y1,y2,x2 = [average(*path) for path in paths]
    return (x1[0]+x2[0])/2,(y1[1]+y2[1])/2


def gradients(p,q):
    # Axis derivatives also have a well-defined limit at zero displacement.
    for numeric,polynomial in ((segment,average),(coordinates,axis)):
        for a,b in zip(numeric(p,q),polynomial(p,q)):
            close(a,b)


def signed(w,d,masks,method):
    observed = np.array(parts(w,d,masks,method))
    # Exchange the independently integrated sensitivities but keep the two
    # signed displacements fixed. Half-sum and half-difference recover C and S.
    gradient = average if method is segment else axis
    gw,gd = [mask*np.array(gradient(*pair)) for pair,mask in zip((w,d),masks)]
    aw,ad = [np.subtract(q,p) for p,q in (w,d)]
    direct = gw@aw-gd@ad
    crossed = gd@aw-gw@ad
    np.testing.assert_allclose(observed,[(direct+crossed)/2,(direct-crossed)/2,direct],
                               rtol=0,atol=1.e-12)
    for swapped in (parts(d,w,masks[::-1],method),parts(w[::-1],d[::-1],masks,method)):
        np.testing.assert_allclose(observed,-np.array(swapped),rtol=0,atol=1.e-12)
    return observed


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    points = list(product((0.,.25,.75,1.-1.e-14,1.,1.+1.e-14,1.25),(0.,.5,1.)))
    for p,q in product(points,repeat=2):
        gradients(p,q)
    print('PASS',len(points)**2,'paths and both sensitivity choices')
