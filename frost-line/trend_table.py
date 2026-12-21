"""Check bookkeeping and describe specificity without treating rotations as random."""
from fractions import Fraction as F
from math import inf
from pathlib import Path

HERE = Path(__file__).resolve().parent


def value(s):
    return inf if s=='inf' else F(s)


def show(r):
    return '∞' if r==inf else f'{float(r):.6g}'


def describe(text,files):
    data = {}
    for line in text.splitlines()[1:]:
        name,tag,n0,n1,base,split,below,equal,above = line.split()
        assert (name,tag) not in data and tag in ('first','common')
        a,b,c,d,e = map(int,(n0,n1,below,equal,above))
        assert min(a,b,c,d,e)>=0 and c+d+e==a+b-1
        assert a+b=={'CR':51,'mars_hot':57,'mars_cold':62}[name.rsplit('_',1)[0]]
        x,y = map(value,(base,split))
        assert 0<=y<=x
        if y==x:
            assert not e
        if not a or not b:
            assert y==x and c==e==0
        data[name,tag] = a,b,x,y,c,d,e
    assert len(data)==2*len(files)
    blocks = []
    for tag in ('common','first'):
        rows = ['| File | No rise / rise | Temperature | With flag | Shifts below / equal / above | Strict drop | Uniquely best |',
                '|---|---|---:|---:|---|---|---|']
        for name in files:
            a,b,x,y,c,d,e = data[name,tag]
            assert data[name,'first'][:2]==(a,b)
            improved = 'yes' if y<x else 'no'
            best = 'yes' if y<x and c+d==0 else 'no'
            rows.append(f'| {name} | {a} / {b} | {show(x)} | {show(y)} | {c} / {d} / {e} | {improved} | {best} |')
        blocks.append('\n'.join(rows))
    return data,blocks


if __name__=='__main__':
    names = [r.split()[1] for r in (HERE/'inputs.txt').read_text().splitlines()]
    print(*describe((HERE/'trend.txt').read_text(),names)[1],sep='\n\n')
