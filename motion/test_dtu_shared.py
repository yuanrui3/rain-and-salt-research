"""Verify strict contradictions by adding four rows of signed site comparisons."""
from collections import Counter
from pathlib import Path
from test_dtu_order import ROWS,feasible
from dtu_shared import experiment


def check():
    seen = set()
    article = Path(__file__).with_name('DTUShared.md').read_text().splitlines()
    illustrated = 0
    counts = Counter()
    for label,seq,q,x in experiment():
        key = tuple(sorted(q,key=q.get))
        assert key not in seen and len(key)==14 and feasible(seq)
        seen.add(key)
        if all(f'| {p} | {q[0,p]} | {q[1,p]} |' in article for p in seq):
            assert label=='incompatible'
            illustrated += 1
        for site in (0,1):
            assert tuple(p for i,p in key if i==site)==seq
            values = [x[site,p] for p in seq]
            assert all(a<b for a,b in zip(values,values[1:]))
            # Recover each band's total by subtraction from its neighbours.
            t = [0]+[x[site,p] for p in range(1,8)]
            bands = [t[4]-t[5],t[5]-t[6],t[2]-t[1],t[3]-t[2],t[4]-t[3]]
            assert min(bands)>0
            for p,row in ROWS.items():
                assert sum(a*b for a,b in zip(row,bands))==t[p]
        if label=='incompatible':
            total = [0]*10
            for p in (1,2,6,7):
                sign = 1 if q[0,p]>q[1,p] else -1
                for i,b in enumerate(ROWS[p]):
                    total[i] += sign*b
                    total[i+5] -= sign*b
            assert total==[0]*10
        else:
            assert sorted(x,key=x.get)==list(key) and len(set(x.values()))==14
        counts[label]+=1
    assert counts=={'incompatible':224,'compatible':28}
    assert illustrated==1
    assert any('All 224 orders passed separately and failed together.' in line for line in article)
    assert any('All 28 controls passed.' in line for line in article)
    print(dict(counts))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
