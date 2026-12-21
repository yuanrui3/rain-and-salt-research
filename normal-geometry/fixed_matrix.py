"""Exact scaled contrasts and a separate decimal directional replay."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from math import isqrt


U = 2**80
MARGIN = F(224, U)
PAIRS = ((0, 0), (0, 1), (1, 1), (0, 2), (1, 2), (2, 2))


class OutsideCap(ValueError):
    pass


def truncate(raw):
    ratios = [float(x).as_integer_ratio() for x in raw]
    denom = max(d for _, d in ratios)
    x, y, z = (n*(denom//d) for n, d in ratios)
    if z <= 0 or z*z <= x*x+y*y:
        raise OutsideCap('normal does not strictly illuminate the full disk')
    length2 = x*x+y*y+z*z
    result = []
    for v in (x, y, z):
        target = (U*v)**2
        k = isqrt(target//length2)
        assert k*k*length2 <= target < (k+1)**2*length2
        result.append(-k if v < 0 else k)
    return tuple(result)


def scatter(records):
    """One six-entry outer-product sum per storm pair. Retain failing indices."""
    rows = []
    for field in records:
        total = [0]*6
        try:
            for j in range(16):
                vec = [truncate(field[cell][j]) for cell in range(4)]
                delta = [a-b-c+d for a, b, c, d in zip(*vec)]
                for pos, (x, y) in enumerate(PAIRS):
                    total[pos] += delta[x]*delta[y]
        except OutsideCap:
            rows.append(None)
        else:
            rows.append(tuple(total))
    return rows


def matrix(rows, ids):
    if any(rows[i] is None for i in ids):
        raise OutsideCap('one or more pairs fail the cap')
    return tuple(F(sum(rows[i][j] for i in ids), len(ids)*16*U**2) for j in range(6))


def normalize(raw):
    coords = tuple(D.from_float(float(x)) for x in raw)
    length = sum(x*x for x in coords).sqrt()
    return tuple(x/length for x in coords)


def direct(records, ids, point):
    """Original per-cell irradiances. No outer products or truncation."""
    with localcontext() as ctx:
        ctx.prec = 52
        light = [D(t.numerator)/D(t.denominator) for t in (*point, F(1))]
        norm = sum(x*x for x in light).sqrt()
        light = tuple(x/norm for x in light)
        total = D(0)
        for i in ids:
            for j in range(16):
                samples = []
                for cell in records[i]:
                    v = normalize(cell[j])
                    raw = sum(x*y for x, y in zip(v, light))
                    assert raw > 0
                    samples.append(max(raw, D(0)))
                a, b, c, d = samples
                total += ((a-b)-(c-d))**2
        return total/(16*len(ids))
