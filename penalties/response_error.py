"""Per-storm contrast errors averaged over schedules and registered sites."""
from math import fsum, sqrt
import numpy as np


def paired_error(predicted,target):
    p,t = map(lambda x: np.asarray(x,dtype=float),(predicted,target))
    if (p.shape!=t.shape or p.ndim!=4 or p.shape[1]!=4 or not p.shape[0]
            or not p.shape[2] or p.shape[3] not in (1,3)
            or not np.isfinite(p).all() or not np.isfinite(t).all()):
        raise ValueError('expected matching finite four-cell records')
    residual = (p[:,::2]-p[:,1::2])-(t[:,::2]-t[:,1::2])
    direct = np.linalg.norm(residual,axis=-1).mean(axis=(1,2))
    independent = []
    for sample,truth in zip(p.tolist(),t.tolist(),strict=True):
        values = []
        for start in (0,2):
            for site in range(p.shape[2]):
                parts = []
                for j in range(p.shape[3]):
                    wet = sample[start][site][j]-truth[start][site][j]
                    dry = sample[start+1][site][j]-truth[start+1][site][j]
                    parts.append((wet-dry)**2)
                values.append(sqrt(fsum(parts)))
        independent.append(fsum(values)/len(values))
    np.testing.assert_allclose(direct,independent,atol=1e-12,rtol=0,equal_nan=False)
    return direct,np.array(independent)
