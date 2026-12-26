"""Scalar facts for liquid-state memory and discrete event times."""
from math import log1p


def warm(h,a,b,decay):
    if h<0 or a<=0 or b<=0 or not 0<decay<1:
        raise ValueError('Expected liquid warming')
    return decay*h+(1-decay)*a/b


def crossing(h,a,b,depth):
    if h<0 or a>=0 or b<=0 or depth<0:
        raise ValueError('Expected cooling from liquid')
    return log1p(b*h/(-a))/b+depth/(-a)


def first(mask):
    return next((10*i for i,hit in enumerate(mask) if hit),None)


def lower_bound(a,b):
    if a is None or b is None:
        return None
    return abs(a-b)/2
