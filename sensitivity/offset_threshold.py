"""One crossing from the projected Gram matrix and direct bisection."""
from math import sqrt
import numpy as np
from offset import HERE, UNITS, information, inputs, screen
from check_offset import columns


def solve(key):
    mat = columns(*key)
    q, _ = np.linalg.qr(mat[:, :2])
    data = mat[:, 2:] - q @ (q.T @ mat[:, 2:])
    b, z = data[:, :3], data[:, 3]*sqrt(2)
    v = b.T @ z
    gap = b.T @ b-np.eye(3)
    assert np.linalg.eigvalsh(gap).min() > 0
    excess = v @ np.linalg.solve(gap, v)-z @ z
    assert excess > 0
    return 1/sqrt(excess)


def bracket(key):
    layout, p, sigma = key
    pairs, scales = inputs(layout)
    raw = screen.jacobian(pairs, p)
    def signal(t):
        return information(raw[:, :2], raw[:, 2:]*UNITS, sigma*scales, sigma*t, 'independent')[2]
    low, high = 1., 2.
    assert signal(low) > 1
    while signal(high) > 1:
        high *= 2
        assert high < 1e6
    for _ in range(42):
        mid = (high+low)/2
        if signal(mid) > 1:
            low = mid
        else:
            high = mid
    exact = solve(key)
    assert max(abs(low-exact), abs(high-exact)) < 1e-7
    assert signal(exact-1e-5) > 1 > signal(exact+1e-5)
    return exact


if __name__ == '__main__':
    lines = (HERE/'offset.txt').read_text().splitlines()[1:]
    assert len(lines) == 12
    for line in lines:
        name, p, sd, *rest = line.split()
        s, i, f = map(float, rest[-3:])
        assert s >= i >= f
        if s > 1 > f:
            print(name, p, sd, f'{bracket((name, int(p), float(sd))):.9f}')
