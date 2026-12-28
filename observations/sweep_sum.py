"""Change only reduction order and precision on identical array entries."""
from contextlib import redirect_stdout
from io import StringIO
from math import fsum
from fractions import Fraction as F
from unittest.mock import patch
import numpy as np
import sweep_folds as driver
from cross_clock_core import measure
from sweep_replay import HERE, read


def accurate(bank,target,old):
    events = measure(bank)
    def means(x):
        return [fsum(map(float,row[::-1]))/len(row) for row in x.reshape(len(x),-1)]
    errors,squares = [],[]
    for key in driver.ORDERS:
        w = events[key]
        errors.append(means(abs(w-target[:,None])))
        squares.append(means((w[:,0]-w[:,1])**2))
    return np.array(errors).T,np.array(squares).T


def stats(row,x,scale):
    changed = int(np.count_nonzero(row!=x))
    delta = max(abs(F(float(a))-F(float(b))) for a,b in zip(row.flat,x.flat,strict=True))
    def flat(y):
        return sum(len(set(v))==1 for v in y)
    def count(z):
        return flat(z),flat([[round(F(float(v))*scale) for v in r] for r in z])
    return (changed,f'{float(delta):.10e}',*count(row),*count(x))


if __name__=='__main__':
    with redirect_stdout(StringIO()),patch.object(driver,'losses',accurate):
        alternate = list(driver.contrasts())
    records = read((HERE/'sweep-costs.txt').read_bytes())
    print('input control metric changed max_difference original_flat original_rounded alternate_flat alternate_rounded')
    for (key,rows,folds),(p,a,m,cost,k,scale,_,_) in zip(records,alternate,strict=True):
        assert key==(p,a,m) and folds==list(k)
        print(*key,*stats(np.asarray(rows),cost,scale))
