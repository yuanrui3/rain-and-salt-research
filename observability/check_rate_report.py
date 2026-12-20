"""Independently compare rate-limited findings to the released trace analysis."""
from collections import Counter
from decimal import Decimal as D
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EPS = D('1e-12')


def sign(x):
    return int(x > EPS)-int(x < -EPS)


def classify(target,outer,witness):
    if not sign(target):
        return 'tie'
    i = int(target<0)
    if sign(outer[i])==sign(target):
        return 'certified'
    if not sign(witness[i]):
        return 'tie'
    if sign(witness[i]) != sign(target):
        return 'reversal'
    return 'unresolved'


def audit(base,report):
    earlier = {}
    for line in base.splitlines():
        r = line.split()
        if r[:1]==['loss'] and r[3]=='repeated':
            earlier[r[1],r[2]] = tuple(map(D,r[6:9]))
    assert len(earlier)==4
    rows = iter(report.splitlines())
    assert next(rows)=='step channel bound baseline one_low one_high first crossing before at decision'
    counts = Counter()
    for step,channel in (('2','normal'),('2','roughness'),('10','normal'),('10','roughness')):
        target,lo,hi = earlier[step,channel]
        assert target>EPS and lo<0<hi
        decisions,brackets,costs = [],[],[]
        for name in (('outer','witness') if channel=='normal' else ('exact',)):
            row = next(rows).split()
            assert len(row)==11 and row[:3]==[step,channel,name]
            x,l,h = map(D,row[3:6])
            assert abs(x-target)<=EPS and l<=x+EPS and h>=x-EPS
            assert l>=lo-EPS and h<=hi+EPS
            brackets.append((l,h))
            decisions.append(row[-1])
            if row[6]=='-':
                assert row[7:10]==['unavailable','-','-'] and l>EPS
                costs.append(257)
                continue
            k = int(row[6])
            costs.append(k)
            before,at = map(D,row[8:10])
            assert 1<=k<=256 and before>EPS and at<=EPS
            assert row[7]==('tie' if abs(at)<=EPS else 'cross')
            assert (k==1)==(l<=EPS)
            if k==1:
                assert abs(before-x)<=EPS and abs(at-l)<=EPS
            else:
                assert before<=l+EPS
        a,b = brackets[0],brackets[-1]
        assert a[0]<=b[0]+EPS and a[1]>=b[1]-EPS and costs[0]<=costs[-1]
        verdict = classify(target,a,b)
        assert all(v==verdict for v in decisions)
        counts[verdict]+=1
    assert next(rows)=='one_trace certified tie reversal unresolved'
    assert next(rows).split()==['counts',*(str(counts[k]) for k in
                                        ('certified','tie','reversal','unresolved'))]
    assert next(rows,None) is None


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    archive = (ROOT/'rates.txt').read_text()
    baseline = (ROOT/'traces.txt').read_text()
    audit(baseline,archive)
    rows = archive.splitlines()
    for column,value in ((3,'99'),(4,'-99'),(6,'500'),(10,'inverted')):
        fields = rows[1].split()
        fields[column] = value
        changed = '\n'.join([rows[0],' '.join(fields),*rows[2:]])
        try:
            audit(baseline,changed)
        except AssertionError:
            continue
        raise AssertionError('changed report accepted')
    print('PASS trace baseline, decisions, containment, budgets and four faults')
