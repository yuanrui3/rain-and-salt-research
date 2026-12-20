"""Synthetic end-to-end controls for paired scoring. No benchmark inputs."""
import numpy as np
from study import (freeze, decode, score, comparisons, METHODS, X, Y, close,
                   site_terms, gather_terms)
from verify import normals
from test_stream import reject


def run():
    rng = np.random.default_rng(327)
    raw = rng.uniform(-.2,.2,(16,128,128,3))
    raw[...,2] += .5
    raw[0] = (0,0,.09)
    reference = np.concatenate([normals(raw),raw[...,2:]],axis=-1)
    # Alternating controls ensure both bit values at probes regardless of selector.
    masks,blobs = freeze(reference)
    unpacked = decode(masks,blobs,reference[...,:3])
    reject(AssertionError,decode,~masks,blobs,reference[...,:3])
    damaged = {**blobs, 'anchored':blobs['anchored'][:-1]+b'x'}
    reject(AssertionError,decode,masks,damaged,reference[...,:3])
    levels = rng.uniform(size=(6,2,2))
    levels[0] = [[0.,1.],[1.,0.]]
    levels[1] = .25
    target = rng.normal(size=(levels.size,64,4))
    for u,v in ((0,0),(1,3),(3,0),(2,1)):
        pure = []
        for j,key in enumerate(METHODS):
            loss,repair,pred = score(unpacked[key],levels,target,u,v)
            assert repair==(0,0)
            if j<2:
                pure.append(site_terms(pred,target))
                close(loss,pure[-1].mean(axis=0))
            else:
                close(loss,gather_terms(np.array(pure),masks[j-2,Y//4,X//4]))
        bits = np.arange(64)%2==1
        mixed = unpacked['anchored'].copy()
        mixed[:,Y[bits]+v,X[bits]+u] = unpacked['offset'][:,Y[bits]+v,X[bits]+u]
        loss,_,_ = score(mixed,levels,target,u,v)
        close(loss,gather_terms(np.array(pure),bits))
        assert np.max(abs(loss-gather_terms(np.array(pure),~bits)))>1e-8
    # Constant predictions and constant reference vanish from interaction.
    fixed = np.broadcast_to([2.,0.,-.5],(16,128,128,3))
    row,rep,_ = score(fixed,levels,target*0,0,0)
    assert rep==(levels.size*64,levels.size*64)
    close(row[:,1],np.zeros(2))
    assert row[0,0]>0
    # Seven improvements alone, and a lower mean alone, are each insufficient.
    x = np.zeros((8,4,2,3))
    assert comparisons(x)==(0,0,0.)
    x[:7,2,0,1] = .01
    x[7,3,0,1] = .15
    assert comparisons(x)[:2]==(7,0)
    x[7,3,0,1] = .01
    assert comparisons(x)[:2]==(7,1)
    x[6,2,0,1] = 0.
    assert comparisons(x)[:2]==(6,0)
    x[:] = 0.
    x[:,2,0,1] = 1e-12
    assert comparisons(x)[:2]==(0,0)
    print('PASS invented paired replay, masked site sums, repairs and decision controls')


if __name__=='__main__':
    run()
