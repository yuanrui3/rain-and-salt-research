"""Synthetic palette checks with no original histories, tiles or scores."""
import numpy as np
from unittest.mock import patch
import aligned_response as ar
from origins import rolled
from measure import project
from registered import from_keys
from response_loss import measure


def refused(call):
    try:
        call()
    except (AssertionError,ValueError):
        return
    raise AssertionError('Corruption accepted')


def samples():
    # Spatial frequencies are distinct in the two axes to detect transposition.
    rng = np.random.default_rng(708)
    u,v = np.meshgrid(np.linspace(0,1,128),np.linspace(0,1,128))
    shape = np.stack([.1*np.sin(u*27),.18*np.cos(v*9),.3+.2*v*u],axis=-1)
    keys = np.stack([(1+j/49)*shape+rng.normal(0,.01,shape.shape) for j in range(16)])
    f = np.array([[[0.,1.],[.7,.21]],[[1/15,14/15],[.379,.711]]])
    target = np.broadcast_to([0.,0.,1.],(8,64,3)).copy()
    return keys,f,target


def main():
    keys,f,t = samples()
    rows = list(ar.tile(keys,f,t,t.copy()))
    assert [o for o,_,_ in rows]==list(ar.GRID)
    assert len({v[0,0,0] for _,v,_ in rows})==16
    for o,v,c in rows:
        assert v.shape==(3,2,6) and c==(0,)*6
        ar.compare_paths(v)
        np.testing.assert_array_equal(v[2],rows[0][1][2])
    raw = keys[:,8::16,8::16].reshape(16,64,3)
    def validate(x):
        a,_,disk,clamp = project(from_keys(x,f))
        b,counts = ar.alternative(x,f)
        ar.close(a,b)
        assert counts==(disk,clamp)
        return counts
    assert validate(raw)==(0,0)
    broken = raw.copy()
    broken[...,0] = 1.3
    broken[...,2] = -1
    assert validate(broken)==(512,512)
    def swapped(a):
        y = rolled(a)
        y[0,[1,4]] = y[0,[4,1]]
        return y
    with patch.object(ar.origins,'rolled',swapped):
        refused(lambda:next(ar.maps(keys)))
    refused(lambda:next(ar.tile(keys,f,t,t+.1)))
    refused(lambda:next(ar.tile(keys[:15],f,t,t)))
    print('PASS invented keys, both projections, 16 origins, invariant control, repairs and swapped axes')


if __name__=='__main__':
    main()
