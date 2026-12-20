"""Exact lower bounds for individual inequalities, with recursive cross-checks."""
from dataclasses import dataclass
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from itertools import combinations
from math import prod


@dataclass(frozen=True)
class Root:
    """a + b sqrt(3), stored in a rational basis."""
    a: F = F(0)
    b: F = F(0)

    def __post_init__(self):
        if not isinstance(self.a, F) or not isinstance(self.b, F):
            raise TypeError('rational coefficients required')

    def __add__(self, other):
        return Root(self.a + other.a, self.b + other.b)

    def __neg__(self):
        return Root(-self.a, -self.b)

    def __sub__(self, other):
        return self + (-other)

    def __mul__(self, other):
        return Root(self.a*other.a + 3*self.b*other.b, self.a*other.b + self.b*other.a)

    def __truediv__(self, other):
        norm = other.a**2 - 3*other.b**2
        return self * Root(other.a/norm, -other.b/norm)

    def sign(self):
        if self.a*self.b >= 0:
            value = self.a + self.b
        else:
            value = self.a * (self.a**2 - 3*self.b**2)
        return (value > 0) - (value < 0)

    def __lt__(self, other):
        return (self-other).sign() < 0

    def __abs__(self):
        return -self if self.sign() < 0 else self

    def __str__(self):
        return f'{self.a}:{self.b}'

    @staticmethod
    def parse(text):
        a, b = text.split(':')
        return Root(F(a), F(b))

    def decimal(self):
        return decimal(self.a) + decimal(self.b)*D(3).sqrt()


def decimal(r):
    return D(r.numerator)/D(r.denominator)


ZERO, ONE = Root(), Root(F(1))
HALF, SIN60 = Root(F(1,2)), Root(F(0), F(1,2))
NODES = (ZERO, ONE-SIN60, HALF, ONE, ONE+HALF, ONE+SIN60, ONE+ONE)
ORDERS = range(1,7)
CUTS = tuple(Root(F(t,100)) for t in (1,2,5))


def weights(indices):
    x = [NODES[i] for i in indices]
    return tuple(ONE / prod((a-b for b in x if a != b), start=ONE) for a in x)


SUBSETS = {ids:weights(ids) for k in ORDERS for ids in combinations(range(7), k+1)}


def recursive(x, lo, hi):
    """Independent interval endpoints propagated by the difference recurrence."""
    # Adjacent subproblems use the same extremal signs on the overlap.
    for k in range(1, len(x)):
        lo, hi = ([(lo[i+1]-hi[i])/(x[i+k]-x[i]) for i in range(len(x)-k)],
                  [(hi[i+1]-lo[i])/(x[i+k]-x[i]) for i in range(len(x)-k)])
    return lo[0], hi[0]


def check_decimal(ids, y, result):
    # Recompute with no explicit barycentric weights. At radius one the
    # upper endpoint minus the centre gives the normalization.
    with localcontext() as ctx:
        ctx.prec = 96
        cosines = [D(1), D('0.75').sqrt(), D('0.5'), D(0),
                   -D('0.5'), -D('0.75').sqrt(), D(-1)]
        x = [1-cosines[i] for i in ids]
        values = [decimal(y[i]) for i in ids]
        center, other = recursive(x, values, values)
        assert center == other
        _, hi = recursive(x, [D(0)]*len(ids), [2*v for v in values])
        observed = max(D(0), -center/(hi-center))
        assert abs(observed-result.decimal()) <= D('1e-20')
        for cut in CUTS:
            if result == cut:
                assert abs(observed-cut.decimal()) <= D('1e-70')
            else:
                assert (observed > cut.decimal()) == (cut < result)


def endpoint(ids, y, radius):
    lo = [Root(y[i])*(ONE-radius) for i in ids]
    hi = [Root(y[i])*(ONE+radius) for i in ids]
    return recursive([NODES[i] for i in ids], lo, hi)[1]


def evaluate(y):
    if len(y) != 7 or any(not isinstance(v,F) or v <= 0 for v in y):
        raise ValueError('seven positive rational readings required')
    best = {k:(ZERO,[]) for k in ORDERS}
    for ids, w in SUBSETS.items():
        terms = [a*Root(y[i]) for a,i in zip(w,ids)]
        r = max(ZERO, -sum(terms,ZERO)) / sum(map(abs,terms),ZERO)
        check_decimal(ids, y, r)
        k = len(ids)-1
        if best[k][0] < r:
            best[k] = (r, [])
        if ZERO < r and r == best[k][0]:
            best[k][1].append(ids)
    for r, ties in best.values():
        for ids in ties:
            assert endpoint(ids, y, r) == ZERO
            assert endpoint(ids, y, r*Root(F(10**18-1,10**18))) < ZERO
    return best
