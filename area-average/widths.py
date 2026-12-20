"""Separate prediction and target widths for the fixed signed stamp response."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from average import scaled, field, difference, study
from isolate import poly, value
from quadrants import UNIT, integer
from strips import at, bracket, certify, direction, line, N, Z, U

HERE = Path(__file__).resolve().parent
NAMES = ('neural','table','omitted','target')


def polynomial(p,q,r,scale):
    left,right,target = [field(v,True) for v in (p,q,r)]
    cols = [[0]*5 for _ in range(3)]
    for i,(a,b) in enumerate(zip(left,right)):
        for j,(u,v,w) in enumerate(zip(left,right,target)):
            cols[0][i+j] += int(((a-b)*(u+v)).sum())
            cols[j][i] -= 2*int(((a-b)*w).sum())
    return tuple(poly(F(n,165*(64*scale)**2) for n in c) for c in cols)


def midpoints(v,width):
    # Evaluate branches separately at the four quadrant midpoints. The
    # denominator of each tent coordinate is four times that of width.
    n,d = width.numerator,4*width.denominator
    def sample(x,y):
        def crop(i,j):
            return v[:,1+i:16+i,1+j:12+j]
        return (d-n)**2*crop(0,0)+n*(d-n)*(crop(x,0)+crop(0,y))+n*n*crop(x,y)
    grid = sum(sample(x,y) for x,y in product((-1,1),repeat=2))
    return grid[1]-grid[0],4*d*d*UNIT


def direct(raw,p,q):
    target,b = midpoints(raw['target'],q)
    losses = {}
    for name in NAMES[:3]:
        y,a = midpoints(raw[name],p)
        losses[name] = F(int(((b*y-a*target)**2).sum()),165*(a*b)**2)
    return {(i,j):losses[i]-losses[j] for i,j in study.PAIRS}


def models(raw):
    scale, vs = scaled(*(raw[k] for k in NAMES))
    data = dict(zip(NAMES,vs))
    actual = {k:integer(raw[k]) for k in NAMES}
    curves = {}
    for a,b in study.PAIRS:
        x,y,z = data[a],data[b],data['target']
        g = polynomial(x,y,z,scale)
        assert line(g,U,Z)==difference(x,y,z,scale,True)
        assert poly(value(c,Z) for c in g)==difference(x,y,z,scale,False)
        assert polynomial(x[::-1],y[::-1],z[::-1],scale)==g
        assert polynomial(y,x,z,scale)==tuple(tuple(-v for v in c) for c in g)
        curves[a,b] = g
    for p,q in product([F(i,4) for i in range(5)],repeat=2):
        assert direct(actual,p,q)=={pair:at(g,p,q) for pair,g in curves.items()}
    return curves,actual


def report():
    rows = (HERE/"results.txt").read_text().splitlines()[1:]
    archived = {tuple(s[:5]):poly(map(F,s[-1].split(","))) for s in map(str.split,rows)}
    assert len(archived)==60
    fit = study.compare.trial.fit(*study.compare.trial.training())
    active = {}
    for t in study.TIMES:
        fields = study.originals(t,fit)
        for ch,subset in study.CHANNELS:
            curves,raw = models({k:v[...,subset] for k,v in fields.items()})
            for (a,b),g in curves.items():
                assert archived[str(t),ch,a,b,'matched']==line(g,U,Z)
                assert archived[str(t),ch,a,b,'reference']==poly(value(c,Z) for c in g)
            key = ch+str(t)
            if t not in study.LIVE:
                assert all(not any(g) for g in curves.values())
                yield f'{key} null'
                continue
            for k in ('neural','table'):
                g = curves[k,'omitted']
                yield f'{key} {k} omission_strict {certify(g,-1)}'
            g = curves['neural','table']
            active[key] = g,raw
            yield f'{key} derivative {direction(g)}'
            yield key+' columns '+' '.join(','.join(map(str,c)) or '0' for c in g)

    def result(names,side,joint):
        curves = [active[k][0] for k in names]
        if not all(direction(g)==-side for g in curves):
            raise ArithmeticError('unresolved direction')
        row = bracket(curves,side,joint)
        if row is None:
            return 'full'
        lo,hi,p,q = row
        gaps = []
        for k in names:
            g,raw = active[k]
            gap = direct(raw,p,q)['neural','table']
            assert gap==at(g,p,q)
            gaps.append(gap)
        assert F(lo,N)<abs(q-p)<=F(hi,N)
        loc = 'boundary' if {p,q}&{Z,U} else 'interior'
        return ' '.join(map(str,(lo,hi,p,q,loc,*gaps)))

    directions = set()
    for name,(g,_) in active.items():
        sign = direction(g)
        assert sign in (-1,1)
        directions.add(sign)
        for side in (1,-1):
            # The favourable side for the table has minimum at the
            # matched diagonal, previously certified strictly positive.
            if side==sign:
                from isolate import isolate
                assert isolate(line(g,U,Z))==((),(1,))
                desc = 'full'
            else:
                desc = result([name],side,False)
            yield f'{name} side {side} {desc}'
    if len(directions)==1:
        side = -directions.pop()
        yield f'joint side {side} '+result(list(active),side,True)
    else:
        yield 'joint unresolved'


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print('\n'.join(report()))
