"""Exact hidden-cause experiment. See CausePlan.md for the evaluation rules."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product

WORDS = tuple(product((0, 1), repeat=4))
LAWS = {'A': (True, False), 'B': (False, True), 'C': (False, False)}
RULES = ('current', 'previous', 'count_A', 'ordered_A', 'reverse_A', 'oracle')


def paths(n, sticky):
    for word in product((0, 1), repeat=n):
        p = F(1 if word[0] else 3, 4)
        for before, after in zip(word, word[1:]):
            q = (F(3, 4) if before else F(1, 12)) if sticky else F(1, 4)
            p *= q if after else 1 - q
        yield word, p


def observe(x, g):
    return tuple(a | b for a, b in zip(x, g, strict=True))


def stationary(sticky_x, sticky_g):
    mass = defaultdict(F)
    for x, px in paths(4, sticky_x):
        for g, pg in paths(4, sticky_g):
            mass[observe(x, g), x[-1]] += px * pg
    assert sum(mass.values()) == 1
    return dict(mass)


def recovery(sticky_x, sticky_g):
    # X spans steps -3 through 3. Independence and stationarity let us
    # marginalize G outside each scoring window without breaking its order.
    rows = [defaultdict(F) for _ in range(4)]
    event = F()
    for x, px in paths(7, sticky_x):
        if x[2:] != (1, 0, 0, 0, 0):
            continue
        event += px
        for g, pg in paths(4, sticky_g):
            for j, row in enumerate(rows):
                row[observe(x[j:j+4], g)] += px * pg
    assert event > 0 and all(sum(r.values()) == event for r in rows)
    return event, [{y: p / event for y, p in r.items()} for r in rows]


def posterior(mass, key):
    total, positive = defaultdict(F), defaultdict(F)
    for (y, truth), p in mass.items():
        total[key(y)] += p
        positive[key(y)] += p * truth
    return {y: positive[key(y)] / total[key(y)] for y in WORDS}


def score(prob, mass, clear):
    hit = {y: 2 * v >= 1 for y, v in prob.items()}
    brier = sum(p * (prob[y] - x)**2 for (y, x), p in mass.items())
    def error(x):
        return (sum(p for (y, t), p in mass.items() if t == x and hit[y] != x)
                / sum(p for (_, t), p in mass.items() if t == x))
    fp = tuple(sum(p for y, p in row.items() if hit[y]) for row in clear)
    return brier, error(1), error(0), *fp, sum(fp) / 4


def experiment():
    masses = {k: stationary(*law) for k, law in LAWS.items()}
    marg = {k: {y: sum(m.get((y, t), F()) for t in (0, 1)) for y in WORDS}
            for k, m in masses.items()}
    assert marg['A'] == marg['B'] and all(min(row.values()) > 0 for row in marg.values())
    odds = {k: posterior(m, lambda y: y) for k, m in masses.items()}
    current = {y: F(4, 7) * y[-1] for y in WORDS}
    assert all(posterior(m, lambda y: y[-1]) == current for m in masses.values())
    assert odds['C'] == current
    assert all(3 * odds['A'][y] + 4 * odds['B'][y] == 7 * current[y] for y in WORDS)
    fixed = (current, {y: F(4, 7) * y[-2] for y in WORDS},
             posterior(masses['A'], lambda y: (y[-1], sum(y[:-1]))),
             odds['A'], {y: odds['A'][y[-2::-1] + y[-1:]] for y in WORDS})
    results = {}
    for k, law in LAWS.items():
        event, clear = recovery(*law)
        scores = {name: score(pred, masses[k], clear)
                  for name, pred in zip(RULES, (*fixed, odds[k]), strict=True)}
        results[k] = event, scores
    return results


if __name__ == '__main__':
    for name, (mass, rows) in experiment().items():
        print(name, 'event', mass, 'Brier miss false_alarm clear0 clear1 clear2 clear3 clear_mean')
        for rule, scores in rows.items():
            print(rule, *scores)
