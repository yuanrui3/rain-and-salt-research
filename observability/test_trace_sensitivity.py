"""Test trace completion against small direct enumeration and scalar cap geometry."""
from itertools import combinations, product
import numpy as np
from hidden import support
import trace_sensitivity as m


def scalar_bounds(z, ref, a, b, repeated):
    # Separate loop per site. Use the actual four branches, Python float keys,
    # and cap witnesses from the analytic one-site calculation.
    def interaction(v):
        return v[1]+v[2]-v[0]-v[3]
    out = []
    for i,row in enumerate(ref):
        f = i*len(z)//len(ref)
        weights,values = {},{}
        for t in range(len(row)):
            impact = 2*(interaction(b[i,t])-interaction(a[i,t]))
            for k in range(4):
                key = float(z[f,t,k]) if repeated else (t,k)
                weights[key] = weights.get(key,0)+(impact if k in (1,2) else -impact)
                values[key] = row[t,k]
        extremes = []
        for d in (-1,1):
            delta = 0.
            for key,c in weights.items():
                best = support(c*d,0)[0] if len(c)==3 else max(0.,d*c[0])
                delta += d*best - c@values[key]
            extremes.append(delta/len(row))
        out.append(extremes)
    return np.array(out).T


def complete_loss(a,v):
    e = a-v
    signed = e[:,:,2]+e[:,:,1]-e[:,:,3]-e[:,:,0]
    return np.sum(signed*signed,axis=-1).mean()


def exhaustive(shared):
    # Two sites, one night. An arbitrary allowed scalar completion is a box.
    # The linear difference attains its extremes at vertices.
    z = np.array([[[0.,.25,0.,.75]]])
    ref = np.stack([z[0],1-z[0]])[...,None]
    a = np.array([[[0.,.75,.5,1.]],[[.1,.3,.6,.2]]])[...,None]
    b = np.zeros_like(a)
    result,_ = m.measure(ref,a,b,z,shared)
    for k in (1,2):
        scores = []
        for selected in combinations(range(2),k):
            for choices in product((0,1),repeat=(3 if shared else 4)*k):
                x = np.array(choices).reshape(k,-1)
                truth = ref.copy()
                truth[list(selected),0,:,0] = x[:,[0,1,0,2]] if shared else x
                scores.append(complete_loss(a,truth)-complete_loss(b,truth))
        m.same(result[1+2*k:3+2*k],[min(scores),max(scores)])


def known_crossing():
    # Construct two full layouts. Each site has the same interaction error.
    # With no equality constraints a lost site can shift the loss by 8 times
    # its original contribution. The first 32 of 256 sites produce a tie.
    z = np.zeros((4,128,4))
    for dim in (1,3):
        ref = np.zeros((512,2,2,64,4))
        ref[...,2] = 1.
        a = ref.copy()
        if dim == 3:
            a[:,0,0,:,:3] = (-.5,0,np.sqrt(.75))
            a[:,1,0,:,:3] = (.5,0,np.sqrt(.75))
            cols,base = slice(3),1.
        else:
            a[:,0,1,:,3] = .5
            cols,base = slice(3,4),.25
        truth = m.pack(ref)[...,cols]
        candidate = m.pack(a)[...,cols]
        independent,_ = m.measure(truth,candidate,truth,z,False)
        same,_ = m.measure(truth,candidate,truth,z,True)
        assert independent[7:] == (32,'tie') and same[7:] == (None,'unavailable')
        m.same(independent[:7],base*np.array([1,0,1,1-8/256,1+8/256,-7,9]))
        m.same(same[:7],base*np.array([1,0,1,1,1,1,1]))


def run():
    rng = np.random.default_rng(137)
    z = np.array([[[0.,0.,.3,.7],[.7,.3,0.,.3]],
                  [[.25,.5,.75,1.],[.25,.25,.75,.5]]])
    def unit(x):
        x[...,2] = np.abs(x[...,2])
        return x/np.linalg.norm(x,axis=-1,keepdims=True)
    for dim in (1,3):
        shape = (6,2,4,dim)
        a,b = rng.random((2,)+shape)
        v = rng.random((6,5,dim))
        ref = np.empty(shape)
        for i in range(6):
            inv = np.unique(z[i//3].ravel(),return_inverse=True)[1]
            ref[i] = v[i,inv].reshape(2,4,dim)
        if dim == 3:
            ref,a,b = map(unit,(ref,a,b))
        for repeated in (False,True):
            result, change = m.measure(ref,a,b,z,repeated)
            m.same(change,scalar_bounds(z,ref,a,b,repeated))
            for d in (0,1):
                ids,curve = m.order(change[d]*(2*d-1))
                for k in range(7):
                    expected = max(sum(change[d,j]*(2*d-1) for j in js)
                                   for js in combinations(range(6),k))
                    m.same(curve[k],expected)
            swapped,_ = m.measure(ref,b,a,z,repeated)
            assert result[7:] == swapped[7:]
            m.same(result[2:7],-np.array(swapped[:7])[[2,4,3,6,5]])
            tied,_ = m.measure(ref,a,a,z,repeated)
            assert tied[7:] == (0,'tie')
    for shared in (False,True):
        exhaustive(shared)
    # Every reference interaction must vanish under this equality constraint.
    flat = np.zeros((1,1,4,1))
    other = flat.copy()
    other[0,0,1,0] = .5
    linked,_ = m.measure(flat,other,flat,flat[...,0],True)
    free,_ = m.measure(flat,other,flat,flat[...,0],False)
    assert linked[7:] == (None,'unavailable') and free[7:] == (1,'reversal')
    for bad in (other,np.full_like(other,-.5),np.full_like(other,np.nan)):
        try:
            m.measure(bad,other,flat,flat[...,0],True)
        except AssertionError:
            continue
        raise AssertionError('invalid reference accepted')
    known_crossing()
    print('PASS scalar vertices, unit caps, repeated inputs, budgets and two 32-trace ties')


if __name__ == '__main__':
    run()
