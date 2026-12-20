"""Reconstruct the two materials in scalar arithmetic and audit the archived table."""
from functools import lru_cache
from itertools import product
from math import cos, fsum, hypot, isclose, sin, tanh, tau
from pathlib import Path
from statistics import median

import numpy as np

HERE = Path(__file__).resolve().parent
BANDS = ((3.1, 1.7, .44), (-1.9, 5.7, -.32), (7.9, -2.3, .18), (6.4, 8.2, .26))
PHI = np.random.default_rng(0).uniform(0, tau, 4).tolist()
EPS = 1e-12


@lru_cache(maxsize=1)
def layers():
    with np.load(HERE.parent/'materials'/'calibration.npz', allow_pickle=False) as a:
        return [(a[f'w{i}'].T.tolist(), a[f'b{i}'].reshape(-1).tolist()) for i in (1,2,3)]


@lru_cache(maxsize=None)
def sample(learned, u, v, frost):
    theta = [tau*(u*x+v*y)+p for (x,y,_),p in zip(BANDS, PHI, strict=True)]
    s, c = list(map(sin, theta)), list(map(cos, theta))
    if learned:
        signal = s+c+[2*frost-1]
        for i, (weights, bias) in enumerate(layers()):
            result = [b+fsum(x*w for x,w in zip(signal, row, strict=True))
                      for row,b in zip(weights, bias, strict=True)]
            signal = list(map(tanh, result)) if i < 2 else result
        dx, dy, r = signal
    else:
        h = fsum(a*z for (_,_,a),z in zip(BANDS,c,strict=True))
        ridge = tanh(3.2*h+1.8*frost-.9)
        def slope(axis):
            return (1.38-.73*ridge*ridge)*fsum(
                s[i]*a*BANDS[i][axis]/hypot(x,y) for i,(x,y,a) in enumerate(BANDS))
        dx, dy = slope(0), slope(1)
        r = .68*ridge+.22*c[2]*s[0]

    def gate(value):
        return frost*min(1.5,max(-1.5,value))
    x, y = .14*gate(dx), .14*gate(dy)
    length = hypot(x,y,1.)
    return (x/length, y/length, 1/length, min(1.,max(.04,.09+.42*frost+.16*gate(r))))


def reconstructed(u,v,offset,components):
    def pair(a,b):
        def mixture(learned):
            x, y = sample(learned,u,v,a), sample(learned,u+offset,v,b)
            return [(8*x[i]+y[i])/9 for i in components]
        return mixture(False), mixture(True)

    def gap(x,y):
        return max(abs(i-j) for i,j in zip(x,y,strict=True))

    b0,b1 = pair(1., .5)
    s0,s1 = pair(59/62, 55/62)
    matched = min(gap(b0,s0), gap(b1,s1))
    unpaired = min(matched,gap(b0,s1),gap(b1,s0))
    # The standard adds one common lower bound to both off-diagonal
    # cases, leaving both diagonal cases unchanged.
    return [matched, unpaired]+[min(matched,max(unpaired,gap(*pair(t,t))))
                                for t in (0., .5, 1.)]


def counts(rows):
    result = [0]*6
    for m,u,_,h,f in rows:
        result[0] += h-u > EPS
        result[1] += m-u > EPS
        result[2] += m-u > EPS and abs(m-h) <= EPS
        result[3 if f-h > EPS else 5 if h-f > EPS else 4] += 1
    return result


def article_tables(text, lines):
    """Verify the order, labels, counts and rounding of the two printed tables."""
    labels = ('Same, roughness','Same, normal','Shifted, roughness','Shifted, normal')
    rows = [[field.strip() for field in line.strip('|').split('|')]
            for line in text.splitlines() if line.startswith(('| Same,','| Shifted,'))]
    assert len(rows) == 8
    for i,label in enumerate(labels):
        helped, cost, restored, wins, ties, losses = lines[21*i+20].split()
        assert rows[i] == [label, cost, helped, restored, wins, ties, losses]
        values = lines[21*i+18].split()[2:]
        assert rows[i+4] == [label]+[f'{float(x)*100000:.3f}' for x in values]


def check(lines):
    def close(fields, expected):
        for got, want in zip(fields, expected, strict=True):
            assert isclose(float(got), want, abs_tol=2e-14, rel_tol=6e-12), (got, want)

    data = iter(lines)
    for offset in (0., 1/64):
        for label, axes in [('roughness', (3,)), ('normal', (0,1,2))]:
            assert next(data) == f'second_u_offset {offset} {label}'
            assert next(data) == 'u v M U J0 Jhalf J1'
            rows = []
            for a,b in product((1,3,5,7),repeat=2):
                u,v = a/8,b/8
                row = reconstructed(u,v,offset,axes)
                close(next(data).split(), [u,v]+row)
                rows.append(row)
            heading = next(data).split()
            assert heading[:2] == ['median','half-distances']
            close(heading[2:], [median(col)/2 for col in zip(*rows,strict=True)])
            assert next(data) == 'half_helps uncertainty_cost half_recovers full_beats ties loses'
            assert list(map(int,next(data).split())) == counts(rows)
    assert next(data,None) is None


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    lines = (HERE/'readout.txt').read_text().splitlines()
    check(lines)
    article_tables((HERE/'Readout.md').read_text(), lines)
    print('64 scalar reconstructions, 20 medians and 24 counts verified')
