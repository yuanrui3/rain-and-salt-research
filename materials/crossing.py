"""Errors for one paired comparison and decisions for the crossed design."""
import math
import numpy as np


def paired(reference, quadratic, linear):
    values = np.asarray([reference, quadratic, linear], dtype=float)
    if (values.ndim != 3 or values.shape[1] != 2 or not values.shape[2]
            or not np.isfinite(values).all()):
        raise ValueError("Expected three finite low/high pairs of vectors")
    changes = values[:, 1] - values[:, 0]
    losses = np.abs(changes[1:] - changes[0]).mean(axis=1)
    alternate = []
    for method in values[1:]:
        low, high = method - values[0]
        alternate.append(math.fsum(abs(a-b) for a, b in zip(high, low)) / len(low))
    if max(abs(losses - alternate)) > 1e-12 or abs(
            (losses[0] - losses[1]) - (alternate[0] - alternate[1])) > 1e-12:
        raise ArithmeticError("Endpoint and change calculations disagree")
    return losses


def classify(differences):
    x = np.asarray(differences, dtype=float)
    if x.shape != (4, 4) or not np.isfinite(x).all():
        raise ValueError("Expected a finite four by four matrix")
    signs = np.where(abs(x) <= 1e-10, 0, np.sign(x))
    target = np.full((4, 4), -1)
    target[1] = 1
    if np.array_equal(signs, target):
        return "phase"
    if np.array_equal(signs, target.T):
        return "location"
    return "mixed"
