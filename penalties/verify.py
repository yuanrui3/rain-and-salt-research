"""Independent cell-difference construction and pre-fit objective checks."""
import numpy as np
from objective import BASIS, WEIGHTS, transform, fit


def direct(rows, arm):
    # No projection matrix. The base term is the sum of four squared residuals.
    we, de, wl, dl = rows.transpose(1, 0, 2)
    parts = [we, de, wl, dl]
    if arm in ('history', 'both'):
        parts.extend([np.sqrt(2)*(we-de), np.sqrt(2)*(wl-dl)])
    if arm in ('schedule', 'both'):
        parts.extend([np.sqrt(2)*(wl-we), np.sqrt(2)*(dl-de)])
    if arm in ('main', 'scaled'):
        parts.extend([(we-de)+(wl-dl), (wl-we)+(dl-de)])
    a = np.concatenate(parts)
    return np.sqrt(20/12)*a if arm == 'scaled' else a


def audit_fit(x, y, arm):
    """Compare the projected ridge solve with augmented least squares."""
    coef = fit(x, y, arm)
    a = np.vstack([direct(x, arm), np.sqrt(.05)*np.eye(x.shape[-1])])
    b = np.vstack([direct(y, arm), np.zeros((x.shape[-1], y.shape[-1]))])
    check, _, rank, _ = np.linalg.lstsq(a, b, rcond=None)
    assert rank == x.shape[-1]
    np.testing.assert_allclose(x @ coef, x @ check, rtol=0, atol=1e-9)
    return coef, check


def close(a, b):
    np.testing.assert_allclose(a, b, atol=1e-12, rtol=0)


def main():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    close(BASIS @ BASIS.T, np.eye(4))
    assert set(WEIGHTS) == {'endpoint', 'history', 'schedule', 'both', 'main', 'scaled'}
    close(sum(WEIGHTS['both']), sum(WEIGHTS['scaled']))
    close(np.subtract(WEIGHTS['both'], WEIGHTS['main']), [0, 0, 0, 8])
    print('arm B H S I sum')
    # A basis spanning all cells verifies the entire quadratic form, including
    # off-diagonal entries. A non-orthogonal feature matrix checks the solve.
    cells = np.eye(4)[None]
    x = ((np.arange(3*4*7)*17 % 29)-14).reshape(3, 4, 7)/16
    x[..., -1] = 1
    x[..., -2] = x[..., 0]  # duplicate column to test regularization
    y = ((np.arange(3*4*2)*7 % 23)-11).reshape(3, 4, 2)/16
    for arm in WEIGHTS:
        a, b = transform(cells, arm), direct(cells, arm)
        close(a.T @ a, b.T @ b)
        observed = (direct(BASIS.T[None], arm)**2).sum(0)
        close(observed, WEIGHTS[arm])
        print(arm, *(f'{v:.6f}' for v in (*observed, observed.sum())))
        coef, check = audit_fit(x, y, arm)
        close(coef, check)
        resid = x @ coef - y
        base = (direct(resid, arm)**2).sum()
        for indices in ([1, 0, 3, 2], [2, 3, 0, 1], [3, 2, 1, 0]):
            # Relabel only the middle pair. The rest must remain unchanged.
            x2, y2 = x.copy(), y.copy()
            x2[1], y2[1] = x[1, indices], y[1, indices]
            close(fit(x2, y2, arm), coef)
            close((transform(x2 @ coef - y2, arm)**2).sum(), base)
    # Swapping only the late histories changes the interaction.
    pattern = np.array([1., -1., 1., -1.]).reshape(1, 4, 1)
    old = (transform(pattern, 'main')**2).sum()
    new = (transform(pattern[:, [0, 1, 3, 2]], 'main')**2).sum()
    close([old, new], [20., 4.])
    print('PASS six quadratic forms, six ridge solves and 18 paired relabelings')
    print('Single-schedule swap changed main cost from 20 to 4 as expected')


if __name__ == '__main__':
    main()
