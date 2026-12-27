"""Enumerate invented code grids only."""
from itertools import product
import numpy as np
from modes import measure,classify


def explicit(z,one):
    a = np.asarray(z,dtype=float)
    sums = np.zeros(4)
    endpoints = history = drift = count = 0
    freq = np.zeros(len(a),int)
    for i,j,k,l in product(range(len(a)),repeat=4):
        if i+l!=j+k or (one and abs(i-k)!=1):
            continue
        count += 1
        for t in (i,j,k,l):
            freq[t] += 1
        cells = a[[i,j,k,l]]
        x,y,u,v = cells
        modes = np.array([x+y+u+v,y-x+v-u,u-x+v-y,v-u-y+x])/4
        sums += np.sum(modes**2,axis=(1,2))
        endpoints += np.sum(cells**2)/4
        history += (np.sum((y-x)**2)+np.sum((v-u)**2))/2
        drift += np.sum(((v-u)-(y-x))**2)
    assert freq.sum()==4*count
    np.testing.assert_array_equal(freq,[12,24,24,12] if one else [40,48,48,40])
    np.testing.assert_allclose([sum(sums),4*(sums[1]+sums[3]),16*sums[3]],[endpoints,history,drift])
    return count,sums/(count*a.shape[1])


def run():
    signs = np.array([[1,1,1,1],[-1,1,-1,1],[-1,-1,1,1],[1,-1,-1,1]])
    np.testing.assert_array_equal(signs@signs.T,4*np.eye(4))
    for j,branch in enumerate(signs):
        x,y,u,v = branch
        original = np.array([x+y+u+v,y-x+v-u,u-x+v-y,v-u-y+x])/4
        np.testing.assert_array_equal(original,np.eye(4)[j])
        reversed_time = signs@branch[[2,3,0,1]]/4
        np.testing.assert_array_equal(reversed_time,original*[1,1,-1,-1])
    for z in product((-1,0,1),repeat=4):
        for field in (np.array(z)[:,None,None],np.array([[[x,x*i,-x],[1,i,x*x]] for i,x in enumerate(z)])):
            for one in (False,True):
                n,expected = explicit(field,one)
                for order in (field,field[::-1]):
                    m,actual = measure(order,one)
                    assert n==m and n==(18 if one else 44)
                    np.testing.assert_allclose(actual,expected,rtol=0,atol=1e-15)
    assert measure(np.arange(6)[:,None,None])[1][-1]==0
    assert measure(np.ones((4,2,1)))[1]==(1,0,0,0)
    assert classify(-1e-14,1)=='tie' and classify(1,-1e-14)=='tie'
    assert classify(-1,1)=='table endpoints, network drift'
    assert classify(1,-1)=='network endpoints, table drift'
    assert classify(-1,-1)=='table both' and classify(1,1)=='network both'
    print('PASS 324 constructed grids and their reversals')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
