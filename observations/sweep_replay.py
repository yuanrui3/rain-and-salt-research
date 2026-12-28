"""Exact replay from hexadecimal input. Python 3.9+, no numerical packages."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from pathlib import Path
from math import isfinite

HERE = Path(__file__).resolve().parent
PLAN = '74db5552b0dcfae18a6ef522f2144edbb4e4c7a6f6096f029b5470675a2394b6'
COSTS = '380e52a4a96bd1cbed23dd8bd0bae4c4390ef7b2ee84df3c9f113cdb52850344'


def read(raw):
    assert sha256(raw).hexdigest()==COSTS
    rows = raw.decode('ascii').splitlines()
    assert rows[0]=='input control metric pair fold FF RR FR RF' and len(rows)==1969
    it = iter(rows[1:])
    prior = None
    for key in product(('byte','raw'),('main','scaled','coarse'),('error','squared_drift')):
        x,folds = [],[]
        for i in range(164):
            row = next(it).split()
            assert len(row)==9 and tuple(row[:3])==key and int(row[3])==i
            folds.append(int(row[4]))
            y = [float.fromhex(s) for s in row[5:]]
            assert all(map(isfinite,y)) and [v.hex() for v in y]==row[5:]
            x.append(y)
        assert [folds.count(k) for k in range(4)]==[45,42,39,38]
        assert prior is None or prior==folds
        prior = folds
        yield key,x,folds


def dp(part):
    # Store two optimal totals for each count vector, discarding impossible prefixes.
    n = len(part)
    q,r = divmod(n,4)
    top = q+int(r>0)
    states = {(0,0,0,0):(0,0)}
    for i,row in enumerate(part):
        next_states = {}
        for counts,(low,high) in states.items():
            for j,cost in enumerate(row):
                if counts[j]>=top:
                    continue
                new = counts[:j]+(counts[j]+1,)+counts[j+1:]
                if min(new)+n-i-1<q:
                    continue
                a,b = low+cost,high+cost
                if new in next_states:
                    l,h = next_states[new]
                    a,b = min(a,l),max(b,h)
                next_states[new] = a,b
        states = next_states
    return states


def radius(value,threshold):
    return abs(abs(value)-threshold)


def replay(key,x,folds):
    error = key[2]=='error'
    unit = 10**(18 if error else 21)
    tol = F(1,10**(12 if error else 18))
    den = max(v.as_integer_ratio()[1] for row in x for v in row)
    exact = [[int(F(v)*den) for v in row] for row in x]
    rounded = [[round(F(v)*unit) for v in row] for row in x]
    assert all(F(v)==F(w,den) for a,b in zip(x,exact) for v,w in zip(a,b))
    parts = [dp([row for row,k in zip(exact,folds) if k==j]) for j in range(4)]
    scores = []
    for m in product(*parts):
        if all(sum(c)==41 for c in zip(*m)):
            scores.append(tuple(sum(p[q][i] for p,q in zip(parts,m)) for i in (0,1)))
    assert len(scores)==48
    a,b = sum(map(min,exact)),sum(map(max,exact))
    flats = [sum(len(set(row))==1 for row in mat) for mat in (exact,rounded)]
    hits = [sum(l==a for l,h in scores),sum(h==b for l,h in scores),scores.count((a,b))]
    margin = min(radius(F(v,den*164),tol) for ends in scores for v in ends)
    # Truncate downward to a conservative multiple of 10^-24.
    floor = margin*10**24
    return (*flats,*hits,floor.numerator//floor.denominator)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    assert sha256((HERE/'SweepReplayPlan.md').read_bytes()).hexdigest()==PLAN
    print('input control metric flat_binary flat_rounded low high both radius_units_1e-24')
    for key,x,folds in read((HERE/'sweep-costs.txt').read_bytes()):
        print(*key,*replay(key,x,folds))
