"""Carry published per-reading errors into a nominal two-direction test."""
from fractions import Fraction as F
from pathlib import Path


def rows(path):
    return [line.split() for line in path.read_text().splitlines()]


def load(root):
    samples = ('S1','S2','S3')
    source = [r for r in rows(root/'cross-view/bounds.txt') if r[1]=='700']
    assert tuple(r[0] for r in source)==samples
    assert all(r[2]=='294' and r[3]==r[4] and r[5:]==['45','0','70','60'] for r in source)
    margins = tuple(F(r[3]) for r in source)
    assert all(0 < d < 1 for d in margins)
    scores = rows(root/'snow-code/scores.txt')
    assert scores[0][:2]==['direct','126'] and len(scores[0])==3
    limits = {'Direct, 126 bytes': (F(scores[0][2]),)*3}
    lattice = rows(root/'snow-code/lattice.txt')[1:]
    assert tuple(r[0] for r in lattice)==samples
    assert all(r[3]=='yes' and len(r)==11 for r in lattice)
    limits['Per specimen, 66 bytes total'] = tuple(up(F(r[6])) for r in lattice)
    for tol in (2,5):
        row, = [r for r in scores if r[:2]==[str(tol),'pool']]
        assert row[2:5]==['feasible','tight','46'] and row[6:]==['pass']
        limits[f'Pooled at {tol}%, 46 bytes'] = (up(F(row[5])),)*3
    return margins, limits


def up(e):
    assert 0 <= e < 1
    return e+(1+e)/2**24


def lower(d,e):
    assert 0 <= e < 1 and 0 < d < 1
    return max(F(0), (d-e)/(1-d*e))


def cell(d,e):
    x = lower(d,e)
    n = x*100000//1
    decision = 'yes' if x>F(1,20) else 'open'
    return f'{n//1000}.{n%1000:03d}% {decision}'


def table(root):
    ds, limits = load(root)
    for label,errors in limits.items():
        yield '| '+' | '.join([label]+[cell(d,e) for d,e in zip(ds,errors,strict=True)])+' |'


if __name__=='__main__':
    print(*table(Path(__file__).resolve().parents[1]),sep=chr(10))
