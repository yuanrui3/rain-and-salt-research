"""RMS errors for two matched histories and vector-valued site effects."""
from typing import NamedTuple
import numpy as np


class Errors(NamedTuple):
    bound: float
    joint: float
    bias: float
    difference: float
    collapsed: float


def score(target, predicted):
    t, p = (np.asarray(a, dtype=float) for a in (target, predicted))
    if (t.shape != p.shape or t.ndim != 3 or t.shape[0] != 2
            or t.shape[1] == 0 or t.shape[2] not in (1, 3)
            or not np.isfinite(t).all() or not np.isfinite(p).all()):
        raise ValueError("expected two finite histories with matching site and channel axes")

    def rms(field):
        return float(np.sqrt(np.mean(np.sum(field**2, axis=-1))))

    delta = (t[0] - t[1]) / 2
    middle = p.mean(axis=0)
    return Errors(rms(delta), rms(p-t), rms(middle-t.mean(axis=0)),
                  rms((p[0]-p[1])/2-delta), rms(middle-t))


def verdict(error, comparator):
    if not np.isfinite([error, comparator]).all() or min(error, comparator) < 0:
        raise ValueError("expected finite nonnegative RMS errors")
    if abs(error-comparator) <= 1e-12:
        return "tie"
    return "win" if error < comparator else "loss"
