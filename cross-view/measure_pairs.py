"""Certify cross-view error bounds and audit the derived record offline."""
import argparse
from decimal import localcontext
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from pathlib import Path
import sys

from bound import error
from test_bound import numeric

HERE = Path(__file__).resolve().parent
BASE = HERE.parent/'joint-shape'
sys.path.insert(0,str(BASE))
import measure_joint as prior

LABELS = ('S1','S2','S3')
BANDS = (700,900,1300,1500)
CUTS = (F(1,100),F(2,100),F(5,100))
HEAD = 'sample nm pairs lower upper zenith_i azimuth_i zenith_j azimuth_j'
TABLE = 'sample nm pairs prior_max_pct lower_pct upper_pct i_zen_az j_zen_az decisions_1_2_5'
reference = lru_cache(maxsize=None)(numeric)


def decision(lo,hi,t):
    return 'exclude' if lo>t else 'open' if hi<=t else 'unresolved'


def strongest(values):
    keys = sorted(values)
    pairs = [(i,j) for i,j in product(keys,repeat=2) if i[0]!=j[0]]
    if not pairs:
        raise ValueError('need different zeniths')
    scores = [error(i,j,values[i],values[j]) for i,j in pairs]
    low = max(a for a,b in scores)
    high = max(b for a,b in scores)
    witness = next(pair for pair,(a,b) in zip(pairs,scores) if a==low)
    assert 0<=low<=high<1
    return len(pairs),low,high,*witness


def independent(values,row):
    # Evaluate all endpoint products in floating point. Reverse enumeration
    # and compare the full group rather than forcing the same maximizing pair.
    candidates = []
    for j in values:
        for i in values:
            if i[0]==j[0]:
                continue
            ratio = float(values[i]/values[j])
            m,M = reference(i,j)
            candidates.append(tuple(max(0.,(ratio-v)/(ratio+v)) for v in (M,m)))
    assert len(candidates)==row[0]
    low,high = map(max,zip(*candidates))
    assert low<=high
    assert max(abs(low-float(row[1])),abs(high-float(row[2])))<=1.e-10
    for t in CUTS:
        flag = 'exclude' if low>float(t) else 'open' if high<=float(t) else 'unresolved'
        assert flag==decision(row[1],row[2],t)


def groups():
    sweeps = prior.read((BASE/'bounds.txt').read_text(encoding='ascii'))
    result = {}
    for s,w in product(LABELS,BANDS):
        valid = (45,60,70) if w<1000 else (60,70)
        for z in (30,45,60,70):
            assert (sweeps[s,w,z] is not None)==(z in valid)
        result[s,w] = valid,max(sweeps[s,w,z][1] for z in valid)
    return result


def calculate(sources):
    assert prior.calculate(sources)==(BASE/'bounds.txt').read_text(encoding='ascii')
    expected = groups()
    out = [HEAD]
    for s,name in zip(LABELS,prior.SCANS.DIGEST):
        grid = prior.SCANS.scan(name,sources[name])
        for w in BANDS:
            views,_ = expected[s,w]
            values = {(z,p):grid[w,p,z] for z,p in product(views,range(0,181,30))}
            row = strongest(values)
            independent(values,row)
            n,a,b,i,j = row
            out.append(' '.join(map(str,(s,w,n,a,b,*i,*j))))
    return '\n'.join(out)+'\n'


def read(text):
    lines = text.splitlines()
    assert len(lines)==13 and lines[0]==HEAD
    rows = {}
    for ((s,w),(views,old)),line in zip(groups().items(),lines[1:]):
        site,band,count,lo,hi,*trace = line.split()
        assert site==s and int(band)==w and len(trace)==4
        assert int(count)==len(views)*(len(views)-1)*49
        a,b = F(lo),F(hi)
        assert 0<=a<=b<1 and str(a)==lo and str(b)==hi
        u,p,v,q = map(int,trace)
        assert u!=v and u in views and v in views
        assert p in range(0,181,30) and q in range(0,181,30)
        rows[s,w] = (int(count),old,a,b,u,p,v,q)
    assert sum(row[0] for row in rows.values())==2352
    return rows


def percent(x,up):
    # Single integer division with directed rounding to six places in percent.
    a,b = x.numerator*100000000,x.denominator
    z = -((-a)//b) if up else a//b
    return f'{z//1000000}.{z%1000000:06d}'


def summarize(text):
    rows = read(text)
    lines = [TABLE]
    with localcontext() as ctx:
        ctx.prec = 80
        for (s,w),(n,old,a,b,u,p,v,q) in rows.items():
            flags = ' '.join(decision(a,b,t) for t in CUTS)
            lines.append(f'{s} {w} {n} {100*old.decimal():.6f} {percent(a,False)} '
                         f'{percent(b,True)} {u}:{p} {v}:{q} {flags}')
    lines.append('sample nm omitted_zenith missing_azimuth')
    for (s,w),(views,_) in groups().items():
        for z in (30,45,60,70):
            if z not in views:
                lines.append(f'{s} {w} {z} 0')
    return '\n'.join(lines)+'\n'


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,help='Directory containing the three optical scans')
    args = parser.parse_args()
    stored = (HERE/'bounds.txt').read_text(encoding='ascii')
    if args.source:
        assert calculate({k:(args.source/k).read_bytes() for k in prior.SCANS.DIGEST})==stored
    print(summarize(stored),end='')
