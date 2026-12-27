"""Independent determinant, census and direct certificate checks."""
from itertools import product
from pathlib import Path
from light_split import designs, summarize, witness


def measure(row, response):
    return sum(response[j] for j in range(3) if row[j])


def check():
    seen = set()
    tally = [0]*4
    gains = []
    for a, b, q in designs():
        key = tuple(sum(v << i for i, v in enumerate(r)) for r in (a, b, q))
        u, v, w = key
        seen.add((min(u, v), max(u, v), w))
        i, j, k = a
        l, m, n = b
        x, y, z = q
        dependent = i*m*z + j*n*x + k*l*y == k*m*x + i*n*y + j*l*z
        novel = bool(w & ~(u | v))
        tally[2*int(novel) + int(dependent)] += 1
        coeff, pair = witness(a, b, q)
        if dependent:
            assert not novel and pair is None
            s, t = coeff
            assert tuple(s*a[d]+t*b[d] for d in range(3)) == q
            errors = [abs(s*h+t*g) for h, g in product((-1, 1), repeat=2)]
            assert max(errors) == abs(s)+abs(t)
            gains.append(max(errors))
        else:
            assert coeff is None
            p, r = pair
            assert min(p+r) >= 0
            for row in (a, b):
                assert measure(row, p) == measure(row, r)
            assert measure(q, p) != measure(q, r)
    assert seen == {(a,b,c) for a,b,c in product(range(1,8), repeat=3)
                    if a < b and c not in (a,b)}
    counts, gain = summarize()
    assert sum(tally) == len(seen)
    assert tally == [counts[a,b] for a,b in product((False, True), repeat=2)]
    assert tally[0] and tally[1] and max(gains) == gain
    print(len(seen), tally, gain)
    return tally, gain


def verify_text(text, tally, gain):
    a, b, c, d = tally
    required = (f'{sum(tally)} invented designs', f'| No | {a} | {b} |',
                f'| Yes | {c} | {d} |', f'For the {b} exact reconstructions',
                f'unit-bounded input errors was {gain}.', f'for {c} cases.',
                f'yields {b} dependent designs', f'remaining {a} reuse')
    assert all(text.count(s) == 1 for s in required)


if __name__ == '__main__':
    verify_text(Path(__file__).with_name('LightSplit.md').read_text(), *check())
