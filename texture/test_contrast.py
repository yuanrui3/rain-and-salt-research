"""Exact examples and exhaustive small scalar and vector controls."""
import numpy as np
from itertools import product
from branch_loss import decompose, reversal


def run():
    cases = [((0,0,0,0),(0,0,0)), ((1,1,1,1),(1,0,-4)),
             ((-1,1,1,-1),(1,16,12)), ((1,0,0,0),(.25,1,0))]
    for e,answer in cases:
        x = np.array(e)[None,:,None]
        y = np.arange(4)[None,:,None]
        np.testing.assert_array_equal(decompose(x+y,y),answer)
    grid = np.array(list(product(range(-2,3),repeat=4)))
    for e in (grid[:,:,None],np.stack([grid,grid[:,::-1],grid[:,[2,1,3,0]]],axis=-1)):
        a,b,c,d = e.transpose(1,0,2)
        expected = np.mean(((a+d-b-c)**2).sum(-1))
        endpoint = np.sum(e*e)/(4*len(grid))
        y = np.arange(e.size).reshape(e.shape)%5
        for ids in [[0,1,2,3],[2,3,0,1],[1,0,3,2]]:
            got = decompose((e+y)[:,ids],y[:,ids])
            np.testing.assert_allclose(got,[endpoint,expected,expected-4*endpoint],atol=1e-12,rtol=0)
    a = np.tile([1.,0.,-4.],(8,1))
    b = np.tile([.25,1.,0.],(8,1))
    assert reversal(a,b)==(8,True)
    a[0] = b[0]
    assert reversal(a,b)==(7,True)
    a[0] = [1.,16.,12.]
    assert reversal(a,b)==(7,False)
    a[:2] = b[:2]
    assert reversal(a,b)==(6,False)
    with np.testing.assert_raises(ValueError):
        decompose(a,b)
    print('PASS four exact fixtures, 625 scalar and vector patterns, branch swaps and pooled veto')


if __name__=='__main__':
    run()
