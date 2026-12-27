"""Batch integer distances by projecting onto each candidate's interval."""
from itertools import product
import numpy as np
from action_fallback import counts,bank,N


def audit(seed):
    models = bank(seed)
    noise = np.array(list(product(range(-2,3),repeat=3)))
    for side in (0,1):
        freq = counts(models,side)
        for start in range(0,N,512):
            piece = slice(start,start+512)
            center = models[0][side][:,piece].T[:,None,:]
            z = center+noise
            other = models[0][1-side][:,piece].T[:,None,:]
            a,b = [models[1][k][:,piece].T[:,None,:] for k in (side,1-side)]

            def distance(point,r):
                delta = z-np.clip(z,point-r,point+r)
                return np.einsum('ijk,ijk->ij',delta,delta)

            left,right = distance(a,2),distance(b,2)
            unsupported = (left>0)&(right>0)
            original = np.ones_like(left)
            cost = [(original,original),(distance(a,0),distance(b,0)),
                    (left,right),(distance(center,2),distance(other,2))]
            for r,(u,v) in enumerate(cost):
                for k,mask in enumerate((u<v,u>v,u==v)):
                    np.testing.assert_array_equal((mask&unsupported).sum(axis=1),freq[r,piece,k])
                np.testing.assert_array_equal(freq[r,piece].sum(axis=1),125-(~unsupported).sum(axis=1))


if __name__=='__main__':
    for seed in (142,251):
        audit(seed)
