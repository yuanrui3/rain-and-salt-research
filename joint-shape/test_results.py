"""Independent decimal recount of every table entry and input rejection tests."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from itertools import product
from measure_joint import HERE, PRIOR, read, summarize, compare, joint, Root, ZERO, CUTS


def value(text):
    def rational(raw):
        a,_,b = raw.partition('/')
        return D(a)/D(b or '1')
    u,v = text.split(':')
    return 100*(rational(u)+D(3).sqrt()*rational(v))


def verify_table(bounds, table):
    lines = table.splitlines()
    old = (PRIOR/'bounds.txt').read_text().splitlines()[1:]
    fields = bounds.splitlines()[1:]
    assert len(lines)==66 and len(fields)==len(old)==48
    cases = {}
    for prior,source,printed in zip(old,fields,lines[18:]):
        a,b,c = prior.split(),source.split(),printed.split()
        key = tuple(a[:3])
        assert key not in cases and a[:4]==b[:4] and c[:3]==b[:3]
        if a[3]=='missing_0':
            assert a==b==c
            cases[key] = None
            continue
        baseline = max(map(value,a[4::2]))
        score,gap = map(value,b[4:])
        assert abs(score-baseline-gap)<D('1e-40') and gap>=0
        assert c[3:]==[f'{v:.6f}' for v in (baseline,score,gap)]
        cases[key] = (baseline,score)
    assert len(cases)==48 and list(cases.values()).count(None)==18
    expected = list(product(('700','900','1300','1500'),('S1','S2','S3','all')))
    for line,key in zip(lines[1:17],expected):
        w,s,*numbers = line.split()
        assert key==(w,s)
        selected = [v for (site,band,angle),v in cases.items() if s in ('all',site) and w==band]
        good = [v for v in selected if v is not None]
        check = [len(good),selected.count(None)]
        for k in (0,1):
            check.extend(sum(row[k]>t for row in good) for t in (1,2,5))
        check.extend(sum(a<=t<b for a,b in good) for t in (1,2,5))
        assert list(map(int,numbers))==check
    return cases


def amended(text):
    lines = text.splitlines()
    yield '\n'.join(lines[:-1])
    yield text+lines[-1]+'\n'
    for i,bad in [(1,'S1 700 30 ok 0:0 0:0'),(2,'S1 700 45 missing_0'),
                  (2,lines[3]),(2,lines[2]+' extra'),(2,lines[2].replace(' ok ',' invalid '))]:
        yield '\n'.join(lines[:i]+[bad]+lines[i+1:])
    for tail in [('0:0','0:0'), ('1:0','1:0'), ('0:0','-1:0'), ('broken','0:0')]:
        yield '\n'.join(lines[:2]+['S1 700 45 ok '+' '.join(tail)]+lines[3:])


def tests():
    text = (HERE/'bounds.txt').read_text()
    counts = (HERE/'counts.txt').read_text()
    assert summarize(text)==counts
    with localcontext() as ctx:
        ctx.prec = 96
        cases = verify_table(text,counts)
        changes = {key:f'{b-a:.6f}' for key,pair in cases.items() if pair is not None
                   for a,b in (pair,) if b>a}
        assert changes == {
            ('S2','700','60'):'0.027223', ('S2','1300','60'):'0.026896',
            ('S2','1300','70'):'0.006696', ('S3','900','45'):'0.006019',
            ('S3','1300','60'):'0.015993', ('S3','1300','70'):'0.187057'}
        for wave,n,peak in zip(('700','900','1300','1500'),(9,9,6,6),
                               ('0.972761','0.666190','0.595605','12.439887')):
            pairs = [p for (_,w,_),p in cases.items() if w==wave and p is not None]
            assert len(pairs)==n and f'{max(b for a,b in pairs):.6f}' == peak
            for a,b in pairs:
                assert (a<=b<1 if wave!='1500' else 5<a<=b)
    assert joint([F(3)]*7)==ZERO
    assert compare([(t,t,ZERO) for t in CUTS])==[2,1,0,2,1,0,0,0,0]
    step = Root(F(1,10**25))
    assert compare([(t,t+step,step) for t in CUTS])==[2,1,0,3,2,1,1,1,1]
    for altered in amended(text):
        try:
            read(altered)
        except (ValueError,AssertionError):
            continue
        raise AssertionError('accepted a damaged table')
    return cases


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    tests()
    print('PASS 48 cases, independent regrouping, strict thresholds, 11 altered tables')
