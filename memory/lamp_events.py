"""Signed, piecewise sinusoidal squares on the closed front arc."""
import numpy as np
from arc import SIGNS

H = np.pi/2


def events(a,b):
    roots = (np.arctan2(-b,a)+H)%np.pi-H
    edge = np.full_like(roots[:,:1],H)
    t = np.hstack((-edge,np.sort(roots,axis=1),edge))
    m = ((t[:,1:]+t[:,:-1])/2)[:,:,None]
    active = (np.sin(m)*a[:,None,:]+np.cos(m)*b[:,None,:]>0)*SIGNS
    x = (active*a[:,None,:]).sum(-1)
    y = (active*b[:,None,:]).sum(-1)
    c = np.stack(((x*x+y*y)/2,(y*y-x*x)/2,x*y),axis=-1)
    return t.ravel(),np.diff(c,axis=1,prepend=0.,append=0.).reshape(-1,3)


def sweep(u,o):
    ends,updates = zip(events(*u),events(*o))
    t = np.concatenate(ends)
    changes = np.vstack((updates[0],-updates[1]))/len(u[0])
    order = t.argsort(kind='stable')
    t = t[order]
    ix = np.r_[0,np.flatnonzero(np.diff(t)>0)+1]
    t = t[ix]
    cumulative = np.add.reduceat(changes[order],ix,axis=0).cumsum(axis=0)
    assert abs(cumulative[-1]).max()<1e-12
    c,a,b = cumulative[:-1].T
    l,r = t[:-1],t[1:]
    def value(x):
        return c+a*np.cos(2*x)+b*np.sin(2*x)
    points = (l,r,np.clip(np.arctan2(-b,-a)/2,l,r))
    def best(p):
        y = value(p)
        j = y.argmin()
        return y[j],p[j]
    low,angle = min(map(best,points))
    total = c*(r-l)+a*(np.sin(2*r)-np.sin(2*l))/2+b*(np.cos(2*l)-np.cos(2*r))/2
    def at(x):
        j = np.clip(np.searchsorted(t,x,side='right')-1,0,len(c)-1)
        return c[j]+a[j]*np.cos(2*x)+b[j]*np.sin(2*x)
    return low,angle,total.sum()/np.pi,at
