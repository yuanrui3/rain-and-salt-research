"""Angular mean of a squared signed sum of four rectified sinusoids."""
import numpy as np

SIGNS = np.array([1.,-1.,-1.,1.])


def integral(a,b):
    a,b = np.broadcast_arrays(a,b)
    assert a.shape[-1]==4
    h = np.pi/2
    roots = (np.arctan2(-b,a)+h)%np.pi-h
    edge = np.full_like(roots[...,:1],h)
    points = np.concatenate((-edge,np.sort(roots,axis=-1),edge),axis=-1)
    total = np.zeros_like(a[...,0],dtype=float)
    for i in range(5):
        l,r = points[...,i],points[...,i+1]
        mid = ((l+r)/2)[...,None]
        weights = (a*np.sin(mid)+b*np.cos(mid)>0)*SIGNS
        x,y = (a*weights).sum(-1),(b*weights).sum(-1)
        total += (x*x+y*y)*(r-l)/2+(y*y-x*x)*(np.sin(2*r)-np.sin(2*l))/4
        total += x*y*(np.cos(2*l)-np.cos(2*r))/2
    return total/np.pi
