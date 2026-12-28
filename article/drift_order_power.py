"""Signed square-root quantization of small normal coordinates."""
from hashlib import sha256
from functools import lru_cache
from math import isqrt
import numpy as np
from drift_order_fixed import HERE,predictions,encode,measure,reconstruct

PLAN = '3aca259c61700589d12d05fa34d1f2c27b9405691fd22c5ccb56adc76e9e4462'


@lru_cache(None)
def quantize(x,m):
    n,d = abs(x).as_integer_ratio()
    if 8*n>d:
        raise ValueError('unsupported')
    a = 8*n*m*m
    q = isqrt(a//d)
    delta = 4*a-d*(2*q+1)**2
    q += int(delta>0 or (delta==0 and q%2))
    return -q if x<0 else q


def decode(x,b):
    if not np.isfinite(x).all() or x[...,2].min()<=0:
        raise ValueError('invalid normal')
    m = (1<<(b-1))-1
    values,index = np.unique(x[...,:2],return_inverse=True)
    q = np.array([quantize(float(v),m) for v in values],np.int64)
    xy = (q*abs(q)/(8*m*m)).astype(np.float32)
    y = x.copy()
    y[...,:2] = xy[index.ravel()].reshape(x[...,:2].shape)
    return next(reconstruct(y))[1]


def drift(x):
    v = (x[:,:,2]-x[:,:,3])-(x[:,:,0]-x[:,:,1])
    return np.sqrt(np.mean(np.sum(v*v,axis=-1),axis=-1))


def main():
    assert __debug__ and sha256((HERE/'DriftOrderPowerPlan.md').read_bytes()).hexdigest()==PLAN
    print('assignment bits grid direction_change joint_change lost new recovered extra max_vector max_rms_error')
    for k,x,f in predictions():
        ref,zero = measure(x,f)
        values,index = np.unique(x[...,:2],return_inverse=True)
        for b in (8,10,12,16):
            lin,bad = encode(x,8,b,values,index)
            assert not bad
            old = measure(lin,f)[1] & ~zero
            for grid,y in [('linear',lin),('power',decode(x,b))]:
                out,after = measure(y,f)
                lost = after & ~zero
                print(k,b,grid,int(out[3]!=ref[3]),int(out[4]!=ref[4]),
                      lost.sum(),(zero & ~after).sum(),(old & ~lost).sum(),(lost & ~old).sum(),
                      f'{np.linalg.norm(y-x,axis=-1).max():.12e}',f'{abs(drift(y)-drift(x)).max():.12e}')


if __name__=='__main__':
    main()
