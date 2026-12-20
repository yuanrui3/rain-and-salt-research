"""Score global offsets from precomputed lower and upper code responses."""
import numpy as np
from test_offsets import intervals,SCALE

TIE = 1.e-9


def sign(d):
    return (d>TIE).astype(int)-(d<-TIE).astype(int)


def direct(codes,material):
    # Axes are fit, pair, history by schedule, site and channel.
    def contrast(x):
        return (x[:,:,2]-x[:,:,3])-(x[:,:,0]-x[:,:,1])
    v = contrast(material)
    return np.stack([(contrast(codes)/255.)**2,np.mean(v[...,3]**2,axis=2),
                     np.mean(np.sum(v[...,:3]**2,axis=3),axis=2)],axis=-1)


def gather(scaled,banks,idx,u):
    level = (scaled+u)//SCALE
    select = level-scaled//SCALE
    return level,banks[idx,select]


def scan(inputs,banks,omitted):
    assert inputs.ndim==3 and inputs.shape[::2]==(2,4)
    pairs = inputs.shape[1]
    assert 0<=omitted<pairs
    n = inputs.size
    scaled = inputs.reshape(-1)
    idx = np.arange(n)
    assert banks.shape==(n,2,16,4)
    keep = np.arange(pairs)!=omitted
    running = np.zeros((2*pairs,3))
    moment = np.zeros((2,pairs),dtype=np.int64)
    for start,end,values,changed in intervals(scaled.tolist()):
        code = np.array(values).reshape(inputs.shape)
        left,material = gather(scaled,banks,idx,start)
        np.testing.assert_array_equal(left,code.ravel())
        np.testing.assert_array_equal((2*scaled+start+end)//(2*SCALE),left)
        measure = direct(code,material.reshape(2,pairs,4,16,4))
        # Independent contractions, updating only pairs containing an event.
        which = np.unique(np.asarray(changed)//4)
        j = which[:,None]*4+np.arange(4)
        c = code.reshape(-1,4)[which]
        signal = banks[j,c-scaled[j]//SCALE]
        weights = np.array([-1,1,1,-1])
        effect = np.einsum('ijkl,j->ikl',signal,weights)
        running[which] = np.column_stack([((c@weights)/255.)**2,
                                           np.sum(effect[...,3]**2,axis=1)/16,
                                           np.sum(effect[...,:3]**2,axis=(1,2))/16])
        delta = (code[:,:,2]-code[:,:,0])-(code[:,:,3]-code[:,:,1])
        moment += (end-start)*delta**2
        def score(x):
            return np.sqrt(np.stack([x.mean(axis=1),x[:,keep].mean(axis=1)]))
        a,b = score(measure),score(running.reshape(2,pairs,3))
        np.testing.assert_allclose(a,b,rtol=0,atol=1.e-12)
        np.testing.assert_array_equal(sign(a[:,1]-a[:,0]),sign(b[:,1]-b[:,0]))
        yield start,end,a,moment.copy()
