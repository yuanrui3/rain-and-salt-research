"""Algebraic illumination controls on invented normals only."""
from math import sqrt, cos, sin, pi
import numpy as np


def directions():
    return np.array([(sqrt(2/3)*cos(a), sqrt(2/3)*sin(a), 1/sqrt(3))
                     for a in (0, 2*pi/3, 4*pi/3)])


def check(left,right):
    np.testing.assert_allclose(left,right,atol=2e-14,rtol=0)


def rms(x):
    return np.sqrt(np.mean(np.sum(x*x,axis=-1)))


def contrast(x):
    return (x[1,1]-x[1,0])-(x[0,1]-x[0,0])


def front(x,lamps):
    return np.maximum(0.,x@lamps.T)


def run():
    lights = directions()
    check(lights@lights.T,np.eye(3))
    check(lights.T@lights/3,np.eye(3)/3)
    angle = np.arange(31)*2*np.pi/31
    rng = np.random.default_rng(772)
    data = rng.normal(size=(2,2,31,3))
    data /= np.linalg.norm(data,axis=-1,keepdims=True)
    data[...,:2] *= .55
    data[...,2] = np.sqrt(1-np.sum(data[...,:2]**2,axis=-1))
    data[0,0] = np.array([.5*np.cos(angle),.5*np.sin(angle),
                          np.ones(31)*sqrt(.75)]).T
    assert (data@lights.T>0).all()
    def validate(source,signal):
        for v,measured in ((contrast(source),contrast(signal)),
                           (source[1]-source[0],signal[1]-signal[0])):
            check(measured,v@lights.T)
            check(np.sqrt(np.mean(measured**2)),rms(v)/sqrt(3))
    signal = front(data,lights)
    validate(data,signal)
    def average(x):
        return (x[...,:-2,:]+2*x[...,1:-1,:]+x[...,2:,:])/4
    validate(average(data),average(signal))
    assert abs(rms(contrast(data))-rms(contrast(average(data))))>1e-4
    s = 1/sqrt(3)
    def opposite(t):
        return np.array([-t,0.,sqrt(1-t*t)])
    check(opposite(s)@lights[0],0.)
    assert opposite(s-.001)@lights[0]>0>opposite(s+.001)@lights[0]
    plane = np.array([(sin(t),0.,cos(t)) for t in angle])
    up,down = np.array([[0.,.5,sqrt(.75)],[0.,-.5,sqrt(.75)]])
    check(front(up,plane),front(down,plane))
    check(rms(up-down),1.)
    assert np.linalg.matrix_rank(plane)==2
    # Full span but deliberately different weights along each axis.
    weights = np.array([.5,.3,.2])
    M = (lights.T*weights)@lights
    check(np.linalg.eigvalsh(M),weights[::-1])
    v = contrast(data)
    check(np.sum((v@lights.T)**2*weights,axis=-1),np.sum((v@M)*v,axis=-1))
    assert abs(np.average((v@lights.T)**2,axis=-1,weights=weights).mean()
               -rms(v)**2/3)>1e-6
    # Both errors lie in the unclipped cone. Reweighting lamps reverses rank.
    target = np.array([0.,0.,1.])
    ends = np.array([[.1,0.,sqrt(.99)],[0.,.2,sqrt(.96)]])
    assert (ends@lights.T>0).all()
    shifts = ends-target
    vectors = np.linalg.norm(shifts,axis=1)
    changes = front(ends,lights)-front(target,lights)
    check(np.sqrt((changes**2).mean(axis=1)),vectors/sqrt(3))
    weighted = np.sqrt(np.average(changes**2,axis=1,weights=(.8,.1,.1)))
    assert vectors[0] < vectors[1] and weighted[1] < weighted[0]
    from pathlib import Path
    article = Path(__file__).with_name('DiffuseControl.md').read_text()
    for a,b in (vectors,weighted):
        assert f'{a:.6f} and {b:.6f}' in article
    wild = rng.normal(size=data.shape)
    wild /= np.linalg.norm(wild,axis=-1,keepdims=True)
    a,b = front(wild,lights),front(wild,-lights)
    validate(wild,a-b)
    assert abs(rms(contrast(a))-rms(contrast(wild)))>1e-3
    assert abs(rms(contrast(np.concatenate([a,b],axis=-1)))-rms(contrast(a-b)))>1e-3


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
    print('PASS diffuse frame, both contrasts, area averaging, cone, blind axis and paired signs')
