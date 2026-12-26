"""Separate two-point covering problems with attainable registered fields."""
import numpy as np


def distances(values):
    # Shape (symbols, sites, components), with one component for roughness.
    if values.ndim!=3 or values.shape[1]==0 or values.shape[2] not in (1,3):
        raise ValueError('Expected registered fields')
    if not np.isfinite(values).all():
        raise ValueError('Nonfinite field')
    result = np.empty((len(values),len(values)))
    for i,row in enumerate(values):
        result[i] = np.max(np.linalg.norm(values-row,axis=2),axis=1)
    return result


def floor(matrix,a,b,allowed):
    labels = sorted(set(allowed))
    if not {a,b}.issubset(labels) or labels[0]<0 or labels[-1]>=len(matrix):
        raise ValueError('Inconsistent support')
    errors = np.maximum(matrix[a,labels],matrix[b,labels])
    i = int(np.argmin(errors))
    half = float(matrix[a,b])/2
    best = float(errors[i])
    assert half<=best+1e-12 and best<=2*half+1e-12
    return half,best,labels[i]
