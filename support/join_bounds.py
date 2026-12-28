"""Exact bounds on directional site counts with restricted correspondence."""
import math
import numpy as np

def certify(cost, allowed, perm, left, right):
    n = len(cost)
    if sorted(perm) != list(range(n)) or len(left) != n or len(right) != n:
        raise ValueError("invalid assignment or potentials")
    if not all(type(t) is int for t in left + right):
        raise ValueError("noninteger certificate")
    for i, j in enumerate(perm):
        if not allowed[i][j] or left[i] + right[j] != cost[i][j]:
            raise ValueError("forbidden or slack matched edge")
        for k in range(n):
            if allowed[i][k] and left[i] + right[k] > cost[i][k]:
                raise ValueError("dual bound violated")
    total = sum(cost[i][j] for i, j in enumerate(perm))
    if total != sum(left) + sum(right):
        raise ValueError("nonzero optimality gap")
    return total


def minimize(cost, allowed):
    """Shortest augmenting paths with row and column potentials, dummy column 0."""
    n = len(cost)
    if not n or len(allowed) != n or any(len(row) != n for row in cost + allowed):
        raise ValueError("expected nonempty square matrices")
    if any(c not in (0, 1) for row in cost for c in row):
        raise ValueError("expected binary costs")
    weights = [[c if ok else n+1 for c, ok in zip(row, mask)]
               for row, mask in zip(cost, allowed)]
    left, right, owner = ([0]*(n+1) for _ in range(3))
    for root in range(1, n+1):
        owner[0] = root
        j = 0
        used = [False]*(n+1)
        slack = [math.inf]*(n+1)
        prev = [-1]*(n+1)
        while owner[j]:
            used[j] = True
            i = owner[j]
            step = math.inf
            for k in range(1, n+1):
                if used[k]:
                    continue
                gap = weights[i-1][k-1] - left[i] - right[k]
                if gap < slack[k]:
                    slack[k], prev[k] = gap, j
                if slack[k] < step:
                    step, dst = slack[k], k
            for k in range(n+1):
                if used[k]:
                    left[owner[k]] += step
                    right[k] -= step
                else:
                    slack[k] -= step
            j = dst
        while j:
            owner[j] = owner[prev[j]]
            j = prev[j]
    perm = [-1]*n
    for j, i in enumerate(owner[1:]):
        perm[i-1] = j
    return certify(cost, allowed, perm, left[1:], right[1:]), perm


def indicator(early, late, sign):
    if sign not in (-1, 1) or not all(map(math.isfinite, early + late)):
        raise ValueError("invalid sign or observation")
    return [[int(sign*(b-a) > 1e-12) for b in late] for a in early]


def extrema(x, y, k, allowed):
    bounds = []
    for sign in (1, -1):
        mask = indicator(x[:, k].tolist(), y[:, k].tolist(), sign)
        for complement in (False, True):
            cost = [[v ^ int(complement) for v in row] for row in mask]
            count, perm = minimize(cost, allowed)
            value = len(x)-count if complement else count
            delta = y[perm]-x
            np.testing.assert_allclose(delta.mean(0), (y-x).mean(0), rtol=0, atol=1e-14)
            assert int((sign*delta[:, k] > 1e-12).sum()) == value
            bounds.append(value)
    return bounds


def main():
    if not __debug__:
        raise SystemExit("Enable assertions")
    import compare
    a, early = compare.scores(8)
    b, late = compare.scores(10)
    xy = compare.f.XY[a & b]
    x, y = (np.column_stack(t)[a & b] for t in (early, late))
    assert x.shape == y.shape == (110, 3) and len(set(map(tuple, xy))) == 110
    radius = abs(xy[:, None]-xy[None, :]).sum(2)
    equal = abs(x[:, None, 0]-y[None, :, 0]) <= 1e-12
    cases = [('identity', radius == 0), ('step', radius <= 1),
             ('step+mm', (radius <= 1) & equal), ('free', np.ones_like(equal))]
    print("channel restriction min_up max_up min_down max_down")
    for k, name in enumerate(('mm', 'roughness', 'normal')):
        keyed = compare.split(a, b, early[k], late[k])[1]
        out = {}
        for label, edges in cases:
            assert edges.diagonal().all()
            out[label] = extrema(x, y, k, edges.tolist())
            print(name, label, *out[label])
        assert out['identity'] == [keyed[0]]*2 + [keyed[1]]*2
        for child, parent in [('identity','step+mm'),('step+mm','step'),('step','free')]:
            for j in (0, 2):
                assert out[parent][j] <= out[child][j] <= out[child][j+1] <= out[parent][j+1]


if __name__ == '__main__':
    main()
