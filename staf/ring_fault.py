"""Minimum group corruption needed for a shared observation of opposing orders."""
from fractions import Fraction as F
from itertools import product
from collections import Counter
from pathlib import Path
import runpy
from ring_decode import make


def reachable(a,b):
    # Half-open cells. Codes 0 and 255 include the clamped tails.
    assert a<=b
    return {k for k in range(256)
            if (k==0 or 510*b>=2*k-1) and (k==255 or 510*a<2*k+1)}


def collisions(x,y,groups):
    conflicts = {g for (a,b),(c,d),g in zip(x,y,groups,strict=True) if max(a,c)>min(b,d)}
    left = set(sorted(conflicts)[::2])
    z = [a if g in left else c if g in conflicts else max(a,c)
         for (a,b),(c,d),g in zip(x,y,groups,strict=True)]
    return conflicts,z


def misses(z,sets,groups):
    return {g for v,S,g in zip(z,sets,groups,strict=True) if v not in S}


def toys():
    assert reachable(F(-1),F(0))=={0} and reachable(F(1),F(2))=={255}
    assert reachable(F(1,510),F(1,510))=={1}
    assert reachable(F(0),F(1,510))=={0,1}
    assert reachable(F(509,510),F(509,510))=={255}
    choices = [(0,0),(0,1),(1,1)]
    for x,y in product(list(product(choices,repeat=3)),repeat=2):
        X,Y = [[set(range(a,b+1)) for a,b in box] for box in (x,y)]
        for groups in [(0,1,2),(0,0,1),(0,0,0)]:
            bad,z = collisions(x,y,groups)
            errors = [(misses(v,X,groups),misses(v,Y,groups)) for v in product(range(2),repeat=3)]
            assert min(max(len(a),len(b)) for a,b in errors)==(len(bad)+1)//2
            assert max(len(misses(z,w,groups)) for w in (X,Y))==(len(bad)+1)//2
            ids = set(groups)
            masks = [{i for i,k in zip(sorted(ids),bits) if k}
                     for bits in product((0,1),repeat=len(ids))]
            assert min(len(mask) for mask in masks if any(a|b<=mask for a,b in errors))==len(bad)


def record(row):
    _,box,intervals = make(row)
    codes = [reachable(a,b) for a,b in intervals]
    assert all(z==set(range(a,b+1)) for (a,b),z in zip(box,codes,strict=True))
    return box,codes


def score(data,n):
    candidates = [[record(data[h,k,:,:n]) for k in range(6)] for h in (0,1)]
    for kind,groups in [('reading',list(range(16*n))),('site',[k//n for k in range(16*n)]),
                        ('lamp',[k%n for k in range(16*n)])]:
        for i,j in product(range(6),repeat=2):
            x,X = candidates[0][i]
            y,Y = candidates[1][j]
            bad,z = collisions(x,y,groups)
            a,b = misses(z,X,groups),misses(z,Y,groups)
            assert bad and a|b==bad and not a&b
            assert max(len(a),len(b))==(len(bad)+1)//2
            assert bad=={g for g,u,v in zip(groups,X,Y,strict=True) if u.isdisjoint(v)}
            yield (kind,i,j),len(bad)


def main():
    toys()
    from ring_phase import build
    study = runpy.run_path(str(Path(__file__).resolve().parents[1]/'acquisition/study.py'))
    model = study['load_model']()
    rime = study['observations']()[:,0,:]
    data = [build(study,model,rime,i) for i in range(16)]
    print('lamps group surface min_erasures min_corruptions first_AB first_BA')
    for n in (4,5):
        cases = [dict(score(row,n)) for row in data]
        if n==5:
            assert all(c[k]>=p[k] for c,p in zip(cases,prior,strict=True) for k in p)
        prior = cases
        for kind in ('reading','site','lamp'):
            hist = Counter()
            mins = []
            for s,c in enumerate(cases):
                pairs = [(d,i,j) for (k,i,j),d in c.items() if k==kind]
                assert len(pairs)==36
                hist.update(d for d,i,j in pairs)
                d,i,j = min(pairs)
                mins.append(d)
                print(n,kind,s,d,(d+1)//2,i,j)
            print('survive_one',n,kind,sum(v>1 for v in mins),sum(v>2 for v in mins))
            for title,h in [('erasures',hist),('corruptions',Counter((v+1)//2 for v in hist.elements()))]:
                assert sum(h.values())==576
                print(title,n,kind,*[f'{v}:{h[v]}' for v in sorted(h)])


if __name__=='__main__':
    main()
