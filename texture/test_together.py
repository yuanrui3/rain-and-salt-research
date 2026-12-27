"""Constructed checks of simultaneous lighting. No archive is required."""
import numpy as np
from defrost_light import directions, radicals
from together import multiplier, category, interval
from fractions import Fraction as F


def test():
    lo,hi = multiplier()
    assert hi-lo<F(1,10**24)
    assert category((-F(1,10**12),F(1,10**12)))=='tie'
    assert category((F(0),F(2,10**12)))=='uncertain'
    assert interval('1.00e-3')==(F(995,10**6),F(1005,10**6))
    rng = np.random.default_rng(435)
    normals = rng.uniform(-.1,.1,(48,2,2,3))
    normals[...,2] = 1
    normals /= np.linalg.norm(normals,axis=-1,keepdims=True)
    for lamps in (directions(),radicals()):
        response = normals@lamps.T
        assert response.min()>0
        e = np.diff(response,axis=2)[:,0,0]-np.diff(response,axis=2)[:,1,0]
        simultaneous = np.mean(np.mean(e,axis=1)**2)
        direct = np.mean(response.clip(min=0),axis=-1)
        diff = (direct[:,0,1]-direct[:,0,0])-(direct[:,1,1]-direct[:,1,0])
        np.testing.assert_allclose(np.mean(diff**2),simultaneous,atol=1e-17,rtol=0)
        np.testing.assert_allclose(float(lo)*np.mean(e[:,0]**2),simultaneous,atol=1e-17,rtol=0)
        np.testing.assert_allclose(np.mean(e*e)-simultaneous,np.mean(e.var(axis=1)),atol=1e-17,rtol=0)
        # One action turns a vertical normal horizontal. Ignoring clipping fails.
        pair = np.array([[0.,0.,1.],[1.,0.,0.]])@lamps.T
        assert pair.min()<0
        loss = np.diff(pair.clip(min=0).mean(axis=1))[0]**2
        assert abs(loss-float(lo))>.01
    print('PASS 48 invented action comparisons, two lamp constructions and clipping control')


if __name__=='__main__':
    test()
