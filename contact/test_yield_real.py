"""Compare real curves via their exact breakpoints and audit every smaller grid."""
from fractions import Fraction as Q
from pathlib import Path
from itertools import combinations_with_replacement
from math import comb
from yield_real import real_count,subdivisions,collision


def samples(x,p,c,q):
    # Scaled responses on an equally spaced grid. All arithmetic integral.
    return tuple(min(q*c,sum(max(0,q*v-j) for v in x)) for j in range(q*p+1))


def signature(x,p,c):
    # Unclipped line segments are determined by their integer endpoints.
    y = [sum(max(0,v-t) for v in x) for t in range(p+1)]
    clipped = tuple(min(c,z) for z in y)
    for j,(a,b) in enumerate(zip(y,y[1:])):
        if a>=c>b:
            return clipped,j+Q(a-c,a-b)
    return clipped,None


total = cases = failures = 0
for n in range(6):
    for p in range(6):
        words = list(combinations_with_replacement(range(p+1),n))
        for c in range(1,n*p+2):
            exact = len({signature(x,p,c) for x in words})
            assert exact==real_count(n,p,c)
            minimum = subdivisions(n,p,c)
            for q in range(1,n+2):
                observed = len({samples(x,p,c,q) for x in words})
                assert (observed==exact)==(q>=minimum)
                if q<minimum:
                    a,b = collision(n,p,c)
                    assert samples(a,p,c,q)==samples(b,p,c,q)
                    assert signature(a,p,c)!=signature(b,p,c)
                    failures += 1
            total += exact
            cases += 1
print('PASS',cases,'domains,',total,'real curves and',failures,'insufficient grids')


def independent(n,p,caps):
    # Count by building suffix histograms and choosing the multiplicity
    # of the first saturated side's boundary pressure separately.
    max_c = max(caps)
    dp = [[0]*max_c for j in range(n+1)]
    dp[0][0] = 1
    out = [0]*len(caps)
    for top in range(p+1):
        if top:
            for h in range(1,n+1):
                for d in range(top,max_c):
                    dp[h][d] += dp[h-1][d-top]
        # Prefix sums over excess avoid iterating over every pressure word.
        for h,row in enumerate(dp):
            if not any(row):
                continue
            partial = [0]
            for v in row:
                partial.append(partial[-1]+v)
            for j,c in enumerate(caps):
                if top==p:
                    out[j] += partial[c]
                else:
                    for copies in range(n-h+1):
                        out[j] += partial[c]-partial[max(0,c-h-copies)]
    return out


caps = [1,16,48,49,64,67,68]
expected = [8161,4560895,3695032088,4356733701,43054505590,65764809972,75571969913]
assert independent(32,255,caps)==expected
assert [real_count(32,255,c) for c in caps]==expected
assert real_count(32,255,80000)==comb(287,32)
for cap in caps:
    a,b = collision(32,255,cap)
    assert subdivisions(32,255,cap)==32
    assert samples(a,255,cap,31)==samples(b,255,cap,31)
    assert samples(a,255,cap,32)!=samples(b,255,cap,32)
print('PASS independent real counts and all seven byte-domain grid witnesses')

from yield_real import recover
seen = extra = 0
for n,p in ((0,2),(3,4),(4,3),(5,2)):
    for x in combinations_with_replacement(range(p+1),n):
        for cap in range(1,n*p+2):
            probes = []
            def exact(t):
                return min(cap,sum(max(0,v-t) for v in x))
            def oracle(t):
                probes.append(t)
                return exact(t)
            evaluate = recover(n,p,cap,oracle)
            assert probes[:p+1]==list(range(p+1)) and len(probes)<=p+2
            extra += len(probes)>p+1
            for j in range(7*p+1):
                t = Q(j,7)
                assert evaluate(t)==exact(t)
                seen += 1
            _,end = signature(x,p,cap)
            if end is not None:
                assert evaluate(end)==cap
print('PASS',seen,'fractional queries,',extra,'extra boundary observations')

doc = Path(__file__).with_name('YieldArchive.md').read_text()
table = [line for line in doc.splitlines() if line.startswith('| ')][2:]
for cap,n,row in zip(caps,expected,table,strict=True):
    assert row.startswith(f'| {cap} |') and row.endswith(f'| {n:,} | {(n-1).bit_length()} |')
assert expected[2]<2**32<expected[3]
print('PASS seven fractional table columns')

from xml.etree import ElementTree as ET
from yield_figure import draw
svg = Path(__file__).with_name('yield.svg').read_text()
assert svg==draw() and '(yield.svg)' in doc
root = ET.fromstring(svg)
for k,x in [(3,(1,1,1)),(2,(1,1,0))]:
    curve, = root.findall(f".//*[@id='ticks{k}']")
    points = [tuple(map(int,s.split(','))) for s in curve.attrib['points'].split()]
    assert len(points)==4
    for (u,v),t in zip(points,(Q(0),Q(1,2),Q(2,3),Q(1)),strict=True):
        assert (u-76)/Q(468)==t
        assert (346-v)/Q(210)==min(1,sum(max(0,y-t) for y in x))
print('PASS exact plotted values at all eight vertices')
