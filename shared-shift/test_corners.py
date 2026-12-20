"""Check axis order and loss sign without any stamp fields."""
from fractions import Fraction as Q

import numpy as np

from corners import POINTS, area, corners


def run():
    none = np.zeros((2,17,13,1))
    unit = none.copy()
    unit[1] = 1
    x,y = np.meshgrid(np.arange(-8,9),np.arange(-6,7), indexing='ij')
    f = none.copy()
    f[1,:,:,0] = 0.5+2*x-3*y+4*x*y
    grid, den = corners(unit, none, f)
    for i,j in POINTS:
        # 1 - 2(1/2 + 2u - 3v + 4uv) with u=i/4 and v=j/4.
        assert Q(grid[i,j],den) == -i+Q(3*j-i*j,2)
    wrong = f[::-1].copy()
    g, _ = corners(unit, none, wrong)
    assert all(g[p]+grid[p] == 2*den for p in POINTS)
    reverse, _ = corners(none, unit, f)
    assert all(reverse[p] == -grid[p] for p in POINTS)
    vector, d = corners(*(np.repeat(t,3,axis=-1) for t in (unit, none, f)))
    assert d == den and all(vector[p] == 3*grid[p] for p in POINTS)
    null, _ = corners(unit, unit, f)
    assert area([null]*4,3) == {'0000':256}
    # A tied line goes through the origin. A common shift cannot make
    # both comparisons positive.
    bins = area([grid,reverse],6)
    assert '++' not in bins and '--' not in bins and bins['+-'] and bins['-+']
    rng = np.random.default_rng(7735)
    for channels in (1,3):
        random = [rng.uniform(-1,1,(2,17,13,channels)) for _ in range(3)]
        a,b,c = random
        v, _ = corners(a,b,c)
        u, _ = corners(*(t[:,::-1] for t in random))
        assert all(v[i,j] == u[-i,j] for i,j in POINTS)
    print('PASS reference and loss interpolation, axes, ties, branch and model swaps')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
