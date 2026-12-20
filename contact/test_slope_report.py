"""Exercise exact comparisons and rejection of changed records on invented data."""
from fractions import Fraction as Q
from itertools import product

from risk_slope import compare
from slope_report import decide
from verify_slope import independent, audit


def test():
    grid = [(i,j) for j in range(1,12) for i in range(j+1)]
    for x,y in product(grid, repeat=2):
        assert independent(x,y) == compare(Q(*x),Q(*y))
    assert independent((2,7),(3,7)) == 'smaller'
    assert independent((0,1),(0,3)) == 'unresolved'
    assert independent((0,1),(1,2)) == 'smaller'
    examples = [('a','0'),('b','1/2'),('c','3/4'),('d','1'),('e','1')]
    witnesses, previous, report = [], [], []
    for i in range(52):
        for mode, size in examples:
            witnesses.append(f'case 0 {i} {mode} {size} 0 0 0 0 {size} 0 0')
            previous.append(f'support 0 {i} {mode} {size} 0')
        for a,b,old in [('a','b','unresolved'), ('b','c','unresolved' if i<13 else 'smaller'),
                        ('d','c','larger'), ('d','e','equal'), ('d','b','larger'), ('c','a','larger')]:
            previous.append(f'comparison 0 {i} {a} {b} {old}')
    for row in decide(previous):
        report.append('case '+' '.join(row))
    report.extend(['count zero smaller 52', 'count positive smaller 13',
                   'count agrees smaller 39', 'count original larger 52',
                   'count original equal 52', 'count agrees larger 104'])
    audit(report,witnesses,previous)
    try:
        list(decide([s.replace('c a larger','c a smaller') for s in previous]))
    except ValueError:
        pass
    else:
        raise AssertionError('conflicting direction accepted')
    for changed in (report[:-1], report+[report[0]], report+['open 0 a b 2'],
                    [s.replace('zero smaller 52','zero smaller 53') for s in report]):
        try:
            audit(changed,witnesses,previous)
        except AssertionError:
            continue
        raise AssertionError('invalid report accepted')
    print('PASS rational grid, synthetic counts and rejected conflicts')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
