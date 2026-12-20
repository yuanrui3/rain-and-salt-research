"""Alternate scalar shading, Simpson integration and separate byte segments."""
from math import fsum, sqrt
import numpy as np
import finite_check as oracle


def simpson(fn,h):
    if not h:
        return fn(0)
    return sum((1 if k in (0,32) else 4 if k%2 else 2)*fn(-h*k/32)
               for k in range(33))/96


def clip(fn,h,boundaries):
    if not h:
        return fn(0)
    values = []
    for a,b in zip(boundaries,boundaries[1:]):
        length = max(0.,min(0.,b)-max(-h,a))
        if length:
            values.append(length*fn((a+b)/2))
    return sum(values)/h


def verify(data):
    bounds = sorted({-120.,0.,*(t for t,_,_ in oracle.crossings() if t<0)})
    assert set(data)=={'neural','reference'}
    for mode,rows in data.items():
        assert set(rows)=={0,90,120}
        def image(t,packed=False):
            f = [oracle.physical(i,t) for i in range(4)]
            return oracle.signed([round(255*x)/255 for x in f] if packed else f,mode)
        g = image(0)
        for h,(byte,continuous,close,values) in rows.items():
            b = clip(lambda t:image(t,True),h,bounds)
            c = simpson(image,h)
            np.testing.assert_allclose([byte,continuous,close],[b,c,g],rtol=0,atol=1e-10)
            def rms(v):
                return sqrt(fsum(float(x)**2 for x in v)/64)
            scores = [rms(b-g),rms(b-c),rms(c-g),
                      fsum(2*(x-y)*(y-z) for x,y,z in zip(b,c,g,strict=True))/64]
            np.testing.assert_allclose(values,scores,rtol=0,atol=1e-10)
            assert abs(values[-1]-scores[-1])<=1e-14
