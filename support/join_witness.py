"""Export a single joint assignment using the original order and objective."""
import compare
import numpy as np
from join_bounds import minimize, indicator

if not __debug__:
    raise SystemExit("Enable assertions")
a, early = compare.scores(8)
b, late = compare.scores(10)
xy = compare.f.XY[a & b]
x, y = (np.column_stack(t)[a & b] for t in (early, late))
allowed = (abs(xy[:,None]-xy[None,:]).sum(2) <= 1) & (abs(x[:,None,0]-y[None,:,0]) <= 1e-12)
mask = indicator(x[:,1].tolist(),y[:,1].tolist(),1)
cost, p = minimize([[1-v for v in row] for row in mask], allowed.tolist())
assert len(x)-cost == 21
for name, d in zip(('mm','roughness','normal'),(y[p]-x).T,strict=True):
    print(name, int((d > 1e-12).sum()), int((d < -1e-12).sum()), int((abs(d) <= 1e-12).sum()))
print("early_x early_y late_x late_y")
for i,j in enumerate(p):
    if i != j:
        print(*xy[i], *xy[j])
