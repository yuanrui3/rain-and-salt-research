"""Lower bounds for strict reversals of fixed full-light rankings."""
import sys
from pathlib import Path
import numpy as np
from kernel import strict_bound, EPS

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'sampling'))
from evaluate import cells
from law import reduce_nights


def union_lower(groups):
    # Shared assignments within groups. Independence applies only across groups.
    a,b = [max(groups[g]) for g in ('plane','outside')]
    return a,b,a+b-a*b


def validate_bound(lower, upper_log):
    assert 0 <= lower <= 1+EPS
    assert lower <= 10.**float(upper_log)+EPS


def numbers(values):
    return [f'{v:.15g}' for v in values]


def main():
    prior = (HERE.parent/'sampling'/'results.txt').read_text().splitlines()[1:]
    old, families = {}, {}
    for row in map(str.split,prior):
        if row[0]=='family':
            families[tuple(row[1:3])] = row[4]
        else:
            old[tuple(row[:5])] = row[5:]
    assert len(old)==72 and len(families)==6
    data = list(cells())
    print('step group family fixed draws gap sd m1 m2 m3 m4 m5 m6 EY EY2 lower')
    for n in (1,4,512):
        for target in ('forecast','material'):
            groups = {'plane':[], 'outside':[]}
            for key, d in data:
                if key[2]!=target:
                    continue
                header = (*key,str(n))
                previous = old.pop(header)
                estimate = strict_bound(reduce_nights(d,n))
                if estimate is None:
                    assert previous[2]=='raw_tie'
                    print(*header,'unranked')
                    continue
                mu,sd,mom,expect,low = estimate
                np.testing.assert_allclose([mu,sd],list(map(float,previous[:2])),atol=EPS,rtol=0)
                validate_bound(low,previous[2])
                if n!=512:
                    assert low <= int(previous[5])/int(previous[7])+EPS
                groups[key[1]].append(low)
                stats = ['-']*8 if sd==0 else numbers([*mom[1:],*expect])
                print(*header,*numbers([mu,sd]),*stats,*numbers([low]))
            assert all(len(values)==6 for values in groups.values())
            a,b,low = union_lower(groups)
            validate_bound(low,families.pop((target,str(n))))
            print('family',target,n,'plane outside union',*numbers([a,b,low]),
                  'above_0.05',int(low>.05))
    assert not old and not families


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    main()
