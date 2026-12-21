"""Invented histories only. No access to the study fixture."""
from itertools import product
from resolution import quantize, interval, possible, enumerate_levels, observe, effect


def verify(q, deltas, expected=None):
    history = tuple((x, 0) for x in (0, 0, *deltas))
    obs = observe(history, q)
    answers = set(possible(obs, q))
    assert answers == enumerate_levels(obs, q)
    assert effect(history) in answers
    if expected is not None:
        assert answers == expected, (obs, answers, expected)
    return answers


def run():
    for q in range(1, 18):
        for x in range(-80, 81):
            y = quantize(x, q)
            assert y == min((q*j for j in range(-90, 91)),
                            key=lambda v: (abs(x-v), -v))
            a, b = interval(y, q)
            assert a <= x <= b and b-a+1 == q
            assert quantize(a-1, q) == y-q and quantize(b+1, q) == y+q
    assert quantize(-2, 4) == 0 and quantize(2, 4) == 4
    verify(1, [10, -10, 0], {('never',)})
    verify(1, [-11, 10, -10, 10], {('bracket', 2, 3, 2)})
    verify(4, [-20, -20, 20], {('censored', 4)})
    # Forced at 2, possible rebound at 5. Impossible to end at 3 or 4.
    verify(4, [20, 0, 0, -12, 0, 0, 0], {('bracket', 2, 3, 5), ('bracket', 5, 6, 2)})
    verify(4, [0, 8, 0], {('never',), ('censored', 4)})
    total = 0
    for q in (1, 2, 3, 4, 8, 16):
        for heights in product((-16, -10, 0, 10, 16), repeat=4):
            verify(q, heights)
            total += 1
    print('PASS signed ties, thresholds, rebound, separated brackets and', total, 'invented series')


if __name__ == '__main__':
    run()
