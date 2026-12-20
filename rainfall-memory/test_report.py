"""End-to-end control on invented visits and identifier strings."""
from fractions import Fraction
from io import BytesIO, TextIOWrapper
from itertools import product

from archive import HEADER, collect
from report import analyze, exact


def fixture():
    rows = [','.join(HEADER)]
    for soil,level,t in product(('Loam (L)','Loamy sand (LS)','Sandy loam (SL)'),
                                 range(1,4), range(4,9)):
        points = [(0,1)]
        if (soil,level)==('Loam (L)',1):
            points = [(1,3),(11,2),(21,1)] if t==6 else [(1,1),(11,2),(21,3)]
        elif (soil,level)==('Sandy loam (SL)',3):
            points = [(t,1)]
        for h,a in points:
            rows.extend([f'{soil},{t},1,777,0.01,{level},a,{a},{h}']*3)
    return ('\n'.join(rows)+'\n').encode('ascii')


def run():
    with TextIOWrapper(BytesIO(fixture())) as stream:
        n,grid = collect(stream,version_one=True)
    report, witnesses = analyze(n,grid)
    lines = report.splitlines()
    assert lines[0:2] == ['selected_rows 165','cells_one_two_three 40 0 5']
    assert lines[3] == 'L R1 0 0 0 1 10 0 no'
    assert lines[-1] == 'SL R3 0.5 0 2 0 2 0 yes'
    assert len(witnesses)==9 and len(lines)==12
    assert all(row.endswith(' 0 0 0 0 0 0 yes') for row in lines[4:-1])
    assert exact(Fraction('1e-19'))=='0.0000000000000000001'
    for total,bad in ((1,grid),(n,{}),(n,dict(grid,extra=()))):
        try:
            analyze(total,bad)
        except ValueError:
            continue
        raise AssertionError('incomplete support accepted')
    print('PASS 165 invented rows, nine exact results, joint and conflicting assignments')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
