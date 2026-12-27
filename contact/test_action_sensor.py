"""Enumerate every noisy triple and score its prediction by posterior weight."""
from itertools import product
import numpy as np
from action_sensor import bank,score,check,N,TOTAL


def verify(seed):
    counts,expected,parts = score(seed)
    models = bank(seed)
    offsets = np.array(list(product(range(-2,3),repeat=3)))
    for sensor,(x,y,_,_) in enumerate(models):
        observed = np.zeros((N,2,4),dtype=int)
        for start in range(0,N,512):
            batch = slice(start,start+512)
            for origin in range(2):
                z = models[0][origin][:,batch].T[:,None,:]+offsets[None,:,:]
                ok = [np.all(abs(z-c[:,batch].T[:,None,:])<=2,axis=2) for c in (x,y)]
                first,second = ok[origin],ok[1-origin]
                decisions = np.where(first,np.where(second,2,0),np.where(second,1,3))
                for j in range(4):
                    observed[batch,origin,j] = (decisions==j).sum(axis=1)
        assert np.all(observed.sum(axis=2)==125)
        np.testing.assert_array_equal(observed.sum(axis=(0,1)),counts[sensor])
        for response,(_,_,left,right) in enumerate(models):
            detail = np.zeros((4,4,3))
            for origin in range(2):
                truth = models[0][2+origin]
                for j,w in enumerate((1-origin,origin,.5,.5)):
                    err = (w*left+(1-w)*right-truth)**2
                    squared = np.stack([err[:,:,0],err[:,:,1],err[:,:,2:].sum(axis=2)],axis=2)
                    detail[j] += np.einsum('i,ijk->jk',observed[:,origin,j],squared)/TOTAL
            check(detail.sum(axis=0),expected[sensor,response])
            if sensor==response==1:
                check(detail,parts)


if __name__=='__main__':
    for seed in (142,251):
        verify(seed)
