"""Read forecast and lighting outputs separately from the scoring subtraction."""
import math
import numpy as np


def delta(a,b):
    if a.shape!=b.shape or not a.size or not np.isfinite(a).all() or not np.isfinite(b).all():
        raise ValueError('incomplete comparison')
    return float(np.max(np.abs(a-b)))


def same(a,b):
    if delta(a,b)!=0 or a.dtype!=b.dtype or a.tobytes()!=b.tobytes():
        raise ValueError('not bitwise equal')


def endpoints(image,out):
    if image.shape!=(128,2,2,64,12) or out.shape!=(128,64,12):
        raise ValueError('missing observations')
    if not np.isfinite(image).all() or not np.isfinite(out).all():
        raise ValueError('nonfinite value')
    for i in range(128):
        for j in (0,63):
            for k in range(12):
                a,b,c,d = image[i,:,:,j,k].ravel()
                if abs(math.fsum((b,-a,c,-d))-out[i,j,k])>1e-10:
                    raise ValueError('signed contrast mismatch')
