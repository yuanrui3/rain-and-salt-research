"""Absolute tolerance with the original observations and no change of support."""
from fractions import Fraction as F
from pathlib import Path
import sys
from check import check
from geometry import solve
from measure import read, HERE, BANDS
from spread import slope_test

GRID = 2**20
RULES = ('floor','zeros','uniform')


def radius(rule, s, e):
    assert s>=0 and e>=0 and rule in RULES
    if rule=='floor':
        return max(s,e)
    if rule=='zeros' and s>0:
        return s
    return e


def boxes(rows, rule, e):
    return [[(x-radius(rule,s,e), x+radius(rule,s,e)) for x,s in row] for row in rows]


def fit(rows, rule, e):
    data = boxes(rows,rule,e)
    return check(data,*solve(data))


def search(rows, rule):
    if fit(rows,rule,F(0)):
        return (0,0)
    if not fit(rows,rule,F(1)):
        return None
    left,right = 0,GRID
    while right-left>1:
        mid = (left+right)//2
        if fit(rows,rule,F(mid,GRID)):
            right = mid
        else:
            left = mid
    return left,right


def independent(rows, rule, e):
    transformed = []
    for row in reversed(rows):
        values = []
        for mean, spread in row:
            width = {'floor': spread + max(0,e-spread),
                     'zeros': spread if spread else e,
                     'uniform': e}[rule]
            values.append((mean,width))
        transformed.append(values)
    return transformed


def validate(rows, rule, left, right):
    assert right==left+1 and 0<=left<right<=GRID
    for index,expected in [(left,False),(right,True)]:
        e = F(index,GRID)
        data = independent(rows,rule,e)
        back = [[(x-h,x+h) for x,h in row] for row in data]
        assert back==boxes(rows,rule,e)[::-1]
        assert check(back,*solve(back))==expected
        if not expected:
            rejects = []
            for pair in BANDS[:3]:
                projected = [[row[j] for j in pair] for row in back]
                feasible = slope_test(data,pair,F(1))
                assert check(projected,*solve(projected))==feasible
                rejects.append(int(not feasible))
    return rejects


def measure(source):
    print('file rule low_index high_index reject_450_550 reject_450_750 reject_550_750 fit_005 fit_010')
    for line in (HERE/'inputs.txt').read_text(encoding='ascii').splitlines():
        digest,name = line.split()
        rows = read(source/name,digest)
        assert not fit(rows,'zeros',F(0))
        prior = {}
        for rule in RULES:
            bracket = search(rows,rule)
            assert bracket not in (None,(0,0)), (name,rule,bracket)
            left,right = bracket
            rejects = validate(rows,rule,left,right)
            decisions = []
            for e in (F(1,200),F(1,100)):
                ok = fit(rows,rule,e)
                if GRID*e<=left:
                    assert not ok
                if GRID*e>=right:
                    assert ok
                decisions.append(int(ok))
            prior[rule] = (left,right,*decisions)
            print(name,rule,left,right,*rejects,*decisions,flush=True)
        for other in ('zeros','uniform'):
            assert prior['floor'][1]<=prior[other][1]
            assert all(a>=b for a,b in zip(prior['floor'][2:],prior[other][2:]))


if __name__ == '__main__':
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit('Run with assertions and the directory of six text files')
    measure(Path(sys.argv[1]))
