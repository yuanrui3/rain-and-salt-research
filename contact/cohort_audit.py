"""Validate both printed tables by site coordinates and branch residuals."""
from pathlib import Path
from math import dist, fsum
import numpy as np
import compare


def check():
    lines = (Path(__file__).with_name('CohortResults.md')).read_text().splitlines()
    rows = [tuple(v.strip() for v in line.split('|')[1:-1])
            for line in lines if line.startswith('| ') and not line.startswith('| Method')]
    assert len(rows) == 20
    # At 8 s both branches are wet on y >= 0. At 10 s only
    # the unwashed half of this set remains jointly wet.
    xy = compare.ref.POINTS
    assert list(map(tuple, compare.f.XY)) == xy
    a = [i for i,(x,y) in enumerate(xy) if y >= 0]
    b = [i for i in a if xy[i][0] > 0]
    model = compare.trial.fit(*compare.trial.training())
    for index, method in enumerate(compare.METHODS):
        means = []
        for t in (8,10):
            states, truth = compare.ref.oracle(t)
            residual = compare.render(states, method, model) - truth
            per_site = [(abs(x[3]-y[3]), dist(x[:3],y[:3]))
                        for x,y in zip(*residual)]
            means.extend([[fsum(per_site[i][j] for i in sites)/len(sites)
                           for j in (0,1)] for sites in (a,b)])
        for j, name in enumerate(('roughness','normal')):
            k = 2*index+j
            assert rows[k][:2] == rows[k+10][:2] == (method,name)
            u,v,w,z = [pair[j] for pair in means]
            values = [z-u,z-v,v-u,w-u,z-w]
            np.testing.assert_allclose(list(map(float, rows[k][2:])), values,
                                       rtol=0, atol=5.01e-13)
            expected = tuple('up' if d > 1e-12 else 'down' if d < -1e-12 else 'tie'
                             for d in (z-u,z-v,w-u))
            assert rows[k+10][2:] == expected, (method,name,expected)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    check()
