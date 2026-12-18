"""Independent enumeration of the grouping and MAE bound, without the pond model."""
import numpy as np
from check import classes, bounds

rng = np.random.default_rng(505)
x = rng.integers(0, 4, (9, 17, 1, 1))
y = rng.random((9, 17, 2))
same, estimate = classes(x)
counts, spread, errors = [], [], []
for i in range(len(x)):
    for j in range(x.shape[1]):
        matched = [k for k in range(17) if x[i,j,0,0] == x[i,k,0,0]]
        assert estimate[i,j] == matched[(len(matched)-1)//2]
        counts.append(len(matched))
        spread.append(np.ptp(y[i,matched], 0).max() > .2)
        errors.append(abs(np.median(y[i,matched], 0) - y[i,j]))
np.testing.assert_allclose(bounds(same,y), [np.mean(np.array(counts)==1), np.mean(counts),
                                           np.mean(spread), np.mean(errors)])
print("PASS candidate selection, ambiguous sets, spread and conditional median bound.")
