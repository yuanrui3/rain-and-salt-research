"""Independent local check using monotone byte ranges instead of a list of cuts."""
from decimal import Decimal as D,localcontext
from functools import lru_cache
from math import dist
from pathlib import Path
import re
import sys


def chain(read):
    def descend(l,a,r,b,depth):
        if not all(x>=y for x,y in zip(a,b,strict=True)):
            raise ArithmeticError('Nonmonotone observation')
        if a==b:
            return
        if sum(a)-sum(b)==1:
            yield b
            return
        if depth>=100:
            raise ArithmeticError('Unresolved joint change')
        h = (l+r)/2
        v = read(h)
        yield from descend(l,a,h,v,depth+1)
        yield from descend(h,v,r,b,depth+1)
    a,b = read(D(0)),read(D(1))
    yield a
    yield from descend(D(0),a,D(1),b,0)


def raw_trace(m,seconds):
    with localcontext() as ctx:
        ctx.prec = 78
        def smooth(x):
            t = min(D(1),max(D(0),x))
            return 3*t*t-2*t**3
        slope = D(1943+1100*m)/8500
        decay = D(41652)/104650
        scale = D('.68')*smooth(D(m)/3)
        def byte(x):
            y = 255*x+D('.5')
            if abs(y-y.to_integral_value())<D('1e-60'):
                raise ArithmeticError('Ambiguous byte')
            return int(y)
        def read(h):
            t = max(D(0),D(seconds)/3600-(1+decay*h/slope).ln()/decay)
            v = slope*t
            return byte(smooth(v*4/5)),byte(scale*smooth(v*5/8)*(1-(-23*t/100).exp()))
        return list(chain(read))


def inspect_report(text):
    root = Path(__file__).resolve().parents[1]
    sys.path.extend(str(root/d) for d in ('finite-save','normal-geometry','forecast-branch','heat-replay'))
    from reconstruction import evaluator
    from field_check import validate
    def symbol(j,f):
        return (min(j,240),f) if j>10 and f else (0,0)
    def pair(s):
        return tuple(map(int,s[1:-1].split(',')))
    @lru_cache(None)
    def data(m,seconds):
        raw = raw_trace(m,seconds)
        fields = validate(raw,symbol,evaluator)
        return list(dict.fromkeys(symbol(*v) for v in raw)),fields
    found = 0
    expected = {}
    for line in text.splitlines():
        if not re.match(r'^\| (Roughness|Normal chord) \| -[234] \|',line):
            continue
        label,t,*parts = [s.strip() for s in line[1:-1].split('|')]
        if len(parts)==5 and parts[-1] in ('Agreement','Unresolved'):
            expected[label,t] = tuple(map(float,parts[:2]))
        if parts[0] not in ('Half','Reachable'):
            continue
        kind,idx,seconds,a,b,c,n = parts
        a,b,c = map(pair,(a,b,c))
        trace,paths = data(-int(t),int(seconds))
        assert len(trace)==int(n) and c in trace and (a,b) in zip(trace,trace[1:])
        channel = int(label=='Roughness')
        for field in paths:
            def gap(x,y):
                return max(dist(u,v) for u,v in zip(field[x][channel].reshape(16,-1),
                                                    field[y][channel].reshape(16,-1),strict=True))
            costs = {z:max(gap(z,a),gap(z,b)) for z in trace}
            assert costs[c]<=min(costs.values())+1e-12
            j = int(kind=='Reachable')
            score = min(costs.values()) if j else gap(a,b)/2
            # Printed values have half a unit in the twelfth place of rounding.
            assert abs(score-expected[label,t][j])<=1e-12+5e-13
            # Retrospective specificity check on these reported witnesses only.
            assert set(z for z,value in costs.items() if value<=min(costs.values())+1e-12)=={a,b}
            if t=='-4':
                other = min(v for z,v in costs.items() if z not in (a,b))
                assert abs(other-(0.001047247135,0.004301573560)[channel])<=1.5e-12
        found += 1
    assert found==12
    return data.cache_info().currsize


if __name__=='__main__':
    n = inspect_report(Path(__file__).with_name('Results.md').read_text())
    print('PASS 12 lower witnesses from',n,'independently bisected observations')
