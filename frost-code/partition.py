"""Minimum consecutive partitions with in-bin representatives."""
import numpy as np


def optimize(ok):
    n = len(ok)
    assert ok.shape == (n, n) and n and np.all(np.diag(ok))
    # Each representative has a maximal feasible run containing itself.
    runs = []
    for r in range(n):
        a = b = r
        while a and ok[a-1, r]:
            a -= 1
        while b+1 < n and ok[b+1, r]:
            b += 1
        runs.append((a, b))
    # best_start[b, a] is the lowest eligible representative for [a,b].
    best_start = np.full((n, n), n, dtype=int)
    for r in reversed(range(n)):
        a, b = runs[r]
        best_start[r:b+1, a:r+1] = r
    cost = [0]
    back = []
    for b in range(n):
        count, a, r = min((cost[a]+1, a, int(best_start[b, a]))
                          for a in range(b+1) if best_start[b, a] < n)
        cost.append(count)
        back.append((a, r))
    result = []
    end = n
    while end:
        a, r = back[end-1]
        result.append((end-1, r))
        end = a
    assert len(result) == cost[n]
    return result[::-1]


def suffix(ok):
    # Independent recurrence. For each start, intersect the accepted columns
    # of every row so far and restrict the candidates to the current bin.
    n = len(ok)
    costs = [n+1]*n+[0]
    for a in reversed(range(n)):
        possible = np.ones(n, dtype=bool)
        for b in range(a, n):
            possible &= ok[b]
            if possible[a:b+1].any():
                costs[a] = min(costs[a], 1+costs[b+1])
    return costs[0]


def decode(n, bins):
    a = 0
    out = np.empty(n, dtype=int)
    for b, r in bins:
        assert a <= r <= b < n
        out[a:b+1] = r
        a = b+1
    assert a == n
    return out


def uniform(n, count):
    assert 1 <= count <= n
    edges = [n*j//count for j in range(count+1)]
    return [(b-1, (a+b-1)//2) for a, b in zip(edges, edges[1:])]


def first_saving(count):
    width = (count-1).bit_length()
    if width >= 8:
        return None
    # ceil(N*w/8) + H <= N-1 iff N*(8-w) >= 8*(H+1).
    header = 1+2*count
    return (8*(header+1)+7-width)//(8-width)
