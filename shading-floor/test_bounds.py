"""Enumerate every cell response on short paths, including nonmonotone shading."""
from itertools import product
from fractions import Fraction as Q
import numpy as np
from extrema import strongest


def test(seq,cuts,grid,permit_alignment=False):
    labels = [(len(seq)-i,1) for i in range(len(seq))]
    fields = {name:np.array([[x]]) for name,x in zip(labels,seq,strict=True)}
    changes = [[(0,a,b)] for a,b in zip(labels,labels[1:])]
    (half,*_), (lower,*_) = strongest(fields,changes,[labels])
    # Independent minimax over all per-cell assignments from the whole path.
    points = sorted(set(cuts)|{Q(i,grid) for i in range(grid+1)})
    probes = points+[(x+y)/2 for x,y in zip(points,points[1:])]
    cells = [set() for _ in range(grid+1)]
    for x in probes:
        row = sum(x>cut for cut in cuts)
        cells[-((-grid*x)//1)].add(seq[row])
    optimum = min(max(abs(value-decoded[k]) for k,cell in enumerate(cells)
                      for value in cell) for decoded in product(set(seq),repeat=grid+1))
    unrestricted = max((max(cell)-min(cell))/2 for cell in cells)
    if not permit_alignment:
        assert all((grid*x).denominator!=1 for x in cuts)
        assert half<=unrestricted<=optimum and half<=lower<=optimum
    return half,lower,optimum


count = 0
gap = tight = 0
for seq in product((0.,.25,.5,.75,1.),repeat=4):
    for m in (1,2,3):
        half,lower,optimum = test(seq,[Q(1,5),Q(2,5),Q(4,5)],m)
        count += 1
        # In the smaller alphabet the endpoint jump already controls the
        # full range. Preserve this control when adding the 3/4 symbol.
        if .75 not in seq:
            assert lower==optimum
        if lower<optimum:
            gap += 1
        else:
            tight += 1
assert (gap,tight)==(48,1827)
assert test([0.,.25,.5,.75],[Q(1,5),Q(2,5),Q(4,5)],1)==(.125,.25,.5)
# Exact alignment allows a table to evade the proposed bound.
assert test([0.,1.],[Q(1,2)],2,True)==(.5,1.,0.)
print(count,'invented problems checked,',tight,'tight,',gap,'strict, aligned control escaped')
