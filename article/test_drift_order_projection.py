"""Check rounding cells independently and resolve signed terms in decimal."""
from decimal import Decimal as D, getcontext
from functools import lru_cache
from fractions import Fraction as F
import numpy as np
from drift_order_projection import HERE,paths,predictions,inside,rounded,SCALE,coordinates,decompose
from test_drift_order_folds import scalar

getcontext().prec = 60


@lru_cache(None)
def normal(v):
    y = list(map(D,v))
    length = sum(a*a for a in y).sqrt()
    return tuple(a/length for a in y)


def cell_check(v):
    # Only accept strict containment with ample separation at this precision.
    for t,q in zip(normal(v),v,strict=True):
        prev = np.nextafter(np.float16(q),np.float16(-np.inf))
        nxt = np.nextafter(np.float16(q),np.float16(np.inf))
        assert D(float(prev))+D(q)+D('1e-45')<2*t<D(q)+D(float(nxt))-D('1e-45')


def decimal_terms(x,raw,wide):
    sums = [D(0)]*12
    for arm,sign in enumerate([-1,1]):
        for i in range(164):
            for j in range(16):
                vectors = [tuple(map(float,v)) for v in raw[arm,i,:,j]]
                u = [normal(v) for v in vectors]
                def delta(v):
                    a,b,c,d = map(D,v)
                    return (c-a)-(d-b)
                for k in range(3):
                    for channel,data in enumerate([x,wide,raw]):
                        v = delta(map(float,data[arm,i,:,j,k]))
                        sums[3*channel+k] += sign*v*v
                    unit = delta(t[k] for t in u)
                    remainder = v-unit
                    sums[9] += sign*unit*unit
                    sums[10] += sign*2*unit*remainder
                    sums[11] += sign*remainder*remainder
    return [float(t/(164*16)) for t in sums]


# Midpoint between 1 and 1 + 2^-10 rounds to 1.
assert inside(2049,2048**2,1.) and not inside(2049,2048**2,1+2**-10)
assert inside(-2049,2048**2,-1.)
# A constructed unit direction outside the fixture breaks round-trip identity.
x = F(1341,10000)
z = (1-(D(x.numerator)/D(x.denominator))**2).sqrt()
example = (float(x),0.,float(z))
v = scalar(example)
assert v['raw']==(0.1341552734375,0.,0.9912109375)
assert v['repack']==rounded(v['raw'])==(0.1341552734375,0.,0.99072265625)
for a,q in zip([D('0.1341'),D(0),z],v['raw'],strict=True):
    assert D(float(np.nextafter(np.float16(q),np.float16(-np.inf))))+D(q)<2*a
    assert 2*a<D(q)+D(float(np.nextafter(np.float16(q),np.float16(np.inf))))
report = (HERE/'drift-order-projection.txt').read_text().splitlines()
assert len(report)==36
fold = (HERE/'drift-order-folds.txt').read_text().splitlines()
changes = []
for k,base,_ in predictions():
    row = report[k+1].split()
    rows = fold[5*k+1:5*k+6]
    p = dict(paths(base))
    raw = p['raw']
    assert np.array_equal(raw,p['repack'])
    keys = set(map(tuple,raw.reshape(-1,3).tolist()))
    assert list(map(int,row[:21]))==[k,len(keys)]+[0]*19
    for key in keys:
        cell_check(key)
        assert rounded(key)==key
    if any(r.split()[5]!=rows[0].split()[5] for r in rows):
        changes.append(k)
    values = [*coordinates(base),*coordinates(p['wide']),*coordinates(raw),*decompose(raw)]
    np.testing.assert_allclose(list(map(float,row[21:])),values,rtol=0,atol=1e-18)
    assert abs(sum(values[6:9])-sum(values[9:]))<=1e-18
    for i in range(3):
        a,b = map(float,rows[[0,1,4][i]].split()[2:4])
        assert abs(b*b-a*a-sum(values[3*i:3*i+3]))<=1e-18
    if k==29 or k in changes:
        np.testing.assert_allclose(decimal_terms(base,raw,p['wide']),values,rtol=0,atol=1e-18)
assert changes==[29]
for line,tag,count in zip(report[-2:],['original','reassigned'],[1,32],strict=True):
    assert line.split()==[tag,'assignments_nonzero',str(count)]+['0']*19
