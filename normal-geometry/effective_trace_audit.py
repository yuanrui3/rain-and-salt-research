"""Independent gate comparison from directly packed representative trajectories."""
import numpy as np
from state_replay import support
from trace_capacity_audit import packed


def lookup():
    # Equal support values share a rank. A zero product erases both inputs.
    s = np.array([support(j) for j in range(256)])
    t = np.clip((100*np.arange(256)-1020)/22950,0.,1.)
    np.testing.assert_allclose(s,3*t*t-2*t*t*t,rtol=0,atol=1e-14)
    _,rank = np.unique(s,return_inverse=True)
    f = np.arange(256)
    return np.where(s[:,None]*f>0,rank[:,None]*256+f,0).ravel()


def scan(reps,table,packer=packed):
    reached = np.zeros(65536,dtype=bool)
    flags = []
    prior = start = None
    for i in range(0,len(reps),128):
        raw = packer(reps[i:i+128]).astype(np.int32)
        words = raw[...,0]*256+raw[...,1]
        reached[words] = True
        labels = table[words]
        if prior is None:
            start = raw[0]
        else:
            labels = np.concatenate((prior[None,:],labels))
        assert np.all(labels[1:]<=labels[:-1])
        flags.extend(np.any(labels[1:]!=labels[:-1],axis=1))
        prior = labels[-1]
    return flags,{divmod(int(w),256) for w in np.flatnonzero(reached)},start,raw[-1]


def audit(limit,groups,table,flags,reached,initial,final):
    mids = np.array([float((l+r)/2) for l,r in zip(
        [0]+[g[1] for g in groups],[g[0] for g in groups]+[limit[0]],strict=True)])
    assert np.all(np.diff(mids)>0)
    other,seen,start,end = scan(mids,table)
    assert seen==reached and other==flags
    np.testing.assert_array_equal(initial,start)
    np.testing.assert_array_equal(final,end)
    np.testing.assert_array_equal(end,packed(np.array([float(limit[1])]))[0])
