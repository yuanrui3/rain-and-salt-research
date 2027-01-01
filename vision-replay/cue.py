"""A synthetic two-frame probability experiment. See CuePlan.md."""
from collections import defaultdict
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from cause import LAWS, paths, observe

MU = Q(15, 28)
STEP = Q(1, 16)
RULES = ('current', 'previous', 'history', 'random', 'nuisance')


def calibration(y, z):
    if not y:
        return Q(0)
    return Q(4, 5) if z else Q(4, 13)


def adjust(current, both, last_cue, step=STEP):
    return current + step * both * (last_cue - MU)


def observations(x, g):
    # Counterfactual earlier cues are integrated separately from the current cue.
    for prior, now in product((0, 1), repeat=2):
        y0, y1 = observe(x, g)
        z = Q(3 if now == x[1] else 1, 4)
        w = Q(3 if prior == x[0] else 1, 4)
        other = Q(3 if prior == g[0] else 1, 4)
        random = MU if prior else 1 - MU
        c = calibration(y1, now)
        both = y0 * y1
        assert adjust(c, both, prior, 0) == c
        updated = adjust(c, both, prior)
        for name, weight, p in (
                ('current', w, c), ('previous', w, calibration(y0, prior)),
                ('history', w, updated), ('random', random, updated),
                ('nuisance', other, updated)):
            assert 0 <= p <= 1
            yield name, z * weight, p, c, both * (prior - MU)


def scores(sticky_x, sticky_g):
    # The target event is X[-1:4] = 10000. Inside it successive pairs
    # are 10, 00, 00, 00. G is stationary and independent of this event.
    event = dict(paths(5, sticky_x))[(1, 0, 0, 0, 0)]
    count = defaultdict(Q)
    residual = defaultdict(Q)
    for j in range(-1, 4):
        xs = paths(2, sticky_x) if j == -1 else [((int(j == 0), 0), Q(1))]
        for x, px in xs:
            for g, pg in paths(2, sticky_g):
                for rule, prob, p, c, f in observations(x, g):
                    mass = px * pg * prob
                    alarm = int(2 * p >= 1)
                    count[rule, 'mass', j] += mass
                    if j >= 0:
                        count[rule, j] += mass * alarm
                        continue
                    truth = x[1]
                    count[rule, 'loss'] += mass * (truth - p)**2
                    count[rule, 'miss'] += mass * truth * (1 - alarm) * 4
                    count[rule, 'false'] += mass * (1 - truth) * alarm * Q(4, 3)
                    if rule == 'current':
                        residual[c] += mass * (truth - c)
                    if rule in RULES[2:]:
                        count[rule, 'cross'] += mass * (truth - c) * f
                        count[rule, 'square'] += mass * f**2
    assert len(residual) == 3 and not any(residual.values())
    rows = {}
    for name in RULES:
        assert all(count[name, 'mass', j] == 1 for j in range(-1, 4))
        clear = tuple(count[name, j] for j in range(4))
        rows[name] = (count[name, 'loss'], count[name, 'miss'], count[name, 'false'],
                      *clear, sum(clear)/4)
    moments = {r: (count[r, 'cross'], count[r, 'square']) for r in RULES[2:]}
    for r, (a, b) in moments.items():
        assert rows[r][0] - rows['current'][0] == STEP**2 * b - 2 * STEP * a
    return event, rows, moments


def experiment():
    return {k: scores(*law) for k, law in LAWS.items()}
