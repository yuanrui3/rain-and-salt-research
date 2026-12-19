"""Independent scalar checks with exact fractions for the prescribed fixtures."""
from fractions import Fraction as F
from functools import lru_cache
import math


def mean(items):
    return sum(items, F(0)) / len(items)


def percentile(values):
    values = sorted(values)
    k, r = divmod(19 * (len(values) - 1), 20)
    return values[k] + (values[k+1] - values[k]) * F(r, 20)


def verify(case, frames, predictions, threshold, metrics, drift):
    def clock(r):
        return r if case == 'rank' else r*r+r

    @lru_cache(None)
    def sample(r, i):
        t = F(r*r+r, 16384)
        a = F(1, 8 if i >= 64 else 2 if i <= 3 else 4)
        if case == 'global':
            return a + a*t
        if i < 64 and case in ('surface', 'local', 'rank'):
            return a + t * F(i % 8 + 1, 32)
        if case == 'transient' and 45 <= r <= 54 and i <= 3:
            return a + F(1, 8)
        return a

    def check(actual, exact):
        assert math.isclose(float(actual), float(exact), rel_tol=0, abs_tol=1e-12)

    fit = [r for r in range(100) if r < 35 or r > 64]
    test = range(40, 60)
    for r in range(100):
        for i in range(80):
            check(frames[r, i], sample(r, i))
    level = percentile([sample(r, i) for r in fit for i in range(64)])
    check(threshold, level)
    check(drift, mean([abs(sample(r, 64) - sample(0, 64)) for r in test]))
    constant = [mean([sample(r, i) for r in fit]) for i in range(80)]
    for m in range(3):
        errors, tails, overlap, reference = [], [], [], []
        for j, r in enumerate(test):
            before = max(k for k in fit if k < r)
            after = min(k for k in fit if k > r)
            a, b = clock(after) - clock(r), clock(r) - clock(before)
            if m == 0:
                guess = constant
            elif m == 1:
                guess = [sample(before if b <= a else after, i) for i in range(80)]
            else:
                guess = [(a*sample(before, i)+b*sample(after, i))/(a+b) for i in range(80)]
            target = [sample(r, i) for i in range(80)]
            for i, value in enumerate(guess):
                check(predictions[m, j, i], value)
            errors.append(mean([abs(guess[i]-target[i]) for i in range(64)]))
            reference.append(mean([abs(guess[i]-target[i]) for i in range(64, 80)]))
            tails.append(abs(percentile(guess[:64])-percentile(target[:64])))
            u, v = [{i for i in range(64) if row[i] > level} for row in (guess, target)]
            assert u == {i for i in range(64) if predictions[m, j, i] > threshold}
            assert v == {i for i in range(64) if frames[r, i] > threshold}
            if u | v:
                overlap.append(F(len(u & v), len(u | v)))
        mae, tail, iou, empty, panel = metrics[m]
        check(mae, mean(errors))
        check(tail, mean(tails))
        check(panel, mean(reference))
        assert empty == 20-len(overlap)
        if overlap:
            check(iou, mean(overlap))
        else:
            assert math.isnan(iou)
