"""Rebuild the four crossings with independent spatial and angular formulas."""
from functools import lru_cache
from io import BytesIO

from math import cos, sin, pi, sqrt, hypot
from pathlib import Path
import numpy as np
from pair_reader import columns, block
from pair_audit import independent, layouts, measures

ROOT = Path(__file__).resolve().parent


@lru_cache(None)
def waves(n):
    return np.array([[cos((x+.5)*j*pi/n)*sqrt((2 if j else 1)/n)
                      for j in range(n)] for x in range(n)])


def read(stream, spatial, incoming):
    if spatial == 'Split':
        v = columns() @ np.r_[block(stream,220), block(stream,192)]
        x, y = v[:208].reshape(16,13), v[208:].reshape(17,12)
    else:
        x = block(stream,208).reshape(16,13)
        y = block(stream,204).reshape(17,12)
        if spatial == 'Cosine':
            x = waves(16)@x@waves(13).T
            y = waves(17)@y@waves(12).T
        else:
            assert spatial == 'Direct'
    a, b = block(stream,13), block(stream,17)
    if incoming:
        x, y = np.vstack((a,x)), np.column_stack((b,y))
    else:
        x, y = np.vstack((x,a)), np.column_stack((y,b))
    return np.column_stack((x.ravel(), y.ravel()))


def representation(payload, name):
    sizes = (220,192) if name == 'Split' else (208,204)
    raw = BytesIO(payload)
    headers, codes = [], []
    for n in (*sizes,13,17)*2:
        headers.append(raw.read(4))
        codes.append(raw.read((n+1)//2))
    assert raw.tell() == len(payload) == 476
    return headers, codes


def sinc(x):
    return sin(x)/x if x else 1.


def angular(u,v):
    # The chart coordinates are negated horizontal components.
    # Decompose the tangent into radial and transverse parts before rotation.
    a,b = hypot(*u), hypot(*v)
    assert a+b < pi
    radial = u/a if a else np.zeros(2)
    projection = radial@v
    projected = v + (cos(a)-1)*projection*radial
    linear, arc = [], []
    for sign in (-1,1):
        w = u + sign*v
        r = hypot(*w)
        linear.append([-sinc(r)*w[0], -sinc(r)*w[1], cos(r)])
        xy = -cos(b)*sinc(a)*u-sign*sinc(b)*projected
        z = cos(a)*cos(b)-sign*sinc(b)*sin(a)*projection
        arc.append([xy[0],xy[1],z])
    return linear, arc


def crossing(raw, spatial, incoming):
    stream = BytesIO(raw)
    u, v = (read(stream, spatial, incoming) for _ in range(2))
    assert not stream.read(1)
    area = np.max(abs(u[:,0]*v[:,1]-u[:,1]*v[:,0]))
    bound = max(hypot(*x)+hypot(*y) for x,y in zip(u,v))
    predictions = np.array([angular(x,y) for x,y in zip(u,v)]).transpose(1,2,0,3)
    assert np.all(predictions[...,2] > 0)
    difference = np.max(abs(predictions[0]-predictions[1]))
    return area, difference, bound, predictions


def audit(lines, records):
    it = iter(lines)
    assert next(it).split()[-8:] == 'LL_E LL_D LA_E LA_D AL_E AL_D AA_E AA_D'.split()
    lookup = {}
    for line in it:
        t,m,s,g,x,tag,*vals = line.split()
        key = (int(t),m,s,g=='in')
        assert key not in lookup and g in ('in','out')
        lookup[key] = (tag, [float(z) for z in (x,*vals)])
    count = 0
    for t,mat,source in records:
        mapped = independent(source)
        l,a = mapped['Linear'], mapped['Arc']
        for incoming in (False,True):
            streams = [layouts(x,incoming) for x in (l,a)]
            for name in ('Direct','Cosine','Split'):
                key = t,mat,name,incoming
                tag, nums = lookup.pop(key)
                raw = [d[name] for d in streams]
                (h,c),(g,d) = [representation(b,name) for b in raw]
                assert tag == {(True,True):'same', (False,True):'scales',
                               (True,False):'codes', (False,False):'both'}[h==g,c==d]
                p,q,r,left = crossing(raw[0],name,incoming)
                x,y,z,right = crossing(raw[1],name,incoming)
                pred = [*left,*right]
                out = [np.max(abs(l-a)),np.max(abs(left[0]-right[1])),p,q,x,y,max(r,z)]
                for image in pred:
                    out.extend(measures(source,image)[:2])
                np.testing.assert_allclose(nums,out,rtol=0,atol=2e-14,err_msg=str(key))
                for j in (0,1,2,3,4,5):
                    assert (nums[j] <= 1e-12) == (out[j] <= 1e-12)
                for j in (2,4):
                    # A zero determinant over this entire field has an exact
                    # explanation: one vector vanishes or both are identical.
                    if nums[j] == 0:
                        stream = BytesIO(raw[(j-2)//2])
                        u,v = (read(stream,name,incoming) for _ in range(2))
                        assert np.all((u==v).all(axis=1) | (v==0).all(axis=1) | (u==0).all(axis=1))
                    else:
                        assert out[j] > 1e-12
                def sign(value):
                    return 0 if abs(value)<=1e-12 else (1 if value>0 else -1)
                for i,j in ((3,0),(1,0),(3,2),(2,0),(3,1)):
                    for offset in (7,8):
                        k, h = offset+2*i, offset+2*j
                        assert sign(out[k]-out[h]) == sign(nums[k]-nums[h])
                count += 1
    assert not lookup
    return count


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    from trace import inputs
    assert audit((ROOT/'decoder.txt').read_text().splitlines(), inputs()) == 162
    print('PASS 162 paired payloads, 648 reconstructions and all error signs')
