"""Scalar shutter checks using direct clipping and time bisection."""
from itertools import product
import math
import numpy as np
import verify

CASES = tuple(product(('one','four'),(True,False)))


def physical(i,t):
    schedule,ab = CASES[i]
    return verify.frost(ab,schedule,120+t)


def crossings():
    found = []
    for i in range(4):
        for level in range(round(255*physical(i,120)),round(255*physical(i,-120))):
            left,right = -120.,120.
            for _ in range(60):
                middle = (left+right)/2
                if 255*physical(i,middle)>level+.5:
                    left = middle
                else:
                    right = middle
            found.append(((left+right)/2,i,level))
    return sorted(found)


def signed(values,mode):
    rows = []
    for uv in product((.125,.375,.625,.875),repeat=2):
        terms = [verify.material(uv,x,mode) for x in values]
        for lamp in range(4):
            readings = []
            for x,y,z,r in terms:
                side = (x,-x,y,-y)[lamp]
                cos = max(0.,(side+3*z)/math.sqrt(10))
                shine = cos**(2/r**2-2)
                readings.append(max(0.,(3*side+4*z)/5)*(.3+.5*shine))
            a,b,c,d = readings
            rows.append((c-a)-(d-b))
    return np.array(rows)


def check(events,codes,output):
    found = crossings()
    for (t,i,j),(s,k,l) in zip(events,found,strict=True):
        assert abs(s-t)<1e-7 and (i,j)==(k,l)
    boundaries = sorted({-120.,120.,*(s for s,_,_ in found)})
    spans = list(zip(boundaries,boundaries[1:]))
    for (u,v),row in zip(spans,codes,strict=True):
        for t in ((2*u+v)/3,(u+2*v)/3):
            assert list(row)==[round(255*physical(i,t)) for i in range(4)]
    widths = sorted({abs(t) for t in boundaries}|{0.})
    assert set(output)=={'reference','neural'}
    for mode,(target,shutter,rows) in output.items():
        point = [physical(i,0) for i in range(4)]
        ref = signed(point,mode)
        np.testing.assert_allclose(ref,target,rtol=0,atol=1e-10)
        base = signed([round(x*255)/255 for x in point],mode)
        fields = [signed(row/255.,mode) for row in codes]
        assert target.shape==(64,) and rows.shape==(len(spans),64)
        np.testing.assert_allclose(fields,rows,rtol=0,atol=1e-10)
        def loss(h):
            value = base if h==0 else sum(
                field*max(0.,min(h,v)-max(-h,u)) for field,(u,v) in zip(fields,spans)
                )/(2*h)
            np.testing.assert_allclose(value,shutter.average(h),rtol=0,atol=1e-10)
            return verify.rms(value-ref)
        extrema = shutter.extrema(target)
        for height,width in extrema:
            assert abs(loss(width)-height)<=1e-10
        observed = [loss(h) for h in [*widths,15,30,45,60,90,*(h for _,h in extrema)]]
        candidates = [loss(h) for h in widths]
        for lo,hi in zip(widths,widths[1:]):
            observed.append(loss((lo+hi)/2))
            # Reciprocal width varies monotonically on each positive interval.
            for _ in range(75):
                a,b = (2*lo+hi)/3,(lo+2*hi)/3
                if loss(a)<=loss(b):
                    hi = b
                else:
                    lo = a
            candidates.append(loss((lo+hi)/2))
        low,high = min(candidates),max(candidates)
        assert abs(extrema[0][0]-low)<=1e-10 and abs(extrema[1][0]-high)<=1e-10
        assert all(low-1e-10<=v<=high+1e-10 for v in observed)
