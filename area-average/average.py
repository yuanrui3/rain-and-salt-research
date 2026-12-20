"""Point versus area predictions on the fixed contact comparison."""
from fractions import Fraction as F
from pathlib import Path
import sys
import numpy as np

from isolate import isolate, value, poly
from quadrants import integer, score

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'shared-shift'),str(ROOT/'shift')]
import study
from geometry import scaled


def field(v,average):
    """Coefficients of the averaged response, in units of 1/(64*scale)."""
    d = v[1]-v[0]
    c = d[1:-1,1:-1]
    if not average:
        return (64*c,)
    edge = d[2:,1:-1]+d[:-2,1:-1]+d[1:-1,2:]+d[1:-1,:-2]
    corner = d[2:,2:]+d[:-2,2:]+d[2:,:-2]+d[:-2,:-2]
    return 64*c, 8*(edge-4*c), corner-2*edge+4*c


def difference(p,q,r,scale,average):
    # Difference of squares (p-q)(p+q-2r), summed over sites and components.
    a,b,y = field(p,average),field(q,average),field(r,True)
    out = [0]*(len(a)+2)
    for i,(u,v) in enumerate(zip(a,b)):
        for j,z in enumerate(y):
            total = a[j]+b[j] if j<len(a) else 0
            out[i+j] += int(((u-v)*(total-2*z)).sum())
    return poly(F(x,165*(64*scale)**2) for x in out)


def compare(t,ch,raw,reference,means):
    names = ('neural','table','omitted','target')
    scale, arrays = scaled(*(raw[k] for k in names))
    fields = dict(zip(names,arrays))
    exact = {k:integer(raw[k]) for k in names}
    direct = [score(exact,n) for n in range(5)]
    for a,b in study.PAIRS:
        grid, unit = study.corners(raw[a],raw[b],raw['target'])
        study.check((t,ch,a,b),grid,unit,reference[t,ch,a,b])
        p,q,r = (fields[k] for k in (a,b,'target'))
        for idx,rule in enumerate(('matched','reference')):
            both = idx==0
            coeff = difference(p,q,r,scale,both)
            assert len(coeff) <= (5 if both else 3)
            assert value(coeff,F(0)) == F(grid[0,0],unit)
            assert difference(q,p,r,scale,both) == tuple(-x for x in coeff)
            assert difference(p[::-1],q[::-1],r[::-1],scale,both) == coeff
            if t not in study.LIVE:
                assert not coeff
            for n,loss in enumerate(direct):
                gap = value(coeff,F(n,4))
                assert gap == loss[a][idx]-loss[b][idx]
                if not both:
                    assert gap == loss[a][2]-loss[b][2]
            half = value(coeff,F(1,2))
            if not both and b=='table' and t in study.LIVE:
                assert half == means[ch+str(t)] < 0
            roots, signs = isolate(coeff)
            yield ' '.join(map(str,(t,ch,a,b,rule,half,
                  ''.join({1:'+',-1:'-',0:'0'}[s] for s in signs),
                  ','.join(f'{lo}:{hi}:{m}' for lo,hi,m in roots) or '-',
                  ','.join(map(str,coeff)) or '0')))


def report():
    sample = np.ones((2,17,13,1),dtype=object)
    sample[1] *= 3
    constant = field(sample,True)
    assert (constant[0]==128).all() and not any(v.any() for v in constant[1:])
    original = (ROOT/'registration-law/expected.txt').read_text().splitlines()
    assert original[1].split()[0]=='independent'
    means = dict(zip(original[0].split()[1:5],map(F,original[1].split()[1:5]),strict=True))
    records = study.reference((ROOT/'shift/results.txt').read_text())
    fit = study.compare.trial.fit(*study.compare.trial.training())
    yield 'time channel first second averaging gap_at_5mm signs roots_lo:hi:m coefficients'
    for t in study.TIMES:
        fields = study.originals(t,fit)
        for ch,subset in study.CHANNELS:
            raw = {k:v[...,subset] for k,v in fields.items()}
            yield from compare(t,ch,raw,records,means)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print('\n'.join(report()))
