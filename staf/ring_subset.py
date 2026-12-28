"""Exact one-percent checks on positive binary64 signals and every UV subset."""
from fractions import Fraction as F
from itertools import product
from math import log
import numpy as np
from ring_order import panels

N = 16
LIMIT = F(101,99)
MASKS = np.arange(1<<N)
SIZE = np.array([int(i).bit_count() for i in MASKS])


def common(family):
    # Per-coordinate lower bounds define gain lower bounds for every other panel.
    raw = [[F(float(x)) for x in row.ravel()] for row in family]
    assert len(raw)==6 and all(min(a)>0 for a in raw)
    gains = [F(1)]*6
    for _ in range(5):
        floors = [max(x*g for x,g in zip(col,gains)) for col in zip(*raw)]
        gains = [max(g,max(f/x for f,x in zip(floors,a))/LIMIT)
                 for g,a in zip(gains,raw)]
    for col in zip(*raw):
        scaled = [g*x for g,x in zip(gains,col)]
        reading = max(scaled)*F(99,100)
        assert all(abs(reading/x-1)<=F(1,100) for x in scaled)


def check_pair(a,b):
    site = [[F(float(x))/F(float(y)) for x,y in zip(u,v,strict=True)]
            for u,v in zip(a,b,strict=True)]
    assert len(site)==N
    witnesses = set()
    for i,j in product(range(N),repeat=2):
        if max(site[i])>LIMIT**2*min(site[j]):
            witnesses.add((1<<i)|(1<<j))
    present = np.zeros(1<<N,dtype=bool)
    present[list(witnesses)] = True
    for i in range(N):
        halves = present.reshape(-1,2,1<<i)
        halves[:,1] |= halves[:,0]

    logs = np.log(a)-np.log(b)
    lower,upper = np.array([np.inf]),np.array([-np.inf])
    for row in logs:
        lower = np.concatenate((lower,np.minimum(lower,row.min())))
        upper = np.concatenate((upper,np.maximum(upper,row.max())))
    delta = upper-lower-2*log(101/99)
    assert np.array_equal(delta>0,present)
    return present,float(np.min(abs(delta[1:])))


def indices(mask):
    return ','.join(str(i) for i in range(N) if mask&(1<<i)) or '-'


def report(data,m):
    ab,ba = [[x[:,:m] for label,x in data.items() if label.startswith(h)]
             for h in ('AB','BA')]
    common(ab)
    common(ba)
    passed = MASKS!=0
    margin = np.inf
    for a,b in product(ab,ba):
        keep,gap = check_pair(a,b)
        passed &= keep
        margin = min(margin,gap)
    assert passed[-1] and not passed[0]
    counts = np.bincount(SIZE[passed],minlength=17)
    least = min(SIZE[passed])
    print(m,'counts',*counts[1:])
    print(m,'minimum',least,*(indices(k) for k in MASKS[passed&(SIZE==least)]))
    forced = np.bitwise_and.reduce(MASKS[passed])
    failures = MASKS[(~passed)&(SIZE==15)]
    assert int(forced).bit_count()==len(failures)
    print(m,'forced',indices(forced),'max-failure',max(SIZE[~passed]),
          'single-removals-failed',len(failures),'nearest %.8e'%margin)
    return passed


if __name__=='__main__':
    data = panels()
    four,five = [report(data,m) for m in (4,5)]
    assert not np.any(four&~five)
