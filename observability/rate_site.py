"""One-site movement relative to the full reference, with fixed frost states."""
import numpy as np

from rate import UP, bounds, check
from trace_sensitivity import EPS, same, validate


def site(frost, coeff, original, previous):
    """Return outer changes, attainable changes and complete witness fields."""
    assert original.ndim == 2 and coeff.shape == original.shape
    assert frost.shape == (len(coeff),) and len(frost) > 0
    assert previous.shape == (2,) and np.isfinite(previous).all()
    validate(original)
    dim = original.shape[1]
    anchor = np.array([.09]) if dim == 1 else UP
    states = np.concatenate(([0.],frost))
    x,first,inv = np.unique(states,return_index=True,return_inverse=True)
    reference = np.vstack((anchor,original))
    known = reference[first]
    same(known[inv],reference)
    check(x,known)
    merged = np.zeros((len(x),dim))
    np.add.at(merged,inv[1:],coeff)
    start = np.sum(original*coeff)
    same(start,np.sum(known*merged))
    interval,paths = bounds(x,merged)
    outer = interval-start
    if dim == 1:
        assert outer[0] >= previous[0]-EPS and outer[1] <= previous[1]+EPS
    else:
        outer[0] = max(outer[0],previous[0])
        outer[1] = min(outer[1],previous[1])
    assert outer[0] <= EPS and outer[1] >= -EPS
    # Include the actual reference as an attainable choice on both sides.
    choices = np.concatenate((paths,known[None,...]),axis=0)
    movements = np.sum((choices-known)*merged,axis=(1,2))
    which = [np.argmin(movements),np.argmax(movements)]
    inner = movements[which]
    assert outer[0] <= inner[0]+EPS and outer[1] >= inner[1]-EPS
    assert inner[0] <= 0 <= inner[1]
    if dim == 1:
        same(inner,outer)
    witnesses = choices[which][:,inv[1:]]
    same(np.sum((witnesses-original)*coeff,axis=(1,2)),inner)
    return outer,inner,witnesses
