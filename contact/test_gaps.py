"""Compare the reverse scan to all compatible complete histories."""
from itertools import product

from gaps import classify, possible
from witness import loss


def complete(times, state):
    last = None
    quiet = []
    for tick, value in zip(times, state, strict=True):
        if value == 'R':
            last = tick
            quiet.clear()
        else:
            quiet.append(tick)
    if last is None:
        return ('never',)
    if len(quiet) < 3 or quiet[-1]-quiet[0] < 2:
        return ('censored', times[-1])
    return ('bracket', last, quiet[0], quiet[-1]-quiet[0])


def exhaustive():
    schedules = histories = refinements = originals = 0
    for n in range(1, 9):
        for k, clock in enumerate((list(range(n)), [4*(i//2)+i%2 for i in range(n)])):
            expected = {}
            for symbols in product('RQ', repeat=n):
                answer = complete(clock, symbols)
                if k == 0:
                    assert answer == loss([11 if s == 'R' else 10 for s in symbols])
                    originals += 1
                expected[''.join(symbols)] = answer
            for symbols in product('RQ?', repeat=n):
                states = ''.join(symbols)
                variants = product(*('RQ' if s == '?' else s for s in states))
                exact = {expected[''.join(row)] for row in variants}
                got = possible(clock, states)
                assert got == exact
                schedules += 1
                histories += 2**states.count('?')
                # Independent criterion for a single identified interval.
                tail = states.rstrip('Q')
                identified = len(got) == 1 and next(iter(got))[0] == 'bracket'
                assert identified == (tail.endswith('R') and n-len(tail) >= 3)
                for i, value in enumerate(states):
                    if value != '?':
                        continue
                    r, q = (possible(clock, states[:i]+s+states[i+1:]) for s in 'RQ')
                    assert r <= got and q <= got and r | q == got
                    refinements += 1
    print('schedules', schedules, 'completions', histories, 'refinement_pairs', refinements)
    print('complete unit schedules agreeing with original', originals)


def thresholds():
    levels = [(lo, hi) for lo in range(-3, 4) for hi in range(lo, 4)]
    for a, b in product(levels, repeat=2):
        seen = {abs(x-y) > 1 for x in range(a[0], a[1]+1) for y in range(b[0], b[1]+1)}
        assert classify(a, b, 1) == {frozenset([False]): 'Q', frozenset([True]): 'R',
                                      frozenset([True, False]): '?'}[frozenset(seen)]
        assert classify(a, b, 1) == classify(b, a, 1)
    assert classify(None, (0, 0), 1) == classify((0, 0), None, 1) == '?'
    assert classify((1, 1), (1, 1), 0) == 'Q'
    print('interval pairs', len(levels)**2, 'plus missing and zero resolution')


def rejections():
    failures = [
        ('clock', possible, ([], '')),
        ('clock', possible, ([1], 'R')),
        ('clock', possible, ([0, 3, 3], 'RQQ')),
        ('clock', possible, ([0, 3, 2], 'RQQ')),
        ('clock', possible, ([0, 1.5], 'RQ')),
        ('clock', possible, ([False], 'R')),
        ('states', possible, ([0, 1], 'R')),
        ('states', possible, ([0, 1], 'RX')),
        ('states', possible, ([0], ['R'])),
        ('bounds', classify, ((1, -1), (0, 0), 1)),
        ('bounds', classify, (None, (0, 1.5), 1)),
        ('bounds', classify, ((0, 0), (True, 1), 1)),
        ('resolution', classify, ((0, 0), (0, 0), -1)),
        ('resolution', classify, (None, None, False))]
    for reason, fn, args in failures:
        try:
            fn(*args)
        except ValueError as error:
            if str(error) != reason:
                raise
        else:
            raise AssertionError('invalid input accepted')
    print('malformed records rejected', len(failures))


def examples():
    times = (0, 1, 4, 5, 8, 9, 12)
    early = ('bracket', 1, 4, 8)
    late = ('bracket', 5, 8, 4)
    censored = ('censored', 12)
    never = ('never',)
    cases = [
        ('complete', 'RRQQQQQ', {early}),
        ('obscured', 'RRQ?QQQ', {early, late}),
        ('last-missing', 'RRQQQQ?', {early, censored}),
        ('rebound', 'RRQRQQQ', {late}),
        ('before-rebound', 'R??RQQQ', {late}),
        ('never-or-lost', 'Q?QQQQQ', {never, early}),
        ('no-evidence', '???????', {never, censored, early, late,
                                          ('bracket', 0, 1, 11), ('bracket', 4, 5, 7)})]
    print('ticks', *times)
    for name, states, expected in cases:
        got = possible(times, states)
        assert got == expected
        print(name, states, *(':'.join(map(str, row)) for row in sorted(got)))
    assert possible([0, 1000, 2000], 'RQQ') == {('censored', 2000)}
    assert possible([0, 1000, 1001, 1002], 'RQQQ') == {('bracket', 0, 1000, 2)}
    print('PASS long gaps preserve visit counts and elapsed follow-up')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    thresholds()
    rejections()
    exhaustive()
    examples()
