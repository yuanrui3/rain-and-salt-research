"""Synthetic budgets, signed loss checks and outer-only ambiguity."""
import numpy as np

import rate_comparison as study
from audit_rates import interval
from trace_sensitivity import same


def roughness(error):
    # One distinct nonzero state in each quartet. The true zero residual
    # and both maximal residuals are allowed. Each trace has equal weight.
    z = np.array([[[0.,1.,0.,0.]]])
    r = np.tile((.09+.42*z)[...,None],(8,1,1,1))
    p = r.copy()
    p[:,:,1,0] += error
    result = study.measure(r,p,r,z)
    reverse = study.measure(r,r,p,z)
    start,outer,inner,k,kind,upper,hkind,status = result
    same(start,error**2)
    radius = 2*error*.16*(.9+.612)*np.arange(9)/8
    same(outer,[error**2-radius,error**2+radius])
    same(inner,outer)
    same(reverse[1],-outer[::-1])
    assert reverse[3:] == result[3:] and k == upper and kind == hkind
    return k,kind,status


def normal():
    # Two independently generated phases, both containing exact duplicates.
    z = np.array([[[0.,.1,.7,.1],[1.,.3,.7,.3]],
                  [[.2,0.,.2,.8],[0.,.2,.8,1.]]])
    def make(a):
        theta = a*np.repeat(z,3,axis=0)
        return np.stack([np.sin(theta),np.zeros_like(theta),np.cos(theta)],axis=-1)
    r,a,b = make(.05),make(.09),make(.01)
    result = study.measure(r,a,b,z)
    reverse = study.measure(r,b,a,z)
    same(result[1],-reverse[1][::-1])
    same(result[2],-reverse[2][::-1])
    assert result[3:] == reverse[3:]
    outer = np.array([[.1,-.05],[.1,.2]])
    inner = np.array([[.1,.02],[.1,.15]])
    assert study.decision(.1,outer,inner) == 'unresolved'
    assert study.decision(-.1,-outer[::-1],-inner[::-1]) == 'unresolved'

    # A loose Euclidean relaxation can cross zero even when no normal
    # rotating less than 0.32 radians can do so.
    z = np.array([[[0.,1.,1.,0.]]])
    up = np.tile([0.,0.,1.],(1,1,4,1))
    tilted = up.copy()
    tilted[0,0,1] = [.6,0.,.8]
    tilted[0,0,2] = [-.6,0.,.8]
    gap,wide,feasible,lower,_,upper,_,status = study.measure(up,tilted,up,z)
    same(gap,.16)
    assert lower == 1 and upper is None and status == 'unresolved'
    assert wide[0,1] < 0 < feasible[0,1]
    assert gap+1.6*(np.cos(.32)-1) > 0


def crosscheck():
    rng = np.random.default_rng(753)
    z = rng.integers(1,10,size=(11,2,2))/10
    for dim in (1,3):
        def surface(speed):
            v = z[:,:,:,None]*np.asarray(speed)
            if dim==1:
                return (.09+v)[...,None]
            return np.stack((np.sin(v),np.zeros_like(v),np.cos(v)),axis=-1)
        ref = surface([.4]*6 if dim == 1 else [.09]*6)
        a = surface(rng.uniform(0,.7,6))
        b = surface(rng.uniform(0,.7,6))
        actual,lo,hi = interval(z,ref,a,b)
        def pack(v):
            return v.transpose(3,0,1,2,4).reshape(6,11,4,dim)
        start,outer,*_ = study.measure(pack(ref),pack(a),pack(b),z.reshape(1,11,4))
        same([start,outer[0,1],outer[1,1]],[actual.mean(),actual.mean()+min(lo-actual)/6,
                                          actual.mean()+max(hi-actual)/6])


def run():
    assert roughness(0.) == (0,'tie','tie')
    assert roughness(.12096) == (2,'tie','certified')
    assert roughness(.06048) == (1,'tie','tie')
    assert roughness(.04) == (1,'cross','reversal')
    assert roughness(.485) == (None,'unavailable','certified')
    normal()
    crosscheck()
    try:
        study.verify_previous('phase 2 0 4 5','phase 2 0 5 4')
    except AssertionError:
        pass
    else:
        raise AssertionError('changed phase count was ignored')
    print('PASS exact scalar paths, all decisions, reversed losses and prior mismatch')


if __name__ == '__main__':
    run()
