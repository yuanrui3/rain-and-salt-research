"""Directly evaluate both heat trajectories in batches, independent of swept IDs."""
from decimal import Decimal as D,localcontext
import numpy as np


def precise(h,k):
    def evaluate(precision):
        with localcontext() as ctx:
            ctx.prec = precision
            a,b = D(5243)/8500,D(41652)/104650
            x = D(h.numerator)/D(h.denominator)
            u = max(D(0),D(k)/360-(1+b*x/a).ln()/b)
            def smooth(z):
                y = min(z,1)
                return y*y*(3-2*y)
            frost = D('.68')*(1-(-D('.23')*u).exp())*smooth(a*u/D('1.6'))
            raw = [255*smooth(a*u/D('1.25')),255*frost]
            assert all(abs(v-int(v)-D('.5'))>D('1e-40') for v in raw)
            return [int(v+D('.5')) for v in raw]
    out = evaluate(65)
    assert out==evaluate(90)
    return out


def direct(heats):
    a = (20+33-.57)*3.6/306
    b = (11+.57)*3.6/(4186*.025)
    t = np.log1p(np.asarray(heats,float)*b/a)/b
    age = np.maximum(0,np.arange(721)[None,:]/360-t[:,None])
    def smooth(x):
        y = np.minimum(1.,x)
        return (3-2*y)*y*y
    raw = 255*np.stack([smooth(a*age/1.25),
                         -.68*np.expm1(-.23*age)*smooth(a*age/1.6)],axis=-1)
    values = np.floor(raw+.5).astype(np.int32)
    close = np.min(abs(raw-np.floor(raw)-.5),axis=-1)<1e-10
    for i,k in zip(*np.where(close)):
        values[i,k] = precise(heats[i],int(k))
    return values[...,0]*256+values[...,1]


def audit(heats,centers,rows,lookup):
    seen = np.zeros(65536,dtype=bool)
    assert len(heats)==len(centers)==len(rows)
    for start in range(0,len(rows),128):
        selection = slice(start,start+128)
        x,y = direct(heats[selection]),direct(centers[selection])
        seen[x] = seen[y] = True
        for m,(u,v) in enumerate(zip(x,y,strict=True)):
            _,_,raw,grouped = rows[start+m]
            assert raw==set(np.flatnonzero(u!=v))
            assert set(grouped)==set(np.flatnonzero(lookup[u]!=lookup[v]))
            for k,(a,b) in grouped.items():
                assert a==divmod(int(u[k]),256) and b==divmod(int(v[k]),256)
    return {divmod(int(w),256) for w in np.flatnonzero(seen)}
