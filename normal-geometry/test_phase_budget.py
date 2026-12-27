"""Explicit threshold lookup and covariance replay."""
from math import sqrt
import numpy as np
from score import observations
from phase_budget import study, nearest, SIZES


def cov(x):
    f = np.mod(x,1)
    v = 0.
    for i,s in enumerate((1,-1,-1,1)):
        for j,t in enumerate((1,-1,-1,1)):
            a,b = f[:,i],f[:,j]
            v += s*t*(np.minimum(a,b)-a*b).sum()/2624
    return v*10/(9*255**2)


def check():
    for m in SIZES:
        cuts = (np.arange(m)+.5)/m
        for direction in (-1,0,1):
            values = np.nextafter(cuts,direction+cuts)
            observed = (cuts[None,:]<values[:,None]).sum(axis=1)/m
            assert np.array_equal(observed,nearest(values,m))
    for arm,kind,a,b in observations():
        r,table,n = study(a)
        x,y,z = np.moveaxis(b,-1,0)
        h = np.sqrt(.75)*y
        u = 255*np.stack([z+x,z-.5*x+h,z-.5*x-h],axis=-1)/sqrt(2)
        truth = b[:,0]+b[:,3]-b[:,1]-b[:,2]
        base = np.sum(truth**2)/2624
        noise = cov(u)
        assert next(j for j in range(1,n+1) if sqrt(base+noise/j)<=1.1*sqrt(base))==n
        for m,row in zip(SIZES,table,strict=True):
            cuts = (np.arange(m)+.5)/m
            data = np.floor(u)+np.searchsorted(cuts,u%1,side='left')/m
            p,q,t = np.moveaxis((data[:,0]+data[:,3]-data[:,1]-data[:,2])/255,-1,0)
            # Inverse Gram has diagonal 10/9 and off-diagonal -2/9.
            fixed = (10*(p*p+q*q+t*t)-4*(p*q+p*t+q*t)).mean()/9
            expected = np.sqrt([fixed,base+cov(u*m)/m**2,base+noise/m])
            np.testing.assert_allclose(row,expected,atol=1e-12,rtol=0)
    print('PASS grid boundaries, measured response grids and covariance checks')


if __name__=='__main__':
    check()
