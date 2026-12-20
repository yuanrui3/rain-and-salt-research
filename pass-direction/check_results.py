"""Validate every tabulated lower witness and endpoint directly in half-litres."""
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent/'traffic'
sys.path.insert(0,str(BASE))
from verify import certificate, parse


def lower_bound(data,points,b,convex):
    if points=='-':
        return Q(0)
    keys = tuple(map(int,points.split(',')))
    assert tuple(sorted(set(keys)))==keys
    i,j = keys[:2]
    def upper(t):
        return data[t][1] - b*(t%2)
    peak = data[j][0]-b*(j%2)
    if len(keys)==2:
        return (peak-upper(i))/2
    assert convex and len(keys)==3
    k = keys[-1]
    return (peak-(upper(i)*(k-j)+upper(k)*(j-i))/(k-i))/2


def inspect(data,convex,values,proof):
    pooled,d,split,even,odd,gain,gap,a,b = [2*Q(z) for z in values]
    assert a<=b and d>=0 and gain==pooled-d>=0 and gap==d-split>=0
    assert split==max(even,odd)
    def fit(flag,offset):
        x = sorted(t for t in data if flag is None or t%2==flag)
        lo = [data[t][0]-offset*(t%2) for t in x]
        hi = [data[t][1]-offset*(t%2) for t in x]
        return certificate(x,lo,hi,convex)[0]
    assert (pooled,even,odd)==tuple(fit(flag,Q(0)) for flag in (None,0,1))
    assert fit(None,a)==fit(None,b)==d
    bounds = proof.split('|')
    assert len(bounds) in (1,2)
    def at(key,z):
        return lower_bound(data,key,z,convex)
    assert all(at(key,a)==at(key,b)==d for key in bounds)
    if len(bounds)==1:
        assert at(bounds[0],a+1)==d
    else:
        assert a==b and at(bounds[0],a+1)>d and at(bounds[1],a-1)>d
    # A tight inequality must exclude all offsets beyond each finite endpoint.
    keys = [','.join(map(str,g)) for n in ((2,3) if convex else (2,))
            for g in combinations(sorted(data),n)]
    assert any(at(k,a)==d and at(k,a-1)>d for k in keys)
    assert any(at(k,b)==d and at(k,b+1)>d for k in keys)


def verify(text):
    source = (BASE/'volumes.csv').read_text().splitlines()
    times = list(map(int,source[0].split(',')[1:]))
    volumes = {s:dict(zip(times,row)) for s,*row in (line.split(',') for line in source[1:])}
    results = {}
    for line in text.splitlines()[1:]:
        s,m,grid,shape,count,*numbers,proof = line.split()
        assert m in ('rounded','printed') and grid in ('positive','baseline')
        assert shape in ('monotone','convex')
        key = s,m,grid,shape
        assert key not in results
        data = {t:parse(y,m=='rounded') for t,y in volumes[s].items()
                if (t>0 or grid=='baseline') and y!='-'}
        assert len(data)==int(count) and (35 in data)==(s!='HSM')
        inspect(data,shape=='convex',numbers,proof)
        results[key] = tuple(map(Q,numbers))
    assert len(results)==24
    return results


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    verify((HERE/'results.txt').read_text())
    print('PASS 24 lower witnesses, 48 offset endpoints and all earlier controls')
