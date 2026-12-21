"""Convert a displacement curve in material coordinates to a spatial slope."""
from math import atan, degrees, exp, isfinite

R = 5.5
SITES = (7.5, 8., 9., 10., 11., 12., 13., 13.5)


def power(r):
    u = .66*(r/R)**-4.04
    h = .26*(r/R)**-3.25
    return u, h, -4.04*u/r, -3.25*h/r


def exponential(r):
    u = .54*exp(-(r-R)/(.37*R))
    h = .25*exp(-(r-R)/(.42*R))
    return u, h, -u/(.37*R), -h/(.42*R)


def inverse(curve, x):
    # Precondition: the derivative of u is nondecreasing, so the left
    # slope bounds the entire derivative from below.
    lo, hi = 7., 14.
    if not lo <= x <= hi or not 1 + curve(lo)[2] > 0:
        raise ValueError('invalid site or nonpositive lower derivative')
    if not lo+curve(lo)[0] <= x <= hi+curve(hi)[0]:
        raise ValueError('outside moved sheet')
    for _ in range(60):
        mid = (lo+hi)/2
        if mid+curve(mid)[0] < x:
            lo = mid
        else:
            hi = mid
    r = (lo+hi)/2
    if not abs(r+curve(r)[0]-x) <= 1e-12:
        raise ArithmeticError('inverse residual')
    return r


def tilt(s):
    return degrees(atan(abs(s)))


def evaluate(curve, x):
    r = inverse(curve, x)
    _, h, du, dh = curve(r)
    _, hb, _, db = curve(x)
    jac = 1+du
    if jac <= 0:
        raise ValueError('fold')
    s, a, b = tilt(dh/jac), tilt(dh), tilt(db)
    assert all(map(isfinite,(s,a,b)))
    return r, x-r, jac, h-hb, s, a, b


def compare(gap, change):
    return 'transport' if gap > change+1e-9 else 'fit' if change > gap+1e-9 else 'tie'


def main():
    for curve in (power, exponential):
        left = curve(7.)
        print('minimum_dx_dr', curve.__name__, f'{1+left[2]:.9f}')
    print('x family r travel dx_dr lift_delta tilt_s tilt_a tilt_b compression_share transport_gap fit_gap larger')
    for x in SITES:
        rows = [evaluate(f,x) for f in (power, exponential)]
        change = abs(rows[0][4]-rows[1][4])
        for family, vals in zip(('power', 'exponential'), rows, strict=True):
            s,a,b = vals[4:]
            gap = abs(s-b)
            part = 'NA' if gap == 0 else f'{abs(s-a)/gap:.9f}'
            print(x, family, *(f'{v:.9f}' for v in vals), part,
                  f'{gap:.9f}', f'{change:.9f}', compare(gap, change))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
