"""Exact checks of the reversed-order identities. No fitted quantities."""
from fractions import Fraction as Q
from itertools import permutations, product


def require(test, label):
    if not test:
        raise ValueError(label)


def observe(x, weight):
    out = {}
    for i, j in permutations(range(len(x)), 2):
        w = weight(i, j)
        require(0 <= w <= 1, 'weight')
        out[i, j] = x[i]+w*(x[j]-x[i])
    return out


def recover(y, i, j, k):
    def total(a, b):
        return y[a, b]+y[b, a]
    return (total(i, j)+total(i, k)-total(j, k))/2


def check_pair():
    half, eighth = Q(1, 2), Q(1, 8)
    seen = []
    for w, delta in ((0, Q(1, 16)), (Q(1, 3), Q(3, 16))):
        streams = [(half, half), (half+eighth,)*2, (half+delta, half-delta)]
        seen.append([observe(x, lambda i, j: w) for x in streams])
        for ref, a, b in zip(*streams):
            require((abs(a-ref) < abs(b-ref)) == (w > 0), 'winner')
            require(abs(a-ref) != abs(b-ref), 'tie')
    require(seen[0] == seen[1], 'same observations')


def check_four():
    x = tuple(Q(i, 5) for i in range(1, 5))
    d, base = Q(1, 50), Q(1, 4)
    other = (x[0]+d, *x[1:])
    def unequal(i, j):
        w = base
        if i == 0:
            w += 3*d/(4*(x[j]-x[i]))
        if j == 0:
            w -= d/(4*(x[i]-x[j]))
        require(0 < w < Q(1, 2), 'current dominates')
        return w
    seen = observe(x, unequal)
    require(seen == observe(other, lambda i, j: base), 'invisible shift')
    for i, j, k in permutations(range(4), 3):
        require(recover(seen, i, j, k) == other[i], 'coherent shift')
    seen[0, 1] += d
    require(recover(seen, 0, 1, 2) != recover(seen, 0, 2, 3), 'detect fault')


def check_triangle():
    x = (Q(0), Q(1), Q(1, 3))
    clean = observe(x, lambda i, j: Q(i+j-1, 2))
    for i, j, k in permutations(range(3)):
        require(recover(clean, i, j, k) == x[i], 'triangle')
    delta, eta = Q(1, 10), Q(1, 100)
    bound = 3*(delta+2*eta)/2
    edges = list(clean)
    for signs in product((-1, 1), repeat=6):
        # Opposite blend perturbations differ by at most delta.
        sign = dict(zip(edges, signs))
        y = observe(x, lambda i, j: (1+delta*sign[i, j])/2)
        for e in edges:
            y[e] += eta*sign[e]
        for i, j, k in permutations(range(3), 3):
            require(abs(recover(y, i, j, k)-x[i]) <= bound, 'error bound')


if __name__ == '__main__':
    check_pair()
    check_triangle()
    check_four()
    print('PASS reversed orders, symmetric recovery, perturbations and hidden shift')
