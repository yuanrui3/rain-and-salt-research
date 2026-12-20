"""Bounds for the clamped product and normalization. All lengths squared at output."""
from fractions import Fraction as F

A = F(3,2)
R2 = F(882,10000)
CAP = 4*R2/(1+R2)


def product_bound(d,D,rough=False):
    if not 0<=d<=F(1,2) or D<0:
        raise ValueError('unsupported input difference or derivative')
    t = d if rough or not D else min(d,2*A/D)
    residual = A*t+(1-t)*min(2*A,D*t)
    return F('.42')*t+F('.16')*residual if rough else residual


def limits(d,derivatives):
    x,y,r = derivatives
    slope2 = min(4*R2,F('.14')**2*sum(product_bound(d,D)**2 for D in (x,y)))
    return {'roughness':product_bound(d,r,True)**2,
            'slope':slope2,'normal_linear':min(slope2,CAP),
            'normal_chord':4*slope2/(4+slope2)}
