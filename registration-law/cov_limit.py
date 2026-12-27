"""Bound the event change by removing terms fixed by the two marginals."""
from fractions import Fraction as F
import numpy as np
from calibrate import controls
from cells import envelopes


def fit(low,high):
    a,b = np.asarray(low),np.asarray(high)
    n = len(a)
    z = np.zeros(n,dtype=np.int64)
    def score(r,c):
        predictor = r[:,None]+c
        return F(int(np.maximum(b-predictor,predictor-a).sum()),2*n*n)
    def update(grid,other):
        i = (n-1)//2
        return np.partition(grid-2*other,i,axis=1)[:,i]//2
    m = a+b
    result = {}
    def add(name,r,c):
        v = score(r,c)
        if name not in result or v<result[name][0]:
            result[name] = (v,r,c)
    add('constant',z,z)
    add('constant',z,z+1)
    add('row',update(m,z),z)
    add('column',z,update(m.T,z))
    for start in ('rc','cr'):
        r = c = z
        for _ in range(20):
            old = (r,c)
            if start=='rc':
                r = update(m,c)
                c = update(m.T,r)
            else:
                c = update(m.T,r)
                r = update(m,c)
            add(start,r,c)
            if np.array_equal(old[0],r) and np.array_equal(old[1],c):
                break
    return result


def report(check=None):
    fields,_,_ = controls()
    for n in (64,128):
        fitted = fit(*envelopes(fields,n,-1))
        vals = [v for v,r,c in fitted.values()]
        print(2*n,*vals,'best',min(vals))
        if check:
            check(fields,n,fitted)


if __name__=='__main__':
    report()
