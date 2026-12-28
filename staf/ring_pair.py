"""Finite diagonal pairs for the synthetic acquisition lights."""
from fractions import Fraction as Q
from decimal import Decimal as D,localcontext
from math import isqrt,asin,degrees
from pathlib import Path
import runpy
import numpy as np
from ring_gain import scalar


def root(value):
    scale = 10**60
    i = isqrt(value.numerator*scale**2//value.denominator)
    a,b = Q(i,scale),Q(i+1,scale)
    assert a*a<=value<b*b
    return a,b


def bounds(length,sharp):
    # Exact enclosures for each positive lamp response and their ratio.
    x = root(length**2/2)
    z = root(1-length**2)
    norm = root(Q(10))
    def edge(sign,k):
        h = sign*x[k if sign>0 else 1-k]
        beam = (3*h+4*z[k])/5
        cosine = (h+3*z[k])/norm[1-k]
        assert beam>0 and cosine>0
        if sharp:
            lobe = cosine**48
        else:
            v = cosine
            for _ in range(3):
                v = root(v)[k]
            lobe = cosine*v
        return beam*(Q(3,10)+lobe/2)
    lo,hi = [edge(1,i)/edge(-1,1-i) for i in (0,1)]
    assert lo<hi
    return lo,hi


def response(d,r):
    x = d/D(2).sqrt()
    return scalar(x,x,r,D(0))


def ratio(d,r):
    a,b,*_ = response(d,r)
    return a/b


def material(d,r):
    x = d/D(2).sqrt()
    return np.array([[x,x,(1-d*d).sqrt(),r]],dtype=float)


def solve(d,shader):
    r,s = D('.2'),D('.8')
    lo,hi = D(0),D('.1')
    target = ratio(d,r)
    lower,upper = bounds(Q(d),True)
    assert lower<Q(target)<upper
    for end in (lo,hi):
        a,b = bounds(Q(end),False)
        assert a<Q(ratio(end,s))<b
        assert (b<lower or a>upper) and (b<lower)==(ratio(end,s)<target)
    assert ratio(lo,s)<target
    if ratio(hi,s)<target:
        print(d,'outside log-shortfall %.12f'%float((target/ratio(hi,s)).ln()))
        return
    for _ in range(110):
        mid = (lo+hi)/2
        if ratio(mid,s)<target:
            lo = mid
        else:
            hi = mid
    assert 0<hi-lo<D('1e-30')
    assert bounds(Q(lo),False)[1]<lower and bounds(Q(hi),False)[0]>upper
    u = (lo+hi)/2
    left,right = response(d,r),response(u,s)
    gain = left[0]/right[0]
    assert max(abs(1-gain*b/a) for a,b in zip(left[:4],right[:4]))<D('1e-25')
    original = shader(material(d,r))
    changed = float(gain)*shader(material(u,s))
    assert np.max(abs(original-changed))<1e-12
    angle = degrees(abs(asin(float(u))-asin(float(d))))
    print(d,'match %.12f %.12f %.12f %.12f'%(float(u),float(gain),angle,float(left[4]-gain*right[4])))


if __name__=='__main__':
    shade = runpy.run_path(str(Path(__file__).resolve().parents[1]/'acquisition/study.py'))['shade']
    with localcontext() as ctx:
        ctx.prec = 65
        for length in map(D,('.001','.01','.1')):
            solve(length,shade)
