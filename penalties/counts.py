"""Reconstruct integer energy and feasible count pairs from released summaries."""

from decimal import Decimal as D, ROUND_CEILING, ROUND_FLOOR
from itertools import product
from math import isqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EPS = D('1e-12')


def require(ok):
    if not ok:
        raise ValueError('inconsistent summary')


def row(file, *prefix):
    matches = [r[len(prefix):] for r in map(str.split, (ROOT/file).read_text().splitlines())
               if tuple(r[:len(prefix)]) == prefix]
    require(len(matches) == 1)
    return matches[0]


def energy(x, n):
    require(n > 0 and x.is_finite() and x >= 0)
    return tuple(n*(255*max(D(0), x+t))**2 for t in (-EPS, EPS))


def integer(x, n):
    low, high = energy(x, n)
    k = int(low.to_integral_value(rounding=ROUND_CEILING))
    require(k == high.to_integral_value(rounding=ROUND_FLOOR))
    # A separate search over candidate integers compares on the RMS scale.
    require(k < 10000)
    fits = [i for i in range(10000) if abs((D(i)/n).sqrt()/255-x) <= EPS]
    require(fits == [k])
    return k


def partitions(total, maximum):
    if not total:
        yield ()
    for d in range(min(maximum, isqrt(total)), 0, -1):
        for rest in partitions(total-d*d, d):
            yield (d,)+rest


def bounds(n, changed, total, singled, unit):
    """Return all feasible (unequal, equal nonzero) pair counts."""
    require(n >= 1 and 0 <= changed <= 2*n and 0 <= singled <= total < 10000)
    first = isqrt(singled)
    require(first*first == singled)
    cases = set()
    for rest in partitions(total-singled, 2 if unit else isqrt(total)):
        diffs = ((first,) if first else ())+rest
        if len(rest) >= n or (unit and first > 2):
            continue
        # Under unit changes only, 1 costs one branch and 2 costs two.
        # Otherwise every positive d here costs either one or two.
        low, high = (sum(diffs),)*2 if unit else (len(diffs), 2*len(diffs))
        for used in range(low, min(high, changed)+1):
            z, rem = divmod(changed-used, 2)
            if not rem and z+len(diffs) <= n:
                cases.add((len(diffs), z))
    return cases


def reachable(n, changed, total, singled, unit):
    """Independent check by appending actual nonzero branch changes."""
    cap = 1 if unit else isqrt(total)+1
    types = {(int(a != 0)+int(b != 0), (a-b)**2, int(a != b), int(a == b != 0))
             for a, b in product(range(-cap, cap+1), repeat=2)
             if (a or b) and (a-b)**2 <= total}
    todo = {(c, e, u, z) for c, e, u, z in types if e == singled}
    if not singled:
        todo.add((0, 0, 0, 0))
    seen, result = set(), set()
    while todo:
        state = todo.pop()
        if state in seen:
            continue
        seen.add(state)
        c, e, u, z = state
        if c == changed and e == total:
            result.add((u, z))
        if u+z+(singled == 0 and z == 0) >= n:
            continue
        for dc, de, du, dz in types:
            if c+dc <= changed and e+de <= total:
                todo.add((c+dc, e+de, u+du, z+dz))
    return result


def small():
    checked = 0
    for unit in (False, True):
        # Enumerate all records up to energy 4. For nonzero difference
        # d <= 2 both-branch solutions exist within [-3,3].
        cap = 1 if unit else 3
        for n in range(1, 4):
            actual = {}
            for record in product(range(-cap, cap+1), repeat=2*n):
                pairs = list(zip(record[::2], record[1::2]))
                energies = [(a-b)**2 for a, b in pairs]
                if sum(energies) > 4:
                    continue
                key = (sum(x != 0 for x in record), sum(energies), energies[0])
                outcome = sum(a != b for a, b in pairs), sum(a == b != 0 for a, b in pairs)
                actual.setdefault(key, set()).add(outcome)
            for changed, total, first in product(range(2*n+1), range(5), (0, 1, 4)):
                if first > total:
                    continue
                data = (changed, total, first)
                require(bounds(n, *data, unit) == reachable(n, *data, unit) ==
                        actual.get(data, set()))
                checked += 1
    for fun, args in [(integer, (D('.0001'), 164)), (bounds, (2, 5, 1, 1, False)),
                      (bounds, (2, 2, 4, 2, False)), (bounds, (3, 2, 2, 4, False))]:
        try:
            fun(*args)
        except ValueError:
            continue
        raise AssertionError('accepted invalid record')
    print('small exhaustive summaries', checked, 'invalid rejected 4')


def difference(a, b):
    return a[0]-b[1], a[1]-b[0]


def fmt(x):
    tick = D('1e-9')
    low = x[0].quantize(tick, rounding=ROUND_FLOOR)
    high = x[1].quantize(tick, rounding=ROUND_CEILING)
    return f'[{low:.9f},{high:.9f}]'


def run():
    small()
    n = int(row('weather.txt', 'pairs')[0])
    require(n == 164)
    results = {}
    for tag in ('continuous', 'byte'):
        for i, arm in enumerate(('main', 'both')):
            totals = []
            for subset, size in [('all', n), ('omit30', n-1)]:
                x = D(row('stages.txt', 'rms', subset, tag+'_input')[i])
                if tag == 'byte':
                    k = D(integer(x, size))
                    totals.append((k, k))
                else:
                    totals.append(energy(x, size))
            omitted = difference(*totals)
            require(omitted[0] >= 0)
            results[tag, arm] = totals[0], omitted
            print(tag, arm, 'full', fmt(totals[0]), 'without', fmt(totals[1]),
                  'abs30', fmt(tuple(v.sqrt() for v in omitted)))
            if tag == 'byte':
                changed = int(row('weather.txt', 'counts', arm)[-2])
                params = (n, changed, int(totals[0][0]), int(omitted[0]))
                for unit in (False, True):
                    cases = bounds(*params, unit)
                    require(cases == reachable(*params, unit))
                    require(unit or cases)
                    label = 'unit' if unit else 'unrestricted'
                    if cases:
                        active, cancel = zip(*cases)
                        print(arm, label, 'changed', changed, 'active', min(active), max(active),
                              'cancel', min(cancel), max(cancel), 'joint counts', len(cases))
                    else:
                        print(arm, label, 'infeasible')
        all_diff, one_diff = [difference(a, b) for a, b in zip(
            results[tag, 'both'], results[tag, 'main'])]
        require(all_diff[0] > 0)
        ratios = [a/b for a, b in product(one_diff, all_diff)]
        print(tag, 'increase', fmt(all_diff), 'pair30 share', fmt((min(ratios), max(ratios))))


if __name__ == '__main__':
    run()
