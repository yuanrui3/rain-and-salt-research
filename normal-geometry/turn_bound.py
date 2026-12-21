"""Outward integer upper bound on the twist over all 60-step paths."""
from fractions import Fraction as F
from math import factorial, isqrt

S = 10**12


def atan_bounds(n):
    # Alternating series for atan(1/n).
    lower = sum(F((-1)**i, (2*i+1)*n**(2*i+1)) for i in range(12))
    return lower, lower+F(1, 25*n**25)


def pi_bounds():
    a, b = atan_bounds(5)
    c, d = atan_bounds(239)
    return 16*a-4*d, 16*b-4*c


def cosine(deg):
    lo, hi = pi_bounds()

    def partial(x, terms):
        return sum((-1)**i*x**(2*i)/factorial(2*i) for i in range(terms))

    lower = partial(hi*deg/180, 4)
    upper = partial(lo*deg/180, 5)
    return int(S*lower), int(S*upper)+1


def edge_units(left, right, s):
    # s/S bounds sin²(delta). m/(2S), d/(2S) lower-bound the mean
    # vertical component and the absolute half difference.
    a, b = left
    c, e = right
    m = a+c
    d = max(0, a-e, c-b)
    A = 4*S*S-m*m
    x = min(8*s*S, A)
    top = x*(2*A-x)-16*S*(S-s)*d*d
    # Negative upper bound means an impossible edge. Keeping it at zero
    # only enlarges the feasible set of the path maximization.
    den = 2*(2*S-2*s+m)  # Return an upper bound in units of 1/S radian.
    assert den > 0
    return (isqrt(max(0, top))+1+den-1)//den


def graph(count):
    assert count % 5 == 0
    values = [cosine(F(10*i, count)) for i in range(count+1)]
    intervals = [(v[0], u[1]) for u, v in zip(values, values[1:])]
    s = (S-cosine(F(2))[0]+1)//2
    reach = count//5+1
    return [[(j, edge_units(u, v, s)) for j, v in enumerate(intervals)
             if abs(i-j) <= reach] for i, u in enumerate(intervals)]


def upper(count):
    edges = graph(count)
    # The first and last edges touch vertical and cost zero. The first
    # and last interior vertices have tilt at most two degrees.
    limit = count//5
    costs = {i: 0 for i in range(limit+1)}
    for _ in range(58):
        updates = {}
        for i, score in costs.items():
            for j, value in edges[i]:
                updates[j] = max(updates.get(j, 0), score+value)
        costs = updates
    return max(costs[i] for i in range(limit+1))


if __name__ == '__main__':
    for n in (40, 80, 100, 160):
        print(n, upper(n))
