"""Audit rounded grid deductions and replay decisions."""
from decimal import Decimal as D
from pathlib import Path


def audit(root):
    def read(name):
        return [line.split() for line in (root/name).read_text().splitlines()]
    text=(root/'StormResolution.md').read_text()
    direct,header,original,rounded=read('storm-proof.txt')
    assert D(direct[1])>D('1e-11')
    for r in [original,rounded]:
        value,guard,normal,limit,gap=map(D,r[1:])
        assert guard>=0 and normal>=0 and gap>D('1e-11')
        assert abs(value-guard-normal-limit-gap)<=D('3e-15')
    base=read('blend-endpoint.txt')
    coarse=[D(row[i]) for row in base[2:4] for i in [2,3,5]]
    target=sum((coarse[j]-D('1e-9'))*D(w) for j,w in zip([0,1,5],['.122','.045','.833']))
    assert abs(target-limit)<D('1e-15')
    for x in (value,guard,normal,value-guard-normal,limit):
        assert f'| {x*1000000:.3f} |' in text
    rows=read('storm-witness.txt')[1:]
    assert [r[0] for r in rows]==['original','byte']
    for row in rows:
        margins=[x-D(y) for x,y in zip(coarse,row[1:7],strict=True)]
        assert row[-1]=='pass' and min(margins)>D('1.01e-9')
        assert abs(min(margins)-D(row[-3]))<D('2e-15')
        assert D(row[-3])-D(row[-2])==D('1e-9')
    assert margins[-1]==min(margins)
    assert f'{min(margins):.10f}' in text
    assert 'one of 128 fits' in text


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    audit(Path(__file__).parent)
