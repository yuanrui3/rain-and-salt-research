"""Exhaustive verification for Offset.md. Use doubled units for exact half steps."""

from itertools import product
from gaps import classify, possible
from offset import shared


def check(ok):
    if not ok:
        raise AssertionError('common reference test failed')


def reverse(v):
    return None if v is None else (-v[1], -v[0])


def enumerate_regions(t, visits, ref, tau):
    lo, hi = ref
    cuts = {lo, hi}
    for v in visits:
        if v is not None:
            cuts.update(s-x for x in v for s in (-tau, tau) if lo <= s-x <= hi)
    cuts = sorted(cuts)
    mids = [x+y for x, y in zip(cuts, cuts[1:])]
    outcomes = set()
    for b in [2*x for x in cuts] + mids:
        states = ''.join('?' if v is None else
                         classify((2*v[0]+b, 2*v[1]+b), (0, 0), 2*tau)
                         for v in visits)
        outcomes.update(possible(t, states))
    return outcomes


def compare(t, visits, ref, tau):
    exact = shared(t, visits, ref, tau)
    check(exact == enumerate_regions(t, visits, ref, tau))
    check(exact == shared(t, tuple(map(reverse, visits)), reverse(ref), tau))
    states = ''.join('?' if v is None else
                     classify((v[0]+ref[0], v[1]+ref[1]), (0, 0), tau)
                     for v in visits)
    wide = possible(t, states)
    check(exact <= wide)
    if ref[0] == ref[1]:
        check(exact == wide)
    return exact < wide


def main():
    options = (None, (-2, -2), (-1, 0), (0, 0), (0, 1), (2, 2))
    for ref in ((-1, 1), (0, 0)):
        runs = strict = 0
        for n in range(1, 6):
            t = tuple(2*i-i%2 for i in range(n))
            for visits in product(options, repeat=n):
                strict += compare(t, visits, ref, 1)
                runs += 1
        check(runs == 9330)
        print('offset', ref, 'records', runs, 'strict', strict, 'ties', runs-strict)

    t = (0, 1, 4, 5, 8)
    visits = tuple((x, x) for x in (-2, 2, 0, 0, 0))
    check(compare(t, visits, (-1, 1), 1))
    check(shared(t, visits, (-1, 1), 1) ==
          {('bracket', 0, 1, 7), ('bracket', 1, 4, 4)})
    print('opposite shifts exclude never, retain both loss brackets')
    pair = ((-1, -1), (1, 1))
    check(('never',) in shared(t[:2], pair, (-1, 1), 1))
    for b in (-1, 1):
        check(('never',) not in shared(t[:2], pair, (b, b), 1))
    compare(t[:2], pair, (-1, 1), 1)
    compare(t, visits, (-3, 1), 0)
    compare(t, visits, (1, 1), 1)
    compare(t, (None,)*5, (-2, 3), 1)
    print('PASS singleton boundary, asymmetric reflection, fixed shift, missing visits')
    bad = [
        ((), (), (-1, 1), 1), (t, visits[:4], (-1, 1), 1),
        (t, None, (-1, 1), 1), (t, visits, None, 1),
        (t, visits, (2, 1), 1), (t, visits, (0, 1.0), 1),
        (t, visits, (-1, 1), -1), (t, visits, (-1, 1), True),
        (t, ((2, 1),)+visits[1:], (0, 0), 1),
    ]
    for args in bad:
        try:
            shared(*args)
        except ValueError:
            continue
        raise AssertionError('invalid record accepted')
    print('malformed records rejected', len(bad))


if __name__ == '__main__':
    main()
