"""Retrospective sensitivity to two shared view corrections."""
from fractions import Fraction as F
from pathlib import Path

K = F(21,19)
BUDGETS = (F(0), F(1,100), F(1,50))


def load(root):
    specimens = {}
    for line in (root/'cross-view/bounds.txt').read_text().splitlines()[1:]:
        s, band, n, lo, hi, *angles = line.split()
        if band == '700':
            assert s not in specimens and n == '294' and lo == hi
            assert angles == ['45','0','70','60']
            specimens[s] = (1+F(lo))/(1-F(lo))
    assert sorted(specimens) == ['S1','S2','S3']
    cases = {'point': (F(1),F(1))}
    rows = (root/'aperture-balance/results.txt').read_text().splitlines()
    for line in rows[1:]:
        if line.startswith('radius_deg'):
            break
        radius, eta, lo, hi, *_ = line.split()
        if F(radius) == F(41,20):
            assert eta not in cases and 1 <= F(lo) <= F(hi)
            cases[eta] = F(lo), F(hi)
    assert list(cases) == ['point','0','1/10','1/4','1/2','3/4','1']
    return tuple(specimens.values()), cases


def threshold(rs, bound):
    # Correction ratio D = correction_B / correction_A.
    d = max(F(1), max(rs)/(K*bound))
    assert d <= min(rs)*K  # all corrected tolerance bands can reach at least 1
    return (d-1)/(d+1)


def status(rs, lo, hi, e):
    if e < threshold(rs,hi):
        return 'E'
    if e >= threshold(rs,lo):
        return 'F'
    return '?'


def rounded(x, up):
    n = -((-x*100000)//1) if up else (x*100000)//1
    return f'{n//1000}.{n%1000:03d}'


def table(root):
    rs, cases = load(root)
    for name,(lo,hi) in cases.items():
        a,b = threshold(rs,hi),threshold(rs,lo)
        row = [name, rounded(a,False), rounded(b,True)]
        for e in BUDGETS:
            row.append(status(rs,lo,hi,e)+' / '+''.join(status([r],lo,hi,e) for r in rs))
        yield '| '+' | '.join(row)+' |'


if __name__ == '__main__':
    print(*table(Path(__file__).resolve().parents[1]),sep=chr(10))
