"""Check the manuscript's trace comparison against fixed signed-error reports."""
from decimal import Decimal as D
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def verify(text, report):
    rows = [s.split() for s in report.splitlines()]
    phases = {tuple(r[1:3]):tuple(map(int,r[3:])) for r in rows
              if r[0]=='phase' and r[1]!='step'}
    assert set(phases)==set(product(('2','10'),('0','1','2','3')))
    assert all(1 <= n <= 512 and 1 <= hi <= 513-n and n*hi >= 512
               for n,hi in phases.values())
    cells = {tuple(r[1:4]):r[4:] for r in rows if r[0]=='loss' and r[1]!='step'}
    assert set(cells)==set(product(('2','10'),('normal','roughness'),('independent','repeated')))
    for step,channel in product(('2','10'),('normal','roughness')):
        free = cells[step,channel,'independent']
        linked = cells[step,channel,'repeated']
        assert free[:3] == linked[:3]
        for r in (free,linked):
            neural,table,gap,lo,hi,all_lo,all_hi = map(D,r[:7])
            assert neural > table >= 0 and abs(neural-table-gap)<D('1e-18')
            assert all_lo<=lo<0<gap<=hi<=all_hi and r[7:]==['1','reversal']
        assert D(free[3])<=D(linked[3]) and D(free[4])>=D(linked[4])
    a,b = (D(x)*10**6 for x in cells['2','normal','repeated'][:2])
    expected = f'{a:.3f} millionths for the network and {b:.3f} millionths for the table'
    assert text.count(expected)==1
    assert text.count('one site on 128 nights, or 512 outputs')==1
    assert text.count('(observability/TraceResults.md)')==1


def check_rates(text,old,rates):
    previous, = [r for r in map(str.split,old.splitlines())
                 if r[:4]==['loss','2','normal','repeated']]
    wide, = [r for r in map(str.split,rates.splitlines()) if r[:3]==['2','normal','outer']]
    feasible, = [r for r in map(str.split,rates.splitlines()) if r[:3]==['2','normal','witness']]
    old_width = (D(previous[8])-D(previous[7]))*10**6
    new_width = (D(wide[5])-D(wide[4]))*10**6
    a,b = (D(x)*10**6 for x in feasible[3:5])
    assert 0<new_width<old_width and D(wide[4])*10**6<=b<0<a
    assert f'from {old_width:.4f} to {new_width:.4f} millionths' in text
    assert f'from +{a:.4f} to −{-b:.4f} millionths' in text
    assert feasible[6:8]==['1','cross'] and feasible[10]=='reversal'


if __name__ == '__main__':
    paper = ROOT/'PAPER.md'
    text = (paper if paper.exists() else ROOT/'Manuscript.md').read_text()
    data = (ROOT/'observability/traces.txt').read_text()
    verify(text,data)
    rates = (ROOT/'observability/rates.txt').read_text()
    check_rates(text,data,rates)
    try:
        check_rates(text.replace('−10.6116','−10.9833'),data,rates)
    except AssertionError:
        pass
    else:
        raise AssertionError('outer bound substituted for a feasible result')
    for a,b in ((text.replace('1.909 millionths','1.908 millionths'),data),
                (text,data.replace('1 reversal','1 tie',1))):
        try:
            verify(a,b)
        except AssertionError:
            continue
        raise AssertionError('accepted a corrupted claim')
    print('PASS original trace rankings, all eight ranges, rate comparison and three faults')
