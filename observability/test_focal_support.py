"""Pinhole contrasts for seven algebraic points, no image inputs."""
from fractions import Fraction as F
from itertools import combinations

assert __debug__
Z = tuple(range(1, 8))
R = {z: F(1, z) for z in Z}
U = {z: F(1, 4) + (int(z == 4) - int(z == 6) - F(1, 2)) / z for z in Z}
V = {z: -F(1, 8) - (int(z == 5) - int(z == 7) + F(1, 4)) / z for z in Z}


def dot(x, y):
    return sum(x[i] * y[i] for i in x)


def center(values, groups):
    result = {}
    for g in groups:
        avg = sum(values[i] for i in g) / len(g)
        for i in g:
            result[i] = values[i] - avg
    return result


def fit(values, groups):
    """Remove group intercepts and one common inverse-depth term."""
    x = center(R, groups)
    y = center(values, groups)
    slope = dot(x, y) / dot(x, x)
    return {i: y[i] - slope * x[i] for i in x}


def square(x):
    return dot(x, x)


def minor(q, g):
    numerator = sum(((R[j] - R[i]) * (q[k] - q[i]) -
                     (R[k] - R[i]) * (q[j] - q[i])) ** 2
                    for i, j, k in combinations(g, 3))
    return numerator / sum((R[i] - R[j]) ** 2 for i, j in combinations(g, 2))


def support(g):
    batches = g, tuple(i for i in Z if i not in g)
    flag = {i: F(i in g) for i in Z}
    l = fit(flag, (Z,))
    h = square(l)
    cap = F(1, 64)  # contrast difference between two candidates
    fixed = limited = free = separate = 0
    for q in (U, V):
        residual = fit(q, (Z,))
        assert square(residual) == minor(q, Z)
        fixed += square(residual)
        a = dot(residual, l) / h
        unconstrained = square(fit(q, batches))
        assert unconstrained == square(residual) - h * a * a
        free += unconstrained
        constrained = unconstrained + h * max(0, abs(a) - cap) ** 2
        at_edges = [square(fit({i: q[i] - sign * cap * flag[i] for i in Z}, (Z,)))
                    for sign in (-1, 1)]
        assert constrained == (unconstrained if abs(a) <= cap else min(at_edges))
        limited += constrained
        for group in batches:
            value = minor(q, group)
            assert value == square(fit(q, (group,)))
            separate += value
    assert fixed >= limited >= free >= separate >= 0
    return fixed, limited, free, separate


def main():
    for q in (U, V):
        for n in (2, 3):
            assert minor(q, Z[:n]) == 0
    assert minor(U, Z[:4]) > 0
    rows = [support(g) for g in combinations(Z, 3)]
    assert len(rows) == 35
    ranges = [(min(col), max(col)) for col in zip(*rows)]
    assert ranges == [
        (F(3656861, 24510456),) * 2,
        (F(216028181, 1568669184), F(1856241793, 12549353472)),
        (F(572713, 5904624), F(956377, 6469398)),
        (F(3847, 108642), F(180488, 1222119)),
    ]
    assert all(sum(r[j] > r[j + 1] for r in rows) == 35 for j in range(3))
    for low, high in ranges:
        print(low, high, f'{float(low):.6f}', f'{float(high):.6f}')


if __name__ == '__main__':
    main()
