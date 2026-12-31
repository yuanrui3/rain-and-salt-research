"""Development controls for General.md and Domain.md. Run beside verify.py."""
from math import fsum, inf
from verify import C, R, S, CENTERS, RHO, QUERIES, WEIGHTS, LIMIT
from verify import close, compare, hinges, rates


def expand(x, rain, use_records=True):
    """Evaluate all four quantities by weighted changes of basis."""
    n = len(rain)
    if n == 0:
        return x, 65., 0., 0.
    b = 0.
    low = inf
    ground = [65*S**n]
    runoff = []
    for j, raw in enumerate(rain):
        p = min(10., raw)
        b += p/R**j
        t = C/R**j-b
        low = min(t, low) if use_records else t
        h = max(x-low, 0.)
        retained = x+b-h
        ground.append((1-R)*S**(n-j)*R**j*retained)
        weight = R**j * (1 if j == n-1 else 1-R)
        runoff.extend((raw-p, weight*h))
    soil, g, u = R**n*retained, fsum(ground), fsum(runoff)
    return soil, g, u, fsum([x, 65., *rain, -soil, -g, -u])


def test_records():
    for rain in ((), (0.,)*24, (10.,)*24, (8., 0.), (15.,), (15., 0., 13.),
                 (C*(1-R),)*24, (0., 15., .5, 0., 3., 13.)*4):
        for x in (0., 4., 45.9, C-10, C-8, R*C, C):
            for a, b in zip(expand(x, rain), compare(x, rain)):
                close(a, b)
    close(expand(0., (15.,))[2], 5.)
    close(expand(C, (8., 0.))[2], 8.)
    # Without running minima the second hour spuriously cancels shed water.
    close(8.-expand(C, (8., 0.), False)[2], C*(1-R))


def encode(knots, skip):
    alpha = WEIGHTS[-2]/(2*WEIGHTS[-1])
    return knots[skip:-2]+(knots[-1]+alpha*(knots[-2]-CENTERS[-2]),)


def decode(code, skip):
    alpha = WEIGHTS[-2]/(2*WEIGHTS[-1])
    m = code[-1]
    lo = max(-RHO, (m-CENTERS[-1]-RHO)/alpha)
    hi = min(RHO, (m-CENTERS[-1]+RHO)/alpha)
    assert lo <= hi+1e-10
    d = (lo+hi)/2
    return CENTERS[:skip]+code[:-1]+(CENTERS[-2]+d, m-alpha*d)


def test_domains():
    alpha = WEIGHTS[-2]/(2*WEIGHTS[-1])
    for skip, ceiling, top, band in ((0, R*C, 58.10, (56.50, 58.10)),
                                     (6, 45.9, 45.9, (44.455, 45.895))):
        queries = (top,)+QUERIES[skip+1:]
        assert len(queries) == 25-skip and top <= ceiling
        assert all(t-RHO > ceiling for t in CENTERS[:skip])
        for edge in band:
            knots = CENTERS[:skip]+(edge,)+CENTERS[skip+1:]
            data = rates(knots)
            samples = [compare(x, data)[2] for x in queries]
            for j, (hi, lo) in enumerate(zip(queries, queries[1:])):
                i = skip+j
                assert hi >= knots[i] >= lo
                diff = samples[j]-samples[j+1]
                shift = (hi-lo)*fsum(WEIGHTS[i+1:])
                close(hi-(diff-shift)/WEIGHTS[i], knots[i])
        for v in (-RHO, 0., RHO):
            for u in (-RHO, -RHO+alpha*RHO, -alpha*v, 0., RHO-alpha*RHO, RHO):
                knots = tuple(c+v for c in CENTERS[:-1])+(CENTERS[-1]+u,)
                code = encode(knots, skip)
                fitted = decode(code, skip)
                assert len(code) == 23-skip and len(fitted) == 24
                assert all(abs(t-c) <= RHO+1e-10 for t, c in zip(fitted, CENTERS))
                assert all(0 < p < 10 for p in rates(fitted))
                for a, b in zip(encode(fitted, skip), code):
                    close(a, b)
                rain = rates(knots)
                peaks = []
                for x in (0., ceiling, *queries, *knots, *fitted):
                    if x > ceiling:
                        continue
                    actual = compare(x, rain)[2]
                    close(hinges(x, knots), actual)
                    peaks.append(abs(hinges(x, fitted)-actual))
                assert max(peaks) <= LIMIT+1e-9
                close(max(peaks), WEIGHTS[-2]*abs(fitted[-2]-knots[-2])/2)
        codes = []
        for v in (-RHO, RHO):
            pair = CENTERS[:-2]+(CENTERS[-2]+v, CENTERS[-1]-alpha*v)
            codes.append(encode(pair, skip))
            x = QUERIES[-2]
            close(compare(x, rates(pair))[2]-hinges(x, CENTERS), WEIGHTS[-2]*v/2)
        for a, b in zip(*codes):
            close(a, b)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test_records()
    test_domains()
    print('PASS running minima, four endpoints, restricted inverse and in-family decoder')
