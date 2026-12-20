"""Constructed fixtures only. No archived predictions or model fits."""
from math import sqrt
import numpy as np
from mask_scores import mask, counts, scores, attribution, validate, verdict


def reject(f):
    try:
        f()
    except ValueError:
        return
    raise AssertionError('accepted a faulty comparison')


def test():
    edge = mask(np.array([0,10,11,239,240,255],np.uint8))
    assert edge[0]==edge[1]==0 and 0<edge[2]<edge[3]<1 and edge[4]==edge[5]==1
    ref = np.array([[0,255,0,255],[0,0,0,0]],np.uint8)
    pred = np.array([[10,240,11,10],[0,0,255,0]],np.uint8)
    assert counts(pred,ref)==(5,3,2,1,3)
    assert counts(ref,ref)==(0,0,0,0,0)
    validate(mask(pred),pred)
    reject(lambda:validate(mask(ref),pred))
    reject(lambda:counts(pred,pred))
    reject(lambda:mask(pred.astype(float)))
    # Linear toy response with a positive mask but no frost on the first pair.
    x = np.zeros((2,4,2,1))
    x[1,2,0,0] = 1
    r,p = (x*mask(c)[:,:,None,None] for c in (ref,pred))
    t = np.zeros_like(x)
    sr,dr = scores(r,t)
    sp,dp = scores(p,t)
    assert sr==(0,0,0) and sp==(.5,1/8,1/16)
    assert attribution(dr,dp)==(.25,0)
    assert attribution(dp,dp)==(0,0)
    assert attribution(dp,dr)==(.25,-.5)
    # One single active site may not stand in for the full area.
    assert scores(p[:,:,[0]],t[:,:,[0]])[0][0] != sp[0]
    reject(lambda:scores(p[:,:,[0]],t))
    reject(lambda:scores(p,p))
    reject(lambda:attribution(dr,dp[:,:1]))
    s,d = scores(p[:,[1,0,3,2]],t)
    assert s==sp and np.array_equal(d,-dp)
    v,_ = scores(np.repeat(p,3,axis=-1),np.repeat(t,3,axis=-1))
    np.testing.assert_allclose(v,np.multiply(sp,sqrt(3)),rtol=0,atol=1e-15)
    assert list(map(verdict,(-2e-9,-1e-9,0,1e-9,2e-9))) == [
        'reverse','tie','tie','tie','increase']
    print('PASS saturation, dry reference, orientation, cancellation and mask faults')


if __name__=='__main__':
    test()
