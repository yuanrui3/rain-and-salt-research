"""Project free brightness after whitening each branch-difference covariance."""
from pathlib import Path
import numpy as np
from design import BRIGHT, CUTOFF, UNITS, inputs, screen

HERE = Path(__file__).resolve().parent
MODES = ('shared', 'independent', 'free')


def information(a, b, noise, sigma, mode, gain=False):
    assert mode in MODES and min(noise) > 0 and sigma > 0
    cov = np.diag(2*noise**2)
    if mode == 'independent':
        cov += 2*sigma**2*np.ones_like(cov)
    if gain:
        a = np.column_stack((a, a @ BRIGHT))
    if mode == 'free':
        a = np.column_stack((a, np.ones(len(b))))
    root = np.linalg.cholesky(cov)
    nuisance = np.linalg.solve(root, a)
    scaled = np.linalg.solve(root, b)
    residual = scaled-nuisance @ np.linalg.lstsq(nuisance, scaled, rcond=CUTOFF)[0]
    tol = CUTOFF*np.linalg.norm(np.column_stack((nuisance, scaled)), ord=2)
    singular = np.linalg.svd(residual, compute_uv=False)
    rank = int(np.sum(singular > tol))
    return residual.T @ residual, rank, float(singular[-1]) if rank == b.shape[1] else 0.


def run():
    rows = (HERE/'results.txt').read_text().splitlines()[1:]
    print('layout p sigma shared_rank independent_rank free_rank shared independent free')
    seen = set()
    for row in rows:
        fields = row.split()
        if len(fields) < 13 or fields[0] not in ('Full', 'Noisy'):
            continue
        layout, power, noise = fields[:3]
        p, sigma = int(power), float(noise)
        key = layout, p, sigma
        assert key not in seen and int(fields[6]) == 3
        seen.add(key)
        pairs, scales = inputs(layout)
        raw = screen.jacobian(pairs, p)
        args = raw[:, :2], raw[:, 2:]*UNITS, sigma*scales, sigma
        ranks, values = [], []
        previous = None
        for mode in MODES:
            info, rank, value = information(*args, mode)
            control, r, v = information(*args, mode, gain=True)
            np.testing.assert_allclose(control, info, atol=1e-8, rtol=0)
            assert r == rank and abs(v-value) < 1e-8
            if previous is not None:
                assert np.linalg.eigvalsh(previous-info).min() >= -1e-8
            assert abs(value-1.) > 1e-8
            previous = info
            ranks.append(rank)
            values.append(value)
        assert abs(values[0]-float(fields[10])) < 1e-8
        print(layout, power, noise, *ranks, *(f'{s:.10f}' for s in values))
    assert len(seen) == 12


if __name__ == '__main__':
    run()
