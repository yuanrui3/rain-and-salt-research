"""Report both global bounds and finite probes. Do not use probes to tune constants."""
from fractions import Fraction as F
from itertools import product
from math import dist, sqrt, isfinite
from pathlib import Path
import sys
import numpy as np

from paths import GAPS, RANGE2, analytic2, neural2, coefficients

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from materials.ice import evaluate, load_model
from trampling.check_readout import sample

EPS = 1e-12
GRID = tuple(product((.125,.375,.625,.875),repeat=2))
PROBES = tuple((u,v,j) for u,v in GRID for j in range(65))


def contract(w):
    # Independently propagate a signed and an absolute signal, switching
    # signs before each contraction. No explicit path matrix.
    def push(values,layer,magnitude):
        out = []
        for col in layer.T.tolist():
            terms = [x*F(y) for x,y in zip(values,col,strict=True)]
            out.append(sum(map(abs,terms)) if magnitude else sum(terms))
        return out
    s = [F(0)]*8+[F(2)]
    abs_last = push(push(push(s,w['w1'],True),w['w2'],True),w['w3'],True)
    a = push(s,w['w1'],False)
    b = push(a,w['w2'],False)
    total = push(b,w['w3'],False)
    cols = push(b,w['w3'],True)
    rows = []
    for col in w['w3'].T.tolist():
        y = push(list(map(F,col)),w['w2'].T,False)
        rows.append(sum(abs(i*j) for i,j in zip(a,y,strict=True)))
    return tuple((z,(z+abs(t)+r+c)/4) for z,t,r,c in zip(abs_last,total,rows,cols,strict=True))


def check_inputs(mode,weights,f):
    xy = np.array([(u,v) for u,v,j in PROBES])
    batch = evaluate(xy,f,0,1,weights,mode)
    blank = evaluate(xy,f,0,0,weights,mode)
    assert np.all(blank==np.array([0.,0.,1.,.09]))
    scalar = [sample(mode=='neural',u,v,float(x)) for (u,v,j),x in zip(PROBES,f,strict=True)]
    assert np.isfinite(batch).all()
    np.testing.assert_allclose(batch,scalar,atol=EPS,rtol=0,equal_nan=False)
    return batch,scalar


def probe_pair(upper,lower,key):
    diff = upper[0]-lower[0]
    deltas = np.linalg.norm(diff[:,:3],axis=1) if key=='normal' else np.abs(diff[:,3])
    scalar = [dist(a[:3],b[:3]) if key=='normal' else abs(a[3]-b[3])
              for a,b in zip(upper[1],lower[1],strict=True)]
    assert all(map(isfinite,scalar))
    np.testing.assert_allclose(deltas,scalar,atol=EPS,rtol=0,equal_nan=False)
    peak = float(max(deltas))
    witness = next(p for p,d in zip(PROBES,deltas,strict=True) if peak-d<=EPS)
    return peak,witness


def report():
    w = load_model()
    limits = coefficients(w)
    assert limits==contract(w)
    print('component absolute centered')
    for name,(a,c) in zip(('x','y','r'),limits,strict=True):
        print(name,f'{float(a):.14e}',f'{float(c):.14e}')
    constants = {'analytic':analytic2(),
                 'absolute':neural2([a for a,c in limits]),
                 'centered':neural2([c for a,c in limits])}
    f = np.array([j/64 for u,v,j in PROBES])
    print('method d channel range raw capped informative probe u v j')
    cases = {}
    for mode,methods in [('reference',('analytic',)),('neural',('absolute','centered'))]:
        high = check_inputs(mode,w,f)
        for d in (F(0),)+GAPS:
            low = check_inputs(mode,w,f*float(1-d))
            for channel in ('roughness','normal'):
                value,witness = probe_pair(high,low,channel)
                if not d:
                    assert value==0
                    continue
                for method in methods:
                    limit = RANGE2[channel]
                    raw = d*d*constants[method][channel]
                    cap = min(raw,limit)
                    assert value<=sqrt(cap)+EPS
                    cases[method,d,channel] = raw<limit
                    print(method,d,channel,f'{sqrt(limit):.14e}',f'{sqrt(raw):.14e}',
                          f'{sqrt(cap):.14e}',int(raw<limit),f'{value:.14e}',*witness)
    for m in constants:
        print(m,'informative',sum(v for (k,d,c),v in cases.items() if k==m))
    switches = [(d,c) for d,c in product(GAPS,RANGE2)
                if cases['absolute',d,c]!=cases['centered',d,c]]
    print('switches',len(switches),*(f'{d}-{c}' for d,c in switches))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report()
