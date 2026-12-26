"""Vectorized two-target distances and an independent scalar prediction oracle."""
import numpy as np
from math import dist
from cap_mean import orientation,scalar


def distances(gaps,prediction,cap,normal):
    # Shape (changes, sites). Each probability is for the lower-heat target.
    d = np.asarray(gaps,dtype=float)
    p = np.asarray(prediction,dtype=float)
    if d.ndim!=2 or p.shape!=(len(d),):
        raise ValueError('Incompatible prediction dimensions')
    if not np.all((p>=0)&(p<=1)) or not np.all((d>=0)&(d<=(2 if normal else 1))):
        raise ValueError('Invalid distances or probabilities')
    if not 0<=cap<=(2 if normal else 1):
        raise ValueError('Invalid cap')
    p = p[:,None]
    if normal:
        theta = 2*np.arcsin(d/2)
        limit = 2*np.arcsin(cap/2)
        # In the plane of the two targets, start at the first target.
        angle = np.arctan2((1-p)*np.sin(theta),p+(1-p)*np.cos(theta))
        angle = np.where((d==2)&(p==.5),np.pi/2,angle)
        full = theta
    else:
        full = d
        limit = cap
        angle = (1-p)*d
    if np.any(full>2*limit+1e-12):
        raise ArithmeticError('Infeasible shared cap')
    pos = np.maximum(full-limit,np.minimum(limit,angle))
    if normal:
        x,y = 2*np.sin(pos/2),2*np.sin((full-pos)/2)
    else:
        x,y = pos,full-pos
    if np.any(np.maximum(x,y)>cap+1e-12):
        raise ArithmeticError('Cap violated')
    return x,y


def verify_one(a,b,q,cap,normal,x,y):
    if normal:
        center = orientation(a,b,q,cap)
        actual = dist(a,center),dist(b,center)
    else:
        center = scalar(a,b,q,cap)
        actual = abs(a-center),abs(b-center)
    assert abs(actual[0]-x)<=1e-12 and abs(actual[1]-y)<=1e-12


def loss(x,y,true):
    p = np.asarray(true)[:,None]
    return p*x*x+(1-p)*y*y


def batch(gaps,true,codes,cap,normal):
    true = np.asarray(true)
    predictions = {'Midpoint':np.full(len(true),.5),**codes,'Oracle':true,'Free':true}
    out = {}
    for key,q in predictions.items():
        bound = (2 if normal else 1) if key=='Free' else cap
        x,y = distances(gaps,q,bound,normal)
        out[key] = (loss(x,y,true),x,y)
    free = out['Free'][0]
    best = out['Oracle'][0]
    assert np.all(free<=best+1e-14)
    for key,q in predictions.items():
        if key=='Free':
            continue
        delta = out[key][0]-best
        assert np.all(delta>=-1e-14)
        e = np.abs(np.asarray(q)-true)[:,None]
        assert np.all(delta<=2*cap**2*e+1e-14)
        d = np.asarray(gaps)
        c = np.sqrt(np.maximum(0,1-(d/2)**2)) if normal else 1.
        assert np.all(c*delta<=(e*d)**2+1e-14)
    return out
