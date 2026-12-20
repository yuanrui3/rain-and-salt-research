"""Separate oracle on small integer inputs. No contact data."""
from fractions import Fraction as F
from itertools import combinations
from random import Random
from class_risk import measure, squared_distances


def audit(values, keys):
    n = len(keys)
    errors = F(0)
    determined = 0
    best, pair = F(0), None
    for i, x in enumerate(values):
        members = [v for v, k in zip(values, keys) if k == keys[i]]
        determined += int(all(v == x for v in members))
        for j, observed in enumerate(x):
            average = F(sum(v[j] for v in members), len(members))
            errors += (observed-average)**2
    for a, b in combinations(range(n), 2):
        loss = sum((p-q)**2 for p, q in zip(values[a], values[b]))
        if keys[a] == keys[b] and loss > best:
            best, pair = loss, (a, b)
    return errors/n, F(best, 4), pair, determined


if __name__ == '__main__':
    rng = Random(2117)
    for i in range(200):
        keys = [rng.randrange(4) for _ in range(rng.randrange(1, 15))]
        data = [[rng.randrange(-3, 4) for _ in range(3)] for k in keys]
        shaped = [[v] for v in data]
        assert measure(shaped, keys, squared_distances(shaped)) == audit(data, keys)
    print('PASS 200 exact checks on invented vectors')
