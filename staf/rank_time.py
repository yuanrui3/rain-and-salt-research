"""Check the original compact records at five simultaneous reading times."""
from fractions import Fraction as F
from itertools import product
from math import exp
from pathlib import Path
import runpy
import numpy as np
from ring_phase import build
from ring_unlabelled import summarize,compatible,by_codes
from ring_matching import realize

HERE = Path(__file__).resolve().parent
TIMES = (15,85,120,155,225)
BIT = (1,0,1,0,0,0,1,1,0,0,1,1,1,0,0,1)
PIX = (3,4,6,22,41,53)
RECORDS = ('known','group','six','full')


def records(panel):
    full = summarize(panel,'registered',4)
    ranks = summarize(panel,'two',4)
    return ranks,ranks,[full[i] for i in PIX],full


def panels():
    study = runpy.run_path(str(HERE.parent/'acquisition/study.py'))
    rime = study['observations']()
    assert rime.shape==(3,5,2)
    times = (120,*(120+t for t in study['OFFSETS']))
    assert sorted(times)==list(TIMES)
    model = study['load_model']()
    out = {}
    for t in TIMES:
        observed = rime[:,times.index(t),:]
        np.testing.assert_allclose(observed,rime[:,0,:]*exp(-.55*(t-120)/3600),
                                   rtol=0,atol=1e-13)
        items = [build(study,model,observed,s) for s in range(16)]
        out[t] = [[records(arr[h,k]) for arr in items for k in range(6)] for h in range(2)]
    return out


def certify_rank(full,codes):
    for lamp,rank,v in ((1,14,codes[0]),(2,15,codes[1])):
        seq = sorted(full[lamp::4],key=lambda r:r[1][0])
        raw = []
        for i,((a,b),uv) in enumerate(seq):
            code = a if i<rank else b if i>rank else v
            realize(code,uv)
            raw.append(code)
        assert sorted(raw)[rank]==v


def check_pair(left,right):
    groups = {}
    for k,key in enumerate(RECORDS):
        X,Y = [[p[k] for p in bank] for bank in (left,right)]
        def label(i):
            return i//6 if key=='known' else BIT[i//6] if key=='group' else 0
        matches = {(i,j) for i,x in enumerate(X) for j,y in enumerate(Y)
                   if label(i)==label(j) and compatible(x,y)}
        test = by_codes(X,Y)
        if key=='known':
            test = {(i,j) for i,j in test if i//6==j//6}
        if key=='group':
            test = {(i,j) for i,j in test if BIT[i//6]==BIT[j//6]}
        assert test==matches
        groups[key] = matches
        if matches:
            i,j = min(matches)
            codes = [max(a[0][0],b[0][0]) for a,b in zip(X[i],Y[j],strict=True)]
            for p in (left[i],right[j]):
                for v,(_,uv) in zip(codes,p[k],strict=True):
                    realize(v,uv)
                if k<2:
                    certify_rank(p[-1],codes)
    assert groups['known']<=groups['group']
    assert groups['full']<=groups['six']
    return groups


def info(pairs):
    surfaces = {(i//6,j//6) for i,j in pairs}
    witness = 'none'
    if pairs:
        i,j = min(pairs)
        witness = f'{i//6},{i%6}/{j//6},{j%6}'
    return len(pairs),len(surfaces),sum(i==j for i,j in surfaces),witness


def compute():
    banks = panels()
    cells = {(a,b):check_pair(banks[a][0],banks[b][1]) for a,b in product(TIMES,repeat=2)}
    assert not any(cells[120,120].values())
    x,y = [[p[0] for p in bank] for bank in banks[120]]
    assert len(by_codes(x,y))==68
    return cells


def main():
    cells = compute()
    print('AB_seconds BA_seconds record ambiguous_pairs ordered_surfaces same_surface_count first_AB_BA')
    for (a,b),cell in cells.items():
        for key,pairs in cell.items():
            print(a,b,key,*info(pairs))
    for key in RECORDS:
        for label,diag in [('diagonal',True),('grid',False)]:
            union = set().union(*(c[key] for (a,b),c in cells.items() if not diag or a==b))
            print(label,key,*info(union))


if __name__=='__main__':
    main()
