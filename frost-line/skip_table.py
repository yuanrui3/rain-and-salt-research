"""Check the omission counts against each file's original comparison."""
from fractions import Fraction as F
from math import inf
from pathlib import Path

HERE = Path(__file__).resolve().parent


def value(s):
    return inf if s=='inf' else F(s)


def describe(text,reference):
    prior = {}
    for row in reference.splitlines()[1:]:
        name,tag,n0,n1,b,a,*_ = row.split()
        assert (name,tag) not in prior
        prior[name,tag] = int(n0)+int(n1)-1,value(b),value(a)
    data = {}
    for row in text.splitlines()[1:]:
        name,tag,m,p,r,o,amount,runs,longest,indices = row.split()
        key = name,tag
        assert key not in data
        n,b,a = prior[key]
        m,p,r,o = map(int,(m,p,r,o))
        assert n==m and 0<=r<=p<=m and 0<=o<=p and b>=a
        if a<b:
            assert o==0
        if amount=='unreachable':
            assert a<b and r==0 and (runs,longest,indices)==('-','-','-')
            minimum = None
        else:
            minimum = int(amount)
            assert 0<=minimum<=m
            assert (minimum==0)==(a==b)
            if a<b:
                assert (minimum==1)==(r>0)
            assert int(runs)==int(minimum>0) and int(longest)==minimum
            witness = () if indices=='-' else tuple(map(int,indices.split(',')))
            assert len(witness)==minimum
            if witness:
                assert witness==tuple(range(witness[0],witness[0]+minimum))
                assert 1<=witness[0] and witness[-1]<=m
        data[key] = m,p,r,o,minimum,indices
    assert set(data)==set(prior)
    result = []
    for tag in ('common','first'):
        out = ['| File | Single omissions | Keep original limit | Reach it with updated flag | With saved flag | Minimum omissions | One minimum witness |',
               '|---|---:|---:|---:|---:|---|---|']
        for (name,rule),(m,p,r,o,minimum,indices) in data.items():
            if tag!=rule:
                continue
            desc = 'already tied' if minimum==0 else 'unreachable' if minimum is None else str(minimum)
            example = '—' if indices=='-' else indices
            out.append(f'| {name} | {m} | {p} | {r} | {o} | {desc} | {example} |')
        result.append('\n'.join(out))
    return data,result


if __name__=='__main__':
    print(*describe((HERE/'skip.txt').read_text(),(HERE/'trend.txt').read_text())[1],sep='\n\n')
