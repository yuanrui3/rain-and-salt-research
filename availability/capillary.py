"""A documentary calibration audit and exact linear baseline checks."""
from fractions import Fraction as Q
from itertools import product

from evidence import Source, Feature, classify


def audit_inputs():
    # Logical order, not acquisition times. Even instantaneous processing is too late.
    records = [
        Source('first', 'observation', 0, 0),
        Source('final', 'target', 2, 2),
        Source('later profiles', 'observation', 1, 1),
        Source('independent calibration', 'observation', -1, -1),
        Feature('retention', ('final',)),
        Feature('conductivity', ('retention', 'later profiles')),
        Feature('refit on prefix', ('retention', 'first')),
        Feature('separate fit', ('independent calibration', 'first')),
    ]
    designs = [
        ('retention', 'forbidden', ('final', 'first')),
        ('conductivity', 'forbidden', ('final', 'first', 'later profiles')),
        ('refit on prefix', 'forbidden', ('final', 'first')),
        ('separate fit', 'forecast', ('first', 'independent calibration')),
    ]
    for name, expected, sources in designs:
        assert classify(records, ('first', name), 0, 2) == (expected, sources)
    return len(designs)


def profile(signal, weights, dry):
    return sum(w*(s-b) for w, s, b in zip(weights, signal, dry, strict=True))


def audit_changes():
    # Two sites. Compare directly computed profile changes with a bound
    # that uses only the weight changes and the span of the baseline.
    weights = [(Q(i,4), 1-Q(i,4)) for i in range(5)]
    offsets = list(product((Q(0), Q(1,20), Q(1,10)), repeat=2))
    early, late = (Q(1,5), Q(1,4)), (Q(3,10), Q(1,5))
    zero = (0, 0)
    total = 0
    for p, q in product(weights, repeat=2):
        raw = profile(late, q, zero) - profile(early, p, zero)
        shifts = []
        for b in offsets:
            change = profile(late, q, b) - profile(early, p, b)
            shift = change - raw
            assert shift == sum((u-v)*z for u,v,z in zip(p,q,b))
            if p == q or b[0] == b[1]:
                assert shift == 0
            shifts.append(shift)
            total += 1
        limit = Q(1,10) * sum(abs(u-v) for u,v in zip(p,q))/2
        assert (min(shifts), max(shifts)) == (-limit, limit)
    # A profile can move in the opposite direction under a changing mask.
    p, q = (1, 0), (0, 1)
    y, z, b = (Q(1,5),)*2, (Q(1,4),)*2, (0, Q(1,10))
    assert profile(z, q, zero) - profile(y, p, zero) == Q(1,20)
    assert profile(z, q, b) - profile(y, p, b) == -Q(1,20)
    # A drift in attenuation can mimic a water increment even at one fixed ray.
    wetting = ((Q(1,10), Q(1,10)), (Q(1,10), Q(3,20)))
    solid_change = ((Q(1,10), Q(1,10)), (Q(3,20), Q(1,10)))
    worlds = (wetting, solid_change)
    for world in worlds:
        assert tuple(map(sum, world)) == (Q(1,5), Q(1,4))
    # Same readout, opposite winners on squared error of the liquid increment.
    def loss_gap(world):
        change = world[1][1] - world[0][1]
        return change**2 - (change - Q(1,20))**2
    assert tuple(map(loss_gap, worlds)) == (Q(1,400), -Q(1,400))
    # Recover the ranking threshold independently for a 0.05 measured increment.
    for i in range(51):
        drift = Q(i,1000)
        second = (Q(1,10) + drift, Q(3,20) - drift)
        gap = loss_gap((wetting[0], second))
        assert sum(second) == Q(1,4)
        assert gap == (Q(1,40) - drift)/10
        assert (gap > 0) == (i < 25)
        assert (gap == 0) == (i == 25)
    return total


if __name__ == '__main__':
    print('lineage checks', audit_inputs(), 'baseline checks', audit_changes())
