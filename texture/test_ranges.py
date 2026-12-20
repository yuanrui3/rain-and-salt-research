"""Reconstruct primary counts and pooled margins directly from printed tile rows."""
from pathlib import Path
from fractions import Fraction as F
from itertools import product

ROOT = Path(__file__).parent
EPS = F(1,10**12)


def audit(report,text):
    values = {}
    for line in report.splitlines():
        row = line.split()
        if row[0] not in ('sites','blocks') or not row[1].isdigit() or not row[3].isdigit():
            continue
        kind,u,v,tile,e,i,c = row
        key = kind,int(u),int(v),int(tile)
        assert key not in values
        e,i,c = map(F,(e,i,c))
        assert abs(4*e+c-i)<=EPS
        values[key] = e,i
    tiles = range(72814,72822)
    grid = range(4)
    assert set(values)==set(product(['sites','blocks'],grid,grid,tiles))
    expected = []
    for kind in ('sites','blocks'):
        positions = []
        successes = 0
        for u,v in product(grid,grid):
            pairs = [values[kind,u,v,t] for t in tiles]
            mean_e,mean_i = [sum(col)/8 for col in zip(*pairs)]
            assert mean_e>EPS and mean_i<-EPS
            positions.append((mean_e,mean_i))
            successes += sum(e>EPS and i<-EPS for e,i in pairs)>=7
        limits = [f'{float(op(col)*10**6):+.4f}'.replace('-','−')
                  for col in zip(*positions) for op in (min,max)]
        expected.append('| '+' | '.join([kind.capitalize(),*limits,'16/16',f'{successes}/16'])+' |')
    assert [s for s in text.splitlines() if s.startswith(('| Sites |','| Blocks |'))]==expected


def run():
    report = (ROOT/'offsets.txt').read_text()
    text = (ROOT/'Averaging.md').read_text()
    audit(report,text)
    for a,b in ((report,text.replace('−0.1207','−0.1206')),
                (report,text.replace('3/16','4/16')),
                (report.replace('sites 0 0 72814','sites 0 0 72815'),text)):
        try:
            audit(a,b)
        except AssertionError:
            continue
        raise AssertionError('missed a damaged range, decision or position')
    print('PASS 256 tile records, pooled bounds, joint decisions and three faults')


if __name__=='__main__':
    run()
