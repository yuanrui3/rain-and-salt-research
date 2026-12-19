"""Exact arithmetic for two histories crossed with two update schedules."""
from fractions import Fraction as F
from itertools import product

SIGNS = (-1, 1)
CELLS = tuple(product(SIGNS, repeat=2))
WEIGHTS = tuple(product((0, 1), repeat=2))


def mse(values):
    return F(sum(x*x for x in values), len(values))


def direct(prediction, target):
    errors = [prediction[c]-target[c] for c in CELLS]
    history = [(prediction[1, s]-prediction[-1, s]) -
               (target[1, s]-target[-1, s]) for s in SIGNS]
    schedule = [prediction[h, 1]-prediction[h, -1] for h in SIGNS]
    return mse(errors), mse(history), mse(schedule)


def project(errors):
    return tuple(F(sum(errors[h, s]*h**i*s**j for h, s in CELLS), 4)
                 for i, j in ((0, 0), (1, 0), (0, 1), (1, 1)))


def verify(errors, target):
    prediction = {c: target[c]+errors[c] for c in CELLS}
    endpoint, history, schedule = direct(prediction, target)
    b, h, s, i = project(errors)
    assert endpoint == b*b+h*h+s*s+i*i
    assert history == 4*(h*h+i*i)
    assert schedule == 4*(s*s+i*i)
    for u, v in WEIGHTS:
        joint = endpoint+u*history+v*schedule
        assert joint == b*b+(1+4*u)*h*h+(1+4*v)*s*s+(1+4*u+4*v)*i*i
    return endpoint, history, schedule


def main():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    count = 0
    for gap in (0, 3):
        target = {(h, s): 2 + (gap if h == 1 else 0) for h, s in CELLS}
        for values in product((-1, 0, 1), repeat=4):
            verify(dict(zip(CELLS, values, strict=True)), target)
            count += 1
    print('Quartets checked', count, 'weighted objectives', count*len(WEIGHTS))
    print('mode endpoint history schedule total_with_unit_weights')
    for name, a, b in (('B', 0, 0), ('H', 1, 0), ('S', 0, 1), ('I', 1, 1)):
        errors = {(h, s): h**a*s**b for h, s in CELLS}
        losses = verify(errors, target)
        assert losses == (1, 4*a, 4*b)
        print(name, *losses, sum(losses))
    shifted = {(h, s): target[h, s]+int(s == 1) for h, s in CELLS}
    negative = direct(shifted, shifted)
    assert negative == (0, 0, 1)
    print('Schedule-dependent target with perfect prediction', *negative)


if __name__ == '__main__':
    main()
