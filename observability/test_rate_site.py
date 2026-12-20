"""Invented one-site repeated observations, including a state at the anchor."""
from itertools import product
import numpy as np

from rate import primitive
from rate_site import site
from trace_sensitivity import extreme, same


def previous(f,c,y):
    ids = np.unique(f,return_inverse=True)[1]
    args = (c.reshape(1,1,len(f),-1), y.reshape(1,1,len(f),-1), ids)
    return np.array([extreme(*args,d)[0][0] for d in (-1,1)])


def run():
    f = np.array([.7,.1,.1,.2,1.,.7,0.,.45])
    rng = np.random.default_rng(95)
    for dim in (1,3):
        if dim == 1:
            y = (.09+.4*f)[:,None]
        else:
            y = np.column_stack((np.sin(.1*f),np.zeros(len(f)),np.cos(.1*f)))
        for trial in range(20):
            c = rng.normal(size=y.shape)
            c -= c.mean(axis=0)
            p = previous(f,c,y)
            outer,inner,w = site(f,c,y,p)
            assert p[0]-1e-12 <= outer[0] <= inner[0]+1e-12
            assert p[1]+1e-12 >= outer[1] >= inner[1]-1e-12
            same(w[:,1],w[:,2])
            same(w[:,0],w[:,5])
            for j in range(2):
                same((w[j]*c).sum()-(y*c).sum(),inner[j])
            if dim == 1:
                x,ids = np.unique(f,return_inverse=True)
                scores = []
                for signs in product((-1,1),repeat=len(x)-1):
                    values = .09+.42*x+np.r_[0,np.cumsum(signs*np.diff(primitive(x,1)))]
                    scores.append(np.sum(c[:,0]*(values[ids]-y[:,0])))
                same(outer,[min(scores),max(scores)])
            # Remove the anchor observation. Insertion must retain the anchor.
            mask = f>0
            new = site(f[mask],c[mask],y[mask],previous(f[mask],c[mask],y[mask]))
            same(new[0],outer)
            same(new[1],inner)
        invalid = y.copy()
        invalid[1] = invalid[0]
        try:
            site(f,c,invalid,p)
        except AssertionError:
            pass
        else:
            raise AssertionError('inconsistent duplicates accepted')
    print('PASS 40 one-site cases with and without the anchor and 640 scalar paths')


if __name__ == '__main__':
    run()
