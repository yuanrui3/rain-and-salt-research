"""Cross normal and roughness sources only in the decoder templates."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import runpy
import numpy as np
from rank_time import panels
from rank_budget import data_for
from rank_graph import SEVEN
from rank_gain_check import byte
from rank_transfer import gap,missing,intersects,boxes,feasible


def bank():
    raw = data_for(panels())
    study = runpy.run_path(str(Path(__file__).resolve().parents[1]/'acquisition/study.py'))
    states = study['observations']()
    model = study['load_model']()
    times = (120,15,85,155,225)
    out = {}
    for h,i in product(range(2),range(240)):
        s = i%3
        r = states[s,times.index(sorted(times)[i//48]),h]
        mats = [study['evaluate'](study['UV'],.85*r,i//3%16,1,model,mode)
                for mode in ('reference','neural')]
        for n,q in product(range(2),repeat=2):
            material = np.column_stack((mats[n][:,:3],mats[q][:,3]))
            values = study['shade'](material).ravel()
            pairs = [(F(float(v))*F(99,100),F(float(v))*F(101,100)) for v in values]
            if n==q:
                assert pairs==list(map(tuple,raw[h,i*2+n]))
            out[n,q,h,i] = tuple(pairs[p] for p in SEVEN)
    return out


def restrict(x,y):
    return tuple((max(a,c),min(b,d)) for (a,b),(c,d) in zip(x,y,strict=True))


def first_gap(regions,bank):
    for x in regions:
        nearby = [y for y in bank if intersects(x,y)]
        v = gap(x,nearby)
        assert (v is not None)==missing(x,nearby)
        if v is not None:
            return v
    return None


def main():
    assert first_gap([((2,3),)],[((1,4),)]) is None
    assert first_gap([((2,5),)],[((1,4),)])==(5,)
    values = bank()
    pieces = {k:boxes(x) for k,x in values.items()}
    pools = defaultdict(list)
    for (n,q,h,i),regions in pieces.items():
        pools[n,q,h,i%3].extend((i,z) for z in regions)
    prior = (Path(__file__).with_name('rank-transfer.txt')).read_text().splitlines()[1:]
    print('source scope changed uncovered opposing strict_wrong nominal_covered')
    for m,local in product(range(2),(True,False)):
        scope = 'same' if local else 'all'
        mask = Counter()
        for change in range(4):
            n,q = m^(change&1),m^(change>>1)
            totals = Counter()
            for h,i in product(range(2),range(240)):
                key = m,m,h,i
                actual = pieces[key]
                bound = tuple((min(x[p][0] for x in actual),max(x[p][1] for x in actual))
                              for p in range(7))
                def nearby(k):
                    return [z for j,z in pools[n,q,k,i%3] if (not local or j==i) and intersects(bound,z)]
                def support(k,v):
                    ids = [i] if local else range(i%3,240,3)
                    return any(feasible(values[n,q,k,j],v) for j in ids)
                own,other = nearby(h),nearby(1-h)
                failure = first_gap(actual,own)
                if failure is not None:
                    assert feasible(values[key],failure) and not support(h,failure)
                    assert change>0
                    mask[h,i] |= 1<<(change-1)
                    totals['loss'] += 1
                common = [restrict(x,y) for x in actual for y in other if intersects(x,y)]
                if common:
                    v = tuple(a for a,b in common[0])
                    assert feasible(values[key],v) and support(1-h,v)
                    totals['opposing'] += 1
                    wrong = first_gap(common,own)
                    if wrong is not None:
                        assert feasible(values[key],wrong) and support(1-h,wrong) and not support(h,wrong)
                        totals['wrong'] += 1
                nominal = tuple(byte((a+b)/2) for a,b in values[key])
                totals['nominal'] += any(all(a<=k<=b for (a,b),k in zip(y,nominal,strict=True)) for y in own)
            if change in (0,3):
                token = 'other' if change else 'matched'
                row, = [line.split() for line in prior if line.startswith(f'{m} {token} {scope} ')]
                assert [480-totals['loss'],totals['nominal']]==list(map(int,row[3:5]))
                assert totals['opposing']==0
            print(m,scope,change,totals['loss'],totals['opposing'],totals['wrong'],totals['nominal'])
        hist = Counter(mask[k] for k in product(range(2),range(240)))
        print('patterns',m,scope,*[hist[k] for k in range(8)])


if __name__=='__main__':
    main()
