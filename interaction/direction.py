"""Compare branch signs to the previously published interaction classes."""
from itertools import product
from pathlib import Path
import numpy as np
from contrast import inputs, interaction

HERE = Path(__file__).resolve().parent
SIGNS = ('-', '0', '+')
ORDER = list(product(SIGNS, repeat=2))


def classify(y, other=None):
    radius = 1e-12 if other is None else np.maximum(1e-12, abs(y-other))
    assert np.isfinite(y).all() and np.isfinite(radius).all()
    return np.where(y > radius, '+', np.where(y < -radius, '-', '0'))


def run():
    states = inputs()
    delta = {k:v[:, :, 1]-v[:, :, 0] for k,v in states.items()}
    effect = {k:interaction(v) for k,v in states.items()}
    group = classify(effect[2], effect[10])
    assert [int((group == s).sum()) for s in SIGNS] == [22, 4, 486]
    data = (HERE/'results.txt').read_text().splitlines()
    errors = [abs(effect[2]).mean()] + [abs(effect[k]-effect[2]).mean() for k in (10,60)]
    assert [f'{x:.8f}' for x in errors] == data[2].split()[-3:]
    direct = {k:classify(v) for k,v in delta.items()}
    print('rule I', *(''.join(pair) for pair in ORDER))
    for name, pair in [('resolved', classify(delta[2], delta[10])), *direct.items()]:
        for sign in SIGNS:
            w, c = pair[group == sign].T
            counts = [int(((w == a) & (c == b)).sum()) for a,b in ORDER]
            assert sum(counts) == len(w)
            print(name, sign, *counts)
    for k in (10,60):
        print('changed', k, int(np.any(direct[k] != direct[2], axis=1).sum()))


if __name__ == '__main__':
    run()
