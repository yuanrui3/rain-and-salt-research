"""Compare signed drift moments across the 33 previously specified partitions."""
from collections import Counter
from contextlib import redirect_stdout
from fractions import Fraction as F
from io import StringIO
from math import sqrt
from pathlib import Path
import sys
import numpy as np

from forms import extrema, loss_bracket, plane, signs, value

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'fold-choice'))
from score import fit, study
from splits import assignments

SCALE = F(8, 5)


def moment(q):
    def entry(z):
        return F(float(z))
    vectors = []
    for row in q:
        we, de, wl, dl = [(max(0, -entry(h))/SCALE, entry(r)) for h, r in row]
        vectors.append([(wl[i]-dl[i])-(we[i]-de[i]) for i in (0, 1)])
    return tuple(sum(z[i]*z[j] for z in vectors)/len(vectors)
                 for i, j in ((0,0), (0,1), (1,1)))


def direct(q, t):
    # Independently form the output in each cell before taking differences.
    def output(cell):
        h, r = map(lambda x: F.from_float(float(x)), cell)
        return (1-t)*max(-5*h, 0)/8 + t*r
    total = F(0)
    for row in q:
        a, b, c, d = map(output, row)
        total += (a-b-c+d)**2
    return total/len(q)


def verify(states, g):
    def project(z, t):
        field = (1-t)*np.maximum(0, -z[:,:,0])/1.6 + t*z[:,:,1]
        return np.mean((field @ np.array([1,-1,-1,1]))**2)
    for t in (0., .25, .5, .75, 1.):
        a, b = [project(z, t) for z in states]
        assert abs(b-a-float(value(g, F(t)))) <= 1e-12
    a, mid, c = [direct(states[1], t)-direct(states[0], t)
                 for t in (F(0), F(1,2), F(1))]
    assert (a, (4*mid-a-c)/2, c) == g


def archived(k, digest, moments):
    ice = (ROOT/'fold-choice/scores.txt').read_text().splitlines()[1+5*k].split()
    assert ice[:3] == [str(k), digest, 'ice']
    for m, x in zip(moments, ice[3:5], strict=True):
        assert abs(sqrt(m[0])*1.6-float(x)) <= 1.01e-9
    if k == 0:
        row, = [s.split() for s in (ROOT/'penalties/stages.txt').read_text().splitlines()
                if s.startswith('rms all rime ')]
        for m, x in zip(moments, row[3:5], strict=True):
            assert abs(sqrt(m[2])-float(x)) <= 1.01e-9


def run():
    with redirect_stdout(StringIO()):
        x, _, ref, _, _ = study.inputs()
    forms = []
    print('assignment G11 G12 G22 nonnegative_weights unrestricted')
    for k, labels, digest in assignments():
        states = fit(x, ref, labels)
        a, b = map(moment, states)
        archived(k, digest, (a,b))
        g = tuple(v-u for u,v in zip(a,b,strict=True))
        verify(states, g)
        forms.append(g)
        printed = [f'{float(y):.12e}' for y in g]
        assert all(abs(F(s)-y) < F(6,10**19) for s,y in zip(printed,g,strict=True))
        print(k, *printed, signs(*extrema(g)), plane(g))
    assert len(forms) == 33
    for name, fn in [('cone', lambda g: signs(*extrema(g))), ('plane', plane)]:
        counts = Counter(map(fn, forms[1:]))
        print(name, 'original', fn(forms[0]), 'others', *sorted(counts.items()))
    for t in (F(0), F(1,2), F(1)):
        v = [value(g, t) for g in forms]
        labels = ['L' if y < 0 else 'H' if y > 0 else 'T' for y in v]
        print('t', t, 'original', labels[0], 'others L T H', *(labels[1:].count(i) for i in 'LTH'))
    bracket = loss_bracket(forms)
    if bracket is None:
        print('strict improvement throughout')
    else:
        lo, hi, ids = bracket
        print('first loss', lo, hi, 'assignments', *ids)
        assert all(extrema(g, lo)[1] < 0 for g in forms) or lo == 0
        assert all(extrema(forms[i], hi)[1] >= 0 for i in ids)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
