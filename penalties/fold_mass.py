"""Move probability mass among four fixed folds to the nearest exact tie."""
from fractions import Fraction as F
from pathlib import Path
from math import sqrt

CHANNELS = ('ice','byte_rough','byte_normal','continuous_rough','continuous_normal')
COUNTS = (45,42,39,38)
ORIGINAL = tuple(F(n,164) for n in COUNTS)
UNIFORM = (F(1,4),)*4


def dot(a,b):
    return sum(x*y for x,y in zip(a,b,strict=True))


def tv(p,q):
    return sum(abs(x-y) for x,y in zip(p,q,strict=True))/F(2)


def nearest(p,d):
    gap = dot(p,d)
    if gap == 0:
        return tuple(p)
    signed = [x if gap>0 else -x for x in d]
    sink = signed.index(min(signed))
    if signed[sink] > 0:
        return None
    left = abs(gap)
    q = list(p)
    for i in sorted(range(len(p)),key=signed.__getitem__,reverse=True):
        gain = signed[i]-signed[sink]
        if gain == 0:
            break
        mass = min(q[i], F(left)/gain)
        q[i] -= mass
        q[sink] += mass
        left -= gain*mass
        if left == 0:
            assert sum(q)==1 and min(q)>=0 and dot(q,d)==0
            return tuple(q)
    raise AssertionError('feasible tie not reached')


def data():
    rows = {}
    for line in Path(__file__).with_name('influence.txt').read_text().splitlines():
        r = line.split()
        if r[0]=='score' and r[1] in CHANNELS and (r[2]=='all' or r[2].startswith('fold')):
            assert (r[1],r[2]) not in rows
            rows[r[1],r[2]] = int(r[3]),F(r[4])**2,F(r[5])**2,r[7]
    assert len(rows)==20+5
    for name in CHANNELS:
        sizes,a,b,_ = zip(*(rows[name,f'fold{i}'] for i in range(4)))
        assert sizes==COUNTS
        n,x,y,label = rows[name,'all']
        assert n==164
        for field,value in ((a,x),(b,y)):
            assert abs(sqrt(dot(ORIGINAL,field))-sqrt(value)) < 1e-13
        d = tuple(v-u for u,v in zip(a,b,strict=True))
        assert direction(dot(ORIGINAL,d))==direction(y-x)==label
        yield name,d


def direction(x):
    return 'H' if x>0 else 'L' if x<0 else 'T'


def report():
    print('uniform',tv(ORIGINAL,UNIFORM))
    for name,d in data():
        q = nearest(ORIGINAL,d)
        value = 'unavailable' if q is None else f'{float(tv(ORIGINAL,q)):.8f}'
        print(name,direction(dot(ORIGINAL,d)),direction(dot(UNIFORM,d)),value)


if __name__=='__main__':
    report()
