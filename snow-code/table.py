"""Regenerate manuscript tables from derived comparisons and earlier bounds."""
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent


def percent(r):
    return f'{float(100*r):.6f}%'


def tables(report,bounds):
    controls = [line.split() for line in bounds.splitlines()[1:]
                if line.split()[1]=='700' and line.split()[3]=='ok']
    assert len(controls)==9
    lines = report.splitlines()
    assert len(lines)==16
    label,size,value = lines[0].split()
    direct = F(value)
    assert (label,size)==('direct','126') and direct>=0
    header = ['| Tolerance | S1 | S2 | S3 | Shared across all | Constant rows | Independent monotone rows | Direct |',
              '|---|---|---|---|---|---:|---:|---|']
    detail = ['| Tolerance | Group | Solver target | Bytes | Largest relative error | After rounding |',
              '|---|---|---|---:|---:|---|']
    previous = [False]*4
    for index,pct in enumerate([1,2,5]):
        t = F(pct,100)
        present = []
        for i,name in enumerate(['S1','S2','S3','pool']):
            fields = lines[1+index*5+i].split()
            assert fields[:2]==[str(pct),name]
            if fields[2:]==['excluded']:
                assert not previous[i]
                present.append(False)
                continue
            present.append(True)
            assert fields[2]=='feasible' and fields[3] in ('tight','original')
            target = t*(F(9,10) if fields[3]=='tight' else 1)
            if fields[4:]==['overflow']:
                detail.append(f'| {pct}% | {name} | {percent(target)} | — | overflow | fail |')
                continue
            n,r,outcome = fields[4:]
            assert int(n)==(46 if i==3 else 22)
            assert F(r)>=0 and outcome==('pass' if F(r)<=t else 'fail')
            detail.append(f'| {pct}% | {name} | {percent(target)} | {n} | {percent(F(r))} | {outcome} |')
        assert not present[3] or all(present[:3])
        previous = present
        c,m = [sum(F(row[col])<=t for row in controls) for col in (14,6)]
        outcome = 'pass' if direct<=t else 'fail'
        assert lines[5+index*5]==f'{pct} controls {c} {m} {outcome}'
        assert not present[3] or m==9
        detail.append(f'| {pct}% | direct | — | 126 | {percent(direct)} | {outcome} |')
        decisions = ' | '.join('yes' if b else 'no' for b in present)
        header.append(f'| {pct}% | {decisions} | {c}/9 | {m}/9 | {outcome} |')
    return '\n'.join(header), '\n'.join(detail)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    blocks = tables((HERE/'scores.txt').read_text(),(HERE.parent/'snow-angle'/'bounds.txt').read_text())
    print(*blocks,sep='\n\n')
