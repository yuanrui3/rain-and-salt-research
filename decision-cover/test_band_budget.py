"""Independent-start disagreement bounds in units of one quarter."""
from collections import Counter
from itertools import product
from test_band_scan import positions, scan

assert __debug__


def scores(bits, weights):
    n = len(weights)
    return (2,) + tuple(sum(x * w for x, w in zip(bits[i:i + n], weights))
                        for i in (0, n))


def minimum(bits, weights):
    """Smallest useful subset of branch changes that displaces the winner."""
    p = scores(bits, weights)
    i = p.index(max(p))
    costs = []
    for j in range(3):
        if i == j:
            continue
        reachable = {0}
        for k, weight in enumerate(weights + weights):
            owner = 1 + k // len(weights)
            if (owner == i and bits[k]) or (owner == j and not bits[k]):
                reachable |= {v + weight for v in reachable}
        required = p[i] - p[j] + int(j > i)
        costs.extend(v for v in reachable if v >= required)
    return min(costs)


def check_single():
    excess = Counter()
    for weights in [(1, 3), (2, 2), (3, 1), (1, 1, 2), (1, 2, 1), (2, 1, 1)]:
        patterns = list(product((0, 1), repeat=2 * len(weights)))
        winners = {}
        for bits in patterns:
            a = sum(weights[k] for k in range(len(weights)) if bits[k])
            b = sum(weights[k] for k in range(len(weights)) if bits[k + len(weights)])
            winners[bits] = 0 if max(a, b) <= 2 else 1 if a >= b else 2
        for old in patterns:
            exact = min(sum(w for x, y, w in zip(old, new, weights + weights) if x != y)
                        for new in patterns if winners[old] != winners[new])
            assert exact == minimum(old, weights)
            p = sorted(scores(old, weights))
            excess[exact - (p[-1] - p[-2])] += 1
    assert excess == {0: 104, 1: 91, 2: 45}
    print('extra quarters over margin', sorted(excess.items()))


def relaxed(costs, budget):
    count = 0
    for cost in sorted(costs):
        if budget < cost:
            break
        count += 1
        budget -= cost
    return count


def compare(discrete):
    gaps = Counter()
    for old in positions:
        local, margins = [], []
        for k in ((0, 2, 4, 6) if discrete else (1, 3, 5)):
            active = tuple(2 * x - 2 <= k <= 2 * x for x in old)
            local.append(minimum(active, (2, 2)))
            p = sorted(scores(active, (2, 2)))
            margins.append(p[-1] - p[-2])
        for budget, actual in enumerate(scan(old, discrete)):
            bound = relaxed(local, budget)
            raw = relaxed(margins, budget)
            assert actual <= bound <= raw
            if budget == 6 and old == ((0, 0, 1, 3) if discrete else (1, 2, 1, 3)):
                assert (actual, bound) == (1, 3)
            gaps[bound - actual, raw - actual] += 1
    result = (sum(gaps.values()), sum(n for (x, y), n in gaps.items() if x),
              sum(n for (x, y), n in gaps.items() if y), max(x for x, y in gaps))
    assert result == ((20625, 6352, 8834, 2) if discrete else (15625, 9424, 13484, 2))
    print('discrete' if discrete else 'continuous', result)


if __name__ == '__main__':
    check_single()
    compare(True)
    compare(False)
