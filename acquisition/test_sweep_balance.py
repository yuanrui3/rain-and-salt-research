"""Two-dimensional reconstruction and direct 64-channel comparison."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
from pathlib import Path
import numpy as np
import sweep_balance as sb
import study


def geometric(values):
    a,b,m,f,r = map(float,values)
    u = (4*m*m-a*a-b*b)/(2*a)
    # The vector lengths are RMS, so work in norm-scaled coordinates.
    return np.array([a,0.]),np.array([u,np.sqrt((b-u)*(b+u))]),min(f,r)


def direct(mode):
    z = study.observations()
    model = study.load_model()
    data = np.array([study.evaluate(study.UV,.85*v,0,1,model,mode) for v in z.flat])
    image = study.shade(data.reshape(*z.shape,16,4))
    assert image.shape==(3,5,2,16,4)
    a = image[:,:,0]-image[:,:,1]
    target = a[1,0]-a[0,0]
    def error(rev1,rev4):
        out = []
        for j in range(4):
            one = 4-j if rev1 else j+1
            four = 4-j if rev4 else j+1
            out.extend(a[1,four,:,j]-a[0,one,:,j]-target[:,j])
        return np.asarray(out)/8
    return error(False,True),error(True,False),min(np.linalg.norm(error(k,k)) for k in (True,False))


def score(x,y,ref):
    def length(w):
        return np.linalg.norm(w*x+(1-w)*y)
    def radius(t):
        lo,hi = 0.,.5
        for _ in range(58):
            mid = (lo+hi)/2
            if max(length(.5-mid),length(.5+mid))>t:
                hi = mid
            else:
                lo = mid
        return lo
    v = x-y
    w = -np.dot(y,v)/np.dot(v,v)
    assert 0<w<1
    return w,length(w),radius(ref),radius(2*length(.5)),length(.45),length(.55)


def positive_controls():
    # Exercise the actual scoring path on constructed signed responses.
    from unittest.mock import patch
    from math import sqrt
    for tiny in (False,True):
        image = np.zeros((3,5,2,16,4))
        if tiny:
            g = study.EPS*np.array([1.,-2.,0.,4.])
            a = b = np.zeros(4)
            reverse = study.EPS*np.array([-4.,1.,0.,-3.])
        else:
            g = np.array([1.,-2.,3.,-4.])
            a,b = np.array([7.,11.,13.,17.]),np.array([23.,29.,31.,37.])
            reverse = a-g
        image[1,0,0] = g
        # Tag unused lamp/time entries so a frame-index error cannot hide.
        image[:2,1:,0] = -400
        for j in range(4):
            image[0,1+j,0,:,j] = a[j]
            image[0,4-j,0,:,j] = b[j]
            image[1,4-j,0,:,j] = reverse[j]
            image[1,1+j,0,:,j] = b[j]+3*g[j]+2
        output = StringIO()
        with patch.object(study,'shade',return_value=image),redirect_stdout(output):
            study.score('reference',study.observations())
        rows = {s.split()[0]:s.split() for s in output.getvalue().splitlines()}
        r = rows['oneF-fourR']
        if tiny:
            assert (int(r[6]),int(r[8]))==(16,48)
        else:
            assert (int(r[6]),int(r[8]))==(64,0)
            assert float(r[2])==float(rows['simultaneous'][2])
            assert abs(float(r[4])-2*sqrt(7.5))<1e-12
            assert float(rows['cross-mean'][4])==1


def test():
    positive_controls()
    for mode,values in sb.archive():
        box = sb.bounds(values)
        def inside(actual):
            for k,(value,(_,lo,hi)) in enumerate(zip(actual,box,strict=True)):
                assert float(lo)-2e-15<=value<=float(hi)+2e-15,(mode,k,value,lo,hi)
        inside(score(*direct(mode)))
        np.testing.assert_allclose(score(*geometric(values)),[float(v) for v,_,_ in box],rtol=0,atol=2e-14)
        for signs in product((-1,1),repeat=5):
            vals = [v+i*sb.EPS for i,v in zip(signs,values)]
            inside(score(*geometric(vals)))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    test()
    buf = StringIO()
    with redirect_stdout(buf):
        sb.report()
    print(buf.getvalue(),end='')
    assert buf.getvalue() in Path(__file__).with_name('SweepBalance.md').read_text()
