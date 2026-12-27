"""Calibration from paired, keyed synthetic luminance patches."""
from itertools import product
from math import fsum
import calibrate as c
from test_calibrate import fixture,example
from control_faults import strict

U = 2.**-13
MULT = (1,.5,.75,.5,1,1.25)
KINDS = ('locked','return','positive','negative')
PIXELS = tuple(product(range(2),range(2),range(3)))
KEYS = frozenset((g,k,*p) for g in range(6)
                 for k in KINDS[:2 if g<3 else 4] for p in PIXELS)
MODES = ('patch','pixel','pooled','absolute')


def streams():
    change = ((9,-4,-2),(-5,-2,-2),(4,1,1),(1,2,-3))
    pos = ((6,8,10),(5,4,9),(8,8,5),(9,7,8))
    neg = ((-7,-4,-7),(-9,-8,-7),(-9,-10,-8),(-8,-7,-6))
    a,b = [],[]
    for key in sorted(KEYS):
        g,k,v,h,i = key
        j = 2*v+h
        x = 128+9*j+i
        if k in KINDS[:2]:
            delta = MULT[g]*change[j][i]*(.5 if k=='locked' else 1.)
        else:
            delta = (pos if k=='positive' else neg)[j][i]
        a.append((key,U*x))
        b.append((key,U*(x+delta)))
    return a,b


def index(stream):
    values = {}
    for key,x in stream:
        if (type(key) is not tuple or len(key)!=5 or type(key[1]) is not str or
            any(type(key[i]) is not int for i in (0,2,3,4)) or key not in KEYS or key in values):
            raise ValueError('unexpected or repeated sample')
        values[key] = c.scalar(x)
    return values


def reduce_group(d,g,mode):
    patches = {}
    for k in KINDS[:2 if g<3 else 4]:
        means = []
        for v,h in product(range(2),repeat=2):
            values = [d[g,k,v,h,i] for i in range(3)]
            if k in KINDS[:2] and mode=='pixel':
                means.append(max(map(abs,values)))
            elif k in KINDS[:2] and mode=='absolute':
                means.append(fsum(map(abs,values))/3)
            else:
                means.append(fsum(values)/3)
        patches[k] = tuple(means)
    nulls = [abs(fsum(patches[k])/4) if mode=='pooled' else max(map(abs,patches[k]))
             for k in KINDS[:2]]
    null = max(nulls)
    if g<3:
        return patches,null
    return patches,dict(null=null,positive=min(patches['positive']),negative=max(patches['negative']))


def compute(a,b,mode='patch'):
    if mode not in MODES:
        raise ValueError('unknown rule')
    left,right = index(a),index(b)
    missing = {key[0] for key in KEYS if key not in left or key not in right}
    d = {k:right[k]-left[k] for k in left.keys()&right.keys()}
    args = fixture()
    logs = []
    for g,row in enumerate(args[2]+args[3]):
        patches,summary = ({},None) if g in missing else reduce_group(d,g,mode)
        logs.append((patches,summary))
        row['observations']['light'] = summary
    cal = strict(*args)
    assert cal==c.calibrate(*args)
    return logs,cal,c.eligible(cal,example())


def report():
    a,b = streams()
    for mode in MODES:
        logs,cal,result = compute(a,b,mode)
        bound,status = next((x,s) for k,x,s in cal.values if k=='light')
        nulls = [r if g<3 else r['null'] for g,(_,r) in enumerate(logs)]
        print(mode,*(f'{x/U:.6g}' for x in [*nulls,bound]),status,result['joint'])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report()
