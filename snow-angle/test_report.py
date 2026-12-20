"""Check individual bounds, comparison summaries and corrupted-input fixtures."""
from fractions import Fraction as F
from pathlib import Path
from measure import bounds, summarize, scan, DIGEST

HERE = Path(__file__).resolve().parent


def main():
    report = (HERE/'bounds.txt').read_text()
    rows = [s.split() for s in report.splitlines()[1:]]
    complete = [r for r in rows if r[3]=='ok']
    assert len(rows)==48 and len(complete)==30
    for row in rows:
        expected = row[2]=='30' or (row[2]=='45' and int(row[1])>=1300)
        assert (row[3]=='missing_0')==expected
    red = [r for r in complete if r[1]=='700']
    assert len(red)==9
    assert all(F(r[6])<F(36,10000) and F(r[14])>F(3,100) for r in red)
    assert sum(F(r[6])>0 for r in red)==7
    assert sum(F(r[14])>F(5,100) for r in red)==6
    assert all(r[10:12]==r[14:16] for r in red)
    strict = [r for r in complete if F(r[6])>F(1,20)]
    assert len(strict)==1 and strict[0][:3]==['S2','1500','60']
    assert strict[0][7]=='120:150' and F('0.0709')<F(strict[0][6])<F('0.07091')
    synthetic = list(zip(range(0,181,30),map(F,[3,1,3,1,3,1,3])))
    for order in ('increasing','decreasing','constant'):
        for relative in (False,True):
            val,ties = bounds(synthetic,order,relative)
            assert val==(F(1,2) if relative else 1)
            assert len(ties.split(','))==(12 if order=='constant' else 6)
    for check in (lambda:scan(next(iter(DIGEST)),b'changed'),
                  lambda:summarize(report.replace('missing_0','ok',1)),
                  lambda:summarize(report+report.splitlines()[1]+'\n')):
        try:
            check()
        except AssertionError:
            continue
        raise AssertionError('accepted altered input')
    print('PASS coverage, red and infrared controls, ties and altered inputs')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    main()
