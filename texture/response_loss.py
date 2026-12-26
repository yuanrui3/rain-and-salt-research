"""Four endpoints ordered by weather history, then parked and idling action."""
import numpy as np


def matched(p,t):
    p,t = np.asarray(p,float),np.asarray(t,float)
    if (p.shape!=t.shape or p.ndim!=4 or p.shape[-2]!=4 or p.shape[-1] not in (1,3)
            or not p.size or not np.isfinite(p).all() or not np.isfinite(t).all()):
        raise ValueError('Expected finite matched night by site by four by channel arrays')
    return p,t


def measure(p,t):
    p,t = matched(p,t)
    def change(a):
        return a[:,:,1::2,:]-a[:,:,::2,:]
    def energy(a):
        return np.mean(np.sum(a*a,axis=-1))
    response = change(p)-change(t)
    x,y = response[:,:,0,:],response[:,:,1,:]
    return np.array([energy(p-t),energy(x-y),energy(x),energy(y),energy(response),energy((x+y)/2)])


def expanded(p,t):
    p,t = matched(p,t)
    v = (p-t).transpose(2,0,1,3).reshape(4,-1)
    gram = (v@v.T)/(p.shape[0]*p.shape[1])
    def quadratic(row):
        x = np.array(row)
        return x@gram@x
    first = quadratic((-1,1,0,0))
    second = quadratic((0,0,-1,1))
    common = quadratic((-1,1,-1,1))/4
    interaction = quadratic((-1,1,1,-1))
    return np.array([np.trace(gram)/4,interaction,first,second,common+interaction/4,common])


def verify(x,y):
    for z in (x,y):
        assert z.shape==(6,) and np.isfinite(z).all() and min(z)>=-1e-12
        E,I,left,right,A,S = z
        assert I/4-1e-12<=A<=4*E+1e-12
        assert abs(A-S-I/4)<=1e-12 and abs(A-(left+right)/2)<=1e-12
    np.testing.assert_allclose(x,y,rtol=0,atol=1e-12)
