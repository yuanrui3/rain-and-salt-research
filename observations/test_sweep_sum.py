"""Independently round exact dyadic sums and compare the separate reduction."""
from contextlib import redirect_stdout
from io import StringIO
from fractions import Fraction as F
from unittest.mock import patch
import numpy as np
import sweep_folds as driver
from cross_clock_core import measure
from sweep_replay import HERE, read
from sweep_sum import stats


def exact_mean(row):
    # Every summand is a finite binary64. Lift by a common power of two.
    parts = [float(z).as_integer_ratio() for z in row]
    denominator = max(d for _,d in parts)
    total = sum(n*(denominator//d) for n,d in parts)
    return float(F(total,len(row)*denominator))


def scalar(bank,target,old):
    tables = measure(bank)
    e,s = [],[]
    for k in driver.ORDERS:
        y = tables[k]
        values = abs(y-target[:,None])
        squares = (y[:,0]-y[:,1])**2
        e.append([exact_mean(row) for row in values.reshape(164,128)])
        s.append([exact_mean(row) for row in squares.reshape(164,64)])
    return np.array(e).T,np.array(s).T


def check():
    with patch.object(driver,'losses',scalar),redirect_stdout(StringIO()):
        ary = list(driver.contrasts())
    old = read((HERE/'sweep-costs.txt').read_bytes())
    rows = (HERE/'sweep-sum.txt').read_text().splitlines()[1:]
    replay = (HERE/'sweep-replay.txt').read_text().splitlines()[1:]
    for (key,x,folds),(p,a,m,z,f,u,_,_),line,certificate in zip(old,ary,rows,replay,strict=True):
        assert key==(p,a,m) and folds==list(f)
        values = stats(np.asarray(x),z,u)
        assert line.split()==[*key,*map(str,values)]
        record = certificate.split()
        assert record[:3]==list(key)
        margin = F(int(record[-1]),10**24)
        assert all(abs(F(v)-F(float(w)))<margin for v,w in zip(np.asarray(x).flat,z.flat,strict=True))
    assert sum(int(r.split()[3]) for r in rows)==850


if __name__=='__main__':
    check()
