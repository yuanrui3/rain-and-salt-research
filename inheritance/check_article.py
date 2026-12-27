"""Check the repair claims in both papers against the fixed neural archive."""
from decimal import Decimal as D
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def check(scores,omissions,radii,short,long):
    paths = ('CC','FC','CF')
    data = {}
    for row in scores.splitlines():
        if row.startswith('errors 10 3600 '):
            _,_,_,field,path,_,_,x,y,d = row.split()
            assert (field,path) not in data
            data[field,path] = (D(x)+D(y))*500,D(d)
    phrases = [f'{data["ice",path][0]:.3f} µm' for path in paths]
    for paper,link in [(short,'../inheritance/Results.md'),(long,'inheritance/Results.md')]:
        paragraph, = [s for s in paper.splitlines() if ']('+link+')' in s]
        assert re.findall(r'[0-9]+\.[0-9]+ µm',paragraph)==phrases
        assert 'inheritance/Omissions.md' in paper
    assert 'analytic material target' in short and 'shared neural decoder' in short
    assert 'inheritance/TargetRadius.md' in long
    for channel in ('rough','normal'):
        assert all(data[channel,path][1]==0 for path in paths)
        assert 0<data[channel,'FC'][0]<data[channel,'CC'][0]<data[channel,'CF'][0]
        first = [s.split() for s in radii.splitlines() if s.startswith(channel+' FC ')]
        assert {r[2] for r in first}=={'CC','CF'} and len(first)==2
        assert all(0<D(r[3])<D(r[5]) for r in first)
    rows = [s.split() for s in omissions.splitlines()[1:] if s.split()[1]=='3600']
    assert len(rows)==12
    removable = min(int(k) for r in rows for k in r[8:10])
    assert f'any {removable} pairs' in short
    assert f'any {removable} of the 164 synthetic pairs' in long
    assert scores.splitlines()[0]=='pairs 164'


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    files = ['inheritance/results.txt','inheritance/omissions.txt','inheritance/target_radius.txt',
             'article/ShortPaper.md','PAPER.md']
    args = [(ROOT/p).read_text() for p in files]
    check(*args)
    for i,old,new in [(3,'0.320 µm','0.320 mm'),(4,'any 20 of the 164','any 21 of the 164'),
                      (2,'normal FC CC','normal CC FC'),(3,'shared neural decoder','shared decoder')]:
        bad = args.copy()
        assert old in bad[i]
        bad[i] = bad[i].replace(old,new)
        try:
            check(*bad)
        except AssertionError:
            continue
        raise AssertionError('Accepted altered paper or table')
    print('PASS repair claims, units, material rankings and scope in both papers')
