"""Matched terminal corrections. Rows are wet early, dry early, wet late, dry late."""
import numpy as np

BASIS = np.array([[1, 1, 1, 1], [1, -1, 1, -1],
                  [-1, -1, 1, 1], [-1, 1, 1, -1]], dtype=float)/2
WEIGHTS = {
    'endpoint': (1, 1, 1, 1),
    'history': (1, 5, 1, 5),
    'schedule': (1, 1, 5, 5),
    'both': (1, 5, 5, 9),
    'main': (1, 5, 5, 1),
    'scaled': (5/3, 25/3, 25/3, 5/3),
}
RIDGE = .05


def transform(rows, arm):
    if rows.ndim != 3 or rows.shape[1] != 4 or not np.isfinite(rows).all():
        raise ValueError('Expected finite [pairs, four cells, channels]')
    weights = np.sqrt(WEIGHTS[arm])[:, None]
    return ((BASIS @ rows)*weights).reshape(-1, rows.shape[-1])


def fit(x, y, arm):
    """Regress desired corrections y on fixed features x, penalizing all columns."""
    if len(x) != len(y) or not len(x):
        raise ValueError('Expected matching nonempty pairs')
    a, b = transform(x, arm), transform(y, arm)
    return np.linalg.solve(a.T @ a + RIDGE*np.eye(a.shape[1]), a.T @ b)
