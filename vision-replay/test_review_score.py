"""Five fixed slots. Exact index oracle independent of the time and review code."""
from collections import Counter
from dataclasses import replace
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from review_score import compare
from review_pair import Review
from label_join import Capture
from test_label_join import PLAN, SOURCE, S, MS, trial, reject, annotate
from test_support import records, PLAN as SHORT

T = 6025 * MS
A = (1, 1, 1, 0, 0)
B = (1, 0, 0, 1, 0)
Y = (1, 1, 0, 0, 0)


def sheet(keys, images, cases):
    original, other, a, b = [], [], [], []
    for i, (k, im, state) in enumerate(zip(keys, images, cases, strict=True)):
        if k.image is not None:
            x = Review((Y[i], Y[i]), (0, 0), (0, 0))
            if state == 'g':
                z = replace(x, glare=(1, 0))
            elif state == 'b':
                z = replace(x, blade=(0, 1))
            elif state == 'x':
                z = replace(x, glass=(1-Y[i], Y[i]))
            else:
                z = x
            original.append((im, x))
            other.append((im, z))
        a.append((k, A[i] if k.status == 'ready' else None))
        b.append((k, B[i] if k.status == 'ready' else None))
    return tuple(original), tuple(other), tuple(a), tuple(b)


def run(keys, rows, plan=PLAN, end=9*S):
    return compare(SOURCE, plan, keys, *rows, T-1, T, end, limits=(4*MS, 0))


def check_design():
    keys, _ = trial(0, 54)
    images = tuple(annotate(i)[0] for i in (40, 60, 80, 100, 120))
    spans = [k.image.envelope() for k in keys]
    assert spans == [(t*S-4*MS, t*S) for t in range(5, 10)]
    assert [i for i, (lo, hi) in enumerate(spans) if T <= lo and hi < T+2*S] == [2, 3]
    assert all(hi < T or lo >= T for lo, hi in spans)
    totals = Counter()
    coverage = Counter()
    # Follow-up after the original fully observed index assumption failed.
    # For a missing image the end could be at either edge of its 50 ms bin.
    possible = {i for i in range(5) for end in ((5+i)*S, (5+i)*S + 50*MS - 1)
                if end >= T and end - 4*MS < T + 2*S}
    assert possible == {1, 2, 3}
    discrepant = eligible = 0
    for cases in product('agbxsm', repeat=5):
        current = tuple(replace(k, status='short_history') if c == 's' else
                        replace(k, status='missing', image=None) if c == 'm' else k
                        for k, c in zip(keys, cases))
        rows = sheet(current, images, cases)
        panel, r = run(current, rows)
        paired = tuple(i for i, c in enumerate(cases) if c in 'ag')
        assert tuple(k for k, _ in panel) == current
        for i, (_, review) in enumerate(panel):
            assert review.glass == (Y[i] if cases[i] in 'ags' else None)
            assert review.group() == (('glass' if i < 2 else 'clean')
                                      if cases[i] in 'as' else 'unresolved')
        assert r.paired == paired
        # Per-slot A minus B errors are 0, -1, +1, -1, 0.
        delta = int(2 in paired) - int(1 in paired) - int(3 in paired)
        assert r.brier == (F(delta, len(paired)) if paired else None)
        assert r.obstructed == sum(i < 2 for i in paired)
        assert r.misses == (0, int(1 in paired))
        coverage[len(paired)] += 1
        pair = tuple(i for i in (2, 3) if i in paired)
        totals[pair] += 1
        nominal = len(pair) == 2
        scored = r.rate_delta() is not None
        discrepant += nominal != scored
        eligible += scored
        uncertain = any(cases[i] == 'm' for i in possible - {2, 3})
        if uncertain:
            assert {'missing', 'ambiguous membership'} <= set(r.censored)
        if nominal and not uncertain:
            assert r.recovery == pair and not r.censored
            assert r.false_positives == (1, 1) and r.rate_delta() == 0
        else:
            assert r.recovery == () and r.censored
            assert r.false_positives is None and r.rate_delta() is None
    # Check both independent marginal distributions analytically.
    assert totals == {(): 16*216, (2,): 8*216, (3,): 8*216, (2, 3): 4*216}
    from math import comb
    assert coverage == {n: comb(5, n) * 2**n * 4**(5-n) for n in range(6)}
    assert discrepant == 144 and eligible == 720
    print('Nominal recovery indices', sorted(totals.items()))
    print('Disagree with nominal expectation', discrepant, 'fully scoreable', eligible)
    print('Paired current samples', sorted(coverage.items()))
    return keys, images


def check_controls(keys, images):
    p, q, a, b = sheet(keys, images, 'aagaa')
    panel, r = run(keys, (p, q, a, b))
    swapped, alt = run(keys, (q[::-1], p[::-1], b[::-1], a[::-1]))
    assert panel == swapped and r.brier == -alt.brier == F(-1, 5)
    assert r.misses == alt.misses[::-1] and r.rate_delta() == -alt.rate_delta() == 0
    reject(run, keys, (p[1:], q, a, b))
    reject(run, keys, (p, q, a[1:], b))
    reject(run, keys, (p, q, a, b+b[:1]))
    altered = (replace(keys[0], tick=keys[0].tick+1), 1)
    reject(run, keys, (p, q, (altered, *a[1:]), b))
    bad = ((p[0][0], replace(p[0][1], glass=(0, 0))), *p[1:])
    reject(run, keys, (bad, bad, a, b))
    # The last slot lies beyond observation support and is explicitly unknown.
    _, early = run(keys, sheet(keys, images, 'aaaab'), end=T+2*S-1)
    assert 'short observation' in early.censored and early.rate_delta() is None
    assert early.paired == (0, 1, 2, 3)
    # Two possible exposure supports with the same other four receipts.
    # Missing receipt vs. retained timestamp with unknown glass.
    gap = keys[:1] + (replace(keys[1], status='missing', image=None),) + keys[2:]
    _, no_time = run(gap, sheet(gap, images, 'amaaa'))
    _, no_label = run(keys, sheet(keys, images, 'abaaa'))
    assert no_time.paired == no_label.paired == (0, 2, 3, 4)
    assert no_time.rate_delta() is None and no_label.rate_delta() == 0
    assert 6*S < T < 6*S+36*MS < 6*S+40*MS < 6*S+50*MS
    # Alternative schedule-level witness only. This does not assert that
    # a specific omitted log message had these times or these scores.
    clock = dict(main_start=6*S+36*MS, wide_start=6*S+36*MS,
                 main_end=6*S+40*MS, wide_end=6*S+40*MS)
    later = replace(keys[1].image, **clock, available=6*S+65*MS)
    other = (keys[0], replace(keys[1], image=later), *keys[2:])
    im = (images[0], replace(images[1], **clock), *images[2:])
    late_p, _, late_a, late_b = sheet(other, im, 'aaaaa')
    now_clear = (late_p[0], (im[1], Review((0, 0), (0, 0), (0, 0))), *late_p[2:])
    _, three = run(other, (now_clear, now_clear, late_a, late_b))
    assert three.recovery == (1, 2, 3) and three.rate_delta() == F(1, 3)
    assert (other[0], replace(other[1], status='missing', image=None), *other[2:]) == gap
    # Anchor is a real output of the synthetic binder, not a replaced status.
    for data, states, cause in (
        (records(24, 24, drop=80), 'aams', 'missing'),
        (records(25, 49), 'abaa', 'ambiguous state')):
        ks = tuple(k for k, _ in data)
        ims = []
        for k in ks:
            v = k.image
            ims.append(None if v is None else Capture(SOURCE, k.segment, v.main, v.wide,
                       v.main_start, v.main_end, v.wide_start, v.wide_end))
        _, result = run(ks, sheet(ks, ims, states), plan=SHORT)
        assert cause in result.censored and result.rate_delta() is None
        if cause == 'missing':
            assert [k.status for k in ks] == ['ready', 'ready', 'missing', 'short_history']
            assert result.paired == (0, 1) and 'short_history' in result.censored
        else:
            assert result.paired == (0, 2, 3)
            reject(run, ks, sheet(ks, ims, 'aaaa'), SHORT)
    print('PASS all 7776 schedules, order and arm controls, partial support and bound replays')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('verification requires assertions')
    check_controls(*check_design())
