"""Reproduce a shape bound from the original scans or recount the derived table."""
import argparse
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys

from shape import evaluate, Root, ZERO, ONE, CUTS, ORDERS

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / 'snow-angle'
sys.path.insert(0, str(BASE))
import measure

LABELS = ('S1','S2','S3')
HEAD = 'sample nm zenith status then a:b and witnesses for orders 1..6'
COLUMNS = 'sample nm zenith strongest_orders maximum_pct first_above_1_2_5pct'


def witnesses(ties):
    return ','.join(':'.join(str(i*30) for i in ids) for ids in ties) or '-'


def calculate(sources):
    assert measure.calculate(sources) == (BASE/'bounds.txt').read_text()
    lines = [HEAD]
    for s, name in zip(LABELS,measure.DIGEST):
        grid = measure.scan(name,sources[name])
        for w,v in product(measure.BANDS, measure.VIEWS):
            y = [grid[w,p,v] for p in measure.ANGLES]
            row = [s,str(w),str(v)]
            if None in y:
                assert y[0] is None and all(t is not None and t>0 for t in y[1:])
                row.append('missing_0')
            else:
                row.append('ok')
                best = evaluate(y)
                for k in ORDERS:
                    r, ids = best[k]
                    row.extend((str(r),witnesses(ids)))
            lines.append(' '.join(row))
    return '\n'.join(lines)+'\n'


def read(text):
    lines = text.splitlines()
    base = (BASE/'bounds.txt').read_text().splitlines()[1:]
    keys = list(product(LABELS, measure.BANDS, measure.VIEWS))
    assert lines[0] == HEAD and len(lines)-1 == len(base) == len(keys)
    rows = {}
    for key, line, original in zip(keys,lines[1:],base):
        s,w,v,status,*pairs = line.split()
        assert (s,int(w),int(v)) == key and line.split()[:4] == original.split()[:4]
        if status == 'missing_0':
            assert not pairs
            rows[key] = None
            continue
        assert status == 'ok' and len(pairs) == 12
        scores = {}
        for k in ORDERS:
            value, trace = pairs[2*k-2:2*k]
            r = Root.parse(value)
            assert str(r) == value and r.sign() >= 0 and r < ONE
            assert (r == ZERO) == (trace == '-')
            if trace != '-':
                ties = [tuple(map(int,t.split(':'))) for t in trace.split(',')]
                assert ties == sorted(set(ties))
                for t in ties:
                    assert len(t) == k+1 and tuple(sorted(set(t))) == t
                    assert set(t) <= set(measure.ANGLES)
            if k == 1:
                assert r == Root(F(original.split()[6])) and trace == original.split()[7]
            scores[k] = r
        rows[key] = scores
    assert sum(row is not None for row in rows.values()) == 30
    return rows


def summarize(text):
    rows = read(text)
    lines = ['nm sample complete missing then counts above 1,2,5 percent for k1 k2 k3 k4 k5 k6 any']
    for w,s in product(measure.BANDS, LABELS+('all',)):
        group = [a for (sample,nm,v),a in rows.items() if nm==w and s in (sample,'all')]
        complete = [a for a in group if a is not None]
        fields = [w,s,len(complete),len(group)-len(complete)]
        for k in (*ORDERS,None):
            values = [a[k] if k else max(a.values()) for a in complete]
            fields.extend(sum(cut < r for r in values) for cut in CUTS)
        lines.append(' '.join(map(str,fields)))
    lines.append(COLUMNS)
    for (s,w,v),a in rows.items():
        if a is None:
            lines.append(f'{s} {w} {v} missing_0')
            continue
        r = max(a.values())
        strong = ','.join(str(k) for k in ORDERS if a[k] == r and r != ZERO) or '-'
        first = [next((str(k) for k in ORDERS if cut < a[k]),'-') for cut in CUTS]
        lines.append(f'{s} {w} {v} {strong} {100*r.decimal():.6f} ' + ' '.join(first))
    return '\n'.join(lines)+'\n'


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,help='Original optical directory')
    args = parser.parse_args()
    text = (HERE/'bounds.txt').read_text(encoding='ascii')
    if args.source:
        assert calculate({n:(args.source/n).read_bytes() for n in measure.DIGEST}) == text
    print(summarize(text),end='')
