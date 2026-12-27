"""A sufficient phase test followed by the full guard when inconclusive."""
from math import ldexp
from unittest.mock import patch
from collections import Counter
import liquid_guard as g


def screen(h,seconds,a,b):
    if not (0<seconds<=64*1800 and float(seconds).is_integer() and
            2.**-200<=h<=2.**200 and abs(a)<=2.**200 and 0<b<=1.5):
        return False
    n = (int(seconds)+1799)//1800
    return a>=0 or h>=ldexp(abs(a),n+2)


def report():
    original = g.guard
    calls = Counter()
    def hybrid(h,seconds,a,b):
        if screen(h,seconds,a,b):
            assert g.strict(h,seconds,a,b)
            calls['cooling' if a<0 else 'nonnegative'] += 1
            return True,0
        accepted,cost = original(h,seconds,a,b)
        calls['fallback'] += 1
        calls['iterations'] += cost
        return accepted,cost
    with patch.object(g,'guard',hybrid):
        g.report()
    # The near-zero probes use b = 0.5, 1, 2 or 4. Check no probe passed
    # the screen before interpreting counts for the training replay.
    all_calls = calls.copy()
    calls.clear()
    with patch.object(g,'guard',hybrid):
        g.probes()
    for name,totals in [('training',all_calls-calls),('boundary',calls)]:
        print(name,*(totals[k] for k in ('nonnegative','cooling','fallback','iterations')))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report()
