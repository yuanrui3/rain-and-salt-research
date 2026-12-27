"""Numerical maxima, independent corner replay and packer witnesses."""
from fractions import Fraction
from math import floor,ceil
from pathlib import Path
import numpy as np
from patch_shade import study


def smooth(t):
    return 3*t**2-2*t**3


def maximum(w,b):
    l,h = 0.,1-w
    def fun(t):
        return smooth(t+w)-(1-b)*smooth(t)
    for _ in range(90):
        a,c = (2*l+h)/3,(l+2*h)/3
        if fun(a)>fun(c):
            h = c
        else:
            l = a
    return fun((l+h)/2)


def replay(d,r,side):
    a = np.clip(2*np.arange(d+1)+side,0,2*d)
    b = np.clip(2*np.arange(r+1)+side,0,2*r)
    depth = a/(2*d)
    c = 255*smooth(np.minimum(1,1.28*depth))[:,None]
    f = 216.75*np.outer(smooth(depth),b/(2*r))
    for tag,v in enumerate((c,f)):
        z = np.floor(v+.5)
        for i,j in np.argwhere(abs(v+.5-np.round(v+.5))<1e-9):
            t = Fraction(int(a[i]),2*d)
            y = (Fraction(867*int(b[j]),8*r)*smooth(t) if tag else
                 255*smooth(min(1,t*Fraction(32,25))))
            z[i,j] = ceil(y-Fraction(1,2)) if side==1 else floor(y+Fraction(1,2))
        yield z


def witness(d,r,m,n,sign,k,value):
    base = np.array([m/d,n/r])
    target = np.clip(base+sign*np.array([.5/d,.5/r]),0,1)
    # Move strictly inside both intervals, including zero and saturated cells.
    x = target*(1-1e-7)+1e-7*(.8*base+.2*np.array([(m+.5)/(d+1),(n+.5)/(r+1)]))
    assert ((x>0)&(x<1)).all()
    assert np.all(abs(x*[d,r]-[m,n])<.5)
    z = np.stack([base,x])
    z[:,0] *= -1.6
    if m==0:
        z[0,1] = 0
    pair = study.SURFACE.packed(z).astype(int)[:,2*k]
    assert (pair[1]-pair[0])*sign==value>1


def check():
    rows = iter(Path(__file__).with_name('patch-pair.txt').read_text().splitlines())
    for p in range(6,11):
        for q in range(6,11):
            d,r = 2**p-1,2**q-1
            fields = next(rows).split()
            assert fields[:2]==[str(p),str(q)]
            bounds = [255*maximum(.64/d,0),216.75*maximum(.5/d,.5/r),
                      216.75*(.75/d+.5/r)]
            np.testing.assert_allclose(list(map(float,fields[2:5])),bounds,atol=1e-9,rtol=0)
            errors = [max((a-b).max(),(c-a).max()) for a,b,c in
                      zip(replay(d,r,0),replay(d,r,-1),replay(d,r,1))]
            assert errors==list(map(int,fields[5:7]))
            assert all(v<=ceil(b) for v,b in zip(errors,bounds))
            if max(errors)>1:
                witness(d,r,*map(int,fields[7:]))
            else:
                assert fields[7:]==['-']
    assert not list(rows)


if __name__=='__main__':
    check()
