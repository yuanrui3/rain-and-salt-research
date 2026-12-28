"""Exact forward interval propagation independent of interval pair selection."""
from fractions import Fraction as F
from itertools import product,combinations
from contact_bias_decision import decide
from contact_slew import GRID,ROOT,records,release


def feasible(final,group,r,s):
    p,q = s.numerator,s.denominator
    m = q*(20-2*r)
    a,b = -m,m
    for t in range(13):
        if group=='reset' and t==6:
            a,b = -m,m
        a,b = max(-m,a-p),min(m,b+p)
        if t<2:
            a,b = max(a,-2*r*q),min(b,2*r*q)
        if t>=10:
            y = final[t-10]*q
            h = (10+2*r)*q
            a,b = max(a,y-h),min(b,y+h)
        if a>b:
            return False
    return True


def check(y,group,r):
    got = release(y,group,r)
    assert (got!=0)==(decide([0]*10+list(y),group,r)=='censored')
    # Include all positive differences between clipped interval endpoints.
    b = 20-2*r
    ends = {t:{max(-b,min(b,z+sign*(10+2*r))) for sign in (-1,1)}
            for t,z in enumerate(y,10)}
    if group=='channel':
        ends[1] = {-min(2*r,b),min(2*r,b)}
    points = {F(0),F(40),F(1,2),F(1),F(2),F(4)}
    for i,j in combinations(sorted(ends),2):
        for x,z in product(ends[i],ends[j]):
            points.add(F(abs(z-x),j-i))
    if got is not None:
        assert got in points
    for speed in points:
        assert feasible(y,group,r,speed)==(got is not None and speed>=got)
    return got


assert check((14,-14,0),'channel',1)==4
assert check((0,0,11),'channel',0)==F(1,11)
for group in ('channel','reset'):
    for r in range(11):
        assert check((0,31,0),group,r) is None
        assert check((0,30,0),group,r) is not None
lines = (ROOT/'contact-slew.txt').read_text().splitlines()
assert len(lines)==46
for line,(group,r) in zip(lines[1:23],product(('channel','reset'),range(11)),strict=True):
    times = [check(y,group,r) for y in product(GRID,repeat=3)]
    values = [sum(t is None or t>v for t in times) for v in [0,F(1,2),1,2,4,40]]
    first = min((t for t in times if t is not None and t>0),default='-')
    assert line.split()==list(map(str,[group,r,*values,first]))
cases = records()
assert len(cases)==11
assert {(row.split()[0],row.split()[1]) for row in lines[24:]}==set(product(cases,('channel','reset')))
for line in lines[24:]:
    name,group,*out = line.split()
    y = [v[0] for v in cases[name][1]['signed'][10:13]]
    for r,value in enumerate(out):
        t = check(y,group,r)
        assert value==('inf' if t is None else str(t))
    assert out==(['inf'] if name=='late-return' else ['0'])*11

article = (ROOT/'ContactSlew.md').read_text()
for i,title in [(1,'Continuous'),(12,'Reset'),(2,'Continuous or reset'),(13,'Continuous or reset')]:
    group,r,*counts,first = lines[i].split()
    assert '| '+title+' | '+r+' µm | '+' | '.join(counts)+' |' in article
assert 'no intermediate thresholds' in article
assert '1/11 µm/s' in article and 'At 4 µm/s' in article
