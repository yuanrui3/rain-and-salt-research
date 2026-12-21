"""Offline red snow compression test. No downloads."""
import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys
from curve import solve
from verify import check
from payload import direct, encode

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'snow-angle'))
from measure import DIGEST, ANGLES, scan


def trial(rows,t):
    ok,w = solve(rows,t)
    decoded = check(rows,t,ok,w)
    if not ok:
        return 'excluded'
    tight,w = solve(rows,t*Q(9,10))
    alt = check(rows,t*Q(9,10),tight,w)
    which = 'tight' if tight else 'original'
    try:
        data,err = encode(rows,*(alt if tight else decoded))
    except OverflowError:
        return f'feasible {which} overflow'
    return f'feasible {which} {len(data)} {err} '+('pass' if err<=t else 'fail')


def compare(rows):
    assert len(rows)==9 and all(len(r)==7 and min(r)>0 for r in rows)
    data,err = direct(rows)
    lines = [f'direct {len(data)} {err}']
    for pct in [1,2,5]:
        t = Q(pct,100)
        passed = []
        for i in [0,3,6,None]:
            group = rows if i is None else rows[i:i+3]
            label = 'pool' if i is None else 'S'+str(i//3+1)
            result = trial(group,t)
            passed.append(result.startswith('feasible'))
            lines.append(f'{pct} {label} {result}')
        assert not passed[-1] or all(passed[:3])
        counts = []
        for constant in (True,False):
            counts.append(sum(all(x*(1-t)<=y*(1+t) for i,x in enumerate(r)
                                  for y in (r if constant else r[i:])) for r in rows))
        assert counts[0]<=counts[1]
        assert not passed[-1] or counts[1]==9
        lines.append(f'{pct} controls {counts[0]} {counts[1]} '+('pass' if err<=t else 'fail'))
    return '\n'.join(lines)+'\n'


def calculate(raw):
    rows = []
    for name in DIGEST:
        cells = scan(name,raw[name])
        assert cells[700,0,30] is None
        for v in [45,60,70]:
            rows.append([cells[700,p,v] for p in ANGLES])
    return compare(rows)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',required=True,type=Path)
    args = parser.parse_args()
    print(calculate({n:(args.source/n).read_bytes() for n in DIGEST}),end='')
