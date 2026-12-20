"""Generate or audit joint angular bounds. Source files remain external."""
import argparse
from decimal import localcontext
from itertools import product
from pathlib import Path
import sys

from check import verify, high_precision
from solver import optimize

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / 'angular-shape'
sys.path.insert(0,str(PRIOR))
import report as previous
from shape import Root, ZERO, ONE, NODES, CUTS

SCANS = previous.measure
HEAD = 'sample nm zenith status joint gap'
GROUPS = 'nm sample eligible missing separate_1_2_5 joint_1_2_5 added_1_2_5'
VALUES = 'sample nm zenith separate_pct joint_pct gap_percentage_points'


def joint(values):
    y = [Root(v) for v in values]
    answer = optimize(NODES,y,ONE)
    verify(NODES,y,answer,ONE)
    high_precision(NODES,y,answer)
    return answer[0]


def calculate(sources):
    old = (PRIOR/'bounds.txt').read_text(encoding='ascii')
    # Reproduce the earlier measurements and mask before solving anything.
    assert previous.calculate(sources) == old
    prior = previous.read(old)
    lines = [HEAD]
    for s,name in zip(previous.LABELS,SCANS.DIGEST):
        grid = SCANS.scan(name,sources[name])
        for w,v in product(SCANS.BANDS,SCANS.VIEWS):
            y = [grid[w,p,v] for p in SCANS.ANGLES]
            bounds = prior[s,w,v]
            if bounds is None:
                assert y[0] is None and all(a is not None and a>0 for a in y[1:])
                lines.append(f'{s} {w} {v} missing_0')
                continue
            assert all(a is not None and a>0 for a in y)
            value = joint(y)
            diff = value-max(bounds.values())
            assert not diff < ZERO
            lines.append(f'{s} {w} {v} ok {value} {diff}')
    return '\n'.join(lines)+'\n'


def read(text):
    prior = previous.read((PRIOR/'bounds.txt').read_text(encoding='ascii'))
    lines = text.splitlines()
    assert lines[0] == HEAD and len(lines) == len(prior)+1
    result = {}
    for key,line in zip(prior,lines[1:]):
        s,w,v,status,*fields = line.split()
        assert (s,int(w),int(v)) == key
        if prior[key] is None:
            assert status == 'missing_0' and not fields
            result[key] = None
        else:
            assert status == 'ok' and len(fields)==2
            value,gap = map(Root.parse,fields)
            assert [str(value),str(gap)] == fields
            bound = max(prior[key].values())
            assert not gap < ZERO and value < ONE and bound+gap == value
            result[key] = (bound,value,gap)
    assert sum(x is not None for x in result.values()) == 30
    return result


def compare(rows):
    old = [sum(t<a for a,b,g in rows) for t in CUTS]
    new = [sum(t<b for a,b,g in rows) for t in CUTS]
    added = [sum(t<b and not t<a for a,b,g in rows) for t in CUTS]
    assert added == [j-i for i,j in zip(old,new)]
    return old+new+added


def summarize(text):
    data = read(text)
    lines = [GROUPS]
    for w,s in product(SCANS.BANDS,previous.LABELS+('all',)):
        group = [row for (sample,wave,_),row in data.items() if w==wave and s in (sample,'all')]
        eligible = [row for row in group if row is not None]
        row = [w,s,len(eligible),len(group)-len(eligible),*compare(eligible)]
        lines.append(' '.join(map(str,row)))
    lines.append(VALUES)
    with localcontext() as ctx:
        ctx.prec = 80
        for (s,w,v),row in data.items():
            fields = 'missing_0' if row is None else ' '.join(f'{100*x.decimal():.6f}' for x in row)
            lines.append(f'{s} {w} {v} {fields}')
    return '\n'.join(lines)+'\n'


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,help='Directory with the three original scans')
    args = parser.parse_args()
    source = (HERE/'bounds.txt').read_text(encoding='ascii')
    if args.source:
        assert calculate({k:(args.source/k).read_bytes() for k in SCANS.DIGEST}) == source
    print(summarize(source),end='')
