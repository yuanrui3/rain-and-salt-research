"""Exhaustive scalar check of the fixed Grid.md design."""
from fractions import Fraction
from itertools import product
from math import hypot, sqrt

# Both coordinates are stored in quarters. Frost is stored in units of 1/DEN.
STATES = list(product(range(6), (0, 2, 4)))
DEN = 20*4*4**3
TOL = 1e-10


def frost(p):
    w, r = p
    t = min(w, 4)
    return 17*r*t*t*(12-2*t)


def packed(n):
    return (510*n + DEN)//(2*DEN)


def difference(v, u):
    return v[0]-u[0], v[1]-u[1]


def length(v):
    return hypot(*v)/4


def integral(p, q):
    # Independently evaluate the derivative on each side of saturation.
    w, r = (x/4 for x in p)
    dw, dr = (x/4 for x in difference(q, p))
    cuts = [0., 1.]
    if dw and 0 < (1-w)/dw < 1:
        cuts.insert(1, (1-w)/dw)
    result = 0.
    for lo, hi in zip(cuts, cuts[1:]):
        half = (hi-lo)/2
        for sign in (-1, 1):
            t = (lo+hi)/2 + sign*half/sqrt(3)
            x = w+t*dw
            if x >= 1:
                deriv = dr
            else:
                deriv = 6*x*(1-x)*dw*(r+t*dr) + x*x*(3-2*x)*dr
            result += .85*half*deriv
    return result


def mixed(table, x, y, u, v):
    return (table[v]-table[u]) - (table[y]-table[x])


def run():
    cont = {p: frost(p) for p in STATES}
    byte = {p: packed(n) for p, n in cont.items()}
    affine = {p: p[0]+2*p[1] for p in STATES}
    path = {(p, q): integral(p, q) for p, q in product(STATES, repeat=2)}
    total = bad_bound = bad_integral = bad_controls = 0
    zero = changed = created = erased = max_pack = 0
    largest, witness = -1, None
    for x, y, u, v in product(STATES, repeat=4):
        total += 1
        b, a = difference(u, x), difference(v, y)
        d = difference(a, b)
        out = mixed(cont, x, y, u, v)
        code = mixed(byte, x, y, u, v)
        max_pack = max(max_pack, abs(code*DEN - 255*out))
        separation = (length(difference(y, x)) + length(difference(v, u)))/2
        bound = .85*sqrt(13/4)*length(d) + 5.1*min(length(a), length(b))*separation
        bad_bound += abs(out)/DEN > bound+TOL
        bad_integral += abs(out/DEN - (path[y, v]-path[x, u])) > TOL
        for table, drift in ((cont, out), (byte, code), (affine, d[0]+2*d[1])):
            bad_controls += mixed(table, x, y, u, v) != drift
            bad_controls += mixed(table, y, x, v, u) != -drift
            bad_controls += mixed(table, u, v, x, y) != -drift
        if d == (0, 0):
            zero += 1
            changed += out != 0
            created += out == 0 and code != 0
            erased += out != 0 and code == 0
            if abs(out) > largest:
                largest = abs(out)
                witness = (x, y, u, v)

    print('total', total, 'bound_failures', bad_bound, 'integral_failures', bad_integral,
          'control_failures', bad_controls)
    print('max_packing_error', Fraction(max_pack, DEN*255))
    print('state_zero', zero, 'continuous_nonzero', changed)
    print('created', created, 'erased', erased)
    print('max_abs_continuous', Fraction(largest, DEN))
    for key, p in zip(('x', 'y', 'x+b', 'y+a'), witness):
        print(key, Fraction(p[0], 4), Fraction(p[1], 4), Fraction(cont[p], DEN), byte[p])
    if bad_bound or bad_integral or bad_controls or max_pack > 2*DEN:
        raise AssertionError('drift or packing check failed')


if __name__ == '__main__':
    run()
