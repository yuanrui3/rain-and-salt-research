"""Independent checks for response errors at each storm and spatial site."""
from math import fsum, hypot

import numpy as np


def close(lhs, rhs, name, tol=1e-12):
    left, right = np.asarray(lhs), np.asarray(rhs)
    if (left.shape != right.shape or not np.isfinite(left).all()
            or not np.isfinite(right).all() or np.max(np.abs(left-right)) > tol):
        raise ArithmeticError(name)


def energy(v):
    return np.einsum('...i,...i->...', v, v)


def verify(p, ref, response, lengths, cells):
    # Compute the factorial components from *endpoint* residuals. None of
    # the production contrasts are needed to construct these components.
    a,b,c,d = [p[:,i]-ref[:,i%2] for i in range(4)]
    h = (a-b+c-d)/4
    s = (c+d-a-b)/4
    interaction = (b+c-a-d)/4
    for off,term in ((0,interaction),(2,s)):
        close(response[:,off], 2*(h-term), 'first contrast')
        close(response[:,off+1], 2*(h+term), 'second contrast')
        close((lengths[:,off]**2 + lengths[:,off+1]**2)/2,
              4*(energy(h)+energy(term)), 'squared response identity')
        close(response[:,off:off+2].mean(axis=1), 2*h, 'signed mean')
    # Scalar audit. Swap the loop order, compute branch errors separately,
    # and use hypot and compensated summation even for scalar channels.
    check = np.empty_like(cells)
    for storm in range(len(p)):
        for index,(wet,dry) in enumerate(((a,b),(c,d),(a,d),(c,b))):
            sizes = [hypot(*(x-y)) for x,y in zip(wet[storm], dry[storm], strict=True)]
            check[storm,index] = fsum(sizes)/len(sizes)
    close(cells, check, 'four-cell replay')
    direct = np.array([fsum(row)/4 for row in check])
    close(cells.mean(axis=1), direct, 'independent replay')
