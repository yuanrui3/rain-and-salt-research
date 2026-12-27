"""Verify witnesses with individual lamps and integer minors."""
from itertools import product
from pathlib import Path
from test_dtu_lights import rank
from dtu_offset import solve


def check():
    on = [(),range(6),range(10),range(14),range(16),range(2,16),range(6,16),range(10,16)]
    article = Path(__file__).with_name('DTUOffset.md').read_text().splitlines()
    seen = set()
    for mode,i,full,r,w,v in solve():
        assert (mode,i) not in seen
        seen.add((mode,i))
        cols = 16 if mode=='zero' else 17
        rows = {j:tuple(int(k in lamps or k==16) for k in range(cols))
                for j,lamps in enumerate(on) if j or mode=='dark'}
        assert rank(list(rows.values()))==full
        target = rows.pop(i)
        assert rank(list(rows.values()))==r
        assert len(v)==6 and (cols==17 or v[-1]==0)
        x = [0]*cols
        for j,val in zip((0,2,6,10,14),v[:5],strict=True):
            x[j] = val
        if cols==17:
            x[16] = v[-1]
        def measure(row,signal):
            return sum(value for flag,value in zip(row,signal,strict=True) if flag)
        if w:
            assert set(w)<=rows.keys() and full==r
            assert all(sum(w[j]*rows[j][k] for j in w)==t for k,t in enumerate(target))
            assert all(abs(measure(row,x))<=1 for row in rows.values())
            corners = [sum(a*b for a,b in zip(w.values(),signs))
                       for signs in product((-1,1),repeat=len(w))]
            assert max(corners)==measure(target,x)==sum(map(abs,w.values()))
            bound = str(max(corners))
        else:
            assert full==r+1
            positive = [max(z,0) for z in x]
            negative = [max(-z,0) for z in x]
            assert all(measure(row,positive)==measure(row,negative) for row in rows.values())
            assert measure(target,positive)-measure(target,negative)==1
            bound = '—'
        assert article.count(f'| {mode} | {i} | {full} | {r} | {bound} |')==1
        print(mode,i,full,r,w,v)
    assert seen==set(product(('zero','unknown','dark'),range(1,8)))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
