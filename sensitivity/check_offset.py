"""Half-angle geometry and a rank-one update after eliminating brightness."""
from itertools import product
from math import radians, sin, cos, log, sqrt
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent


def columns(layout, p, sigma):
    directions = [(a,0) for a in (-65,-43,-27,-8,15,25,37,50)]
    directions += [(18,90),(38,-90),(65,47),(43,160)]
    rows = []
    for j, (theta, azimuth) in enumerate(directions):
        t, a = radians(theta), radians(azimuth)
        k, q = cos(t), cos(t/2)
        h = q**p
        tilt = sin(t)*(.3+.5*h)+.5*k*p*h*sin(t/2)/q
        scale = 10 if j >= 8 and layout == 'Noisy' else 1
        row = [k,k*h,.05*k*h*p*log(q),.01*tilt*cos(a),.01*tilt*sin(a),sigma]
        rows.append(np.asarray(row)/(sqrt(2)*sigma*scale))
    return np.array(rows)


def reduce(matrix):
    a = matrix[:, :2]
    others = matrix[:, 2:]
    residual = others-a @ np.linalg.solve(a.T @ a, a.T @ others)
    b, z = residual[:, :3], residual[:, 3]
    v = b.T @ z
    # z is a unit physical offset times sigma in difference-noise coordinates.
    # The difference of two independent offsets has variance 2 sigma squared.
    nominal = b.T @ b
    assert z @ z > 1e-12
    return [nominal, nominal-np.outer(v,v)/(.5+z @ z), nominal-np.outer(v,v)/(z @ z)]


def check(text):
    keys = set(product(('Full','Noisy'), (4,16,64), (.001,.01)))
    for line in text.splitlines()[1:]:
        layout, p, sigma, *values = line.split()
        key = layout, int(p), float(sigma)
        keys.remove(key)
        assert len(values)==6
        for i, info in enumerate(reduce(columns(*key))):
            eigen = np.linalg.eigvalsh(info)
            # These twelve cases are far from a null direction.
            assert eigen[0] > 1e-10 and int(values[i]) == 3
            assert abs(sqrt(eigen[0])-float(values[3+i])) < 1e-8
    assert not keys


if __name__ == '__main__':
    check((HERE/'offset.txt').read_text())
    print('PASS angular geometry, brightness elimination and offset penalty')
