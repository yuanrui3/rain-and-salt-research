"""Independent normal-only score for the first storm pair."""
from math import fsum, sqrt
import numpy as np


def scalar_normal(field):
    if field.shape != (164, 4, 16, 4):
        raise ValueError('Expected 164 pairs, four cells, 16 sites and four channels')
    # Each site stores three normal components followed by roughness.
    x = field[0, :, :, :3]
    if x.shape != (4, 16, 3) or not np.isfinite(x).all():
        raise ValueError('Invalid normal field')
    squared = ((c-a-(d-b))**2 for site in zip(*x.tolist(), strict=True)
               for a,b,c,d in zip(*site, strict=True))
    return sqrt(fsum(squared)/16)
