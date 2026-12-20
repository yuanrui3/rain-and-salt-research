"""Check the published tables, graphic and selected cases against archived values."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from pathlib import Path
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent


def check(text, chart, paper):
    groups = defaultdict(Counter)
    points = defaultdict(set)
    cases = {}
    eligible = {}
    for line in (HERE/'admissible.txt').read_text().splitlines():
        _,e,x,m,s,r,p,c,t,u = line.split()
        r,p,c = map(Q,(r,p,c))
        k = (e,m,int(x))
        spans = [tuple(map(Q,v.split(':'))) for v in s.split(',')]
        cases[k] = spans,r,p,c,Q(t),Q(u)
        two = len(spans)==2 and all(a==b for a,b in spans)
        if two:
            points[e,m].add(int(x))
        positive = spans[0][0] < spans[-1][1]
        assert positive == (r>Q('1e-10'))
        if positive:
            eligible[k] = round(p/r,9), round(c/r,9)
        for g in ((e,m),('all','all')):
            row = groups[g]
            row['connected' if len(spans)==1 else 'disconnected'] += 1
            row['positive' if positive else 'zero'] += 1
            if p > r+Q('1e-9'):
                row['path'] += 1
            if c > p+Q('1e-9'):
                row['consistent'] += 1
            if two:
                row['two'] += 1

    keys = 'connected disconnected zero positive path consistent two'.split()
    assert len(cases)==260 and len(eligible)==215
    counts = tuple(groups['all','all'][key] for key in keys)
    assert counts == (204,56,45,215,176,48,16)
    assert tuple(groups['1','levels'][key] for key in keys) == (13,0,0,13,13,0,0)
    primary = [float(p-r) for (e,m,x),(_,r,p,*rest) in cases.items() if (e,m)==('1','levels')]
    assert f'{min(primary):.2e}' == '1.33e-09' and f'{max(primary):.2e}' == '7.68e-08'
    assert '1.33 × 10⁻⁹ to 7.68 × 10⁻⁸' in text
    found, isolated = {}, {}
    for line in text.splitlines():
        if not line.startswith('| '):
            continue
        columns = [v.strip() for v in line.split('|')[1:-1]]
        if len(columns)==9 and columns[0]!='e':
            e,m,*numbers = columns
            found[e,m.lower()] = tuple(map(int,numbers))
        elif len(columns)==3 and columns[0]!='Report':
            m,e,xs = columns
            isolated[e,m.lower()] = set(map(int,xs.replace('−','-').split(',')))
    assert found == {k:tuple(g[key] for key in keys) for k,g in groups.items()}
    assert isolated == points
    peaks = set()
    for label,i in [('path',0),('consistent',1)]:
        maximum = max(values[i] for values in eligible.values())
        top = {k for k,v in eligible.items() if v[i] == maximum}
        assert len(top)==(86 if i==0 else 16)
        assert maximum == (Q('1.000205385') if i==0 else 2)
        if i:
            assert top == {(e,m,x) for (e,m),xs in points.items() for x in xs}
        for e,m,x in top:
            peaks.add(f'peak {label} {float(maximum):.9f} {e} {m} {x}')
    raw = (HERE/'admissible_summary.txt').read_text().splitlines()
    assert {line for line in raw if line.startswith('peak ')} == peaks
    assert '1.000205385' in text and '48 of the 56' in text
    assert '48 of 56' in paper and '16 two-point' in paper

    svg = ET.fromstring(chart)
    diamonds = [el.get('d') for el in svg if el.get('fill') == '#B94C20']
    bars = [el.get('d') for el in svg if el.get('stroke') == '#007A71']
    assert len(diamonds)==4 and len(bars)==5
    expected = []
    for j,k in enumerate([('1','levels',-6),('1','final',-6),('0','final',-6)]):
        spans,r,p,c,t,u = cases[k]
        y = 195+83*j
        assert abs(float(diamonds[j+1].split()[1])-(315+500*float(t)))<.0001
        label = f'{float(c/r):.3f}×'
        assert any(el.text==label and el.get('y')==str(y+7) for el in svg)
        for a,b in spans:
            expected.append(f'M{315+round(float(a)*500,4)} {y} H{315+round(float(b)*500,4)}')
    assert expected == bars
    _,r,p,c,t,u = cases['1','final',-6]
    assert u == Q(1,4) and round(float(p),6)==.000595 and round(float(c),6)==.000892


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    text = (HERE/'AdmissibleResults.md').read_text()
    chart = (HERE/'admissible.svg').read_text()
    paper = (HERE.parent/'PAPER.md').read_text()
    check(text,chart,paper)
    for a,b,c in [(text.replace('204 | 56','205 | 55'), chart,paper),
                  (text,chart.replace('1.501×','1.000×'),paper),
                  (text,chart,paper.replace('48 of 56','47 of 56'))]:
        try:
            check(a,b,c)
        except AssertionError:
            continue
        raise AssertionError('modified claim accepted')
    print('PASS intervals, two tables, both maximal ratios, chart and three mutations')
