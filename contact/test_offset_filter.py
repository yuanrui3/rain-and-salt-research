import numpy as np
from offset_filter import check_sample

points = np.array([(x,y,x*y,1) for x in range(17) for y in range(13)])
rows = check_sample(points)
assert len({tuple(row[:2]) for row in rows})==768
for x,y,xy,c in rows:
    assert 0<x<16 and 0<y<12 and x%1 in (.25,.75) and y%1 in (.25,.75)
    assert xy==x*y and c==1
corner = np.zeros((221,1))
corner[0] = 1
assert sorted(t for t in check_sample(corner).flat if t)==[1/16,3/16,3/16,9/16]
print('All quarter-cell coordinates, products and corner weights passed.')
